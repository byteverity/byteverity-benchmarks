# `byteverity-fptgrep` — MIT Python `rebar` KLV Runner for `fptgrep 2.0.1` (`ZMM=0`)

Wraps stripped portable `x86-64-v3` `fptgrep_avx2` (`ZMM=0`) via the standard `BurntSushi/rebar` KLV protocol (`FPTGREP_BIN=/opt/bv-stream/bin/fptgrep_avx2`).
Honest caveat: KLV single-file `--no-index` regex mode trails `ripgrep` on unindexed email regex; `fptgrep`'s primary advantage is indexed and live mmap/inotify daemon repository search (`9.64×` vs `rg`, `4.04×` vs `tgrep`, `2.57 MiB` peak `RssAnon`).
