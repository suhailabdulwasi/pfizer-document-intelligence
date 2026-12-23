import unittest
import pymupdf
from pfizer_di.layout import extract_layout
from pfizer_di.contracts import document_id


class LayoutTests(unittest.TestCase):
    def fixture(self, rotation=0):
        with pymupdf.open() as doc:
            page = doc.new_page(width=300, height=400)
            page.insert_text((20, 30), "Study ID: SYN-42")
            for x in (20, 120, 220):
                page.draw_line((x, 80), (x, 140))
            for y in (80, 110, 140):
                page.draw_line((20, y), (220, y))
            for x, y, text in ((30, 100, "Group"), (130, 100, "Count"),
                               (30, 130, "A"), (130, 130, "42")):
                page.insert_text((x, y), text)
            page.set_rotation(rotation)
            doc.new_page()
            return doc.tobytes()

    def test_fields_and_provenance(self):
        data = self.fixture()
        items = extract_layout(data)
        fields = [i for i in items if i.kind == "field"]
        self.assertEqual(fields[0].label, "Study ID")
        self.assertEqual(fields[0].evidence.text, "Study ID: SYN-42")
        self.assertTrue(all(i.evidence.document_id == document_id(data) and i.evidence.page == 1 for i in items))

    def test_table(self):
        cells = [i for i in extract_layout(self.fixture()) if i.kind == "cell"]
        self.assertEqual({(i.row, i.column): i.evidence.text for i in cells},
                         {(0, 0): "Group", (0, 1): "Count", (1, 0): "A", (1, 1): "42"})

    def test_rotation(self):
        items = extract_layout(self.fixture(90))
        self.assertTrue(any(i.kind == "field" for i in items))
        self.assertEqual({(i.row, i.column): i.evidence.text for i in items if i.kind == "cell"},
                         {(0, 0): "Group", (0, 1): "Count", (1, 0): "A", (1, 1): "42"})
        for item in items:
            x0, y0, x1, y1 = item.evidence.bbox
            self.assertTrue(0 <= x0 < x1 <= 1 and 0 <= y0 < y1 <= 1)
