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

- **Canonical Ed25519 Public Key:** `BYTEVERITY_RELEASE_PUBKEY.pem` (`SHA-256: c274ef1051cdc5d064141672b4ef4426682c85453bf68e7ee55aa07c210237a5`).
- **Proprietary Evaluation Binaries (`EVALUATION_LICENSE.txt`):** Governed by the **ByteVerity Software & Evaluation Licence v1.0** ([online](https://byteverity.github.io/byteverity-benchmarks/license.html)). Free self-service for **Personal Non-Commercial Use** (Schedule A, renewable 90-day periods) and **Public Benchmarking & Non-Production Evaluation** (Schedule C, up to 90 days; 100% local execution, zero telemetry, zero vendor training; Customer retains full ownership of data & Outputs).
- **Commercial, Enterprise, OEM / Hosted Service, Academic & DF-SKM NDA Access:** Requires a separate ByteVerity-approved signed Order or NDA — contact **`mohit@byteverity.com`**.
- **Open-Source Harnesses, Public C Headers & Read-Only Verifier (`LICENSE-MIT`):** Benchmark scripts, adapters, `bv_vectordb.h`, `fp_stream_sdk.h`, `engines/byteverity-fpstream/main.c`, `bdt_ot.py`, and `verifier/bdt_verify_cli.cpp` are separately **MIT-licensed** (does not extend to proprietary binaries).
- **Governing Law & Notices:** Laws of India (New Delhi B2B arbitration seat; mandatory consumer forums preserved); legal, licensing, security, and abuse contact: **`mohit@byteverity.com`**.
