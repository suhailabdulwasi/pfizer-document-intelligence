"""Conservative extractive RAG with exact source citations and explicit abstention."""
from dataclasses import dataclass
import re
from .retrieval import HybridRetriever, tokenize

STOP = frozenset('a an the is are was were what which who when where how many much does do did of in on for to and or by with please tell me about'.split())


@dataclass(frozen=True)
class Citation:
    chunk_id: str
    document_id: str
    page: int
    start: int
    end: int
    quote: str


@dataclass(frozen=True)
class Answer:
    text: str
    citations: tuple[Citation, ...]
    abstained: bool
    reason: str


def verify(citation: Citation, chunks) -> bool:
    for c in chunks:
        if c.chunk_id == citation.chunk_id:
            return (c.evidence.document_id == citation.document_id
                    and c.evidence.page == citation.page
                    and c.start <= citation.start < citation.end <= c.end
                    and c.evidence.text[citation.start:citation.end] == citation.quote
                    and bool(citation.quote.strip()))
    return False


def answer(question: str, retriever: HybridRetriever, *, document_id=None, k=5,
           min_coverage=0.8) -> Answer:
    """Return a source excerpt, not an unsupported free-form generated conclusion."""
    if not 0 < min_coverage <= 1 or k < 1:
        raise ValueError('invalid answer settings')
    terms = set(tokenize(question)) - STOP
    if not terms:
        return Answer('', (), True, 'no informative query terms')
    hits = retriever.search(question,k=k,candidates=max(20,k),document_id=document_id)
    candidates = []
    for hit in hits:
        c = hit.chunk
        for m in re.finditer(r'[^.!?\n]+(?:[.!?]+|$)', c.text):
            raw = m.group()
            quote = raw.strip()
            if not quote:
                continue
            start = c.start + m.start() + len(raw)-len(raw.lstrip())
            end = start + len(quote)
            words = set(tokenize(quote))
            coverage = len(terms & words)/len(terms)
            # Require at least one additional token beyond the query; this is
            # a conservative lexical gate, not a proof of semantic answerability.
            if coverage < min_coverage or not (words-terms-STOP):
                continue
            citation = Citation(c.chunk_id,c.evidence.document_id,c.evidence.page,start,end,quote)
            if verify(citation, retriever.index.chunks):
                candidates.append((coverage,hit.score,citation))
    if not candidates:
        return Answer('', (), True, 'no verified excerpt passed lexical gate')
    _, _, best = sorted(candidates,key=lambda x:(-x[0],-x[1],x[2].chunk_id,x[2].start))[0]
    return Answer(best.quote,(best,),False,'verified extract; semantic support not guaranteed')
