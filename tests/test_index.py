import unittest
from pfizer_di.contracts import Evidence, document_id
from pfizer_di.index import chunk_evidence, HashEmbedder, ExactIndex


class IndexTests(unittest.TestCase):
    def setUp(self):
        self.a = Evidence(document_id(b'a'), 1, 'alpha beta gamma delta epsilon zeta')
        self.b = Evidence(document_id(b'b'), 2, 'storage temperature cold')
        self.chunks = chunk_evidence([self.a,self.b],size=3,overlap=1)

    def test_offsets_overlap(self):
        a = [c for c in self.chunks if c.evidence == self.a]
        self.assertEqual([c.text for c in a], ['alpha beta gamma','gamma delta epsilon','epsilon zeta'])
        self.assertTrue(all(c.text == c.evidence.text[c.start:c.end] for c in a))

    def test_dedup_and_stability(self):
        self.assertEqual(chunk_evidence([self.a,self.a]),chunk_evidence([self.a]))
        self.assertEqual([c.chunk_id for c in self.chunks],
                         [c.chunk_id for c in chunk_evidence([self.a,self.b],size=3,overlap=1)])

    def test_rank_and_filter(self):
        idx = ExactIndex(HashEmbedder(1024), self.chunks)
        self.assertEqual(idx.search('storage temperature')[0][0].evidence,self.b)
        self.assertTrue(all(c.evidence == self.a for c,s in idx.search('storage',document_id=self.a.document_id)))
        self.assertEqual(idx.search('storage',document_id='missing'),[])

    def test_empty_and_limits(self):
        idx = ExactIndex(HashEmbedder(),self.chunks)
        self.assertEqual(idx.search(' '),[])
        self.assertEqual(ExactIndex(HashEmbedder(),[]).search('alpha'),[])
        with self.assertRaises(ValueError): chunk_evidence([self.a],size=2,overlap=2)
        with self.assertRaises(ValueError): idx.search('alpha',k=0)

    def test_manifest(self):
        self.assertEqual(ExactIndex(HashEmbedder(),self.chunks).manifest(),
                         ExactIndex(HashEmbedder(),self.chunks).manifest())
        self.assertNotEqual(ExactIndex(HashEmbedder(),self.chunks).manifest()['index_id'],
                            ExactIndex(HashEmbedder(512),self.chunks).manifest()['index_id'])

    def test_bad_vectors(self):
        class Bad:
            model_id = 'bad'
            def encode(self,texts): return [[float('nan')]]*len(texts)
        with self.assertRaises(ValueError): ExactIndex(Bad(),self.chunks)
