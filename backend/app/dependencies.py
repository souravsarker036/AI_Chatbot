from functools import lru_cache
from pathlib import Path

from app.services.embeddings import Embedder
from app.services.llm_service import generate_answer
from app.services.vector_store import VectorStore

# backend/storage/chroma, kothay theke server chalao tar upor nirbhor kore na
CHROMA_PATH = Path(__file__).resolve().parent.parent / "storage" / "chroma"


@lru_cache
def get_embedder() -> Embedder:
    return Embedder()


@lru_cache
def get_store() -> VectorStore:
    return VectorStore(path=str(CHROMA_PATH))


def get_generate():
    return generate_answer