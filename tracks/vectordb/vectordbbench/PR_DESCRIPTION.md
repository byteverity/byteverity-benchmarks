# Add ByteVerity VectorDB v0.3 Client (`Graph-RaBitQ4` + Exact exact-bound Rerank Pruning + Certified Filtered Search)

> **Draft Status (`SUBMITTED = 0`):** This PR package is staged locally for independent technical verification and review only. It has **NOT** been submitted to upstream `zilliztech/VectorDBBench` (`SUBMITTED = 0`).

## Summary
This PR adds MIT-licensed `VectorDBBench` support for **ByteVerity VectorDB v0.3** (`byteverity_fastpass_client.py`), communicating over a lightweight length-prefixed JSON+binary Unix-socket/TCP protocol with `bv-vectordb-server` (`x86-64-v3`, `ZMM=0`, `EVEX=0`, zero `libgomp.so.1`, `max_glibc = GLIBC_2.38`, bare `ubuntu:24.04` verified, Ed25519-signed evaluation binary).

### What's New in v0.3 (`Graph-RaBitQ4` + Exact CS Pruning)
- **Navigable `Graph-RaBitQ4` (`IndexType.HNSW`):** Single-layer navigable graph graph directly in global 128 RaBitQ-4bit space (`8x` smaller vector payloads than FP32 HNSW) with `2x`-unrolled dual-vector AVX2 `dot_u4_i8` kernels, L1/L2-cache-resident open-addressed visited hash sets, self-contained C++20 `std::thread` persistent worker pool (zero `libgomp` dependency), and zero per-query heap allocations.
- **Exact-Bound Rerank Pruning:** Stores exact quantization residual norm `err4` per vector and certifies upper bounds during Tier-2 FP32 reranking with **`0` false prunes** across all 4,000 full-dataset audit queries.
- **Selectivity-Aware Filtered Search (`FilterOp.NumGE`, `FilterOp.StrEqual`):** Automatically routes low-selectivity (`<= 15%`) filters to a single-quantization exact-certified pre-filter (`R@10 = 1.0000`, `min = 1.0000`) and high-selectivity filters to predicate-aware graph/IVF traversal.

## Reproducible Head-to-Head Qualification (16 Threads, Same Host)
| Dataset | Engine / Mode | Build (s) | Resident RAM (MiB) | Recall@10 | Batch16 QPS | 1% Filtered R@10 & QPS |
|---|---|---:|---:|---:|---:|---|
| AGNews-1024 (`769K × 1024D`, L2) | **bv-v0.3 Graph-RaBitQ4 (`ef=128, rk=128`)** | **45.3** (`32.5` std::thread) | **460.9** (`7.0x` less) | **0.9771** | **32,412** (`42,817` std::thread) | **`1.0000` (`12,268 QPS`)** |
| AGNews-1024 | **bv-v0.3 Graph-RaBitQ4 (`ef=512, rk=128`)** | **45.3** (`32.5` std::thread) | **460.9** | **0.9935** | **12,103** (`16,585` std::thread) | **`1.0000` (`12,268 QPS`)** |
| AGNews-1024 | FAISS IndexHNSWFlat (`M=32, ef=32/128`) | 166.6 | 3,205.1 | 0.9754 / 0.9961 | 10,751 / 3,704 | `0.497–0.680` (`3.6K–5.3K QPS`) |
| Yahoo-384 (`677K × 384D`, COSINE) | **bv-v0.3 Graph-RaBitQ4 (`ef=64/256/512`)** | **26.6** | **219.7** (`5.3x` less) | **0.9434 / 0.9872 / 0.9942** | **103,563 / 44,900 / 19,867** | **`1.0000` (`42,823 QPS`)** |
| Yahoo-384 | FAISS IndexHNSWFlat (`M=32, ef=32/64/128`) | 51.4 | 1,167.9 | 0.9466 / 0.9783 / 0.9910 | 34,277 / 16,884 / 9,969 | `0.541–0.707` (`8.8K–16.8K QPS`) |
| SIFT-128 (`1M × 128D`, L2) | **bv-v0.3 Graph-RaBitQ4 (`ef=64/128/512`)** | **29.2** (`19.7` std::thread) | **202.0** (`3.7x` less) | **0.9252 / 0.9677 / 0.9923** | **116,051 / 61,729 / 25,455** (`255,754 / 127,582 / 40,185` std::thread) | — |
| SIFT-128 | FAISS IndexHNSWFlat (`M=32, ef=32/64/128`) | 36.6 | 747.8 | 0.9186 / 0.9703 / 0.9919 | 60,821 / 38,485 / 20,203 | — |
| GloVe-100 (`1.18M × 100D`, COSINE) | **bv-v0.3 IVF-RaBitQ4 (`np=64/128`)** | 44.4 (all) | **96.1** (`7.9x` less) | **0.9283 / 0.9656** | **33,470 / 18,149** | — |
| GloVe-100 | FAISS IndexHNSWFlat (`M=32, ef=256`) | 38.6 | 758.7 | 0.9214 | 17,374 | — |

### Hard Zero-Swap Linux Cgroup v2 OOC Survival (`MemorySwapMax=0`)
- **`AGNews-1024` (`3.01 GiB` raw) @ `512 MiB` zero-swap:** All in-RAM FP32/I8 HNSW & Flat engines OOM-kill (`RC=137`). `bv-v0.3 Graph-RaBitQ4` survives (`oom_kill=0`) at **`32,723` cold / `50,853` warm QPS** (`R@10=0.9485`, `rk=0`) and **`1,644.2` cold QPS** (`R@10=0.9885`, CS-pruned `rk=128`, **`97x`** faster cold than `USearch-F32 mmap`'s `16.9 QPS`), plus `1%` filtered `R@10 = 1.0000`.
- **`SIFT-128` (`488 MiB` raw) @ `256 MiB` zero-swap:** `bv-v0.3 Graph-RaBitQ4` (`9,565/23,611 QPS` at `rk=0`, `918/1,024 QPS` at `R@10=0.9875`) and `IVF-RaBitQ4` (`1,145` cold / `10,494` warm QPS at `R@10=0.9970`) survive (`oom_kill=0`) while all in-RAM HNSW/Flat engines OOM-kill.

### Live Upstream Interface Verification (`zilliztech/VectorDBBench` commit `fc016777`) & Bare `ubuntu:24.04` Portability
- `ConcurrentInsertRunner`, `SerialSearchRunner`, `MultiProcessingSearchRunner` (**`96,906 QPS`** at `nq=1`, **`137,862 QPS`** at `nq=16` on SIFT-25K), `FilterOp.NumGE` (`R@10=1.0000`), `FilterOp.StrEqual` (`R@10=1.0000`), and TCP smoke test all **PASS**.
- **Bare `ubuntu:24.04` LTS Docker (`--network=none`, `0` `apt-get` installs, GLIBC 2.39):** `sha256sum -c SHA256SUMS.txt` PASS, `ldd` `0` missing libraries, live `build` + `graph_rabitq4` (`0` CS false prunes) + `exact` (`1.0000`) + `1% filtered` (`1.0000`) + clean shutdown (`rc=0`) **PASS**.

## Honest Caveats & Licensing
- **Isotropic Uniform Random $\mathbb{S}^{383}$ Negative Control:** Approximate search modes (`Graph-RaBitQ4`, `IVF-RaBitQ4`) degrade honestly (`R@10 = 0.109–0.312`); `Exact-SQ8` preserves `min R@10 = 1.0000`.
- **Licensing:** Adapter code and C99 header are **MIT licensed**. The evaluation binary (`bv-vectordb-server` / `libbv_vectordb.so`) is distributed under `EVALUATION_LICENSE.txt`, verified via SHA-256 and Ed25519 signature (`BYTEVERITY_RELEASE_PUBKEY.pem`), and communicates strictly over OS process / socket IPC.
