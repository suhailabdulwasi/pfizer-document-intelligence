# Hybrid retrieval

BM25 with corpus document frequency and length normalization, positive cosine candidates, reciprocal-rank fusion and optional query-token coverage reranking. Document filters are applied to both candidate streams. The default feature hashing vector backend is lexical, not semantic; a separately provisioned sentence-transformers model can be used through the prior adapter. Reranking is heuristic, not a trained cross-encoder. Scores are not probabilities. Six synthetic unit tests supplied; execution not yet verified. No retrieval benchmark or measured improvement.
