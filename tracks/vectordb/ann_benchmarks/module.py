"""
erikbern/ann-benchmarks BaseANN Adapter for ByteVerity VectorDB v0.3 (MIT License).

Supports angular (cosine), euclidean (L2), and dot (IP) metrics across:
  - graph_rabitq4 : Compact navigable graph Graph in global 128 RaBitQ-4bit space +
                    exact exact-bound Tier-2 rerank pruning
  - exact         : Certified Recall@K = 1.0000 (Rotated SQ8 + Exact Witness + Tier-2 mmap)
  - rabitq4       : 4-bit 128 Extended RaBitQ IVF + exact CS-pruned Tier-2 rerank
  - rabitq1       : 1-bit 128 Extended RaBitQ IVF + Tier-2 exact rerank
"""
import os
import sys
import tempfile
import numpy as np

try:
    from ann_benchmarks.algorithms.base.module import BaseANN
except ImportError:
    class BaseANN:  # Standalone fallback for offline qualification
        def done(self):
            pass

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "vectordbbench")))
from byteverity_fastpass_client import ByteVerityVectorDB


class ByteVerityVectorDBANN(BaseANN):
    def __init__(
        self,
        metric: str,
        mode: str = "graph_rabitq4",
        nlist: int = 1024,
        enable_p3_witness: bool = True,
        graph_m: int = 0,
        graph_ef_c: int = 96,
        lib_path: str = "",
        unix_socket: str = "",
    ):
        self._metric = metric
        self._mode = mode
        self._nlist = int(nlist)
        self._enable_p3 = bool(enable_p3_witness)
        self._graph_m = int(graph_m)
        self._graph_ef_c = int(graph_ef_c)
        self._lib_path = lib_path or os.environ.get("BV_VECTORDB_LIB", "/opt/byteverity/lib/libbv_vectordb.so")
        self._unix_socket = unix_socket or os.environ.get("BV_VECTORDB_UNIX", "")
        self._nprobe = 64
        self._ef_search = 64
        self._rerank_k = 64
        self._tmp_dir = tempfile.mkdtemp(prefix="bv_vdb_ann_")
        self._prefix = os.path.join(self._tmp_dir, "index")
        self._db = None

    def fit(self, X: np.ndarray) -> None:
        X = np.ascontiguousarray(X, dtype=np.float32)
        m = self._metric.lower()
        if m in ("angular", "cosine", "normalized"):
            vdb_metric = "COSINE"
        elif m in ("euclidean", "l2"):
            vdb_metric = "L2"
        else:
            vdb_metric = "IP"

        self._db = ByteVerityVectorDB(
            dim=X.shape[1],
            index_prefix=self._prefix,
            metric=vdb_metric,
            mode=self._mode,
            nlist=self._nlist,
            nprobe=self._nprobe,
            ef_search=self._ef_search,
            rerank_k=self._rerank_k,
            graph_m=self._graph_m,
            graph_ef_c=self._graph_ef_c,
            enable_p3_witness=self._enable_p3,
            drop_old=True,
            unix_socket=self._unix_socket or None,
            lib_path=self._lib_path,
        )
        self._db.insert_embeddings(X, list(range(X.shape[0])))
        self._db.optimize()

    def set_query_arguments(self, ef_or_nprobe: int = 64, rerank_k: int = 64) -> None:
        self._nprobe = int(ef_or_nprobe)
        self._ef_search = int(ef_or_nprobe)
        self._rerank_k = int(rerank_k)
        if self._db is not None:
            self._db.nprobe = self._nprobe
            self._db.ef_search = self._ef_search
            self._db.rerank_k = self._rerank_k

    def query(self, v: np.ndarray, n: int) -> np.ndarray:
        ids = self._db.search_embedding(v, k=int(n))
        return np.asarray(ids, dtype=np.int32)

    def batch_query(self, X: np.ndarray, n: int) -> np.ndarray:
        return self._db.batch_search(X, k=int(n))

    def get_memory_usage(self) -> float:
        if not self._db:
            return 0.0
        t1_b, _ = self._db.memory_stats()
        return t1_b / 1024.0  # KiB (ann-benchmarks convention)

    def done(self) -> None:
        if self._db:
            self._db.close()
            self._db = None

    def __str__(self) -> str:
        return (
            f"ByteVerityVectorDB(v0.3, metric={self._metric}, mode={self._mode}, "
            f"nlist={self._nlist}, ef/nprobe={self._ef_search}, rerank_k={self._rerank_k})"
        )


ByteVerityFastPassANN = ByteVerityVectorDBANN
