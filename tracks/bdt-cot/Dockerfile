# MIT License — Copyright (c) 2026 ByteVerity
# Clean-Room Ubuntu 24.04 Replay Environment for BDT-COT v5.0.1 (OT-Bench / DOTmark / POT / UOT_TV)
#
# Note: The shipped x86-64-v3 binaries (ZMM=0, GLIBC <= 2.38, static libgomp.a) ALSO run directly
# on completely bare `ubuntu:24.04` with ZERO `apt-get` installs! This Dockerfile adds `g++`,
# `openssl`, and Python (`numpy`, `scipy`, `POT`) solely to compile the MIT zero-trust verifier
# (`verifier/bdt_verify_cli.cpp`) from source and compare head-to-head against POT / HiGHS LP.
#
# Usage (from a directory containing the extracted signed release dir & this kit):
#   docker build -t bdt-cot-v5-otbench -f Dockerfile .
#   docker run --rm -v /path/to/byteverity-bdt-cot-v5.0.1:/opt/bdt_cot_v5:ro bdt-cot-v5-otbench
#
# Optional: mount official DOTmark Data/ directory for full DOTmark replay:
#   docker run --rm -v /path/to/byteverity-bdt-cot-v5.0.1:/opt/bdt_cot_v5:ro -v /path/to/DOTmark/Data:/data/dotmark:ro \
#       bdt-cot-v5-otbench python3 /opt/otbench/reproduce_ot_bench_v5.py --mode dotmark --dotmark-dir /data/dotmark

FROM ubuntu:24.04

ENV DEBIAN_FRONTEND=noninteractive \
    OMP_NUM_THREADS=1 \
    OPENBLAS_NUM_THREADS=1 \
    MKL_NUM_THREADS=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    g++ \
    openssl \
    python3 \
    python3-pip \
    python3-venv \
    time \
    && rm -rf /var/lib/apt/lists/*

# Create isolated Python venv with NumPy + SciPy (HiGHS LP oracle) + POT
RUN python3 -m venv /opt/venv \
    && /opt/venv/bin/pip install --no-cache-dir --upgrade pip \
    && /opt/venv/bin/pip install --no-cache-dir numpy scipy POT

ENV PATH="/opt/venv/bin:${PATH}"

WORKDIR /opt/otbench

COPY BYTEVERITY_RELEASE_PUBKEY.pem /opt/otbench/BYTEVERITY_RELEASE_PUBKEY.pem
COPY reproduce_ot_bench_v5.py /opt/otbench/reproduce_ot_bench_v5.py

CMD ["python3", "/opt/otbench/reproduce_ot_bench_v5.py", "--mode", "quick"]
