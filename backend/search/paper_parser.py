"""Extract metadata from uploaded PDF/TXT files."""

import re
from pathlib import Path


async def extract_metadata_from_pdf(file_path: str) -> dict:
    """Extract title, authors, and abstract from a PDF using PyMuPDF."""
    import fitz  # PyMuPDF

    doc = fitz.open(file_path)
    metadata = doc.metadata or {}

    # Try metadata first
    title = metadata.get("title", "").strip()
    author = metadata.get("author", "").strip()

    # Fallback: extract from first page text
    first_page_text = ""
    if doc.page_count > 0:
        first_page_text = doc[0].get_text()

    if not title:
        # Heuristic: first non-empty line is often the title
        lines = [l.strip() for l in first_page_text.split("\n") if l.strip()]
        title = lines[0] if lines else Path(file_path).stem

    # Extract abstract
    abstract = ""
    abstract_match = re.search(
        r"(?i)abstract[:\s]*\n?(.*?)(?:\n\s*\n|introduction|keywords|1[\.\s])",
        first_page_text,
        re.DOTALL,
    )
    if abstract_match:
        abstract = abstract_match.group(1).strip()[:1000]

    # Full text for analysis
    full_text = ""
    for page in doc:
        full_text += page.get_text()

    doc.close()

    authors = [a.strip() for a in author.split(",")] if author else []

    return {
        "title": title,
        "authors": authors,
        "abstract": abstract,
        "full_text": full_text[:10000],  # Limit for context window
    }


async def extract_metadata_from_txt(file_path: str) -> dict:
    """Extract metadata from a plain text file."""
    text = Path(file_path).read_text(encoding="utf-8", errors="replace")
    lines = [l.strip() for l in text.split("\n") if l.strip()]

    title = lines[0] if lines else Path(file_path).stem
    abstract = ""
    abstract_match = re.search(
        r"(?i)abstract[:\s]*\n?(.*?)(?:\n\s*\n|introduction|keywords|1[\.\s])",
        text,
        re.DOTALL,
    )
    if abstract_match:
        abstract = abstract_match.group(1).strip()[:1000]

    return {
        "title": title,
        "authors": [],
        "abstract": abstract,
        "full_text": text[:10000],
    }


async def extract_metadata(file_path: str) -> dict:
    """Route to appropriate parser based on file extension."""
    ext = Path(file_path).suffix.lower()
    if ext == ".pdf":
        return await extract_metadata_from_pdf(file_path)
    elif ext in (".txt", ".text"):
        return await extract_metadata_from_txt(file_path)
    else:
        return {
            "title": Path(file_path).stem,
            "authors": [],
            "abstract": "",
            "full_text": Path(file_path).read_text(encoding="utf-8", errors="replace")[:10000],
        }
