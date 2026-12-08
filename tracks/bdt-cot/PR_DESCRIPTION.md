# [Benchmark Submission] Add BDT-COT v5.0.1 Certified Exact & Unbalanced (`UOT_TV`) Optimal Transport (`x86-64-v3`, `ZMM=0`, `GLIBC <= 2.38`, Zero-`libgomp`, MIT Zero-Trust Verifier)

> **Draft Status (`SUBMITTED = 0`):** Prepared local clean-room draft (`SUBMITTED = 0`, `PUBLISHED = 0`, `EXTERNAL_PUSHES = 0`). Ready for upstream `OT-Bench` / `DOTmark` / `POT` benchmark integration upon release hosting URL publication.

## Summary

This PR adds a clean-room, MIT-licensed benchmark adapter (`reproduce_ot_bench_v5.py`, `Dockerfile`), pinned Ed25519 release public key (`BYTEVERITY_RELEASE_PUBKEY.pem`, `113 B`), and reproducible qualification ledger (`qualification_receipt.json`) for **ByteVerity BDT-COT v5.0.1** (`byteverity-bdt-cot-v5.0.1-linux-x86_64.tar.gz`, `670,383 B`, SHA-256 `198e32bd467ca16f6b8c010b5527f2ce9e08cfa8ea9bf119a1422058b8f59065`) — a sparse dual-tree exact optimal transport solver for both balanced OT ($W_2^2$, $W_1$) and exact $L_1$-TV Unbalanced OT (`UOT_TV`) that avoids materializing the $O(N^2)$ cost matrix and emits independently verifiable Kantorovich optimality certificates (`.bdtcert` `BDTC0001` / `BDTC0002`).

### Key Differentiators in `v5.0.1`
1. **Universal Bare-Ubuntu Portability (`x86-64-v3`, `ZMM=0`, `GLIBC <= 2.38`, Zero-`libgomp.so.1`):** All three stripped binaries (`bdt_solve`, `bdt_certify_ext`, `bdt_verify`) report `ZMM = 0`, `EVEX/k-reg = 0`, `xmm16-31/ymm16-31 = 0`, `VNNI = 0`, `max_glibc = GLIBC_2.38`, `max_glibcxx = GLIBCXX_3.4.32`, and zero dynamic `libgomp.so.1` dependency (OpenMP statically linked via `libgomp.a`), running out-of-the-box on bare `ubuntu:24.04` (`--network=none`, `0` `apt-get` installs, `ldd` `0` missing libraries).
2. **MIT Zero-Trust Open-Source Verifier (`0` Local Includes, Hardened `v5.0.1`):** `verifier/bdt_verify_cli.cpp` compiles with `-Wall -Wextra -Werror` and strict IEEE-754 outward rounding (`-ffp-contract=off -fno-fast-math -fno-associative-math -frounding-math`), passes **`47/47` adversarial torture tests (`0` false accepts)** including `M1`/`M2`/`H1`/`H2` hardened checks, `OP_PRUNE_CONVEX_SEP = 8`, `UOT_TV` `BDTC0002`, `V3_B01E`, and `1T == 8T` bit-exact parity, and maps 1-to-1 to **`21/21` Lean 4.29.1 kernel-checked theorems** (`0 sorry`, `leanchecker -v PASS`, standard axioms only).
3. **Trillion-Pair Scale Architecture:** Portable `v5.0.1` solves 3D `Dragon 250K × 250K` (`62.5B` pairs, `gap == 0`) in **`56.28 s` (`1T`, `2.61×` faster than portable `v4.0` `146.87 s`) / `37.25 s` (`8T`)** using **`530.3 MB` RSS** (`308.6 ms` / `91.0 ms` verify, bit-identical `1T == 8T` `.bdtcert` SHA-256 `91b8dc56...`), scaling on the verified `v5.0.1` host scale receipt to **`Dragon 1,000,000 × 1,000,000` (`1 Trillion` pairs)** in `579.52 s` (`1T`) / `516.84 s` (`8T`), `2.36 / 2.74 GiB` RSS, `98.73 MB` cert (`~81,000×` smaller than `8 TB` dense FP64), verified in `1.183 s` / `402.4 ms`.
4. **Convexity-Decoupled Block Pruning (`OP_PRUNE_CONVEX_SEP = 8`):** Cuts verified leaf pairs up to **`6.07×`** and speeds standalone verification up to **`4.22×`** on real 3D `W1_L2` (`Armadillo↔Dragon 16K`: `1.271 s` = `8.69×` faster than `deblais 1.2.1`, verify `1,033.9 -> 244.8 ms`, `gap = 3.40e-14`), and speeds verification `1.51×–2.08×` on `Digits PCA d=8, 16, 32`.
5. **Certified Exact Unbalanced / Partial OT (`UOT_TV`):** Matches non-circular SciPy `HiGHS` LP with **`0` exact integer error (`56.6×–62.5×` faster)** and **`<= 1.33e-15` FP64 error** across `W2_SQ`, `W1_L2`, `F=0`, and `λ=0`; solves `Dragon 100K × 90K` (`9.0B` pairs, `9,000` outliers) in **`5.97 s` (`1T`, `284.4 MB` RSS, `gap == 0`, `1T == 8T` SHA-256)** and unbalanced `DOTmark Microscopy 256` (`1.70B` pairs) in **`0.787 s` (`1T`)**.

---

## Controlled Portable `x86-64-v3` (`ZMM=0`) Benchmark Summary (`63/63` `bdt_verify` PASS, `0` Failures)

### 1. Frontier 1 — Balanced Scale Frontier (`1T` Primary, `EXACT_INT W2_SQ`, `gap == 0`)

| Workload | $N \times M$ (Pairs) | `BDT-COT v5.0.1` (`1T`, Cert.) | `bdt_verify` (`1T`) | Peak RSS | Sealed `v4.0` (`1T`) | `hybrid_bdt_ot` (`1T`, FP64) | `deblais 1.2.1` (`1T`, Uncert.) | `GridOT` (`1T`, Uncert.) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| DOTmark 128 Classic (dense) | `16K × 16K` (`268M`) | `0.541 s` | `10.0 ms` | `30.2 MB` | `0.578 s` (`1.07×`) | `0.602 s` (`1.87e-12`) | **`0.503 s`** | `0.753 s` |
| DOTmark 128 Microscopy (sparse) | `6.0K × 11.8K` (`70.8M`) | **`0.173 s`** | `4.9 ms` | `19.1 MB` | `0.164 s` (`0.95×`) | — | `0.258 s` | `10.386 s` (`2.82 GB`) |
| DOTmark 128 Shapes (sparse) | `16.4K × 6.4K` (`104.9M`) | **`0.144 s`** | `5.9 ms` | `25.9 MB` | `0.146 s` (`1.01×`) | — | `0.389 s` | `0.201 s` |
| DOTmark 256 Classic (dense) | `65.5K × 65.5K` (`4.29B`) | `5.435 s` | `39.8 ms` | `109.6 MB` | `5.119 s` (`0.94×`) | **`3.862 s`** (`2.23e-12`) | `3.000 s` | `12.668 s` |
| DOTmark 256 Microscopy (sparse) | `31.9K × 53.2K` (`1.70B`) | `2.282 s` | `23.7 ms` | `70.6 MB` | `2.264 s` (`0.99×`) | — | **`1.631 s`** | Slow sparse |
| 3D Dragon 32K | `32.8K × 32.8K` (`1.07B`) | **`2.015 s`** | `38.3 ms` | `70.4 MB` | `2.534 s` (`1.26×`) | — | `6.329 s` (`3.14×` slower) | N/A (3D) |
| 3D Dragon 100K | `100K × 100K` (`10.0B`) | **`11.227 s`** | `115.5 ms` | `221.0 MB` | `16.953 s` (`1.51×`) | — | `35.738 s` (`3.18×` slower) | N/A (3D) |
| 3D Dragon 250K | `250K × 250K` (`62.5B`) | **`56.279 s`** | `308.6 ms` | `530.3 MB` | `146.867 s` (**`2.61×`**) | — | — | N/A (3D) |
| *Host Scale Receipt: Dragon 1M*\* | *`1M × 1M` (`1.00T`)* | *`579.52 s`* | *`1,182.9 ms`* | *`2.36 GiB`* | — | — | — | *N/A (3D)* |

*\*Provenance tag `VERIFIED_V5_0_1_HOST_SCALE_RECEIPT` (`Dragon 1,000,000 × 1,000,000`, `1T == 8T` bit-identical `.bdtcert` SHA-256 `8cfa26ac...`). Exact integer bit-exactness between portable `ZMM=0` and host builds is independently verified (`4/4` bit-identical SHA-256 on `DM128`, `DM256`, `Dragon 32K`, `Dragon 100K`, plus `Dragon 250K` matching `91b8dc56...`).*

### 2. Dedicated Multi-Thread Parallel Scaling (`1T` vs `8T`, `100%` Bit-Identical `.bdtcert` SHA-256)

| Workload | `v5.0.1 1T` | `v5.0.1 8T` | `8T` Speedup | `bdt_verify 1T → 8T` | `deblais 8T` (Uncert.) | `hybrid 8T` (Cert.) | `1T == 8T` SHA-256 |
|---|---:|---:|---:|---:|---:|---:|:---:|
| DOTmark 128 Classic | `0.541 s` | `0.379 s` | `1.42×` | `10.0 → 3.4 ms` | `0.207 s` | — | **IDENTICAL** |
| DOTmark 128 Shapes | `0.144 s` | **`0.047 s`** | **`3.04×`** | `5.9 → 1.9 ms` | `0.138 s` | — | **IDENTICAL** |
| DOTmark 256 Classic | `5.435 s` | `3.741 s` | `1.45×` | `39.8 → 12.1 ms` | `0.879 s` | `1.454 s` | **IDENTICAL** |
| 3D Dragon 32K | `2.015 s` | **`1.224 s`** | `1.65×` | `38.3 → 15.1 ms` | `2.595 s` | — | **IDENTICAL** |
| 3D Dragon 100K (`10B`) | `11.227 s` | **`5.913 s`** | **`1.90×`** | `115.5 → 33.4 ms` | `22.847 s` | — | **IDENTICAL** |
| 3D Dragon 250K (`62.5B`) | `56.279 s` | **`37.250 s`** | `1.51×` | `308.6 → 91.0 ms` | — | — | **IDENTICAL** |

### 3. Frontier 2 — `OP_PRUNE_CONVEX_SEP = 8` (`3D W1_L2` & High-`d` Manifolds + Isotropic Negative Controls, `1T`)

| Workload (`kind`) | $N$, $d$ | `v4.0 1T` | **`v5.0.1 1T`** | Leaf-Pair Cut | Verify (`v4 → v5`) | `POT 1T` | `deblais 1T` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Bunny↔Arma W1_L2` (FP64) | 8K, 3 | `0.697 s` | **`0.633 s`** (`1.10×`) | **`2.02×`** | **`1.84×`** (`740.7 → 402.7 ms`) | `12.974 s` | `3.176 s` |
| `Arma↔Dragon W1_L2` (FP64) | 8K, 3 | `0.555 s` | **`0.431 s`** (`1.29×`) | **`5.00×`** | **`3.48×`** (`384.1 → 110.3 ms`) | `11.640 s` | `3.391 s` |
| `Arma↔Dragon W1_L2` (FP64) | 16K, 3 | `1.758 s` | **`1.271 s`** (`1.38×`) | **`6.07×`** | **`4.22×`** (`1,033.9 → 244.8 ms`) | — | `11.049 s` |
| `Digits PCA d=8` (manifold) | 4K, 8 | `0.536 s` | **`0.371 s`** (`1.44×`) | **`2.20×`** | **`1.51×`** (`46.4 → 30.8 ms`) | `1.007 s` | `0.720 s` |
| `Digits PCA d=16` (manifold) | 4K, 16 | `1.610 s` | **`0.992 s`** (`1.62×`) | **`2.40×`** | **`2.08×`** (`190.1 → 91.3 ms`) | `1.871 s` | Unsupported (`d>8`) |
| `Digits PCA d=32` (manifold) | 4K, 32 | `2.371 s` | `2.338 s` (`1.01×`) | **`1.61×`** | **`1.52×`** (`407.4 → 267.9 ms`) | **`1.276 s`** | Unsupported (`d>8`) |
| `Isotropic Uniform d=8` *(neg ctrl)* | 2K, 8 | `0.213 s` | `0.211 s` (`1.01×`) | `1.60×` | `1.51×` (`30.3 → 20.0 ms`) | `0.298 s` | **`0.089 s`** |
| `Isotropic Uniform d=16` *(neg ctrl)* | 2K, 16 | `0.412 s` | `0.456 s` (`0.90×`) | `1.01×` | `1.14×` (`57.3 → 50.1 ms`) | **`0.383 s`** | Unsupported (`d>8`) |
| `Isotropic Uniform d=32` *(neg ctrl)* | 2K, 32 | `0.789 s` | `0.866 s` (`0.91×`) | `1.00×` | `1.11×` (`105.6 → 95.0 ms`) | **`0.416 s`** | Unsupported (`d>8`) |

### 4. Frontier 3 — Certified Exact Unbalanced OT (`UOT_TV`, `BDOT0002` / `BDTC0002`)

- **Non-Circular `HiGHS` LP Oracle (`128×96`, `256×224`, `F=0`, `λ=0`):** Exact **`0` integer error** (`56.6×–62.5×` faster than `HiGHS`) and **`2.33e-16`–`1.33e-15` FP64 relative error** (`<= 2.3e-15`), `100%` `--exhaustive` verified.
- **Large-Scale `UOT_TV` (`EXACT_INT W2_SQ`, `gap == 0`, `1T == 8T` Bit-Identical `.bdtcert` SHA-256):**
  - `DOTmark Microscopy 256` (`+15%` intensity, `31.9K × 53.2K`, `1.70B` pairs): **`0.787 s` (`1T`) / `0.713 s` (`8T`)**, verify `14.3 / 6.1 ms`, `65.1 MB` RSS.
  - `DOTmark Shapes 128` (genuine zero-rescaling spatial ROI crop, `16.4K × 5.2K`): **`0.115 s` (`1T`) / `0.096 s` (`8T`)**, verify `4.1 / 1.6 ms`, `19.5 MB` RSS.
  - `Dragon 100K × 90K` (`9.0B` pairs, `9,000` outliers): **`5.968 s` (`1T`) / `7.688 s` (`8T`)**, verify `98.9 / 39.4 ms`, `284.4 MB` RSS (`1T`).

---

## Honest Disclosures & Limitations

1. **Dense 2D $W_2^2$ Grids:** Uncertified `deblais 1.2.1` leads pure `bdt_cot` on dense 2D $W_2^2$ grids (`3.000 s` vs `5.435 s` `1T` on DOTmark 256 Classic; `0.879 s` vs `3.741 s` `8T`). For certified FP64 dense 2D grids (`N >= 2048`), `hybrid_bdt_ot` (`--engine auto`) wraps `deblais` via `bdt_certify_ext` + standalone `bdt_verify` (`3.862 s` `1T` / `1.454 s` `8T`, `rel_gap = 2.23e-12`) and fails closed back to native `bdt_cot` if `deblais` is absent or verification fails.
2. **High-Dimensional Degradation ($d \ge 16$ Isotropic & $d = 32$):** While `OP_PRUNE_CONVEX_SEP` accelerates verification `1.51×–2.08×` on `Digits PCA`, dense `POT` leads solve time at `d = 32` (`1.276 s` vs `2.338 s`) and on isotropic uniform negative controls for `d >= 16` (`0.383 s` vs `0.456 s` at `d=16`; `0.416 s` vs `0.866 s` at `d=32`), where no low-dimensional manifold geometry exists.
3. **Multi-Thread `UOT_TV` Scaling:** On `Dragon 100K × 90K` `UOT_TV`, `8T` speeds verification `2.51×` (`98.9 → 39.4 ms`) with bit-identical `.bdtcert` SHA-256, whereas `1T` solve (`5.97 s`) is faster than `8T` (`7.69 s`) because single-threaded simplex pivots dominate after `$2\lambda$` block retirement.
4. **Evaluation Binary Licensing:** `bdt_solve` and `bdt_certify_ext` are closed-source evaluation binaries (`EVALUATION_LICENSE.txt`); the entire zero-trust verifier (`verifier/bdt_verify_cli.cpp`), build script, Python wrapper, Dockerfile, and benchmark harness are **MIT-licensed**.

## Checklist
- [x] Portable `x86-64-v3` binaries verified `ZMM = 0`, `EVEX/k-reg = 0`, `xmm/ymm16-31 = 0`, `VNNI = 0`, `GLIBC <= 2.38`, `GLIBCXX <= 3.4.32`, zero dynamic `libgomp.so.1`, stripped, Ed25519-signed
- [x] `BYTEVERITY_RELEASE_PUBKEY.pem` (`113 B`) pinned in PR tree and included in internal `SHA256SUMS.txt` (+ `.sig`)
- [x] `24/24` Network Simplex unit tests, `47/47` adversarial verifier torture tests (`0` false accepts), `21/21` Lean 4.29.1 theorems + `leanchecker -v PASS`
- [x] `63/63` portable qualification benchmark outputs pass standalone zero-trust `bdt_verify` (`0` failures) with `1T == 8T` bit-identical `.bdtcert` SHA-256
- [x] Clean-room bare `ubuntu:24.04` Docker (`--network=none`, `0` `apt-get` installs) replay verified for both balanced OT and `UOT_TV` + live `+1` dual forgery rejected fail-closed
- [x] Zero proprietary source leaks, zero internal host paths, zero `__pycache__`/`.pyc`
