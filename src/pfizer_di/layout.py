"""Native layout, ruled tables and explicit label/value fields."""
from dataclasses import dataclass
import re
import pymupdf
from .contracts import Evidence
from .ingest import ingest_pdf


@dataclass(frozen=True)
class LayoutItem:
    kind: str
    evidence: Evidence
    table: int | None = None
    row: int | None = None
    column: int | None = None
    label: str | None = None


def extract_layout(data: bytes, *, borderless: bool = False) -> tuple[LayoutItem, ...]:
    record = ingest_pdf(data)
    result = []
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        for page, meta in zip(doc, record.pages):
            # Native text and table coordinates are in unrotated page space.
            def evidence(text, box):
                x0, y0, x1, y1 = box
                bounds = (max(0, x0 / meta.width), max(0, y0 / meta.height),
                          min(1, x1 / meta.width), min(1, y1 / meta.height))
                if not text.strip() or bounds[0] >= bounds[2] or bounds[1] >= bounds[3]:
                    return None
                return Evidence(record.document_id, meta.page, text.strip(), bounds)

            for block in page.get_text("dict", flags=pymupdf.TEXTFLAGS_TEXT)["blocks"]:
                for line in block.get("lines", []):
                    text = "".join(span["text"] for span in line["spans"])
                    item = evidence(text, line["bbox"])
                    if item:
                        result.append(LayoutItem("line", item))
                        match = re.fullmatch(r"([^:\n]{1,80}):\s*(\S.*)", text.strip())
                        if match:
                            # Evidence retains the entire source line, not a fabricated value box.
                            result.append(LayoutItem("field", item, label=match.group(1).strip()))
            # This document is an in-memory copy; normalize rotation for table detection.
            page.set_rotation(0)
            tables = page.find_tables(strategy="lines").tables
            if borderless and not tables:
                tables = page.find_tables(strategy="text", min_words_vertical=3).tables
            for ti, table in enumerate(tables):
                values = table.extract()
                for ri, row in enumerate(table.rows):
                    for ci, box in enumerate(row.cells):
                        if box is None or ri >= len(values) or ci >= len(values[ri]):
                            continue
                        item = evidence(values[ri][ci] or "", box)
                        if item:
                            result.append(LayoutItem("cell", item, ti, ri, ci))
    return tuple(result)
