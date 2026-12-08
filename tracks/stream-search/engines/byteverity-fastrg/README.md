# `byteverity-fastrg` — MIT Python `rebar` KLV Runner for `FastRG 3.0.1` (`ZMM=0`)

Wraps stripped portable `x86-64-v3` `fastrg_avx2` (`ZMM=0`) via the standard `BurntSushi/rebar` KLV protocol (`FASTRG_BIN=/opt/bv-stream/bin/fastrg_avx2`).
Honest caveat: KLV single-file `--no-index` regex mode trails `ripgrep` on unindexed email regex; `FastRG`'s primary advantage is indexed multi-file repository search (`5.80×` vs `rg`, `0.00 MiB` resident daemon).
