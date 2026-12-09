import pymupdf
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from openpyxl import load_workbook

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


def _table_to_text(table: Table) -> str:
    """Table ke 'Heading: value, Heading: value' line e bodlay,
    jate price ar product er naam alada hoye na jay."""
    rows = table.rows
    if not rows:
        return ""
    headers = [c.text.strip() for c in rows[0].cells]
    if len(rows) == 1:
        return " | ".join(h for h in headers if h)

    lines = []
    for row in rows[1:]:
        values = [c.text.strip() for c in row.cells]
        pairs = [f"{h}: {v}" for h, v in zip(headers, values) if v]
        if pairs:
            lines.append(", ".join(pairs))
    return "\n".join(lines)


def extract_docx(path: str) -> list[dict]:
    """DOCX er paragraph ar table document er krome ber kore.
    Return: [{"kind": "paragraph" ba "table", "text": "..."}, ...]"""
    doc = Document(path)
    blocks = []
    for child in doc.element.body.iterchildren():
        if child.tag.endswith("}p"):
            text = clean_text(Paragraph(child, doc).text)
            if text:
                blocks.append({"kind": "paragraph", "text": text})
        elif child.tag.endswith("}tbl"):
            text = _table_to_text(Table(child, doc))
            if text:
                blocks.append({"kind": "table", "text": text})
    return blocks


def _cell_text(value) -> str:
    if value is None:
        return ""
    if isinstance(value, float) and value.is_integer():
        value = int(value)
    return str(value).strip()


def extract_excel(path: str) -> list[dict]:
    """Excel er prottek sheet er prottek row ke ekta sompurno record banay.
    Prothom non-empty row ke heading dhora hoy.
    Return: [{"sheet": "Products", "row": 2, "text": "Product Name: A\\nSKU: A101"}, ...]"""
    wb = load_workbook(path, data_only=True, read_only=True)
    records = []
    for ws in wb.worksheets:
        headers = None
        for row_number, row in enumerate(ws.iter_rows(values_only=True), start=1):
            cells = [_cell_text(c) for c in row]
            if not any(cells):
                continue
            if headers is None:
                headers = cells
                continue
            lines = [f"{h}: {v}" for h, v in zip(headers, cells) if h and v]
            if lines:
                records.append(
                    {"sheet": ws.title, "row": row_number, "text": "\n".join(lines)}
                )
    wb.close()
    return records