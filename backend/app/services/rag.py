from app.services.llm_service import generate_answer
from app.services.prompt import NOT_FOUND_MESSAGE, build_messages, source_label
from app.services.retrieval import retrieve
from app.services.sources import select_sources

MAX_QUERY_CONTEXT_CHARS = 300


def build_search_query(question: str, history: list[dict] | None) -> str:
    """Follow-up proshno (jemon 'its warranty?') te product er naam thake na.
    Tai khujar shomoy ager user proshno o jog kori."""
    if not history:
        return question
    for message in reversed(history):
        if message.get("role") == "user":
            return f"{message['content'][:MAX_QUERY_CONTEXT_CHARS]} {question}"
    return question


def answer_question(
    question, embedder, store, history=None, generate=generate_answer, top_k=4
) -> dict:
    """Proshno nie: khuje, AI ke diye uttor likhay, source shoho ferot dey.
    Return: {"answer": "...", "sources": [{"label": "...", "text": "..."}]}"""
    search_query = build_search_query(question, history)
    chunks = retrieve(search_query, embedder, store, top_k=top_k)

    # kono document-i nei, AI ke call kore labh nei
    if not chunks:
        return {"answer": NOT_FOUND_MESSAGE, "sources": []}

    # AI ke asol proshno-i dei, khujar jonno jora query na
    messages = build_messages(question, chunks, history=history)
    answer = generate(messages)

    # free model kokhono kokhono prompt er tag uttor e dhukiye dey, ta muche dei
    answer = answer.replace("<context>", "").replace("</context>", "").strip()

    # AI nijei "pai ni" bolle source dekhanor mane nei
    if NOT_FOUND_MESSAGE in answer:
        return {"answer": answer, "sources": []}

    used = select_sources(answer, chunks)
    sources = [{"label": source_label(c["metadata"]), "text": c["text"]} for c in used]
    return {"answer": answer, "sources": sources}