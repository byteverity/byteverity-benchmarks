# [DRAFT ONLY — SUBMITTED = 0] Standalone MIT Silesia / `lzbench`-Methodology Compression Package for ByteVerity `fpzstd 2.0.0` (Clean Repack, `0` Leaks)

> **Custody Guardrail:** `SUBMITTED = 0` / `PUBLISHED = 0` / `$0.00` new cloud spend. Do NOT push or submit externally without explicit Founder sign-off.

## Summary & Clean Repack Status

This package provides a standalone, MIT-licensed reproducible benchmark harness (`reproduce_silesia_benchmark.py`), `ubuntu:24.04` `Dockerfile`, and verified Silesia qualification scorecard for ByteVerity's frozen, Ed25519-signed **`fpzstd 2.0.0`** clean public release (`byteverity-fpzstd-2.0.0-linux-x86_64.tar.gz`, `sha256 = f547f880bcfedaed4a83c4b5cc7b6ad37e0f006f2352aa5150b1a0d9d60754cb`).

- **Exact Untouched Frozen Binaries Preserved:**
  - `bin/fpzstd_avx2`: `sha256 = db622f1e587c94b1d1b2cfbd8c2ccba4e284b391461d786f94e4176700e78042` (`1,321,768 B`, `ZMM=0`, `EVEX/k-reg=0`, stripped)
  - `bin/fpzstd_baseline`: `sha256 = ca8a38bb6332ca84fb6da288f5553ba425a00a0a28454e88245991abe6ca6216` (`1,022,760 B`, `YMM=0`, `ZMM=0`, `EVEX/k-reg=0`, stripped)
- **Prior Markdown Doc Blocker Resolved (`0` IP Leaks):** All legacy internal markdown files were excluded from the clean public repack; the new signed tarball passes automated IP/ELF hygiene auditing with **`0` leaks** across every file and binary, and passes live bidirectional RFC 8878 interop (`fpzstd_avx2` <-> stock `zstd -d`) and hostile corruption fail-closed (`rc = 2`).

## Headline Official Silesia (`silesia.tar`, `211.96 MB`, `T12`) Results vs Version-Matched `zstd 1.6.0` & `pzstd 1.6.0`

- **Multi-Threaded (`T12`) Speed at Half the RAM:** Across levels `L1`, `L3`, `L6`, and `L9`, `fpzstd_avx2` delivers **`1.22×–1.52×` faster compression** than version-matched `zstd 1.6.0` at **`41%–46%` lower compression Peak RSS** (`L3/L6/L9`), **`3.22×–3.60×` faster decompression** than `zstd 1.6.0`, and **`1.46×–1.81×` faster decompression** than `pzstd 1.6.0` at **`49%–74%` lower decompression Peak RSS** (`61.4` vs `178.6 MiB` at L3; `62.2` vs `242.7 MiB` at L9).
- **Mixed Engineering / NDJSON / Log Corpus (`160 MiB`, L3 T12):** `7,849.4 MB/s` compress (`2.16×` vs `zstd 1.6.0`, `56.8%` less RAM) and `7,386.3 MB/s` decompress (`2.27×` vs `zstd 1.6.0`; `1.91×` vs `pzstd 1.6.0` at `74.6%` less RAM).
- **FastCDC `--prev` Incremental Delta Recompression (`100 MiB`, L3):** Cuts CPU core-seconds by **`2.6×–5.5×` (`T12`) / `3.2×–6.5×` (`T1`)** on `1%–5%` localized contiguous edits (including byte-shifting mid-file insertions), producing standard RFC 8878 `.zst` files decoded bit-for-bit identically by stock `zstd -d`.

## Honest Upstream Policy, Negative Results & Tradeoff Disclosures

1. **Upstream `inikep/lzbench` OSS-Vendoring Policy:** `inikep/lzbench` (`README.md` & `CONTRIBUTING.md §5`) strictly requires vendored open-source C/C++ codec source code built across ~30 CI platforms (`Slug` and `lzturbo` are excluded because closed-source). Accordingly, **`fpzstd 2.0.0` is NOT proposed as an unsolicited upstream `lzbench` codec PR**; instead, this standalone MIT harness reproduces `lzbench`'s exact Silesia corpus and decimal `MB/s` / ratio methodology transparently.
2. **Single-Thread (`T1`) Version-Matched `zstd 1.6.0` Lead:** Controlling for `libzstd 1.6.0` parity proves `zstd 1.6.0` beats `fpzstd_avx2` by **`+1.9%–4.4%`** on `T1` compression (`L1/L3/L6`) and **`+14%–18%`** on `T1` decompression on `silesia.tar` (`+34.7%` on `mixed_160m`). `fpzstd`'s advantage is multi-threaded compression/decompression, lower parallel RSS, and FastCDC incremental delta recompression.
3. **Small-File `T12` Auto-Split Ratio Delta:** On `1–21 MB` repetitive individual files at `T12`, automatic parallel chunking adds **`+6.1%–15.2%` compressed size** (`xml`: `7.293x` vs `8.404x`, `dickens`: `+10.4%`, `samba`: `+7.6%`, `osdb`: `+6.1%`) in exchange for `3.9×–6.8×` faster multi-core compression. At `T1`, this penalty disappears (`<= 0.5%` across all 12 Silesia files). On `212 MB` `silesia.tar`, size delta vs single-frame `zstd 1.6.0` is `+0.16%` (L1), `+0.42%` (L3), `+0.70%` (L6), `+1.58%` (L9). Tiny files (`64–256 KiB`) incur a fixed `+117-byte` RFC 8878 seekable footer.
4. **FastCDC Scattered-Edit Limit:** Uniformly scattered edits (`200 × 5 KiB` across `100 MiB`, `1%` total bytes changed) invalidate nearly every FastCDC chunk (`~0%` delta reuse; `0.150 s` CPU vs `0.120 s` fresh `zstd 1.6.0`). On ultra-compressible JSON at L3 T12, sequential Gear-hash scanning caps `--prev` wall-clock below fresh non-CDC `fpzstd` even though `--prev` uses `2.2×–3.0×` less total CPU.

## Files Included
- `reproduce_silesia_benchmark.py` (MIT standalone benchmark harness)
- `Dockerfile` (clean-room `ubuntu:24.04` reproduction container)
- `BENCHMARK_SCORECARD.md` (full verified Silesia, mixed corpus, and FastCDC tables)
- `qualification_receipt.json` (verified Silesia + live repack RFC 8878 interop & corruption receipt)
- `BYTEVERITY_RELEASE_PUBKEY.pem` & `LICENSE` (MIT)
