# Evaluation protocol (planned; not yet executed)

Research question: Does layout-aware extraction plus evidence verification improve supported-answer accuracy over a lexical baseline, especially on scans and tables, without unacceptable coverage loss?

Use public documents with verified redistribution rights or synthetic fixtures only. Record source URL, license, SHA-256, document family, scan/layout condition and annotation provenance. Do not ingest confidential externship material or personal medical records.

Split by document family/source before tuning; keep near-duplicates together. Use train for fitting, validation for retrieval and model selection, calibration for abstention thresholds, and locked test for one final evaluation. Include answerable and unanswerable questions, native PDFs, scanned pages, tables and distractors. Preserve exact evidence page and bounding box where possible. Freeze manifest, split seed and metric definitions before inspecting test outcomes.

Compare lexical overlap, BM25, dense retrieval, hybrid retrieval, and hybrid + reranking on identical candidates and k. Measure recall@k and MRR; extraction field exact match and normalized F1; classification macro-F1; answer correctness, citation precision/recall, unsupported-answer rate and coverage. Treat lexical scores as ranking scores, not probabilities. Report document-family bootstrap intervals, counts and subgroup results. Fit a confidence threshold on calibration data only; assess selective risk and coverage on test. Report latency and cost under identical hardware/model conditions. Ablate OCR, layout, reranking and verification independently. Report failures and do not claim improvement without measurements.

Status: protocol drafted; dataset and benchmark not yet built. Unit tests on synthetic evidence are software checks, not benchmark evidence.
