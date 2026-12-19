"""Immutable, page-level evidence contracts. Page numbers are one-based."""
from dataclasses import dataclass
from hashlib import sha256
from math import isfinite


def document_id(data: bytes) -> str:
    return sha256(data).hexdigest()


@dataclass(frozen=True)
class Evidence:
    document_id: str
    page: int
    text: str
    bbox: tuple[float, float, float, float] | None = None

    def __post_init__(self):
        if len(self.document_id) != 64 or any(c not in '0123456789abcdef' for c in self.document_id):
            raise ValueError('document_id must be a lowercase SHA-256 hex digest')
        if type(self.page) is not int or self.page < 1 or not self.text.strip():
            raise ValueError('evidence requires a positive page and nonempty text')
        if self.bbox is not None:
            x0, y0, x1, y1 = self.bbox
            if not all(isfinite(v) for v in self.bbox) or not (0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1):
                raise ValueError('bbox must be normalized, ordered and within the page')

    @property
    def evidence_id(self) -> str:
        return sha256(repr((self.document_id, self.page, self.text, self.bbox)).encode('utf-8')).hexdigest()
