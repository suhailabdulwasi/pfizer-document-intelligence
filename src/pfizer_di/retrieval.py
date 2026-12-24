"""BM25 and vector retrieval with reciprocal-rank fusion and lexical reranking."""
from collections import Counter
from dataclasses import dataclass
import math
import re
from .index import Chunk, ExactIndex


def tokenize(text):
    return re.findall(r'\w+', text.casefold())


class BM25:
    def __init__(self, chunks, *, k1=1.2, b=0.75):
        if not math.isfinite(k1) or k1 <= 0 or not 0 <= b <= 1:
            raise ValueError('invalid BM25 parameters')
        self.chunks = tuple({c.chunk_id: c for c in chunks}.values())
        self.counts = tuple(Counter(tokenize(c.text)) for c in self.chunks)
        self.lengths = tuple(sum(c.values()) for c in self.counts)
        self.avgdl = sum(self.lengths) / len(self.lengths) if self.lengths else 1
        self.df = Counter(t for c in self.counts for t in c)
        self.k1, self.b = k1, b

    def search(self, query, *, k=10, document_id=None):
        if k < 1:
            raise ValueError('k must be positive')
        q = set(tokenize(query))
        n = len(self.chunks)
        scores = []
        for c, counts, dl in zip(self.chunks, self.counts, self.lengths):
            if document_id is not None and c.evidence.document_id != document_id:
                continue
            score = 0.0
            for t in q & counts.keys():
                f = counts[t]
                idf = math.log1p((n-self.df[t]+0.5)/(self.df[t]+0.5))
                score += idf*f*(self.k1+1)/(f+self.k1*(1-self.b+self.b*dl/max(self.avgdl,1)))
            if score > 0:
                scores.append((c,score))
        return sorted(scores,key=lambda x:(-x[1],x[0].chunk_id))[:k]


@dataclass(frozen=True)
class Hit:
    chunk: Chunk
    score: float
    bm25_rank: int | None
    vector_rank: int | None
    coverage: float


class HybridRetriever:
    def __init__(self, index: ExactIndex, *, rrf_k=60):
        if not math.isfinite(rrf_k) or rrf_k <= 0:
            raise ValueError('invalid RRF constant')
        self.index = index
        self.lexical = BM25(index.chunks)
        self.rrf_k = rrf_k

    def search(self, query, *, k=5, candidates=20, document_id=None, rerank=True):
        if not 1 <= k <= candidates:
            raise ValueError('require 1 <= k <= candidates')
        q = set(tokenize(query))
        if not q:
            return []
        lexical = self.lexical.search(query,k=candidates,document_id=document_id)
        dense = [(c,s) for c,s in self.index.search(query,k=candidates,document_id=document_id) if s > 0]
        lr = {c.chunk_id:i for i,(c,_) in enumerate(lexical,1)}
        dr = {c.chunk_id:i for i,(c,_) in enumerate(dense,1)}
        unique = {c.chunk_id:c for c,_ in lexical+dense}
        hits = []
        for cid,c in unique.items():
            l,d = lr.get(cid),dr.get(cid)
            coverage = len(q & set(tokenize(c.text)))/len(q)
            score = sum(1/(self.rrf_k+r) for r in (l,d) if r is not None)
            hits.append(Hit(c,score,l,d,coverage))
        # Lexical reranker is explicitly heuristic, not a learned cross-encoder.
        return sorted(hits,key=lambda h:(-h.coverage if rerank else 0,-h.score,h.chunk.chunk_id))[:k]
