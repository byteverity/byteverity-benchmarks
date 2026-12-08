#!/usr/bin/env python3
"""
BurntSushi/rebar KLV Protocol Runner for ByteVerity fptgrep 2.0.1-eval (MIT License).
Reads standard rebar Key-Length-Value (key:len:value\n) frames from stdin, executes stripped
portable x86-64-v3 `fptgrep_avx2` (ZMM_COUNT = 0) on the materialized haystack file, and
prints `<nanos>,<count>` samples on stdout.
"""
import os
import subprocess
import sys
import tempfile
import time


def parse_klv(stream) -> dict:
    req = {
        "name": "",
        "model": "count",
        "patterns": [],
        "pattern_mode": "regex",
        "haystack": b"",
        "max_iters": 5,
        "max_warmup_iters": 2,
        "max_time": 3_000_000_000,
        "max_warmup_time": 1_000_000_000,
        "threads": 1,
    }
    buf = stream.read()
    pos = 0
    n = len(buf)
    while pos < n:
        c1 = buf.index(b":", pos)
        key = buf[pos:c1].decode("utf-8")
        c2 = buf.index(b":", c1 + 1)
        vlen = int(buf[c1 + 1:c2].decode("ascii"))
        vstart = c2 + 1
        val = buf[vstart:vstart + vlen]
        pos = vstart + vlen
        if pos < n and buf[pos:pos + 1] == b"\n":
            pos += 1
        if key == "pattern":
            req["patterns"].append(val.decode("utf-8"))
        elif key == "haystack":
            req["haystack"] = val
        elif key == "pattern-mode":
            req["pattern_mode"] = val.decode("utf-8")
        elif key in ("max-iters", "max-warmup-iters", "max-time", "max-warmup-time", "threads"):
            req[key.replace("-", "_")] = int(val.decode("ascii"))
        elif key in ("name", "model"):
            req[key] = val.decode("utf-8")
    return req


def main():
    fptgrep_bin = os.environ.get("FPTGREP_BIN", "fptgrep_avx2")
    if len(sys.argv) >= 2 and sys.argv[1] == "--version":
        out = subprocess.check_output([fptgrep_bin, "--version"], text=True).strip()
        print(out)
        return

    req = parse_klv(sys.stdin.buffer)
    if not req["patterns"]:
        sys.stderr.write("error: no pattern in KLV input\n")
        sys.exit(2)

    pat = req["patterns"][0] if len(req["patterns"]) == 1 else "|".join(req["patterns"])
    is_literal = (req["pattern_mode"] == "literal" and len(req["patterns"]) == 1)

    work_dir = os.environ.get("FPTGREP_WORK_DIR")
    with tempfile.NamedTemporaryFile(dir=work_dir, prefix="rebar_fptgrep_", suffix=".txt", delete=False) as tf:
        tf.write(req["haystack"])
        hay_path = tf.name

    try:
        cmd = [fptgrep_bin, "--no-index", "--no-serve", "-c", "-j", str(max(1, req["threads"]))]
        if is_literal:
            cmd.append("-F")
        cmd.extend(["--", pat, hay_path])

        def run_once():
            t0 = time.perf_counter_ns()
            p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            dt = time.perf_counter_ns() - t0
            if p.returncode not in (0, 1):
                sys.stderr.write(f"fptgrep error rc={p.returncode}: {p.stderr}\n")
                sys.exit(3)
            out = p.stdout.strip()
            cnt = int(out.split(":")[-1]) if out else 0
            return dt, cnt

        wt0 = time.perf_counter_ns()
        for _ in range(req["max_warmup_iters"]):
            run_once()
            if time.perf_counter_ns() - wt0 >= req["max_warmup_time"]:
                break

        t_all = time.perf_counter_ns()
        for _ in range(req["max_iters"]):
            dt, cnt = run_once()
            print(f"{dt},{cnt}")
            if time.perf_counter_ns() - t_all >= req["max_time"]:
                break
    finally:
        if os.path.exists(hay_path):
            os.unlink(hay_path)


if __name__ == "__main__":
    main()
