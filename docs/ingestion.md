# Native PDF ingestion

Milestone 2 (planned December 20, implemented December 21).

Input: immutable PDF bytes. Default limits: 50 MB and 500 pages. Reject missing PDF headers, parser errors, password-protected and repaired documents. These checks are not a sandbox; hostile PDFs require isolated workers and resource limits before deployment.

Output: document SHA-256, byte count, extractor/version and ordered one-based page records with native text, dimensions in unrotated PDF points and rotation metadata. Empty text flags OCR candidates; mixed image/text pages and poor text layers require improved routing later. No OCR or bounding-box extraction yet. Text reading order is heuristic.

Validation: five new synthetic unit tests executed locally with PyMuPDF 1.26.7; all passed. The nine earlier baseline tests were not rerun during this milestone. No accuracy benchmark executed.

Dependency: PyMuPDF is available under AGPL or commercial licensing; review distribution and deployment obligations before releasing a service.
