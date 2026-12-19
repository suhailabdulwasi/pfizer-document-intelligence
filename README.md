# Pfizer Document Intelligence

Independent follow-up to the Pfizer Advanced AI-Powered Document Insights & Data Extraction group externship. This is a research prototype, not official Pfizer software or a clinical decision tool.

Goal: extract structured information from heterogeneous documents and answer questions with traceable evidence, calibrated abstention and reproducible evaluation. Only public or synthetic documents will be used.

## Current status — milestone 1

Implemented: SHA-256 document identity, immutable page evidence contracts, deterministic lexical overlap retrieval and unit tests. OCR, layout extraction, classification, dense retrieval, generation, calibration and deployment are planned, not implemented yet. No real-world performance claims.

## Run locally

Python 3.11+; no runtime dependencies for the baseline.

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
```

See [evaluation protocol](docs/benchmark.md) for planned splits, metrics and comparison controls. Next: PDF ingestion and page provenance.
