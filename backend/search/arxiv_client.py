"""arxiv API client using the arxiv PyPI package."""

import asyncio

import arxiv


async def search(query: str, max_results: int = 10) -> list[dict]:
    """Search arxiv for papers matching the query."""

    def _sync_search():
        client = arxiv.Client()
        results = []
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.Relevance,
        )
        for paper in client.results(search):
            results.append(
                {
                    "source": "arxiv",
                    "external_id": paper.entry_id.split("/abs/")[-1],
                    "title": paper.title,
                    "authors": [a.name for a in paper.authors],
                    "abstract": paper.summary[:500],
                    "year": paper.published.year if paper.published else None,
                    "url": paper.entry_id,
                    "categories": paper.categories,
                    "citation_count": None,
                }
            )
        return results

    return await asyncio.to_thread(_sync_search)
