# Self-Hosted VIBE Benchmark Kit for ByteVerity VectorDB v0.3

> **Policy Honesty Notice:** Upstream `vector-index-bench/vibe` expects open-source build transparency. This draft kit is maintained for transparent self-hosted reproducible evaluation on VIBE datasets (`agnews-mxbai-1024-euclidean`, `yahoo-minilm-384-normalized`) and is explicitly held as `SUBMITTED = 0`.

## Summary of Measured VIBE Results (16 Threads, Same Host)
- **`agnews-mxbai-1024-euclidean` (769K × 1024D, L2):**
  - `bv-v0.3 Graph-RaBitQ4` (`460.9 MiB` RAM, `45.3 s` build): `R@10 = 0.9771` @ `32,412 QPS`, `R@10 = 0.9879` @ `17,266 QPS`, `R@10 = 0.9935` @ `12,103 QPS` — **`2.4x–3.9x` faster than `FAISS HNSW` / `hnswlib` / `USearch-F32` at `7.0x–9.4x` less RAM**.
  - `bv-v0.3 IVF-RaBitQ1` (`117.7 MiB` RAM): `R@10 = 0.9956` (`R@100 = 0.9890`) @ `3,447 QPS` (`27.2x` less RAM than HNSW).
  - Exact CS rerank pruning verified on 1,000 queries: **`0` false prunes**, `1.58x–3.00x` fewer Tier-2 FP32 disk reads.
  - `512 MiB` hard zero-swap cgroup v2: survives (`oom_kill = 0`) at `32,723–50,853 QPS` (`rk=0`, `R@10=0.9485`) and `1,644 QPS` cold (`R@10=0.9885`), while all in-RAM FP32/I8 HNSW & Flat engines OOM-kill (`RC=137`).
- **`yahoo-minilm-384-normalized` (677K × 384D, COSINE):**
  - `bv-v0.3 Graph-RaBitQ4` (`219.7 MiB` RAM, `26.6 s` build): `R@10 = 0.9434` @ `103,563 QPS`, `R@10 = 0.9872` @ `44,900 QPS`, `R@10 = 0.9942` @ `19,867 QPS` — **`1.9x–6.1x` faster than in-RAM FP32 HNSW at `5.3x–5.8x` less RAM**.
- **Negative Control ($\mathbb{S}^{383}$):** Approximate modes degrade honestly (`R@10 = 0.109–0.312`); `Exact-SQ8` maintains `R@10 = 1.0000`.
