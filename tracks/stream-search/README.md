# ByteVerity Stream-Search (`FP-StreamMatch v2`, `FastRG 3.0.1`, `fptgrep 2.0.1`) — `BurntSushi/rebar` KLV Suite

MIT-licensed `BurntSushi/rebar` KLV (`key:len:value\n` stdin -> `<nanos>,<count>\n` stdout) runners and clean-room `ubuntu:24.04` reproduction kit targeting ByteVerity's unified portable `x86-64-v3` (`ZMM=0`, `EVEX/k-reg=0`) Ed25519-signed release `byteverity-stream-search-v2.0-linux-x86_64.tar.gz`.

## Quick Start

```bash
# 1. Verify signature & extract signed portable release
openssl pkeyutl -verify -pubin -inkey BYTEVERITY_RELEASE_PUBKEY.pem -rawin \
  -in byteverity-stream-search-v2.0-linux-x86_64.tar.gz \
  -sigfile byteverity-stream-search-v2.0-linux-x86_64.tar.gz.sig

mkdir -p /opt/bv-stream
tar -xzf byteverity-stream-search-v2.0-linux-x86_64.tar.gz -C /opt/bv-stream --strip-components=1

# 2. Run MIT KLV qualification suite
python3 qualify_rebar.py \
  --fpstream-runner /opt/bv-stream/bin/rebar-fpstream \
  --fastrg-runner engines/byteverity-fastrg/runner.py \
  --fastrg-bin /opt/bv-stream/bin/fastrg_avx2 \
  --fptgrep-runner engines/byteverity-fptgrep/runner.py \
  --fptgrep-bin /opt/bv-stream/bin/fptgrep_avx2 \
  --lib-dir /opt/bv-stream/lib \
  --work-dir /tmp/rebar_qual_work \
  --corpus-mb 16 \
  --out ./rebar_qual_out.json
```

See [`PR_DESCRIPTION.md`](PR_DESCRIPTION.md) for complete benchmark tables, honest negative controls, and upstream `rebar` source-build policy disclosure.
