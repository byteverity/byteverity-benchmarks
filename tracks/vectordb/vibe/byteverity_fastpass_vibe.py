"""
VIBE (vector-index-bench/vibe) Self-Hosted Black-Box Adapter for ByteVerity VectorDB v0.3 (MIT License).

IMPORTANT UPSTREAM POLICY CAVEAT:
Upstream `vector-index-bench/vibe` is an open-science academic embedding benchmark that expects
inspectable open-source algorithm builds under `algorithms/<name>`. Closed-source binaries are NOT
eligible for upstream VIBE leaderboard acceptance without open-sourcing the index build.
This adapter enables self-hosted reproducible evaluation on VIBE embedding & OOD datasets
(euclidean, normalized/cosine, and ip) across Graph-RaBitQ4 (with exact exact-bound rerank
pruning), Exact-SQ8+ExactWitness, IVF-RaBitQ-4bit, and IVF-RaBitQ-1bit.
"""
import os
import sys
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "ann_benchmarks")))
from module import ByteVerityVectorDBANN


class ByteVerityVIBE(ByteVerityVectorDBANN):
    def batch_query(self, X: np.ndarray, n: int) -> np.ndarray:
        return self._db.batch_search(X, k=int(n))


ByteVerityFastPassVIBE = ByteVerityVIBE
