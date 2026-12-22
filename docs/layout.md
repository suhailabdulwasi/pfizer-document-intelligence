# Layout extraction

Native PDF lines, explicit colon-delimited fields and ruled table cells carry normalized unrotated page bounding boxes and SHA-256 document identity. Field evidence covers the entire source line. Table row and column indices are zero-based and table indices restart per page. Empty cells are omitted; rotated tables, borderless tables, OCR coordinates and mixed-content pages are not supported. Table detection is heuristic. Synthetic tests are supplied; execution and benchmark results are not yet recorded.
