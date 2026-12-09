from app.services.embeddings import Embedder

embedder = Embedder()

passages = [
    "Product A price is 5000 BDT",
    "Our office is located in Dhaka",
    "Warranty period is one year",
]
queries = [
    "How much does Product A cost?",
    "প্রোডাক্ট A এর দাম কত?",
    "Where is your office?",
]

p_vecs = embedder.embed_passages(passages)

for q in queries:
    q_vec = embedder.embed_query(q)
    scores = [sum(a * b for a, b in zip(q_vec, p)) for p in p_vecs]
    best = scores.index(max(scores))
    print(f"Query {queries.index(q) + 1} -> best match: passage {best + 1}  scores: {[round(s, 3) for s in scores]}")