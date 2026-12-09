import pymupdf

from app.services.chunking import clean_text


def extract_pdf(path: str) -> list[dict]:
    """PDF er prottek page theke text ber kore.
    Return: [{"page": 1, "text": "..."}, ...]. Khali page skip kore."""
    pages = []
    with pymupdf.open(path) as doc:
        for number, page in enumerate(doc, start=1):
            text = clean_text(page.get_text())
            if text:
                pages.append({"page": number, "text": text})
    return pages