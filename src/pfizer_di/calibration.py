"""Fit monotone confidence on labeled, document-disjoint examples."""
from dataclasses import dataclass
from math import isfinite

@dataclass(frozen=True)
class Example:
    document_id: str
    score: float
    correct: bool

    def __post_init__(self):
        if not self.document_id or not isfinite(self.score) or not 0 <= self.score <= 1:
            raise ValueError("invalid example")
        if type(self.correct) is not bool:
            raise ValueError("correct must be boolean")

class Isotonic:
    def __init__(self, examples):
        examples = tuple(examples)
        if not examples or len({e.correct for e in examples}) != 2:
            raise ValueError("require both outcome classes")
        self.documents = frozenset(e.document_id for e in examples)
        groups = {}
        for e in examples:
            n, s = groups.get(e.score, (0, 0))
            groups[e.score] = (n+1, s+int(e.correct))
        blocks = []
        for x, (n,s) in sorted(groups.items()):
            blocks.append((x,x,n,s))
            while len(blocks)>1 and blocks[-2][3]/blocks[-2][2] > blocks[-1][3]/blocks[-1][2]:
                a,b = blocks[-2:]
                blocks[-2:] = [(a[0],b[1],a[2]+b[2],a[3]+b[3])]
        self.blocks = tuple(blocks)

    def predict(self, score):
        if not isfinite(score) or not 0 <= score <= 1:
            raise ValueError("invalid score")
        for lo,hi,n,s in self.blocks:
            if score <= hi:
                return s/n
        return self.blocks[-1][3]/self.blocks[-1][2]

    def evaluate(self, examples, threshold=0.9):
        examples = tuple(examples)
        if not examples or not 0 <= threshold <= 1:
            raise ValueError("invalid evaluation")
        if self.documents.intersection(e.document_id for e in examples):
            raise ValueError("document leakage")
        pairs = [(self.predict(e.score),int(e.correct)) for e in examples]
        accepted = [y for p,y in pairs if p >= threshold]
        return {"n":len(pairs), "accepted":len(accepted),
                "brier":sum((p-y)**2 for p,y in pairs)/len(pairs),
                "coverage":len(accepted)/len(pairs),
                "selective_risk":1-sum(accepted)/len(accepted) if accepted else None}

def guarded_answer(question, retriever, calibrator, *, document_id, threshold=0.9):
    """Scope retrieval and gate exact extracts using calibrated lexical coverage."""
    from .answering import answer, verify, STOP, Answer
    from .retrieval import tokenize
    if not document_id or not 0 <= threshold <= 1:
        raise ValueError("require document scope and valid threshold")
    result = answer(question,retriever,document_id=document_id)
    if result.abstained:
        return result
    if not result.citations or any(c.document_id != document_id or not verify(c,retriever.index.chunks) for c in result.citations):
        return Answer("",(),True,"invalid citation scope")
    terms = set(tokenize(question))-STOP
    score = len(terms & set(tokenize(result.text)))/len(terms) if terms else 0
    if calibrator.predict(score) < threshold:
        return Answer("",(),True,"below calibrated threshold")
    return result
