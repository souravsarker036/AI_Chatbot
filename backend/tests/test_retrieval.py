import pytest

from app.services.retrieval import retrieve
from app.services.vector_store import VectorStore


class FakeEmbedder:
    """Proshno er jonno sobsomoy ekoi vector dey."""

    def __init__(self, vector):
        self.vector = vector

    def embed_query(self, text):
        return self.vector


@pytest.fixture
def store(tmp_path):
    return VectorStore(path=str(tmp_path / "chroma"))


def make_chunk(chunk_id, text, embedding):
    return {
        "id": chunk_id,
        "text": text,
        "embedding": embedding,
        "metadata": {"document_id": 1, "filename": "catalog.xlsx"},
    }


def test_vector_search_kachher_chunk_age_dey(store):
    store.add_chunks([
        make_chunk("p", "Warranty one year", [1.0, 0.0]),
        make_chunk("q", "Office Dhaka", [0.0, 1.0]),
    ])

    results = retrieve("xyz", FakeEmbedder([0.9, 0.1]), store, top_k=2)

    assert results[0]["id"] == "p"


def test_keyword_search_exact_SKU_dhore_jeta_vector_miss_kore(store):
    store.add_chunks([
        make_chunk("x1", "Warranty one year", [1.0, 0.0]),
        make_chunk("x2", "Return policy thirty days", [0.9, 0.1]),
        make_chunk("x3", "Shipping takes three days", [0.8, 0.2]),
        make_chunk("target", "Name: Alpha\nSKU: A101\nPrice: 5000", [0.0, 1.0]),
    ])

    # vector query x1,x2,x3 er kachhe, target er theke dure
    results = retrieve(
        "Tell me about A101", FakeEmbedder([1.0, 0.0]), store, top_k=3, candidates=3
    )

    assert "target" in [r["id"] for r in results]


def test_duto_upaye_pawa_chunk_ekbar_i_ashe(store):
    store.add_chunks([make_chunk("a", "Name: Alpha\nSKU: A101", [1.0, 0.0])])

    results = retrieve("A101", FakeEmbedder([1.0, 0.0]), store)

    assert len(results) == 1


def test_khali_store_e_khali_list(store):
    assert retrieve("anything", FakeEmbedder([1.0, 0.0]), store) == []