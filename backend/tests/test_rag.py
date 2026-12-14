import pytest

from app.services.prompt import NOT_FOUND_MESSAGE
from app.services.rag import answer_question
from app.services.vector_store import VectorStore


class FakeEmbedder:
    def embed_query(self, text):
        return [1.0, 0.0]


class RecordingEmbedder:
    """Konta khujte pathano hoyeche ta mone rakhe."""

    def __init__(self):
        self.queries = []

    def embed_query(self, text):
        self.queries.append(text)
        return [1.0, 0.0]


@pytest.fixture
def store(tmp_path):
    return VectorStore(path=str(tmp_path / "chroma"))


def add_catalog(store):
    store.add_chunks([
        {
            "id": "1-0",
            "text": "Product Name: Alpha X200\nSKU: A101\nPrice: 5000 BDT",
            "embedding": [1.0, 0.0],
            "metadata": {
                "document_id": 1,
                "filename": "catalog.xlsx",
                "sheet_name": "Products",
            },
        }
    ])


def test_uttor_ar_source_dey(store):
    add_catalog(store)
    seen = {}

    def fake_generate(messages):
        seen["messages"] = messages
        return "Alpha X200 costs 5000 BDT."

    result = answer_question(
        "Alpha X200 price?", FakeEmbedder(), store, generate=fake_generate
    )

    assert result["answer"] == "Alpha X200 costs 5000 BDT."
    assert result["sources"][0]["label"] == "catalog.xlsx, sheet Products"
    assert "Price: 5000 BDT" in seen["messages"][-1]["content"]


def test_document_na_thakle_AI_call_hoy_na(store):
    def fail_generate(messages):
        raise AssertionError("AI call howa uchit na")

    result = answer_question("anything", FakeEmbedder(), store, generate=fail_generate)

    assert result["answer"] == NOT_FOUND_MESSAGE
    assert result["sources"] == []


def test_AI_pai_ni_bolle_source_dekhay_na(store):
    add_catalog(store)

    result = answer_question(
        "Gamma?", FakeEmbedder(), store, generate=lambda messages: NOT_FOUND_MESSAGE
    )

    assert result["answer"] == NOT_FOUND_MESSAGE
    assert result["sources"] == []


def test_history_AI_ke_pathano_hoy(store):
    add_catalog(store)
    seen = {}

    def fake_generate(messages):
        seen["roles"] = [m["role"] for m in messages]
        return "ok"

    history = [
        {"role": "user", "content": "Hi"},
        {"role": "assistant", "content": "Hello"},
    ]
    answer_question(
        "Q?", FakeEmbedder(), store, history=history, generate=fake_generate
    )

    assert seen["roles"] == ["system", "user", "assistant", "user"]


def test_uttor_theke_context_tag_muche_dey(store):
    add_catalog(store)
    # tag ta ek sathe na likhe jor kore banai, jate copy korle na kete jay
    open_tag = "<" + "context>"
    close_tag = "<" + "/context>"

    result = answer_question(
        "Alpha X200 price?",
        FakeEmbedder(),
        store,
        generate=lambda messages: f"{open_tag}Price is 5000 BDT{close_tag}",
    )

    assert "context>" not in result["answer"]
    assert "5000 BDT" in result["answer"]


def test_follow_up_proshne_ager_proshno_khujar_shomoy_jog_hoy(store):
    add_catalog(store)
    embedder = RecordingEmbedder()
    history = [
        {"role": "user", "content": "What is the price of Gamma G7?"},
        {"role": "assistant", "content": "12000 BDT"},
    ]

    answer_question(
        "What is its warranty?",
        embedder,
        store,
        history=history,
        generate=lambda messages: "ok",
    )

    assert "Gamma G7" in embedder.queries[0]
    assert "warranty" in embedder.queries[0]


def test_history_na_thakle_shudhu_proshno_diye_khoje(store):
    add_catalog(store)
    embedder = RecordingEmbedder()

    answer_question("Alpha?", embedder, store, generate=lambda messages: "ok")

    assert embedder.queries == ["Alpha?"]


def test_shudhu_je_chunk_uttore_babohar_hoyeche_seta_source_e_ashe(store):
    store.add_chunks([
        {
            "id": "1-0",
            "text": "Product Name: Alpha X200\nSKU: A101\nPrice: 5000 BDT",
            "embedding": [1.0, 0.0],
            "metadata": {"document_id": 1, "filename": "catalog.xlsx"},
        },
        {
            "id": "1-1",
            "text": "Product Name: Beta B15\nSKU: B202\nPrice: 7500 BDT",
            "embedding": [0.9, 0.1],
            "metadata": {"document_id": 1, "filename": "catalog.xlsx"},
        },
    ])

    result = answer_question(
        "Alpha price?",
        FakeEmbedder(),
        store,
        generate=lambda messages: "Alpha X200 costs 5000 BDT.",
    )

    assert len(result["sources"]) == 1
    assert "A101" in result["sources"][0]["text"]