from app.services.embeddings import Embedder


class FakeModel:
    """Asol model er bodole, test er jonno nokol."""

    def __init__(self):
        self.seen = None

    def encode(self, texts, normalize_embeddings=True):
        self.seen = texts
        return [[1.0, 0.0] for _ in texts]


def test_passage_er_age_passage_prefix_lage():
    model = FakeModel()
    embedder = Embedder(model=model)

    vectors = embedder.embed_passages(["Product A", "Product B"])

    assert model.seen == ["passage: Product A", "passage: Product B"]
    assert vectors == [[1.0, 0.0], [1.0, 0.0]]


def test_query_er_age_query_prefix_lage_ar_ekta_vector_dey():
    model = FakeModel()
    embedder = Embedder(model=model)

    vector = embedder.embed_query("Price of A?")

    assert model.seen == ["query: Price of A?"]
    assert vector == [1.0, 0.0]


def test_khali_list_dile_model_load_hoy_na():
    # model dewa nei, tai load korte gele crash korto
    assert Embedder().embed_passages([]) == []