# Validation results — 2026-12-31

Source: [GitHub Actions run 52986223524](https://github.com/suhailabdulwasi/pfizer-document-intelligence/actions/runs/52986223524), main commit `1935c165f22825392fda914311b57477f8639f2c`. Python 3.11.18, Ubuntu runner, Tesseract English installed. [Raw results artifact](https://github.com/suhailabdulwasi/pfizer-document-intelligence/actions/runs/52986223524/artifacts/18337773844).

Full unittest discovery: **55 tests passed in 0.589 seconds**, including API integration, OCR on synthetic scans, provenance, tables, routing, retrieval, calibration and citation verification. CI job concluded success.

| Retrieval variant | Recall@1 | Recall@2 | MRR | Queries |
|---|---:|---:|---:|---:|
| BM25 | 1.0 | 1.0 | 1.0 | 4 |
| Hash cosine | 1.0 | 1.0 | 1.0 | 4 |
| Fusion | 1.0 | 1.0 | 1.0 | 4 |
| Fusion + rerank | 1.0 | 1.0 | 1.0 | 4 |

Answering: 8 questions, 4 answerable, 4 answered correctly with valid citations, 4 abstentions, zero incorrect or unsupported answers among the 4 answered. Coverage 0.5; selective error 0.0. Fixture SHA256: `7e3e70880198c3db3db97762c369282078ac041da844bb2670219f8ac4271b41`.

All retrieval variants tied; no improvement from fusion or reranking was demonstrated. This is a small synthetic text smoke benchmark, not a clinical, real-document, PDF/OCR accuracy or learned-embedding evaluation. The confidence calibration module is unit-tested, not empirically calibrated on a representative held-out corpus. Zero observed errors is not evidence of zero population risk.

Reproduce:
```sh
python -m pip install -e '.[api]'
python -m unittest discover -s tests -v
python benchmarks/synthetic_retrieval.py
```
Install Tesseract English separately. CI emitted nonfatal deprecation warnings for Starlette/httpx, Pillow getdata and Node-based actions. Docker build and deployment remain unverified.
