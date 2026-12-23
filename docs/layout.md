# Layout extraction

Native PDF lines, explicit colon-delimited fields and ruled table cells carry normalized unrotated page bounding boxes and SHA-256 document identity. Fields retain the entire source line. Row, column and page-local table indices are zero-based. Empty cells are omitted. Table detection normalizes rotation on an in-memory PDF copy. Optional borderless detection uses PyMuPDF text heuristics if ruled detection finds no tables; this option has not yet been tested. Scanned-table cell reconstruction is not implemented.

December 23: original three layout tests passed before changes, and updated layout tests plus four routing tests passed locally on synthetic fixtures. No real-document benchmark.
