"""Native PDF ingestion; empty pages are retained for downstream OCR."""
from dataclasses import dataclass
import hashlib
import pymupdf


class IngestionError(ValueError):
    pass


@dataclass(frozen=True)
class PageRecord:
    document_id: str
    page: int
    text: str
    width: float
    height: float
    rotation: int

    @property
    def needs_ocr(self) -> bool:
        return not self.text.strip()


@dataclass(frozen=True)
class PDFRecord:
    document_id: str
    byte_count: int
    extractor: str
    pages: tuple[PageRecord, ...]


def ingest_pdf(data: bytes, *, max_bytes: int = 50_000_000,
               max_pages: int = 500) -> PDFRecord:
    """Extract native text in unrotated page coordinates; fail on repaired PDFs."""
    if not isinstance(data, bytes) or not data or len(data) > max_bytes:
        raise IngestionError('invalid or oversized input')
    if not data.startswith(b'%PDF-'):
        raise IngestionError('missing PDF header')
    digest = hashlib.sha256(data).hexdigest()
    try:
        with pymupdf.open(stream=data, filetype='pdf') as doc:
            if doc.needs_pass or doc.is_repaired or not 1 <= doc.page_count <= max_pages:
                raise IngestionError('encrypted, repaired or invalid page count')
            pages = []
            for page in doc:
                rect = page.rect * page.derotation_matrix
                pages.append(PageRecord(digest, page.number + 1,
                                        page.get_text('text', sort=True),
                                        rect.width, rect.height, page.rotation))
    except IngestionError:
        raise
    except (RuntimeError, ValueError, OSError) as exc:
        raise IngestionError('PDF parsing failed') from exc
    return PDFRecord(digest, len(data), f'PyMuPDF {pymupdf.VersionBind}', tuple(pages))
