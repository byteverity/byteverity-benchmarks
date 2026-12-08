# ByteVerity VectorDB v0.3 — `erikbern/ann-benchmarks` Adapter (MIT License)

BaseANN algorithm integration (`module.py`, `config.yml`, `Dockerfile`) for ByteVerity VectorDB v0.3 (`x86-64-v3`, `ZMM=0`, Ed25519-verified binary download).

## Run Groups
- `graph_rabitq4`: Single-layer navigable graph navigable graph in global 128 RaBitQ-4bit space + exact exact-bound Tier-2 rerank pruning (`0` false prunes).
- `exact`: Certified `Recall@K = 1.0000` (Rotated SQ8 + Exact Witness + out-of-core Tier-2).
- `rabitq4` / `rabitq1`: Compressed IVF 4-bit (with exact CS rerank pruning) and 1-bit Extended RaBitQ.

Status: **Local submit-ready draft package (`SUBMITTED = 0`)**.
