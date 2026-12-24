"""Page-bounded chunks and an exact cosine index with pluggable embeddings."""
from dataclasses import dataclass
from hashlib import sha256
import json
import math
import re
from typing import Protocol, Iterable
from .contracts import Evidence


@dataclass(frozen=True)
class Chunk:
    evidence: Evidence
    start: int
    end: int

    def __post_init__(self):
        if not 0 <= self.start < self.end <= len(self.evidence.text):
            raise ValueError('invalid source offsets')

    @property
    def text(self):
        return self.evidence.text[self.start:self.end]

    @property
    def chunk_id(self):
        return sha256(f'{self.evidence.evidence_id}:{self.start}:{self.end}'.encode()).hexdigest()


def chunk_evidence(items: Iterable[Evidence], *, size=120, overlap=20):
    if not isinstance(size, int) or not isinstance(overlap, int) or not 0 <= overlap < size:
        raise ValueError('require 0 <= overlap < size')
    result = {}
    for item in items:
        spans = list(re.finditer(r'\S+', item.text))
        for start in range(0, len(spans), size-overlap):
            end = min(start+size, len(spans))
            chunk = Chunk(item, spans[start].start(), spans[end-1].end())
            result[chunk.chunk_id] = chunk
            if end == len(spans):
                break
    return tuple(result.values())


class Embedder(Protocol):
    model_id: str
    def encode(self, texts: list[str]) -> list[list[float]]: ...


class HashEmbedder:
    """Offline signed feature hashing; lexical baseline, not semantic inference."""
    def __init__(self, dimensions=256):
        if dimensions < 8:
            raise ValueError('dimensions must be >= 8')
        self.dimensions = dimensions
        self.model_id = f'hash-v1:{dimensions}'

    def encode(self, texts):
        output = []
        for text in texts:
            vec = [0.0]*self.dimensions
            for token in re.findall(r'\w+', text.casefold()):
                digest = sha256(token.encode()).digest()
                vec[int.from_bytes(digest[:8], 'big') % self.dimensions] += 1 if digest[8] & 1 else -1
            output.append(vec)
        return output


class SentenceEmbedder:
    """Optional local sentence-transformers model; no network by default."""
    def __init__(self, model_path: str, *, revision: str):
        from sentence_transformers import SentenceTransformer
        if not revision.strip():
            raise ValueError('record model revision or immutable artifact identifier')
        self.model_id = f'sentence-transformers:{model_path}@{revision}'
        self.model = SentenceTransformer(model_path, revision=revision, local_files_only=True,
                                         trust_remote_code=False)

    def encode(self, texts):
        return self.model.encode(texts, convert_to_numpy=True).tolist()


def _normalize(vector):
    values = tuple(float(v) for v in vector)
    if not values or not all(math.isfinite(v) for v in values):
        raise ValueError('invalid vector')
    norm = math.hypot(*values)
    if not math.isfinite(norm):
        raise ValueError('nonfinite vector norm')
    return tuple(v/norm for v in values) if norm else values


class ExactIndex:
    def __init__(self, embedder: Embedder, chunks: Iterable[Chunk]):
        self.embedder = embedder
        self.model_id = embedder.model_id
        self.chunks = tuple({c.chunk_id:c for c in chunks}.values())
        self.vectors = tuple(_normalize(v) for v in embedder.encode([c.text for c in self.chunks])) if self.chunks else ()
        if len(self.vectors) != len(self.chunks) or len({len(v) for v in self.vectors}) > 1:
            raise ValueError('inconsistent embeddings')

    def search(self, query: str, *, k=5, document_id=None):
        if k < 1:
            raise ValueError('k must be positive')
        if not query.strip() or not self.chunks:
            return []
        if self.embedder.model_id != self.model_id:
            raise ValueError('embedding model changed')
        encoded = self.embedder.encode([query])
        if len(encoded) != 1:
            raise ValueError('invalid query embedding count')
        q = _normalize(encoded[0])
        if len(q) != len(self.vectors[0]):
            raise ValueError('query dimension mismatch')
        if not any(q):
            return []
        scores = [(c, sum(a*b for a,b in zip(q,v))) for c,v in zip(self.chunks,self.vectors)
                  if any(v) and (document_id is None or c.evidence.document_id == document_id)]
        return sorted(scores, key=lambda pair:(-pair[1],pair[0].chunk_id))[:k]

    def manifest(self):
        return {'model_id': self.model_id, 'dimension': len(self.vectors[0]) if self.vectors else 0,
                'chunk_ids': [c.chunk_id for c in self.chunks],
                'index_id': sha256(json.dumps([self.model_id, [(c.chunk_id,v) for c,v in zip(self.chunks,self.vectors)]],
                                               separators=(',',':')).encode()).hexdigest()}
