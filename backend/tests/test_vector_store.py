import pytest

from app.services.vector_store import VectorStore


@pytest.fixture
def store(tmp_path):
    return VectorStore(path=str(tmp_path / "chroma"))


def make_chunk(chunk_id, text, embedding, document_id=1):
    return {
        "id": chunk_id,
        "text": text,
        "embedding": embedding,
        "metadata": {"document_id": document_id, "filename": "catalog.xlsx"},
    }


def test_search_shobcheye_kachher_chunk_age_dey(store):
    store.add_chunks([
        make_chunk("a", "Product A price 5000", [1.0, 0.0, 0.0]),
        make_chunk("b", "Office address Dhaka", [0.0, 1.0, 0.0]),
        make_chunk("c", "Warranty policy", [0.0, 0.0, 1.0]),
    ])

    results = store.search([0.9, 0.1, 0.0], top_k=2)

    assert len(results) == 2
    assert results[0]["id"] == "a"
    assert results[0]["text"] == "Product A price 5000"
    assert results[0]["metadata"]["filename"] == "catalog.xlsx"


def test_delete_document_shudhu_oi_document_er_chunk_muche(store):
    store.add_chunks([
        make_chunk("a", "A", [1.0, 0.0], document_id=1),
        make_chunk("b", "B", [0.0, 1.0], document_id=2),
    ])

    store.delete_document(1)

    results = store.search([1.0, 0.0], top_k=2)
    assert [r["id"] for r in results] == ["b"]