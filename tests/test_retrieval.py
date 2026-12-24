import unittest
from pfizer_di.contracts import Evidence, document_id
from pfizer_di.index import ExactIndex, HashEmbedder, chunk_evidence
from pfizer_di.retrieval import BM25, HybridRetriever


class RetrievalTests(unittest.TestCase):
    def setUp(self):
        self.a = document_id(b'a')
        self.b = document_id(b'b')
        self.chunks = chunk_evidence([Evidence(self.a,1,'storage temperature 5 degrees'),
                                     Evidence(self.b,1,'trial enrollment 42 participants'),
                                     Evidence(self.b,2,'storage conditions dry')])
        self.hybrid = HybridRetriever(ExactIndex(HashEmbedder(1024),self.chunks))

    def test_bm25(self):
        hits = BM25(self.chunks).search('storage temperature')
        self.assertEqual(hits[0][0].evidence.document_id,self.a)
        self.assertGreater(hits[0][1],hits[1][1])

    def test_fusion_and_rerank(self):
        hits = self.hybrid.search('storage temperature')
        self.assertEqual(hits[0].chunk.evidence.document_id,self.a)
        self.assertEqual(hits[0].coverage,1)
        self.assertIsNotNone(hits[0].bm25_rank)
        self.assertIsNotNone(hits[0].vector_rank)
        self.assertEqual(len({h.chunk.chunk_id for h in hits}),len(hits))

    def test_filter(self):
        hits = self.hybrid.search('storage temperature',document_id=self.b)
        self.assertTrue(hits)
        self.assertTrue(all(h.chunk.evidence.document_id == self.b for h in hits))

    def test_empty(self):
        self.assertEqual(self.hybrid.search('   '),[])
        self.assertEqual(BM25([]).search('storage'),[])

    def test_limits(self):
        with self.assertRaises(ValueError): self.hybrid.search('storage',k=3,candidates=2)
        with self.assertRaises(ValueError): BM25(self.chunks,k1=0)

    def test_deterministic(self):
        self.assertEqual(self.hybrid.search('storage'),self.hybrid.search('storage'))
