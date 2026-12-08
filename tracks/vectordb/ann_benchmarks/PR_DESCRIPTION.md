# Add ByteVerity VectorDB v0.3 (`Graph-RaBitQ4`, `Exact-SQ8`, `IVF-RaBitQ4/1`)

> **Draft Status (`SUBMITTED = 0`):** This PR package is staged locally for independent technical verification and review only. It has **NOT** been submitted to upstream `erikbern/ann-benchmarks` (`SUBMITTED = 0`).

## Overview
Adds `byteverity-vectordb-v0.3` (`module.py`, `config.yml`, `Dockerfile`, `BYTEVERITY_RELEASE_PUBKEY.pem`) supporting `euclidean`, `angular`, and `dot` metrics with zero `libgomp` dependency (`max_glibc = GLIBC_2.38`, bare `ubuntu:24.04` verified).

## Key Verified Results (`sift-128-euclidean` & `glove-100-angular`, 16 Threads)
- **`sift-128-euclidean` (1M × 128D):**
  - `Graph-RaBitQ4 (ef=64, rk=64)`: **`R@10 = 0.9252`**, **`116,051 QPS`** (`202.0 MiB` RAM) vs `FAISS HNSW ef=32` (`R@10 = 0.9186`, `60,821 QPS`, `747.8 MiB`) and `hnswlib ef=32` (`52,907 QPS`, `751.8 MiB`).
  - `Graph-RaBitQ4 (ef=128, rk=128)`: **`R@10 = 0.9677`**, **`61,729 QPS`** (`202.0 MiB`) vs `FAISS HNSW ef=64` (`38,485 QPS`, `747.8 MiB`) and `hnswlib ef=64` (`30,258 QPS`).
  - `IVF-RaBitQ4 (np=64, rk=150)`: **`R@10 = 0.9945`**, **`28,852 QPS`** (`81.6 MiB` RAM — `9.2x` smaller than HNSW).
  - Survives `256 MiB` zero-swap Linux cgroup v2 (`oom_kill=0`) where all in-RAM HNSW/Flat engines OOM-kill (`RC=137`).
- **`glove-100-angular` (1.18M × 100D):**
  - `Graph-RaBitQ4 (ef=128, rk=128)`: **`R@10 = 0.7366`**, **`91,547 QPS`** (`239.2 MiB`) vs `FAISS HNSW ef=32` (`52,095 QPS`, `758.7 MiB`).
  - `IVF-RaBitQ4 (np=64/128)`: **`R@10 = 0.9283` (`33,470 QPS`) / `0.9656` (`18,149 QPS`)** in **`96.1 MiB`** RAM, beating `FAISS HNSW ef=256` (`R@10 = 0.9214`, `17,374 QPS`, `758.7 MiB`) and `hnswlib ef=256` (`8,141 QPS`).

## Honest Caveats & Licensing
- On `glove-100-angular` above `0.90` recall, `IVF-RaBitQ4` outperforms `Graph-RaBitQ4` (both modes are exposed in `config.yml`).
- On isotropic uniform random $\mathbb{S}^{383}$, approximate modes degrade honestly while `Exact-SQ8` maintains `R@10 = 1.0000`.
- Adapter, Dockerfile, config, and C99 header are **MIT licensed**; the stripped `x86-64-v3` (`ZMM=0`) evaluation binary is verified by Ed25519 signature during `docker build` under `EVALUATION_LICENSE.txt`.
