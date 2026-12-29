import re
import numpy as np
from rank_bm25 import BM25Plus

def tokens(s): return re.findall(r"[a-z0-9]+", s.lower())

def load_models():
    from sentence_transformers import SentenceTransformer, CrossEncoder
    return (SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2"),
            CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2"))

def search(chunks, query, year=None, basis=None, k=5, embedder=None, reranker=None):
    """Filter first, then BM25 + dense, fused by reciprocal rank, then rerank."""
    pool = [c for c in chunks if (year is None or c.year == year)
            and (basis is None or c.basis == basis)]
    if not pool: return []
    bm25 = BM25Plus([tokens(c.text) for c in pool])
    rankings = [np.argsort(-bm25.get_scores(tokens(query)))]
    if embedder:
        import faiss
        vecs = embedder.encode([c.text for c in pool], normalize_embeddings=True)
        index = faiss.IndexFlatIP(vecs.shape[1])
        index.add(vecs)
        q = embedder.encode([query], normalize_embeddings=True)
        rankings.append(index.search(q, len(pool))[1][0])
    fused = {}
    for ranking in rankings:
        for rank, i in enumerate(ranking):
            fused[int(i)] = fused.get(int(i), 0) + 1 / (60 + rank)
    top = [pool[i] for i in sorted(fused, key=fused.get, reverse=True)[:20]]
    if reranker:
        scores = reranker.predict([(query, c.text) for c in top])
        return [(top[i], float(scores[i])) for i in np.argsort(-scores)[:k]]
    q = set(tokens(query)) - {"what", "is", "the", "are", "of", "a", "an", "in", "how", "much", "was", "for"}
    return [(c, len(q & set(tokens(c.text))) / max(len(q), 1)) for c in top[:k]]
