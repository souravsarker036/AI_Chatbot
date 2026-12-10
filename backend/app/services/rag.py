from app.services.llm_service import generate_answer
from app.services.prompt import NOT_FOUND_MESSAGE, build_messages, source_label
from app.services.retrieval import retrieve


def answer_question(
    question, embedder, store, history=None, generate=generate_answer, top_k=4
) -> dict:
    """Proshno nie: khuje, AI ke diye uttor likhay, source shoho ferot dey.
    Return: {"answer": "...", "sources": [{"label": "...", "text": "..."}]}"""
    chunks = retrieve(question, embedder, store, top_k=top_k)

    # kono document-i nei, AI ke call kore labh nei
    if not chunks:
        return {"answer": NOT_FOUND_MESSAGE, "sources": []}

    messages = build_messages(question, chunks, history=history)
    answer = generate(messages)

    # free model kokhono kokhono prompt er tag uttor e dhukiye dey, ta muche dei
    answer = answer.replace("<context>", "").replace("</context>", "").strip()

    # AI nijei "pai ni" bolle source dekhanor mane nei
    if NOT_FOUND_MESSAGE in answer:
        return {"answer": answer, "sources": []}

    sources = [
        {"label": source_label(c["metadata"]), "text": c["text"]} for c in chunks
    ]
    return {"answer": answer, "sources": sources}