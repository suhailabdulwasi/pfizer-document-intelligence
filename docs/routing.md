# Classification and page routing

Milestone 5, December 23. A transparent keyword baseline assigns clinical_trial, safety, regulatory and manufacturing labels when at least two distinct phrases match; multiple labels are allowed. Unknown is the abstention outcome. Match counts are not calibrated probabilities. A future document-family held-out dataset must measure macro-F1, coverage and false positives. No training or benchmark has been run.

The new route_pdf adapter returns native, OCR or mixed page routes. A nonempty text page with any single image covering at least 15% of the page is routed as mixed. Tesseract TSV word boxes are normalized in unrotated page coordinates; source SHA-256 and page number accompany each word. Native and OCR evidence are separate; deduplication and reading order remain downstream tasks. The image-area heuristic can miss small images and trigger on decorative images. No scanned-table structure is inferred. Existing OCR API remains compatible.

Tests: seven local tests (three layout and four routing), all passed using PyMuPDF 1.26.7, Pillow 12.3.0 and real Tesseract for the scan fixture. Earlier baseline, ingestion and OCR tests were not rerun in this session. No real-document accuracy claim.

A separate experimental scanned_table.reconstruct_grid function is now available; it consumes an aligned image and OCR-style word boxes. Automatic pipeline integration is still pending. Two additional synthetic layout tests passed.
