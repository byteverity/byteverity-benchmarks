# `OT-Bench` / `DOTmark` / `UOT_TV` Reproducible Evaluation Kit — ByteVerity `BDT-COT v5.0.1`

> **Submission Status:** Prepared clean-room local draft (`SUBMITTED = 0`).

This MIT-licensed evaluation kit reproduces ByteVerity **BDT-COT v5.0.1** (Portable `x86-64-v3`, `ZMM=0`, `GLIBC <= 2.38`, statically linked `libgomp.a`, zero-trust MIT verifier) across balanced Optimal Transport (`W2_SQ`, `W1_L2`), convexity-decoupled block pruning (`OP_PRUNE_CONVEX_SEP = 8`), and exact $L_1$-TV Unbalanced Optimal Transport (`UOT_TV`, `BDOT0002` / `BDTC0002`).

## Release Artifact Verification

- **Signed Tarball:** `byteverity-bdt-cot-v5.0.1-linux-x86_64.tar.gz` (`670,383 B`)
- **Tarball SHA-256:** `198e32bd467ca16f6b8c010b5527f2ce9e08cfa8ea9bf119a1422058b8f59065`
- **Pinned Ed25519 Public Key:** `BYTEVERITY_RELEASE_PUBKEY.pem` (`113 B`, SHA-256 `c274ef1051cdc5d064141672b4ef4426682c85453bf68e7ee55aa07c210237a5`)

```bash
# 1. Verify tarball SHA-256 & Ed25519 signature against pinned BYTEVERITY_RELEASE_PUBKEY.pem
sha256sum -c byteverity-bdt-cot-v5.0.1-linux-x86_64.tar.gz.sha256
openssl pkeyutl -verify -pubin -inkey BYTEVERITY_RELEASE_PUBKEY.pem \
    -rawin -in byteverity-bdt-cot-v5.0.1-linux-x86_64.tar.gz \
    -sigfile byteverity-bdt-cot-v5.0.1-linux-x86_64.tar.gz.sig

# 2. Extract and verify inner SHA256SUMS.txt (11/11 incl. pubkey) & Ed25519 signatures
tar -xzf byteverity-bdt-cot-v5.0.1-linux-x86_64.tar.gz
(cd byteverity-bdt-cot-v5.0.1 && sha256sum -c SHA256SUMS.txt)
```

## Quick Clean-Room Replay

```bash
# Run self-contained quick benchmark (compiles MIT bdt_verify_cli.cpp from source with 0 local includes,
# checks POT + HiGHS LP parity, 1T==8T bit-identical cert SHA-256, and balanced + UOT_TV tamper rejection)
python3 reproduce_ot_bench_v5.py --release-dir ./byteverity-bdt-cot-v5.0.1 --mode quick
```

Or inside Docker (`ubuntu:24.04`):
```bash
docker build -t bdt-cot-v5-otbench -f Dockerfile .
docker run --rm -v "$(pwd)/byteverity-bdt-cot-v5.0.1:/opt/bdt_cot_v5:ro" bdt-cot-v5-otbench
```

*(Note: All three release ELFs — `bin/bdt_solve`, `bin/bdt_certify_ext`, and `bin/bdt_verify` — also run directly on completely bare `ubuntu:24.04` with `--network=none` and ZERO `apt-get` installs!)*

## Files Included

- `README.md` — Usage and cryptographic verification instructions (MIT)
- `PR_DESCRIPTION.md` — Draft PR summary with complete `1T` primary + `8T` scaling tables and honest boundary disclosures (MIT)
- `reproduce_ot_bench_v5.py` — Clean-room evaluation & source-built zero-trust verifier harness (MIT)
- `Dockerfile` — Clean-room `ubuntu:24.04` container recipe (MIT)
- `BYTEVERITY_RELEASE_PUBKEY.pem` — Canonical `113 B` Ed25519 release public key
- `qualification_receipt.json` — Machine-readable portable `x86-64-v3` qualification ledger (`63/63` `bdt_verify` PASS)
- `LICENSE` — MIT License
