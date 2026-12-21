"""Bounded OCR fallback for pages without native text."""
from dataclasses import dataclass
from io import BytesIO
import subprocess
import pymupdf
from PIL import Image, ImageOps
from .ingest import ingest_pdf


@dataclass(frozen=True)
class OCRPage:
    document_id: str
    page: int
    text: str
    method: str
    error: str | None = None


def extract_with_ocr(data: bytes, *, dpi: int = 200, timeout: int = 30,
                     max_pixels: int = 20_000_000) -> tuple[OCRPage, ...]:
    if not 72 <= dpi <= 400 or timeout <= 0 or max_pixels <= 0:
        raise ValueError('invalid OCR limits')
    record = ingest_pdf(data)
    output = []
    with pymupdf.open(stream=data, filetype='pdf') as doc:
        for item in record.pages:
            if not item.needs_ocr:
                output.append(OCRPage(item.document_id, item.page, item.text, 'native'))
                continue
            page = doc[item.page - 1]
            scale = dpi / 72
            import math
            if (math.ceil(page.rect.width * scale) + 1) * (math.ceil(page.rect.height * scale) + 1) > max_pixels:
                output.append(OCRPage(item.document_id, item.page, '', 'failed', 'pixel limit'))
                continue
            try:
                pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY, alpha=False)
                image = ImageOps.autocontrast(Image.frombytes('L', (pix.width, pix.height), pix.samples))
                buf = BytesIO()
                image.save(buf, format='PNG', dpi=(dpi, dpi))
                result = subprocess.run(['tesseract', 'stdin', 'stdout', '-l', 'eng', '--psm', '3'],
                                        input=buf.getvalue(), capture_output=True, timeout=timeout, check=True)
                text = result.stdout.decode('utf-8').strip()
                output.append(OCRPage(item.document_id, item.page, text, 'ocr' if text else 'empty'))
            except (OSError, subprocess.SubprocessError, RuntimeError, ValueError):
                output.append(OCRPage(item.document_id, item.page, '', 'failed', 'OCR execution failed'))
    return tuple(output)
