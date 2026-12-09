import re

STOPWORDS = {
    "the", "is", "of", "an", "what", "how", "much", "does", "do", "are", "in",
    "to", "for", "and", "or", "me", "about", "tell", "give", "show", "with",
    "this", "that", "it", "my", "you", "your", "can", "please",
}


def _tokens(text: str) -> list[str]:
    parts = re.split(r"[\s,.:;!?()\[\]\"'।|/\\]+", text.lower())
    return [p for p in parts if len(p) > 1 and p not in STOPWORDS]


def keyword_search(question: str, chunks: list[dict], limit: int) -> list[dict]:
    """Proshner shobdo jei chunk e hubohu ache, tader khuje dey.
    SKU/model number (jate songkhya ache) beshi gurutto pay."""
    q_tokens = set(_tokens(question))
    if not q_tokens:
        return []

    scored = []
    for chunk in chunks:
        matched = q_tokens & set(_tokens(chunk["text"]))
        score = sum(3 if any(c.isdigit() for c in t) else 1 for t in matched)
        if score > 0:
            scored.append((score, chunk))

    scored.sort(key=lambda pair: pair[0], reverse=True)
    return [chunk for _, chunk in scored[:limit]]


def retrieve(question, embedder, store, top_k: int = 4, candidates: int = 10) -> list[dict]:
    """Vector search ar keyword search jore shobcheye bhalo top_k chunk dey."""
    query_vector = embedder.embed_query(question)
    vector_hits = store.search(query_vector, top_k=candidates)
    keyword_hits = keyword_search(question, store.all_chunks(), candidates)

    # Reciprocal Rank Fusion: duto list er je chunk upore thake, tar score beshi
    scores: dict[str, float] = {}
    items: dict[str, dict] = {}
    for hits in (vector_hits, keyword_hits):
        for rank, hit in enumerate(hits):
            scores[hit["id"]] = scores.get(hit["id"], 0) + 1 / (60 + rank + 1)
            items.setdefault(hit["id"], hit)

    ranked = sorted(items, key=lambda chunk_id: scores[chunk_id], reverse=True)
    return [{**items[i], "score": scores[i]} for i in ranked[:top_k]]