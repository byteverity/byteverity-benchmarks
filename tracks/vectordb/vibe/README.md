# ByteVerity VectorDB v0.3 — VIBE Self-Hosted Evaluation Adapter (MIT License)

> **Upstream Policy Disclosure:** `vector-index-bench/vibe` is an open-science benchmark requiring inspectable open-source algorithm builds. Because `libbv_vectordb.so` is distributed as a signed evaluation binary (`EVALUATION_LICENSE.txt`), this adapter is provided strictly for **self-hosted reproducible evaluation on VIBE embedding datasets** (`agnews-mxbai-1024-euclidean`, `yahoo-minilm-384-normalized`) and is NOT submitted to upstream VIBE as an open-source PR (`SUBMITTED = 0`).

## Verified VIBE Dataset Highlights (16 Threads)
- **`agnews-mxbai-1024-euclidean` (769K × 1024D, 3,005 MiB raw):** `Graph-RaBitQ4` uses **`460.9 MiB`** RAM (`7.0x–9.4x` less than FP32 HNSW), builds in **`45.3 s`**, achieves **`32,412 QPS` (`R@10=0.9771`)** and **`12,103 QPS` (`R@10=0.9935`)** (`3.0x–3.3x` faster than in-RAM `FAISS HNSW`), and survives a hard **`512 MiB` zero-swap cgroup** (`32,723–50,853 QPS` at `rk=0`; `1,644 QPS` cold at `R@10=0.9885`).
- **`yahoo-minilm-384-normalized` (677K × 384D, 992 MiB raw):** `Graph-RaBitQ4` uses **`219.7 MiB`** RAM (`5.3x` less than HNSW), builds in **`26.6 s`**, and achieves **`103,563 QPS` (`R@10=0.9434`)**, **`44,900 QPS` (`R@10=0.9872`)**, and **`19,867 QPS` (`R@10=0.9942`)** (`2.0x–3.8x` faster than in-RAM FP32 HNSW).
