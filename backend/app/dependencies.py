from functools import lru_cache
from pathlib import Path

from app.db.conversations import ConversationRepo
from app.db.documents import DocumentRepo
from app.services.embeddings import Embedder
from app.services.llm_service import generate_answer
from app.services.vector_store import VectorStore

# backend/storage, kothay theke server chalao tar upor nirbhor kore na
STORAGE_DIR = Path(__file__).resolve().parent.parent / "storage"
CHROMA_PATH = STORAGE_DIR / "chroma"
UPLOAD_DIR = STORAGE_DIR / "uploads"
DB_PATH = STORAGE_DIR / "app.db"


@lru_cache
def get_embedder() -> Embedder:
    return Embedder()


@lru_cache
def get_store() -> VectorStore:
    return VectorStore(path=str(CHROMA_PATH))


@lru_cache
def get_repo() -> DocumentRepo:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    return DocumentRepo(str(DB_PATH))


@lru_cache
def get_conversations() -> ConversationRepo:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    return ConversationRepo(str(DB_PATH))


def get_upload_dir() -> Path:
    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    return UPLOAD_DIR


def get_generate():
    return generate_answer