"""Deterministic synthetic retrieval/answering smoke benchmark; no clinical claims."""
import json
from hashlib import sha256
from pfizer_di.contracts import Evidence
from pfizer_di.index import chunk_evidence, ExactIndex, HashEmbedder
from pfizer_di.retrieval import HybridRetriever
from pfizer_di.answering import answer, verify

# Fixed authored labels, not inferred from predictions. Each family is independent.
CASES = (
    ("storage", "Storage temperature is five degrees.", "Storage duration is six months.", "What is storage temperature?", "five degrees"),
    ("shipping", "Shipping carrier is fictional Acme.", "Shipping date is Monday.", "What is shipping carrier?", "fictional Acme"),
    ("inventory", "Inventory quantity is forty units.", "Inventory location is warehouse B.", "What is inventory quantity?", "forty units"),
    ("inspection", "Inspection interval is seven days.", "Inspection owner is team C.", "What is inspection interval?", "seven days"),
)

def run():
    ranks = {name: [] for name in ("bm25", "hash_cosine", "fusion", "fusion_rerank")}
    correct = answered = valid = unsupported = negatives = 0
    for family, target, distractor, question, expected in CASES:
        doc = sha256(family.encode()).hexdigest()
        chunks = chunk_evidence([Evidence(doc, 1, target), Evidence(doc, 2, distractor)])
        index = ExactIndex(HashEmbedder(1024), chunks)
        retriever = HybridRetriever(index)
        variants = {
            "bm25": [c for c, _ in retriever.lexical.search(question, k=2)],
            "hash_cosine": [c for c, s in index.search(question, k=2) if s > 0],
            "fusion": [h.chunk for h in retriever.search(question, k=2, rerank=False)],
            "fusion_rerank": [h.chunk for h in retriever.search(question, k=2)],
        }
        for name, hits in variants.items():
            ranks[name].append(next((i for i, c in enumerate(hits, 1) if c.evidence.page == 1), 0))
        for q, label in ((question, expected), ("What is the orbital velocity?", None)):
            result = answer(q, retriever, document_id=doc)
            if label is None:
                negatives += 1
            if not result.abstained:
                answered += 1
                valid += int(bool(result.citations) and all(verify(c, chunks) for c in result.citations))
                if label is not None and label.casefold() in result.text.casefold() and result.citations and result.citations[0].page == 1:
                    correct += 1
                else:
                    unsupported += 1
    n = len(CASES)
    return {
        "scope": "four synthetic text families; no PDF/OCR, learned embeddings or external validity",
        "fixture_sha256": sha256(json.dumps(CASES).encode()).hexdigest(),
        "retrieval": {name: {"n": n, "recall_at_1": sum(r == 1 for r in rs)/n,
                            "recall_at_2": sum(r > 0 for r in rs)/n,
                            "mrr": sum(1/r for r in rs if r)/n}
                      for name, rs in ranks.items()},
        "answering": {"questions": 2*n, "unanswerable": negatives, "answered": answered,
                      "correct_positive": correct, "valid_citations": valid,
                      "incorrect_or_unsupported_answers": unsupported,
                      "coverage": answered/(2*n),
                      "selective_error": unsupported/answered if answered else None},
    }

if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
