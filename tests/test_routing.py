import shutil
import unittest
import pymupdf
from pfizer_di.routing import classify, route_pdf
from pfizer_di.contracts import document_id


def fixture():
    with pymupdf.open() as source:
        page = source.new_page(width=400, height=200)
        page.insert_text((30, 70), 'Enrollment 42', fontsize=26)
        image = page.get_pixmap(dpi=200).tobytes('png')
    with pymupdf.open() as doc:
        p = doc.new_page(width=400, height=200)
        p.insert_text((30, 70), 'Native text')
        p = doc.new_page(width=400, height=200)
        p.insert_image(p.rect, stream=image)
        p = doc.new_page(width=400, height=200)
        p.insert_image(p.rect, stream=image)
        p.insert_text((30, 140), 'Native caption')
        p.set_rotation(90)
        return doc.tobytes()


class RoutingTests(unittest.TestCase):
    def test_multi_label(self):
        result = classify('Study protocol; primary endpoint; batch number; quality control')
        self.assertEqual(result.labels, ('clinical_trial', 'manufacturing'))

    def test_abstention_and_nested_phrases(self):
        self.assertEqual(classify('serious adverse event').labels, ('unknown',))
        self.assertEqual(classify('unrelated text').labels, ('unknown',))
        self.assertEqual(classify('adverse event, safety report').labels, ('safety',))

    def test_limits_and_native_route(self):
        native, scan, mixed = route_pdf(fixture(), max_pixels=10)
        self.assertEqual((native.method, scan.method, mixed.method), ('native', 'ocr', 'mixed'))
        self.assertEqual((scan.error, mixed.error), ('pixel limit', 'pixel limit'))

    @unittest.skipUnless(shutil.which('tesseract'), 'Tesseract unavailable')
    def test_real_ocr_provenance(self):
        data = fixture()
        native, scan, mixed = route_pdf(data)
        for result in (scan, mixed):
            self.assertIsNone(result.error)
            self.assertIn('Enrollment', [w.text for w in result.words])
            for word in result.words:
                self.assertEqual((word.document_id, word.page), (document_id(data), result.page))
                self.assertIsNotNone(word.bbox)
        self.assertFalse(native.words)
