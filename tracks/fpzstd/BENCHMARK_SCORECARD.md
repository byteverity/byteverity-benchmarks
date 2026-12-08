# ByteVerity `fpzstd 2.0.0` — Silesia & Multi-Corpus Compression Benchmark Scorecard

> **GOVERNANCE STATUS:** `INTERNAL_CONTROLLED` | `SUBMITTED = 0` | `EXTERNAL_COMMUNICATIONS = 0` | `AWS_SPEND = $0.00`  
> **Reproducible Harness:** [`reproduce_silesia_benchmark.py`](reproduce_silesia_benchmark.py) (MIT License)  
> **Machine-Readable Receipt:** [`qualification_receipt.json`](qualification_receipt.json)

---

## 1. Environment & Verification Summary

- **CPU:** `AMD Ryzen 9 9950X3D2 16-Core Processor` (`32` threads) | **Kernel:** Linux `7.0.0-44-generic`
- **Methodology:** Warm page cache with RAM-backed `tmpfs` scratch; `/usr/bin/time -v` Peak RSS (MiB) & CPU-s + `time.perf_counter()` wall clock; median of 3 measured runs after 1 warmup; exclusive CPU lock. Throughput in decimal `MB/s` (`10^6 B/s`); XXH64 frame checksums ON by default across `fpzstd`, `zstd`, and `pzstd`.
- **Frozen Binary Verification:**
  - `fpzstd_avx2` (`1,321,768` B, SHA-256 `db622f1e...0e78042`): stripped ELF, **`ZMM_COUNT = 0`**, `libm.so.6` + `libc.so.6` only, `0` IP leaks, Ed25519 verified (`13/13` files + OpenSSL fallback + 4 tamper gates).
  - `fpzstd_baseline` (`1,022,760` B, SHA-256 `ca8a38bb...6ca6216`): stripped ELF, **`ZMM_COUNT = 0`**, `YMM_COUNT = 0` (universal SSE2), `0` IP leaks, Ed25519 verified (`13/13` files + OpenSSL fallback + 4 tamper gates).
- **Correctness & Interop Gates:** **314 / 314** SHA-256 exact round-trips, **34 / 34** bidirectional RFC 8878 interop checks across L1/L3/L6/L9 (`fpzstd` <-> `zstd 1.5.7`, `zstd 1.6.0`, `pzstd 1.5.7`), **4 / 4** hostile fail-closed corruption checks (`rc = 2`).

---

## 2. Official Silesia Corpus (`silesia.tar`, `211.96 MB`) — Headline Comparison

| Level | Threads | `fpzstd_avx2` C / D (MB/s) | `zstd 1.6.0` C / D (MB/s) | `pzstd 1.6.0` C / D (MB/s) | `fpzstd` vs `zstd 1.6.0` (C / D) | `fpzstd` vs `pzstd 1.6.0` (C / D) | Comp RSS (`fp` / `z16` / `pz16` MiB) | Decomp RSS (`fp` / `z16` / `pz16` MiB) | Size Delta vs `z16` |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| L1 | T1 | **702.5** / **1674.8** | 733.4 / 1971.8 | 684.9 / 2035.3 | 0.96× / 0.85× | 1.03× / 0.82× | 7.0 / 13.8 / 14.2 | 6.3 / 5.3 / 11.9 | +0.16% |
| L1 | T12 | **5849.9** / **6862.1** | 4635.2 / 2032.9 | 4694.1 / 4704.8 | 1.26× / 3.38× | 1.25× / 1.46× | 53.6 / 52.3 / 67.1 | 34.6 / 4.8 / 67.4 | +0.16% |
| L3 | T1 | **437.2** / **1700.3** | 445.6 / 1953.7 | 412.8 / 1915.0 | 0.98× / 0.87× | 1.06× / 0.89× | 10.4 / 44.2 / 38.9 | 9.9 / 6.5 / 24.6 | +0.42% |
| L3 | T12 | **3475.7** / **6485.7** | 2384.3 / 1799.8 | 2351.1 / 3595.7 | 1.46× / 3.60× | 1.48× / 1.80× | 95.9 / 177.7 / 166.5 | 61.4 / 6.5 / 178.6 | +0.42% |
| L6 | T1 | **175.7** / **1694.6** | 179.6 / 1809.4 | 169.9 / 1910.4 | 0.98× / 0.94× | 1.03× / 0.89× | 12.7 / 45.3 / 40.7 | 9.8 / 6.0 / 23.2 | +0.70% |
| L6 | T12 | **1619.9** / **6315.6** | 1327.2 / 1958.7 | 1156.9 / 3488.4 | 1.22× / 3.22× | 1.40× / 1.81× | 114.7 / 195.6 / 190.9 | 58.9 / 6.3 / 176.1 | +0.70% |
| L9 | T1 | **123.0** / **1711.0** | 122.8 / 1821.4 | 114.5 / 2020.5 | 1.00× / 0.94× | 1.07× / 0.85× | 19.9 / 90.0 / 78.0 | 9.3 / 8.7 / 32.4 | +1.58% |
| L9 | T12 | **1144.3** / **6430.9** | 751.1 / 1958.8 | 793.0 / 3599.9 | 1.52× / 3.28× | 1.44× / 1.79× | 205.7 / 383.3 / 402.4 | 62.2 / 7.8 / 242.7 | +1.58% |

### Full Multi-Competitor Reference Points (`silesia.tar`, T12 & T1)
- **vs Stock Distro `zstd 1.5.7` (L3 T12):** `fpzstd_avx2` `3,475.7` / `6,485.7 MB/s` vs `zstd 1.5.7` `2,168.6` / `1,591.6 MB/s` (**`1.60×` compress, `4.07×` decompress**, `46.7%` lower compress RAM).
- **vs `pigz 2.8` (L3 T12):** `fpzstd_avx2` `3,475.7` / `6,485.7 MB/s` (`3.1873x`) vs `pigz` `1,318.6` / `555.2 MB/s` (`2.9107x`) — **`2.64×` compress, `11.68×` decompress, `+9.5%` higher ratio**.
- **vs `gzip 1.14` (L3 T1):** `fpzstd_avx2` `437.2` / `1,700.3 MB/s` (`3.1873x`) vs `gzip` `114.2` / `476.4 MB/s` (`2.9015x`) — **`3.83×` compress, `3.57×` decompress**.
- **vs `xz 5.8.3` (L6 T12) & `bzip2 1.0.8` (L9 T1):** `xz -6 -T12` achieves higher ratio (`4.2822x`, `49.5 MB`) at `28.5 MB/s` compress / `1,077.5 MB/s` decompress / `1,079.0 MiB` RSS; `bzip2 -9` achieves `3.8826x` at `25.0` / `58.4 MB/s`.

---

## 3. All 12 Individual Silesia Files (`L3, T12`)

| File | Size (MB) | `fpzstd_avx2` C / D (MB/s) | `fpzstd_avx2` Ratio | `zstd 1.6.0` C / D (MB/s) | `zstd 1.6.0` Ratio | `pzstd 1.6.0` C / D (MB/s) | `pigz 2.8` C / D (MB/s) | Comp vs zstd1.6 | Decomp vs zstd1.6 | Size Delta vs zstd1.6 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `dickens` | 10.19 | 1983.0 / 3975.2 | 2.520x | 310.2 / 1296.9 | 2.781x | 310.8 / 1455.0 | 796.9 / 403.6 | 6.39× | 3.07× | +10.36% |
| `mozilla` | 51.22 | 3918.9 / 6294.8 | 2.763x | 1480.8 / 1608.1 | 2.802x | 1510.6 / 2864.4 | 1086.4 / 477.7 | 2.65× | 3.91× | +1.41% |
| `mr` | 9.97 | 2312.8 / 4423.5 | 2.735x | 380.9 / 1410.3 | 2.810x | 352.5 / 1542.0 | 918.9 / 522.4 | 6.07× | 3.14× | +2.75% |
| `nci` | 33.55 | 7276.8 / 6573.9 | 11.516x | 2049.2 / 2170.6 | 11.834x | 2123.9 / 3131.7 | 3135.0 / 1098.2 | 3.55× | 3.03× | +2.76% |
| `ooffice` | 6.15 | 1682.3 / 3241.4 | 1.938x | 302.2 / 1036.4 | 1.967x | 278.5 / 1005.9 | 660.4 / 303.3 | 5.57× | 3.13× | +1.49% |
| `osdb` | 10.09 | 2767.0 / 4081.6 | 2.714x | 473.9 / 1512.8 | 2.880x | 437.2 / 1594.3 | 1096.0 / 513.6 | 5.84× | 2.70× | +6.13% |
| `reymont` | 6.63 | 1931.6 / 3353.8 | 3.224x | 315.1 / 1305.3 | 3.420x | 304.7 / 1288.1 | 843.7 / 474.2 | 6.13× | 2.57× | +6.06% |
| `samba` | 21.61 | 3820.1 / 5224.0 | 4.050x | 1109.0 / 1863.1 | 4.358x | 1088.1 / 2646.9 | 1596.7 / 622.6 | 3.44× | 2.80× | +7.60% |
| `sao` | 7.25 | 1647.8 / 3135.3 | 1.326x | 250.8 / 1023.9 | 1.311x | 228.9 / 984.5 | 580.0 / 363.0 | 6.57× | 3.06× | -1.14% |
| `webster` | 41.46 | 3033.9 / 6036.5 | 3.349x | 1240.5 / 1577.4 | 3.424x | 1179.3 / 3188.6 | 1256.6 / 487.9 | 2.45× | 3.83× | +2.25% |
| `x-ray` | 8.47 | 1713.0 / 3520.7 | 1.374x | 252.7 / 1059.5 | 1.392x | 214.8 / 988.2 | 654.7 / 323.8 | 6.78× | 3.32× | +1.34% |
| `xml` | 5.35 | 2467.8 / 3237.6 | 7.293x | 633.2 / 1534.2 | 8.404x | 623.7 / 1437.7 | 1420.5 / 774.3 | 3.90× | 2.11× | +15.24% |

---

## 4. Mixed Engineering / NDJSON / Build-Log / Telemetry Corpus (`167.77 MB`) & FastCDC `--prev` (`100 MiB`)

- **Mixed 160 MiB Corpus (L3 T12):** `fpzstd_avx2` **`7,849.4 MB/s` compress** (`63.4 MiB` RSS) / **`7,386.3 MB/s` decompress** (`40.8 MiB` RSS) at **`5.7059x`** vs `zstd 1.6.0` `3,639.9` / `3,260.8 MB/s` (`146.8 MiB` compress RSS, `5.7023x`) -> **`2.16×` faster compress (`56.8%` lower RAM), `2.27×` faster decompress**; vs `pzstd 1.6.0` `3,879.9` / `3,872.9 MB/s` (`160.9 MiB` decompress RSS) -> **`2.02×` compress, `1.91×` decompress (`74.6%` lower decompress RAM)**.
- **FastCDC `--prev` (100 MiB, L3, stock `zstd 1.5.7 -d` interop PASS):**
  - `silesia_100m` 5% contiguous edit: `--prev T12` **`5,289.7 MB/s` (`0.040s` CPU)** vs `zstd 1.6.0` `2,490.4 MB/s` (`0.220s` CPU) — **`2.12×` faster wall, `5.50×` less CPU**; `--prev T1` hits **`2,392.0 MB/s` (`0.040s` CPU, `10.4 MiB` RSS)** on a single core!
  - `silesia_100m` 1% mid-file insertion (byte-shifting): `--prev T12` **`3,591.1 MB/s` (`0.070s` CPU)** vs `zstd 1.6.0` `2,416.5 MB/s` (`0.240s` CPU) — **`1.49×` faster wall, `3.43×` less CPU**.
  - `mixed_100m` 5% contiguous edit: `--prev T12` **`6,525.1 MB/s` (`0.040s` CPU)** vs `zstd 1.6.0` `3,104.0 MB/s` (`0.130s` CPU) — **`2.10×` faster wall, `3.25×` less CPU**.
  - `mixed_100m` 1% **scattered** edits (`200 × 5 KiB` across `100 MiB` — honest negative-edge test): **`3,596.7 MB/s` (`0.150s` CPU)** — zero chunk reuse when edits touch every chunk.

---

## 5. Honest Negative Results & Explicit Limitations

1. **Upstream `inikep/lzbench` Policy:** `lzbench` strictly requires vendored open-source codec source code (`CONTRIBUTING.md §5`); prebuilt closed-source binaries are ineligible for upstream `lzbench` PRs and are evaluated via our standalone MIT harness instead.
2. **Single-Threaded (`T1`) vs Version-Matched `zstd 1.6.0`:** `zstd 1.6.0` beats `fpzstd_avx2` by `+1.9%–4.4%` on T1 compression (L1/L3/L6) and `+14%–18%` on T1 decompression on `silesia.tar` (`+34.7%` on `mixed_160m`).
3. **Compression Ratio Tradeoff:** Seekable independent frames add `+0.16%–1.58%` size on `212 MB` `silesia.tar` (L1–L9), and **`+6.1%–15.2%`** on `1–21 MB` repetitive files (`xml`, `dickens`, `samba`, `osdb`) at `T12` due to parallel auto-chunking (`<=0.5%` at `T1`).
4. **Small-File Overhead:** Fixed `+117-byte` RFC 8878 seekable footer (`+0.43%` on `64 KiB` files).
5. **Decompress RAM vs Single-Threaded `zstd`:** `fpzstd -d -T12` uses `61.4 MiB` vs single-threaded `zstd -d`'s `6.5 MiB` (while cutting RAM `49%–74%` relative to parallel `pzstd -d`).
6. **FastCDC `--prev` Boundaries:** Zero speedup on uniformly scattered edits (`200 × 5 KiB`); sequential Gear-hash scanning caps T12 wall speed below fresh non-CDC `fpzstd` on ultra-compressible L3 JSON (while still saving `2.2×–3.0×` CPU).
