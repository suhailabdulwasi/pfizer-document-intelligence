"""Explainable classification and bounded OCR evidence for document routing."""
from dataclasses import dataclass
import csv
from io import BytesIO, StringIO
import math
import re
import subprocess
import pymupdf
from PIL import Image, ImageOps
from .contracts import Evidence
from .ingest import ingest_pdf


RULES = {
    'clinical_trial': ('study protocol', 'informed consent', 'primary endpoint', 'randomized trial'),
    'safety': ('adverse event', 'serious adverse event', 'pharmacovigilance', 'safety report'),
    'regulatory': ('regulatory submission', 'marketing authorization', 'application number', 'approval letter'),
    'manufacturing': ('batch number', 'certificate of analysis', 'lot number', 'quality control'),
}


@dataclass(frozen=True)
class Classification:
    labels: tuple[str, ...]
    matches: tuple[tuple[str, tuple[str, ...]], ...]


def classify(text: str) -> Classification:
    normalized = ' '.join(re.findall(r'\w+', text.casefold()))
    matched = []
    for label, phrases in RULES.items():
        hits = tuple(p for p in phrases if re.search(r'\b' + re.escape(p) + r'\b', normalized))
        # Nested phrases must not count as independent evidence.
        hits = tuple(p for p in hits if not any(p != q and p in q for q in hits))
        if hits:
            matched.append((label, hits))
    return Classification(tuple(label for label, hits in matched if len(hits) >= 2) or ('unknown',), tuple(matched))


@dataclass(frozen=True)
class PageRoute:
    page: int
    method: str
    words: tuple[Evidence, ...] = ()
    error: str | None = None


def route_pdf(data: bytes, *, dpi: int = 200, timeout: int = 30,
              max_pixels: int = 20_000_000) -> tuple[PageRoute, ...]:
    """OCR blank or image-heavy pages; retain OCR words separately from native text."""
    if not 72 <= dpi <= 400 or timeout <= 0 or max_pixels <= 0:
        raise ValueError('invalid OCR limits')
    record = ingest_pdf(data)
    routes = []
    with pymupdf.open(stream=data, filetype='pdf') as doc:
        for page, meta in zip(doc, record.pages):
            page.set_rotation(0)
            area = page.rect.get_area()
            coverage = max(( (pymupdf.Rect(im['bbox']) & page.rect).get_area() / area
                             for im in page.get_image_info()), default=0.0)
            if not meta.needs_ocr and coverage < 0.15:
                routes.append(PageRoute(meta.page, 'native'))
                continue
            method = 'ocr' if meta.needs_ocr else 'mixed'
            scale = dpi / 72
            if (math.ceil(meta.width * scale) + 1) * (math.ceil(meta.height * scale) + 1) > max_pixels:
                routes.append(PageRoute(meta.page, method, error='pixel limit'))
                continue
            try:
                pix = page.get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY, alpha=False)
                image = ImageOps.autocontrast(Image.frombytes('L', (pix.width, pix.height), pix.samples))
                buf = BytesIO()
                image.save(buf, format='PNG', dpi=(dpi, dpi))
                proc = subprocess.run(['tesseract', 'stdin', 'stdout', '-l', 'eng', '--psm', '3', 'tsv'],
                                      input=buf.getvalue(), capture_output=True, timeout=timeout, check=True)
                words = []
                for row in csv.DictReader(StringIO(proc.stdout.decode('utf-8')), delimiter='\t'):
                    text = (row.get('text') or '').strip()
                    if row['level'] != '5' or not text:
                        continue
                    x, y, w, h = (int(row[k]) for k in ('left', 'top', 'width', 'height'))
                    bounds = (max(0, x / pix.width), max(0, y / pix.height),
                              min(1, (x+w) / pix.width), min(1, (y+h) / pix.height))
                    if bounds[0] < bounds[2] and bounds[1] < bounds[3]:
                        words.append(Evidence(record.document_id, meta.page, text, bounds))
                routes.append(PageRoute(meta.page, method, tuple(words)))
            except (OSError, subprocess.SubprocessError, RuntimeError, ValueError, KeyError):
                routes.append(PageRoute(meta.page, method, error='OCR execution failed'))
    return tuple(routes)
