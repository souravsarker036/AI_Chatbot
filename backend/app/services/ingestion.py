from app.services.chunking import chunk_text
from app.services.extractors import extract_docx, extract_excel, extract_pdf


def _pdf_chunks(path: str) -> list[dict]:
    chunks = []
    for page in extract_pdf(path):
        for piece in chunk_text(page["text"]):
            chunks.append({"text": piece, "metadata": {"page_number": page["page"]}})
    return chunks


def _docx_chunks(path: str) -> list[dict]:
    chunks = []
    buffer = []

    def flush():
        if buffer:
            for piece in chunk_text("\n".join(buffer)):
                chunks.append({"text": piece, "metadata": {}})
            buffer.clear()

    for block in extract_docx(path):
        if block["kind"] == "paragraph":
            buffer.append(block["text"])
        else:
            # table er prottek row alada chunk, jate product ar price ek sathe thake
            flush()
            for line in block["text"].split("\n"):
                chunks.append({"text": line, "metadata": {}})
    flush()
    return chunks


def _excel_chunks(path: str) -> list[dict]:
    return [
        {
            "text": r["text"],
            "metadata": {"sheet_name": r["sheet"], "row_number": r["row"]},
        }
        for r in extract_excel(path)
    ]


EXTRACTORS = {"pdf": _pdf_chunks, "docx": _docx_chunks, "xlsx": _excel_chunks}


def ingest_document(path, filename, file_type, document_id, embedder, store) -> int:
    """Ekta document ke chunk kore, vector banay, ChromaDB te rakhe.
    Return: koyta chunk save holo."""
    extractor = EXTRACTORS.get(file_type)
    if extractor is None:
        raise ValueError(f"Unsupported file type: {file_type}")

    chunks = extractor(path)

    # purono chunk age muchi, jate replace korle duplicate na hoy
    store.delete_document(document_id)
    if not chunks:
        return 0

    vectors = embedder.embed_passages([c["text"] for c in chunks])
    store.add_chunks(
        [
            {
                "id": f"{document_id}-{i}",
                "text": c["text"],
                "embedding": vector,
                "metadata": {
                    **c["metadata"],
                    "document_id": document_id,
                    "filename": filename,
                    "file_type": file_type,
                },
            }
            for i, (c, vector) in enumerate(zip(chunks, vectors))
        ]
    )
    return len(chunks)