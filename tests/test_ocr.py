import shutil
import unittest
from unittest.mock import patch
import pymupdf
from pfizer_di.ocr import extract_with_ocr


def fixture():
    with pymupdf.open() as source:
        page = source.new_page(width=400, height=200)
        page.insert_text((30, 70), 'Enrollment 42', fontsize=26)
        image = page.get_pixmap(dpi=200).tobytes('png')
    with pymupdf.open() as doc:
        page = doc.new_page(width=400, height=200)
        page.insert_text((30, 70), 'Native text')
        page = doc.new_page(width=400, height=200)
        page.insert_image(page.rect, stream=image)
        return doc.tobytes()


class OCRTests(unittest.TestCase):
    @unittest.skipUnless(shutil.which('tesseract'), 'Tesseract unavailable')
    def test_real_scan(self):
        native, scan = extract_with_ocr(fixture())
        self.assertEqual(native.method, 'native')
        self.assertEqual(scan.method, 'ocr')
        self.assertIn('Enrollment 42', scan.text)
        self.assertEqual(scan.document_id, native.document_id)
        self.assertEqual(scan.page, 2)

    def test_pixel_limit(self):
        self.assertEqual(extract_with_ocr(fixture(), max_pixels=10)[1].error, 'pixel limit')

    def test_missing_engine(self):
        with patch('pfizer_di.ocr.subprocess.run', side_effect=FileNotFoundError):
            self.assertEqual(extract_with_ocr(fixture())[1].method, 'failed')

    def test_invalid_limits(self):
        with self.assertRaises(ValueError):
            extract_with_ocr(fixture(), dpi=0)
