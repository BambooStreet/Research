"""Unified paper service: search, details, expand, with caching and rate limiting."""

import hashlib
import json
import time
from typing import Any

from backend.search import arxiv_client, semantic_scholar
from backend.search.rate_limit import get_limiter

# Simple in-memory cache: key -> (timestamp, data)
_cache: dict[str, tuple[float, Any]] = {}
CACHE_TTL = 600  # 10 minutes


def _cache_key(prefix: str, **kwargs) -> str:
    raw = json.dumps(kwargs, sort_keys=True)
    return f"{prefix}:{hashlib.md5(raw.encode()).hexdigest()}"


def _get_cached(key: str) -> Any | None:
    if key in _cache:
        ts, data = _cache[key]
        if time.monotonic() - ts < CACHE_TTL:
            return data
        del _cache[key]
    return None


def _set_cache(key: str, data: Any):
    _cache[key] = (time.monotonic(), data)


async def search_papers(
    query: str, source: str = "both", limit: int = 10
) -> list[dict]:
    """Search papers from arxiv and/or Semantic Scholar."""
    key = _cache_key("search", query=query, source=source, limit=limit)
    cached = _get_cached(key)
    if cached is not None:
        return cached

    results = []

    if source in ("arxiv", "both"):
        limiter = get_limiter("arxiv")
        await limiter.acquire()
        try:
            arxiv_results = await arxiv_client.search(query, max_results=limit)
            results.extend(arxiv_results)
        except Exception as e:
            results.append({"error": f"arxiv search failed: {str(e)}", "source": "arxiv"})

    if source in ("semantic_scholar", "both"):
        limiter = get_limiter("semantic_scholar")
        await limiter.acquire()
        try:
            s2_results = await semantic_scholar.search(query, limit=limit)
            results.extend(s2_results)
        except Exception as e:
            results.append({"error": f"S2 search failed: {str(e)}", "source": "semantic_scholar"})

    # Deduplicate by title (simple heuristic)
    seen_titles: set[str] = set()
    deduped = []
    for r in results:
        title_key = r.get("title", "").lower().strip()
        if title_key and title_key not in seen_titles:
            seen_titles.add(title_key)
            deduped.append(r)

    _set_cache(key, deduped)
    return deduped


async def get_paper_details(paper_ids: list[str]) -> list[dict]:
    """Get detailed info for a list of paper IDs."""
    results = []
    for pid in paper_ids:
        key = _cache_key("detail", paper_id=pid)
        cached = _get_cached(key)
        if cached is not None:
            results.append(cached)
            continue

        limiter = get_limiter("semantic_scholar")
        await limiter.acquire()
        try:
            detail = await semantic_scholar.get_paper(pid)
            if detail:
                _set_cache(key, detail)
                results.append(detail)
            else:
                results.append({"paper_id": pid, "error": "Not found"})
        except Exception as e:
            results.append({"paper_id": pid, "error": str(e)})

    return results


async def expand_related_papers(
    seed_paper_ids: list[str], limit: int = 10
) -> list[dict]:
    """Find related papers using Semantic Scholar recommendations."""
    all_related: list[dict] = []
    for pid in seed_paper_ids[:3]:  # Limit seed papers to avoid rate limiting
        key = _cache_key("related", paper_id=pid, limit=limit)
        cached = _get_cached(key)
        if cached is not None:
            all_related.extend(cached)
            continue

        limiter = get_limiter("semantic_scholar")
        await limiter.acquire()
        try:
            related = await semantic_scholar.get_recommendations(pid, limit=limit)
            _set_cache(key, related)
            all_related.extend(related)
        except Exception as e:
            all_related.append({"error": f"Recommendations failed for {pid}: {str(e)}"})

    # Deduplicate
    seen: set[str] = set()
    deduped = []
    for r in all_related:
        eid = r.get("external_id", "")
        if eid and eid not in seen:
            seen.add(eid)
            deduped.append(r)

    return deduped[:limit]
