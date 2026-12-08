# ByteVerity VectorDB v0.3 — `zilliztech/VectorDBBench` Adapter (MIT License)

Drop-in `VectorDBBench` client adapter (`byteverity_fastpass_client.py`) supporting standalone `bv-vectordb-server` (Unix socket / TCP) and direct C99 ABI (`libbv_vectordb.so`).

## Modes Supported
- **`graph_rabitq4` (`IndexType.HNSW`, Default):** Compact single-layer navigable graph graph in global 128 RaBitQ-4bit space + multi-entry L1/L2 hub seeding + exact exact-bound Tier-2 rerank pruning (`0` false prunes vs unpruned `rerank_k`).
- **`exact` (`IndexType.IVFSQ8` / `IndexType.Flat`):** Certified `Recall@K = 1.0000` out-of-core retrieval via rotated SQ8 exact-bound bounds + Exact Witness witness cache.
- **`rabitq4` / `rabitq1` (`IndexType.IVF_RABITQ`):** Compressed IVF 4-bit (with exact CS rerank pruning) and 1-bit Extended RaBitQ (minimum RAM).

## Upstream Compatibility Verified (`fc016777`)
- `ConcurrentInsertRunner`, `SerialSearchRunner`, `MultiProcessingSearchRunner` (`nq=1` and `nq=16` batch)
- `FilterOp.NonFilter`, `FilterOp.NumGE` (`IntFilter`/`NewIntFilter`), `FilterOp.StrEqual` (`LabelFilter`)
- Portable `x86-64-v3` (`ZMM=0`, `EVEX/k-reg=0`), Ed25519-signed evaluation release.
- Status: **Local submit-ready draft package (`SUBMITTED = 0`)**.
