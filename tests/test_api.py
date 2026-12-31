import unittest
import pymupdf
from fastapi.testclient import TestClient
from pfizer_di.api import app

class APITests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        with pymupdf.open() as doc:
            p = doc.new_page()
            p.insert_text((72,72), "Storage temperature is 5 degrees.")
            p.insert_text((72,100), "Batch number: 123")
            self.pdf = doc.tobytes()

    def test_health_and_ui(self):
        self.assertEqual(self.client.get("/health").json(), {"status":"ok"})
        self.assertIn("Analyze document", self.client.get("/").text)

    def test_end_to_end(self):
        r = self.client.post("/analyze", params={"question":"What is storage temperature?"},
                             content=self.pdf, headers={"Content-Type":"application/pdf"})
        self.assertEqual(r.status_code, 200, r.text)
        d = r.json()
        self.assertEqual(d["pages"], 1)
        self.assertFalse(d["answer"]["abstained"])
        self.assertEqual(d["answer"]["citations"][0]["document_id"], d["document_id"])
        self.assertFalse(d["confidence_calibrated"])
        self.assertEqual(d["fields"][0]["label"], "Batch number")

    def test_invalid(self):
        self.assertEqual(self.client.post("/analyze", content=b"bad",
            headers={"Content-Type":"application/pdf"}).status_code, 422)
        self.assertEqual(self.client.post("/analyze", content=b"bad").status_code, 415)

    def test_abstention(self):
        r = self.client.post("/analyze", params={"question":"What is the drug dosage?"},
                             content=self.pdf, headers={"Content-Type":"application/pdf"})
        self.assertTrue(r.json()["answer"]["abstained"])
