# [DRAFT ONLY — SUBMITTED = 0] ByteVerity Portable `x86-64-v3` (`ZMM=0`) Runners (`FP-StreamMatch v2`, `FastRG 3.0.1`, `fptgrep 2.0.1`) for `BurntSushi/rebar` & Dynamic Streaming

> **Custody Guardrail:** `SUBMITTED = 0` / `PUBLISHED = 0`. Do NOT push or submit externally without explicit Founder approval.

## 1. Unified Portable Release (`ZMM_COUNT = 0`, `EVEX/k-reg = 0`, Ed25519-Signed)

All binaries in `byteverity-stream-search-v2.0-linux-x86_64.tar.gz` (`956,462 B`, `sha256 = 0a124c52194151af2a8a8b74a9dac2c8724eaab5b1fcdec4d1d4532080381abe`) are stripped, portable **`x86-64-v3` (`ZMM_COUNT = 0`, `EVEX/k-reg = 0`)**, Ed25519-signed against `BYTEVERITY_RELEASE_PUBKEY.pem` (`c274ef1051cdc5d064141672b4ef4426682c85453bf68e7ee55aa07c210237a5`), and verified with `0` IP leaks:

| Artifact | Size (B) | ISA (`ZMM` / `EVEX`) | SHA-256 |
|---|---:|---|---|
| `lib/libfp_stream_v3.so` | `207,280` | `x86-64-v3` (`0` / `0`, `1,530` YMM) | `357b232488a51a5df758ee1380f8c90d6e605c2b9c47ad9d3883acb3046a067f` |
| `bin/rebar-fpstream` *(MIT C99 KLV, `$ORIGIN/../lib`)* | `22,656` | `x86-64-v3` (`0` / `0`, `36` YMM) | `aa04a104234d8464b69cd4fe45ac0ecc21f18c08e62471086b13b9d43b0e4e21` |
| `bin/fastrg_avx2` | `604,968` | `x86-64-v3` (`0` / `0`, `1,111` YMM) | `430511ab2d568a04d1e82f36d4aac635d6eac4ab00fc1aad214459f73deeaeab` |
| `bin/fastrg_baseline` | `584,488` | `x86-64` SSE2 (`0` / `0`, `0` YMM) | `681c37065729c2469d18460080820426f0c91c429e182223c7a1d910f6557680` |
| `bin/fptgrep_avx2` | `604,968` | `x86-64-v3` (`0` / `0`, `1,111` YMM) | `99ee30b40cd53f6fe1c30bd37b5b884f9864f46e062d48902f9238527d86a53f` |
| `include/fp_stream_sdk.h` *(MIT C99 ABI)* | `2,427` | C99 header (`9` public symbols) | `b256999f0a4fa1630d5d203f542eced206d476847145191a818c61835fe837c7` |

## 2. Where ByteVerity Wins Decisively (Verified Portable `x86-64-v3` Receipts)

- **Dynamic Live Rule Updates (`W1`, `1,000`–`10,000` rules + `50` live add/remove mutations):**
  - `FP-StreamMatch v2 (libfp_stream_v3.so)` delivers **`43.5×` (`1K` rules, `6.32 ms` vs `275.15 ms`) to `233.1×` (`10K` rules, `12.13 ms` vs `2,826.82 ms`)** faster dynamic lifecycle on `16 MiB` and **`11.7×–75.2×`** faster on `64 MiB` vs `Vectorscan 5.4.11 (AVX2)` (`67×–84×` faster cold compile; `0.30 µs` live update pause vs `62.03 ms` full database recompile), with `100%` exact match-count parity and zero stream teardown.
- **Heterogeneous Multi-Literal Streaming (`W2B`, `1,000` rules, `1T` & `4T`):**
  - **`4.89–4.98 GB/s` (`1T`)** and **`19.36–19.38 GB/s` (`4T`, `3.89×–3.97×` scaling)** — **`6.0×–7.3×` (`1T`) / `23.8×–28.5×` (`4T`)** faster than `rg -F -f` (`0.68–0.81 GB/s`), and `61%–70%` of static `Vectorscan AVX2` (`94.6%` of Vectorscan AVX2 on `400 MB` `10K`-rule `enwik8` at `4T`: `15.04` vs `15.90 GB/s`).
- **Indexed Multi-File Repository Search (`W5`, `4,000` files / `78.95 MiB`, `8T`, `10/10` exact SHA-256 parity):**
  - `fptgrep 2.0.1 --require-serve`: **`9.64×` vs `ripgrep 15.1.0`**, **`4.04×` vs `tgrep 1.2.9`**, `2.57 MiB` peak `RssAnon` vs `tgrep`'s `24.78 MiB`.
  - `FastRG 3.0.1 --fresh`: **`5.80×` vs `ripgrep 15.1.0`**, **`2.43×` vs `tgrep 1.2.9`**, `0.00 MiB` resident daemon, `5.63×` smaller index (`4.74 MiB` vs `26.70 MiB`), beating `rg` even setup-inclusive across just 10 queries (`24.2–35.2 ms` vs `69.2 ms`).
- **Fail-Closed Unsupported Regex Constructs (`W6`, `5/5 PASS`):**
  - Backreferences `(abc)\1`, lookaheads `foo(?=bar)` / `foo(?!bar)`, word boundaries `\bsecret\b`, and empty-match quantifiers `a*` cleanly return `FP_ERR_UNSUPPORTED` (`rc = -2`).

## 3. Honest Negative Controls & Upstream Policy Disclosures

1. **Static Unanchored & Purely Triggerless Regexes (`W4`):** `Vectorscan 5.4.11` (`12.44×–18.55×` faster on `[0-9a-f]{16,32}`, `1.49×–1.62×` faster on 4-rule triggerless, `1.07×–1.46×` faster on 4-rule char-class) and `ripgrep 15.1.0` (`1.08×–4.96×` faster) decisively beat `FP-StreamMatch v2`.
2. **Shared-Prefix Static `1,000` Literals (`W2A`):** When all 1,000 rules share `RULE_LIT_`, `Vectorscan` and `GNU grep` collapse to a single-prefix scan and lead steady-state static scan (~`2×`).
3. **Unindexed Single-File Static Email Regex (`W3B`):** `FastRG --no-index` (`10.10–37.31 ms`) and `fptgrep --no-index` (`9.96–37.21 ms`) trail `ripgrep` (`1.47–2.56 ms`) by **`6.8×–14.6×`**. Position `FastRG`/`fptgrep` strictly for indexed repeated repository search.
4. **Upstream `BurntSushi/rebar` Source-Build Policy:** Upstream `rebar` CI builds engines from source via `rebar build`. Prebuilt signed evaluation binaries require either an explicit maintainer policy exception or distribution as a standalone self-hosted `rebar` extension suite.

## 4. Files Included
- `engines/byteverity-fpstream/{main.c,fp_stream_sdk.h,README.md}` — MIT C99 `rebar` KLV runner linking public `fp_stream_sdk.h` + portable `libfp_stream_v3.so`.
- `engines/byteverity-fastrg/{runner.py,README.md}` — MIT Python `rebar` KLV runner for `fastrg_avx2`.
- `engines/byteverity-fptgrep/{runner.py,README.md}` — MIT Python `rebar` KLV runner for `fptgrep_avx2`.
- `qualify_rebar.py` — Standalone MIT KLV wire-format qualification script.
- `Dockerfile` — Clean-room `ubuntu:24.04` reproduction container.
- `qualification_receipt_live.json` — Live verified smoke & KLV parity receipt on the packaged portable release.
