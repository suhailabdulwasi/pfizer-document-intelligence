"""Deterministic lexical retrieval baseline; no model or answer generation."""
import re
from collections.abc import Iterable
from .contracts import Evidence


def tokens(text: str) -> set[str]:
    return set(re.findall(r'\w+', text.casefold()))


def retrieve(query: str, evidence: Iterable[Evidence], k: int = 5) -> list[tuple[Evidence, float]]:
    if k < 1:
        raise ValueError('k must be positive')
    q = tokens(query)
    if not q:
        return []
    unique = {item.evidence_id: item for item in evidence}
    scored = [(item, len(q & tokens(item.text)) / len(q)) for item in unique.values()]
    return sorted((pair for pair in scored if pair[1] > 0), key=lambda p: (-p[1], p[0].evidence_id))[:k]
