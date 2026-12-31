# Pfizer Document Intelligence

Independent follow-up to the Pfizer Advanced AI-Powered Document Insights & Data Extraction group externship. This is a research prototype, not official Pfizer software or a clinical decision tool.

Goal: extract structured information from heterogeneous documents and answer questions with traceable evidence, calibrated abstention and reproducible evaluation. Only public or synthetic documents will be used.

## Current status — milestone 10

Implemented: document identity, page provenance, lexical retrieval, native PDF ingestion, OCR fallback, native layout/fields/ruled tables, OCR word coordinates, heuristic mixed-page routing and multi-label keyword classification with an unknown outcome. Optional borderless detection and standalone scanned ruled-grid reconstruction pass simple synthetic checks; scanned grids are not yet integrated into the document pipeline. Added source-offset chunks, exact cosine indexing, an offline feature-hashing baseline and an unverified optional local semantic embedding adapter. Added BM25, vector rank fusion, heuristic reranking and extractive answering with exact source citation verification and lexical abstention. Learned classification, semantic backend validation, free-form model generation, empirical calibration and deployment remain pending. No real-world performance claims.

## Run locally

Python 3.11+. Install Tesseract 5 with English language data for OCR.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

Design notes: [evaluation](docs/benchmark.md), [ingestion](docs/ingestion.md), [OCR](docs/ocr.md), [layout](docs/layout.md), [routing](docs/routing.md). [Indexing](docs/index.md). [Retrieval](docs/retrieval.md), [Answering](docs/answering.md). [Calibration](docs/calibration.md): isotonic fitting, document-disjoint evaluation and scoped answer gating implemented; empirical fitting and test execution pending. [Local API and UI](docs/api.md) implemented, integration tests not yet executed. Next: full test suite and benchmark.
