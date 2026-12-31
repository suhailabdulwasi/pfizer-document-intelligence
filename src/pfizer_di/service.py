"""Stateless, document-scoped integration for local research use."""
from dataclasses import asdict
from .ingest import ingest_pdf
from .layout import extract_layout
from .routing import route_pdf, classify
from .contracts import Evidence
from .index import chunk_evidence, ExactIndex, HashEmbedder
from .retrieval import HybridRetriever
from .answering import answer

MAX_BYTES = 10_000_000
MAX_PAGES = 20

def analyze(data: bytes, question: str = ""):
    record = ingest_pdf(data, max_bytes=MAX_BYTES, max_pages=MAX_PAGES)
    layout = extract_layout(data)
    routes = route_pdf(data, timeout=10, max_pixels=8_000_000)
    evidence = []
    for page, route in zip(record.pages, routes):
        if page.text.strip():
            evidence.append(Evidence(record.document_id, page.page, page.text))
        if route.words:
            # Reconstructed OCR text has page provenance, not exact line boxes.
            evidence.append(Evidence(record.document_id, page.page,
                                     " ".join(w.text for w in route.words)))
    chunks = chunk_evidence(evidence)
    result = None
    if question.strip():
        retriever = HybridRetriever(ExactIndex(HashEmbedder(1024), chunks))
        result = asdict(answer(question, retriever, document_id=record.document_id))
    return {"document_id": record.document_id, "pages": len(record.pages),
            "classification": asdict(classify("\n".join(e.text for e in evidence))),
            "routes": [{"page": r.page, "method": r.method, "error": r.error} for r in routes],
            "evidence": [asdict(e) for e in evidence],
            "fields": [asdict(i) for i in layout if i.kind == "field"],
            "cells": [asdict(i) for i in layout if i.kind == "cell"],
            "answer": result, "confidence_calibrated": False}
