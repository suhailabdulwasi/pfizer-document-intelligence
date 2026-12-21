# OCR fallback — December 21

Native text is retained; pages with no native text are rasterized in grayscale at 200 DPI and contrast-normalized, then passed to local Tesseract with English language data. Results preserve document hash and page number and distinguish native, OCR, empty and failed output. Per-page pixel and subprocess timeout limits are enforced. These are not full sandbox or document-wide resource limits.

Install Tesseract 5 and English language data separately. Tested with Tesseract 5.5.0, PyMuPDF 1.26.7 and Pillow 12.3.0. Four OCR tests and five ingestion regression tests passed locally, including actual OCR on a synthetic image-only PDF page. The earlier nine baseline tests were not rerun. No real-document benchmark was performed.

Limitations: mixed text/image pages are not routed to OCR; no deskew, multilingual support, word bounding boxes or confidence calibration yet. Next milestone: layout and table extraction.
