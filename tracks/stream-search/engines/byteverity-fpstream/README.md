# `byteverity-fpstream` — MIT C99 `rebar` KLV Runner for `FP-StreamMatch v2` (`libfp_stream_v3.so`, `ZMM=0`)

Compiles cleanly against `fp_stream_sdk.h` and stripped portable `x86-64-v3` `libfp_stream_v3.so` (`ZMM_COUNT = 0`, `EVEX/k-reg = 0`):

```bash
gcc -std=c11 -O3 -march=x86-64-v3 -mtune=generic \
    -mno-avx512f -mno-avx512dq -mno-avx512bw -mno-avx512vl -mno-avx512cd \
    -I. main.c -L/opt/bv-stream/lib -lfp_stream_v3 -lpthread \
    -Wl,-rpath,'$ORIGIN/../lib' -s -o rebar-fpstream
```

Supports `rebar` models `count` (`1T` and persistent pthread pool `NT`), `compile`, and `dynamic-lifecycle` (live mid-stream `O(1)` rule add/remove).
