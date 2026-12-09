class Embedder:
    """Text ke vector (songkhyar list) e bodlay. Model prothom bar lagle load hoy."""

    def __init__(self, model=None, model_name: str = "intfloat/multilingual-e5-small"):
        self._model = model
        self.model_name = model_name

    def _get_model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        return self._model

    def _encode(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        vectors = self._get_model().encode(texts, normalize_embeddings=True)
        return [[float(x) for x in v] for v in vectors]

    def embed_passages(self, texts: list[str]) -> list[list[float]]:
        """Document er chunk gulo ke vector banay (upload er shomoy)."""
        return self._encode([f"passage: {t}" for t in texts])

    def embed_query(self, text: str) -> list[float]:
        """User er proshno ke vector banay (search er shomoy)."""
        return self._encode([f"query: {text}"])[0]