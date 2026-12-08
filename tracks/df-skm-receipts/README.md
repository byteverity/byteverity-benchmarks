# ByteVerity DF-SKM v8.1 — Certified GPU Kernel Summation & Multiscale Sinkhorn (Verified Receipts)

> **Intellectual Property & Access Notice:** To protect proprietary kernel architecture and formal proof engineering, this public directory publishes **verified physical GPU benchmark receipts, blind-audit summaries, and formal-verification integrity hashes only**. Compiled/NDA GPU evaluation access is available on request via `mohit@byteverity.com`.

## Physical NVIDIA A100-SXM4-80GB / 40GB Verified Results

| Workload | Scale (`N`, `D`) | Materialized FP32 Size | Peak HBM | Verified Latency | Speedup vs Baselines | Strict Certificate Violations |
|---|---|---:|---:|---:|---|---:|
| **Certified Kernel Sum (RBF `L=2`)** | `1,048,576 × 128` (`1.1T` pairs) | `4,096 GB` (`4 TB`) | **`5.084 GB`** (`806×`) | **`67.49 ms` warm** / `805.97 ms` cold E2E | **`75.34×` warm** (`6.31×` cold) vs `FlashKernel TF32`; **`523.38×` warm** vs `FlashKernel IEEE`; `cuBLAS` OOM at `N >= 262,144` | **`0`** |
| **Certified Kernel Sum (Student-t)** | `1,048,576 × 128` (`1.1T` pairs) | `4,096 GB` (`4 TB`) | `5.084 GB` | **`67.56 ms` warm** | Beats `FlashKernel` by orders of magnitude (`cuBLAS` OOM) | **`0`** |
| **Certified Multiscale `L=2` Sinkhorn** | `1,048,576 × 128` (`ε=0.50`) | `4,096 GB` (`4 TB`) | **`8.692 GB`** | **`52.50 s` cold E2E** | **`6.08×`** vs 30-iter `FlashSinkhorn TF32`; **`~40.6×`** vs 200-iter converged `FlashSinkhorn TF32` | **`0`** |
| **Independent Blind Adversarial Audit** | `218` adversarial GPU cases (`A100-40GB`) | — | — | `16.40 ms` @ `262K` (`seed=42`, `-16.5%` faster than `v8`) | `218 / 218` PASS (`0` crashes, `0` non-finite, `0` strict `actual > cert` violations) | **`0`** |
| **Formal Verification (`Lean 4.29.1`)** | `86` unified declarations | — | — | `leanchecker --fresh RC=0` | `0 sorry`, standard axioms only (`LEAN4_VERIFICATION_RECEIPT.json`) | **`0`** |

## Honest Scope & Limitations (Preserved Verbatim)
1. **Hardware Scope:** Measured on physical `NVIDIA A100-SXM4-80GB` and `A100-SXM4-40GB` GPUs; `H100`/`Blackwell` were not benchmarked. The `1M` `80GB` sweep ran `v8`, and `v8.1` non-regression (`-16.5%` faster on `seed=42`, `-2.2%` on `seed=43`) was verified via controlled head-to-head A/B on the same physical `A100-40GB`.
2. **LLM Post-RoPE Attention Boundary:** On real `Qwen/Qwen2.5-1.5B` (`N = 32,768`), early low-frequency head `L00 H0` achieved `97.68%` far-field retirement with `0.00` needle error (though warm latency `237.25 ms` remains slower than fused BF16 FlashAttention-2 `2.50 ms`), while deep high-frequency layers `L07–L27` are honestly rejected by the admission gate to exact causal SDPA (`0` violations).
3. **Level-2 Spill Latency Cliff:** At `N = 262,144`, `0.042%` Level-1 spill (`seed=43`) causes a `2.7×` latency jump (`16.40 ms -> 44.24 ms`).
