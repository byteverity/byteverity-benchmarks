# ByteVerity Public Benchmarks & Signed Evaluation Releases

**Live Benchmarks Portal:** [https://byteverity.github.io/byteverity-benchmarks/](https://byteverity.github.io/byteverity-benchmarks/)  
**ByteVerity MDM v6.0 SQL Portal & Releases:** [https://byteverity.github.io/byteverity-mdm/](https://byteverity.github.io/byteverity-mdm/) ([`byteverity/byteverity-mdm`](https://github.com/byteverity/byteverity-mdm))

This repository hosts open-source **MIT-licensed** benchmark harnesses, adapters, reproduction scripts, and verified benchmark receipts for ByteVerity's evaluation engines. Compiled black-box evaluation binaries are distributed via immutable **Ed25519-signed GitHub Releases** (`x86-64-v3`, `ZMM=0`, `GLIBC <= 2.38`, zero missing libraries on bare `ubuntu:24.04`).

## Tracks Hosted Here

| Track | Engine | Release Tag | Harness Directory |
|---|---|---|---|
| **Track 3** | ByteVerity VectorDB `v0.3` | [`vectordb-v0.3`](https://github.com/byteverity/byteverity-benchmarks/releases/tag/vectordb-v0.3) | `tracks/vectordb/` (`vectordbbench`, `ann_benchmarks`, `vibe`) |
| **Track 4** | ByteVerity BDT-COT `v5.0.1` | [`bdt-cot-v5.0.1`](https://github.com/byteverity/byteverity-benchmarks/releases/tag/bdt-cot-v5.0.1) | `tracks/bdt-cot/` (`DOTmark`, `POT`, `UOT_TV` vs `HiGHS`) |
| **Track 5** | ByteVerity Stream-Search `v2.0` | [`stream-search-v2.0`](https://github.com/byteverity/byteverity-benchmarks/releases/tag/stream-search-v2.0) | `tracks/stream-search/` (`rebar` KLV, dynamic streaming, indexed search) |
| **Track 6** | ByteVerity `fpzstd 2.0.0` | [`fpzstd-2.0.0`](https://github.com/byteverity/byteverity-benchmarks/releases/tag/fpzstd-2.0.0) | `tracks/fpzstd/` (`Silesia` / RFC 8878 `zstd` interop) |
| **Track 7** | ByteVerity `DF-SKM v8.1` | *Receipts-only (proprietary GPU kernels)* | `tracks/df-skm-receipts/` (physical `A100-80GB` `4 TB` & blind-audit receipts) |

For **Tracks 1 & 2 (`ByteVerity MDM v6.0` — ClickBench, TPC-H Derived `SF100`, SSB `13Q`, `db-benchmarks` IPC)**, see [`byteverity/byteverity-mdm`](https://github.com/byteverity/byteverity-mdm).

## Verification & Licensing

- Canonical Ed25519 public key: `BYTEVERITY_RELEASE_PUBKEY.pem` (`SHA-256: c274ef1051cdc5d064141672b4ef4426682c85453bf68e7ee55aa07c210237a5`).
- Benchmark harnesses and adapters in this repository are **MIT-licensed** (`LICENSE-MIT`).
- Compiled binaries on GitHub Releases are provided strictly as black-box stripped executables under the **Evaluation & Benchmark Binary License** (`EVALUATION_LICENSE.txt`).
