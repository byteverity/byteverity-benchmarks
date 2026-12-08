# ByteVerity `fpzstd 2.0.0` — Standalone MIT Silesia / `lzbench`-Methodology Compression Benchmark Kit

Clean-room, MIT-licensed reproducible compression benchmark kit comparing ByteVerity's sanitized, Ed25519-signed **`fpzstd 2.0.0`** (`byteverity-fpzstd-2.0.0-linux-x86_64.tar.gz`, `0` IP leaks, `ZMM_COUNT = 0`, `EVEX/k-reg = 0`) against version-matched `zstd 1.6.0` / `pzstd 1.6.0`, distro `zstd` / `pzstd`, `pigz`, `gzip`, `xz`, and `bzip2`.

## Verified Clean Release Artifact

| Artifact | Size (B) | SHA-256 | ISA & Verification |
|---|---:|---|---|
| `byteverity-fpzstd-2.0.0-linux-x86_64.tar.gz` | `955,639` | `f547f880bcfedaed4a83c4b5cc7b6ad37e0f006f2352aa5150b1a0d9d60754cb` | Ed25519 signed, `0` IP leaks |
| `bin/fpzstd_avx2` *(exact frozen 2.0.0 binary)* | `1,321,768` | `db622f1e587c94b1d1b2cfbd8c2ccba4e284b391461d786f94e4176700e78042` | `x86-64-v3`, `ZMM=0`, `EVEX=0`, stripped |
| `bin/fpzstd_baseline` *(exact frozen 2.0.0 binary)* | `1,022,760` | `ca8a38bb6332ca84fb6da288f5553ba425a00a0a28454e88245991abe6ca6216` | Universal SSE2, `YMM=0`, `ZMM=0`, stripped |
| `BYTEVERITY_RELEASE_PUBKEY.pem` | `113` | `c274ef1051cdc5d064141672b4ef4426682c85453bf68e7ee55aa07c210237a5` | Ed25519 verification root |

## Quick Reproduction

```bash
# 1. Verify Ed25519 signature & SHA-256 checksums
openssl pkeyutl -verify -pubin -inkey BYTEVERITY_RELEASE_PUBKEY.pem -rawin \
  -in byteverity-fpzstd-2.0.0-linux-x86_64.tar.gz \
  -sigfile byteverity-fpzstd-2.0.0-linux-x86_64.tar.gz.sig

mkdir -p /opt/bv-fpzstd
tar -xzf byteverity-fpzstd-2.0.0-linux-x86_64.tar.gz -C /opt/bv-fpzstd --strip-components=1
(cd /opt/bv-fpzstd && sha256sum -c SHA256SUMS.txt)

# 2. Run Silesia corpus benchmark (or --synthetic-mb 160 if Silesia is not downloaded)
python3 reproduce_silesia_benchmark.py \
  --fpzstd /opt/bv-fpzstd/bin/fpzstd_avx2 \
  --file /path/to/silesia.tar \
  --levels 1,3,6,9 \
  --threads 1,12 \
  --out ./silesia_results.json
```

See [`PR_DESCRIPTION.md`](PR_DESCRIPTION.md) and [`BENCHMARK_SCORECARD.md`](BENCHMARK_SCORECARD.md) for full version-controlled benchmark tables, bidirectional RFC 8878 interop proofs, hostile corruption fail-closed gates (`rc=2`), and all honest caveats.
