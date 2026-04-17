"""Semantic Scholar API client using httpx."""

import httpx

from backend.config import settings

BASE_URL = "https://api.semanticscholar.org/graph/v1"
DEFAULT_FIELDS = "title,abstract,year,citationCount,url,authors,venue,externalIds"


def _headers() -> dict:
    headers = {}
    if settings.s2_api_key:
        headers["x-api-key"] = settings.s2_api_key
    return headers


async def search(query: str, limit: int = 10) -> list[dict]:
    """Search Semantic Scholar for papers."""
    params = {
        "query": query,
        "limit": limit,
        "fields": DEFAULT_FIELDS,
    }
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            f"{BASE_URL}/paper/search",
            params=params,
            headers=_headers(),
        )
        resp.raise_for_status()
        data = resp.json().get("data", [])

    results = []
    for paper in data:
        ext_ids = paper.get("externalIds") or {}
        results.append(
            {
                "source": "semantic_scholar",
                "external_id": paper.get("paperId", ""),
                "title": paper.get("title", ""),
                "authors": [a.get("name", "") for a in (paper.get("authors") or [])],
                "abstract": (paper.get("abstract") or "")[:500],
                "year": paper.get("year"),
                "venue": paper.get("venue", ""),
                "url": paper.get("url", ""),
                "citation_count": paper.get("citationCount"),
                "arxiv_id": ext_ids.get("ArXiv"),
            }
        )
    return results


async def get_paper(paper_id: str) -> dict | None:
    """Get detailed info for a single paper by Semantic Scholar ID or arxiv ID."""
    fields = "title,abstract,year,citationCount,references,citations,url,authors,venue,externalIds"
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.get(
            f"{BASE_URL}/paper/{paper_id}",
            params={"fields": fields},
            headers=_headers(),
        )
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.json()


async def get_recommendations(paper_id: str, limit: int = 10) -> list[dict]:
    """Get recommended papers based on a seed paper."""
    async with httpx.AsyncClient(timeout=30) as client:
        resp = await client.post(
            "https://api.semanticscholar.org/recommendations/v1/papers/",
            json={"positivePaperIds": [paper_id]},
            params={"limit": limit, "fields": DEFAULT_FIELDS},
            headers=_headers(),
        )
        if resp.status_code != 200:
            return []
        data = resp.json().get("recommendedPapers", [])

    results = []
    for paper in data:
        results.append(
            {
                "source": "semantic_scholar",
                "external_id": paper.get("paperId", ""),
                "title": paper.get("title", ""),
                "authors": [a.get("name", "") for a in (paper.get("authors") or [])],
                "abstract": (paper.get("abstract") or "")[:500],
                "year": paper.get("year"),
                "url": paper.get("url", ""),
                "citation_count": paper.get("citationCount"),
            }
        )
    return results
