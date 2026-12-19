import unittest
from pfizer_di.contracts import Evidence, document_id
from pfizer_di.baseline import retrieve


class BaselineTests(unittest.TestCase):
    def setUp(self):
        self.doc = document_id(b'synthetic example')
        self.a = Evidence(self.doc, 1, 'Study enrollment: 42 participants')
        self.b = Evidence(self.doc, 2, 'Storage temperature: 5 degrees')

    def test_digest_stable(self):
        self.assertEqual(self.doc, document_id(b'synthetic example'))
        self.assertNotEqual(self.doc, document_id(b'other'))

    def test_page_identity(self):
        self.assertNotEqual(self.a.evidence_id, Evidence(self.doc, 2, self.a.text).evidence_id)

    def test_invalid_page(self):
        with self.assertRaises(ValueError):
            Evidence(self.doc, 0, 'text')

    def test_invalid_bbox(self):
        with self.assertRaises(ValueError):
            Evidence(self.doc, 1, 'text', (0.9, 0, 0.1, 1))

    def test_ranking_and_deduplication(self):
        self.assertEqual(retrieve('study enrollment', [self.b, self.a, self.a]), [(self.a, 1.0)])

    def test_no_match(self):
        self.assertEqual(retrieve('unknown', [self.a, self.b]), [])

    def test_empty_query(self):
        self.assertEqual(retrieve(' ', [self.a]), [])

    def test_tie_break(self):
        self.assertEqual(retrieve('study', [self.a, Evidence(self.doc, 2, 'study')]), retrieve('study', [Evidence(self.doc, 2, 'study'), self.a]))

    def test_invalid_k(self):
        with self.assertRaises(ValueError):
            retrieve('study', [self.a], 0)


if __name__ == '__main__':
    unittest.main()
