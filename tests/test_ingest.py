import hashlib
import unittest
import pymupdf
from pfizer_di.ingest import ingest_pdf, IngestionError


def fixture():
    with pymupdf.open() as doc:
        page = doc.new_page(width=300, height=500)
        page.insert_text((30, 50), 'Synthetic enrollment: 42')
        page.set_rotation(90)
        doc.new_page()
        return doc.tobytes()


class IngestionTests(unittest.TestCase):
    def test_provenance(self):
        data = fixture()
        result = ingest_pdf(data)
        self.assertEqual(result.document_id, hashlib.sha256(data).hexdigest())
        self.assertEqual(result.byte_count, len(data))
        self.assertEqual([p.page for p in result.pages], [1, 2])
        self.assertTrue(all(p.document_id == result.document_id for p in result.pages))
        self.assertIn('Synthetic enrollment: 42', result.pages[0].text)

    def test_blank_and_rotation(self):
        first, second = ingest_pdf(fixture()).pages
        self.assertFalse(first.needs_ocr)
        self.assertTrue(second.needs_ocr)
        self.assertEqual((first.width, first.height, first.rotation), (300, 500, 90))

    def test_invalid_input(self):
        for data in (b'', b'not PDF', b'%PDF-1.7\ninvalid'):
            with self.subTest(data=data), self.assertRaises(IngestionError):
                ingest_pdf(data)

    def test_limits(self):
        data = fixture()
        with self.assertRaises(IngestionError):
            ingest_pdf(data, max_bytes=10)
        with self.assertRaises(IngestionError):
            ingest_pdf(data, max_pages=1)

    def test_encrypted(self):
        with pymupdf.open() as doc:
            doc.new_page()
            data = doc.tobytes(encryption=pymupdf.PDF_ENCRYPT_AES_256,
                               owner_pw='owner-secret', user_pw='user-secret')
        with self.assertRaises(IngestionError):
            ingest_pdf(data)
