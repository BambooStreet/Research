"""Tool definitions for Claude's tool-use feature.

These are the JSON schema dicts passed to the Anthropic API.
Actual execution is in tool_executor.py.
"""

SEARCH_PAPERS = {
    "name": "search_papers",
    "description": (
        "Search for academic papers on arxiv and Semantic Scholar. "
        "Returns title, abstract, authors, year, citation count, and paper ID."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "query": {
                "type": "string",
                "description": "Search query (keywords, phrases, or paper topic)",
            },
            "source": {
                "type": "string",
                "enum": ["arxiv", "semantic_scholar", "both"],
                "description": "Which source to search. Default: both",
            },
            "limit": {
                "type": "integer",
                "description": "Max results per source. Default: 10",
            },
        },
        "required": ["query"],
    },
}

GET_PAPER_DETAILS = {
    "name": "get_paper_details",
    "description": (
        "Get detailed information about specific papers including "
        "full abstract, citation count, references, and related papers."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "paper_ids": {
                "type": "array",
                "items": {"type": "string"},
                "description": "List of paper IDs (arxiv IDs or Semantic Scholar IDs)",
            },
        },
        "required": ["paper_ids"],
    },
}

EXPAND_RELATED_PAPERS = {
    "name": "expand_related_papers",
    "description": (
        "Given seed paper IDs, find related/recommended papers to broaden the search. "
        "Uses Semantic Scholar's recommendation engine."
    ),
    "input_schema": {
        "type": "object",
        "properties": {
            "seed_paper_ids": {
                "type": "array",
                "items": {"type": "string"},
                "description": "Paper IDs to use as seeds for finding related work",
            },
            "limit": {
                "type": "integer",
                "description": "Max related papers to return. Default: 10",
            },
        },
        "required": ["seed_paper_ids"],
    },
}

ALL_TOOLS = [SEARCH_PAPERS, GET_PAPER_DETAILS, EXPAND_RELATED_PAPERS]
