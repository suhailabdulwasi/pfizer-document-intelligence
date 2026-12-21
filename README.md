# Pfizer Document Intelligence

Independent follow-up to the Pfizer Advanced AI-Powered Document Insights & Data Extraction group externship. This is a research prototype, not official Pfizer software or a clinical decision tool.

Goal: extract structured information from heterogeneous documents and answer questions with traceable evidence, calibrated abstention and reproducible evaluation. Only public or synthetic documents will be used.

## Current status — milestone 3

Implemented: SHA-256 document identity, immutable page evidence contracts, deterministic lexical overlap retrieval, native PDF ingestion, and page provenance. Blank pages are routed to local Tesseract OCR with grayscale contrast normalization and explicit failure states. Layout extraction, classification, dense retrieval, generation, calibration and deployment remain planned. No real-world performance claims.

## Run locally

Python 3.11+. Install Tesseract 5 with English language data for OCR.

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
```

See [evaluation protocol](docs/benchmark.md) and [ingestion design](docs/ingestion.md). See [OCR design](docs/ocr.md). Next: layout and table extraction.
