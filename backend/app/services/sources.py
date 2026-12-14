import re

BENGALI_DIGITS = str.maketrans("০১২৩৪৫৬৭৮৯", "0123456789")


def _identifiers(text: str) -> set[str]:
    """Text theke songkhya thaka shobdo (G7, C303, 12000) ber kore."""
    text = text.translate(BENGALI_DIGITS)
    text = re.sub(r"(?<=\d),(?=\d)", "", text)  # 12,000 -> 12000
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    return {t for t in tokens if len(t) >= 2 and any(c.isdigit() for c in t)}


def select_sources(answer: str, chunks: list[dict]) -> list[dict]:
    """Shudhu oi chunk gulo rakhe, jader identifier uttor e ache.
    Kono chunk-i na mille shob chunk ferot dey, jate source khali na hoy."""
    answer_ids = _identifiers(answer)
    used = [c for c in chunks if _identifiers(c["text"]) & answer_ids]
    return used or chunks