# Layout extraction

Native PDF lines, explicit colon-delimited fields and ruled table cells carry normalized unrotated page bounding boxes and SHA-256 document identity. Fields retain the entire source line. Row, column and page-local table indices are zero-based. Empty cells are omitted. Table detection normalizes rotation on an in-memory PDF copy. Optional borderless detection uses PyMuPDF text heuristics if ruled detection finds no tables; this option passes a simple synthetic content test (empty inter-row bands can create nonconsecutive row indices). A standalone scanned-table adapter reconstructs large axis-aligned ruled grids from an image and supplied normalized word boxes. It checks line intersections and abstains on unsupported geometry. It is not integrated into PDF routing and has not been tested with live OCR table output. Skewed, borderless scanned, and merged-cell tables remain unsupported.

December 23: original three layout tests passed before changes, and updated layout tests plus four routing tests passed locally on synthetic fixtures. No real-document benchmark.

Additional validation: nine layout/routing/extended-layout tests passed in the final local run. Pillow emitted a getdata deprecation warning; migrate to get_flattened_data before upgrading to Pillow 14.
