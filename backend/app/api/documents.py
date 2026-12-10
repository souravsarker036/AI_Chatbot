import hashlib
import logging

from fastapi import APIRouter, Depends, HTTPException, Response, UploadFile

from app.auth import require_admin
from app.dependencies import get_embedder, get_repo, get_store, get_upload_dir
from app.services.ingestion import ingest_document

logger = logging.getLogger(__name__)
router = APIRouter(dependencies=[Depends(require_admin)])

MAX_UPLOAD_BYTES = 10 * 1024 * 1024  # 10 MB
ALLOWED_TYPES = {"pdf", "docx", "xlsx"}
# file er shuru r kichu byte dekhei bojha jay file ta asol kina
SIGNATURES = {"pdf": b"%PDF", "docx": b"PK", "xlsx": b"PK"}


def safe_filename(raw: str | None) -> str:
    """Path er ongsho (../ ba C:\\) fele shudhu file er naam rakhe."""
    return (raw or "").replace("\\", "/").split("/")[-1].strip()


def file_extension(name: str) -> str:
    return name.rsplit(".", 1)[-1].lower() if "." in name else ""


@router.post("/api/documents/upload", status_code=201)
def upload_document(
    file: UploadFile,
    embedder=Depends(get_embedder),
    store=Depends(get_store),
    repo=Depends(get_repo),
    upload_dir=Depends(get_upload_dir),
):
    name = safe_filename(file.filename)
    ext = file_extension(name)
    if ext not in ALLOWED_TYPES:
        raise HTTPException(400, "Only PDF, DOCX, XLSX files are allowed.")

    data = file.file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, "File is too large (maximum 10 MB).")
    if not data:
        raise HTTPException(400, "The file is empty.")
    if not data.startswith(SIGNATURES[ext]):
        raise HTTPException(
            400, f"The file content does not look like a real {ext.upper()} file."
        )

    file_hash = hashlib.sha256(data).hexdigest()
    existing = repo.find_by_hash(file_hash)
    if existing:
        if existing["processing_status"] != "failed":
            raise HTTPException(
                409, f"This file was already uploaded as '{existing['filename']}'."
            )
        repo.delete(existing["id"])  # ager bar fail hoyechilo, abar chesta kora jay

    doc = repo.add(name, ext, file_hash)
    # disk e user er naam na, shudhu id diye naam
    path = upload_dir / f"{doc['id']}.{ext}"
    path.write_bytes(data)

    try:
        count = ingest_document(str(path), name, ext, doc["id"], embedder, store)
    except Exception:
        logger.exception("Ingestion failed for document %s", doc["id"])
        count = 0

    if count == 0:
        store.delete_document(doc["id"])
        path.unlink(missing_ok=True)
        repo.set_status(doc["id"], "failed")
        raise HTTPException(
            422,
            "Could not read any text from this file. "
            "(Scanned PDFs are not supported yet.)",
        )

    repo.set_status(doc["id"], "ready")
    return repo.get(doc["id"])


@router.get("/api/documents")
def list_documents(repo=Depends(get_repo)):
    return repo.list_all()


@router.get("/api/documents/{document_id}")
def get_document(document_id: int, repo=Depends(get_repo)):
    doc = repo.get(document_id)
    if doc is None:
        raise HTTPException(404, "Document not found.")
    return doc


@router.delete("/api/documents/{document_id}", status_code=204)
def delete_document(
    document_id: int,
    store=Depends(get_store),
    repo=Depends(get_repo),
    upload_dir=Depends(get_upload_dir),
):
    doc = repo.get(document_id)
    if doc is None:
        raise HTTPException(404, "Document not found.")

    # tin jaygar data-i muchte hobe, noile purono price chatbot bolei jabe
    store.delete_document(document_id)
    (upload_dir / f"{document_id}.{doc['file_type']}").unlink(missing_ok=True)
    repo.delete(document_id)
    return Response(status_code=204)