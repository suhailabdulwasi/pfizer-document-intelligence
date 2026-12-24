import unittest
from dataclasses import replace
from pfizer_di.contracts import Evidence, document_id
from pfizer_di.index import ExactIndex, HashEmbedder, chunk_evidence
from pfizer_di.retrieval import HybridRetriever
from pfizer_di.answering import answer, verify


class AnswerTests(unittest.TestCase):
    def setUp(self):
        self.doc = document_id(b'synthetic')
        self.chunks = chunk_evidence([Evidence(self.doc,2,'Storage temperature is 5 degrees. Enrollment is 42 participants.')])
        self.r = HybridRetriever(ExactIndex(HashEmbedder(1024),self.chunks))

    def test_answer_and_citation(self):
        a = answer('What is the storage temperature?',self.r)
        self.assertFalse(a.abstained)
        self.assertEqual(a.text,'Storage temperature is 5 degrees.')
        self.assertEqual(a.citations[0].page,2)
        self.assertTrue(verify(a.citations[0],self.chunks))

    def test_tampering(self):
        c = answer('What is the storage temperature?',self.r).citations[0]
        for bad in (replace(c,quote='made up'),replace(c,page=3),replace(c,start=c.start+1),
                    replace(c,document_id='wrong'),replace(c,chunk_id='unknown')):
            self.assertFalse(verify(bad,self.chunks))

    def test_missing_answer(self):
        self.assertTrue(answer('What is the drug dosage?',self.r).abstained)

    def test_document_filter(self):
        self.assertTrue(answer('What is the storage temperature?',self.r,document_id='other').abstained)

    def test_empty_query(self):
        self.assertTrue(answer('What is it?',self.r).abstained)

    def test_no_invented_numbers(self):
        a = answer('What is enrollment?',self.r)
        self.assertEqual(a.text,'Enrollment is 42 participants.')
        self.assertTrue(verify(a.citations[0],self.chunks))

    def test_invalid_settings(self):
        with self.assertRaises(ValueError): answer('enrollment',self.r,min_coverage=0)
