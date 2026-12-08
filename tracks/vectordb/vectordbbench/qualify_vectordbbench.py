#!/usr/bin/env python3
"""
VectorDBBench / ANN-Benchmarks / VIBE Standalone Server E2E Qualification Script (v0.3, MIT License).

Spawns `bv-vectordb-server` over Unix domain socket AND TCP socket, exercises
`ByteVerityVectorDB` across COSINE and L2 metrics and all 4 modes:
  - graph_rabitq4 (Compact navigable graph Graph-RaBitQ4 + exact CS rerank pruning)
  - exact (Certified SQ8 + Exact Witness, Recall@10 = 1.0000)
  - rabitq4 (IVF RaBitQ-4bit + exact CS rerank pruning)
  - rabitq1 (IVF RaBitQ-1bit ultra-low RAM)
plus 1% and 10% filtered search!
"""
import argparse
import json
import os
import subprocess
import tempfile
import time
import numpy as np

from byteverity_fastpass_client import ByteVerityVectorDB, _ServerConn


def wait_ready(proc):
    line = proc.stdout.readline().strip()
    if "BV_VECTORDB_SERVER_READY" not in line:
        raise RuntimeError(f"Server failed to start: {line}")


def run_e2e(server_bin: str, work_dir: str):
    os.makedirs(work_dir, exist_ok=True)
    rng = np.random.default_rng(20261208)
    N, D, Q, K = 20_000, 128, 50, 10
    centers = rng.standard_normal((32, D)).astype(np.float32)
    X = (centers[rng.integers(0, 32, size=N)] + 0.25 * rng.standard_normal((N, D))).astype(np.float32)
    queries = (centers[rng.integers(0, 32, size=Q)] + 0.15 * rng.standard_normal((Q, D))).astype(np.float32)
    labels = rng.integers(0, 200, size=N, dtype=np.int32)

    results = {}
    with tempfile.TemporaryDirectory(dir=work_dir) as td:
        sock_path = f"/tmp/bv_vdb_v03_qual_{os.getpid()}.sock"
        if os.path.exists(sock_path):
            os.unlink(sock_path)
        proc = subprocess.Popen(
            [server_bin, "--unix", sock_path, "--threads", "8"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        try:
            wait_ready(proc)
            for metric in ("COSINE", "L2"):
                pfx = os.path.join(td, f"srv_{metric}")
                db = ByteVerityVectorDB(
                    dim=D, index_prefix=pfx, metric=metric, mode="graph_rabitq4",
                    nlist=64, nprobe=32, ef_search=64, rerank_k=64,
                    num_threads=8, unix_socket=sock_path, build_flags=15, load_flags=15,
                )
                custom_ids = np.arange(10_000, 10_000 + N, dtype=np.int32)
                db.insert_embeddings(X[: N // 2], custom_ids[: N // 2].tolist(), labels=labels[: N // 2].tolist())
                db.insert_embeddings(X[N // 2 :], custom_ids[N // 2 :].tolist(), labels=labels[N // 2 :].tolist())
                t0 = time.perf_counter()
                db.optimize()
                build_s = time.perf_counter() - t0
                t1_b, t2_b = db.memory_stats()

                if metric == "COSINE":
                    Xn = X / np.maximum(1e-12, np.linalg.norm(X, axis=1, keepdims=True))
                    Qn = queries / np.maximum(1e-12, np.linalg.norm(queries, axis=1, keepdims=True))
                    scores = Qn @ Xn.T
                else:
                    x2 = (X * X).sum(axis=1)
                    q2 = (queries * queries).sum(axis=1)
                    scores = -(q2[:, None] + x2[None, :] - 2.0 * (queries @ X.T))
                gt = custom_ids[np.argsort(-scores, axis=1)[:, :K]]

                m_res = {
                    "version": db.version(),
                    "build_s": round(build_s, 3),
                    "tier1_ram_mib": round(t1_b / (1024 ** 2), 2),
                    "tier2_disk_mib": round(t2_b / (1024 ** 2), 2),
                }
                with db.init():
                    for mode in ("graph_rabitq4", "exact", "rabitq4", "rabitq1"):
                        db.mode = mode
                        db.nprobe = 24
                        db.ef_search = 64
                        db.rerank_k = 128 if mode == "rabitq1" else 64
                        t0 = time.perf_counter()
                        batch_ids = db.batch_search(queries, k=K)
                        dt_b = time.perf_counter() - t0
                        recs = [len(set(batch_ids[qi].tolist()) & set(gt[qi].tolist())) / K for qi in range(Q)]
                        s0 = db.search_embedding(queries[0], k=K)
                        assert len(s0) == K
                        m_res[mode] = {
                            "mean_recall_at_10": round(float(np.mean(recs)), 6),
                            "min_recall_at_10": round(float(np.min(recs)), 6),
                            "batch_qps": round(Q / max(1e-9, dt_b), 2),
                        }
                        if mode == "exact":
                            assert min(recs) == 1.0, f"Server exact recall < 1.0 on {metric}"

                    for fmode in ("graph_rabitq4", "exact"):
                        db.mode = fmode
                        filt_res = {}
                        for sel_lbl, lo, hi in [("1%", 0, 1), ("10%", 0, 19)]:
                            mask = (labels >= lo) & (labels <= hi)
                            allowed = np.where(mask)[0]
                            frecs = []
                            for qi in range(10):
                                gt_f = custom_ids[allowed[np.argsort(-scores[qi, allowed])[:K]]]
                                got_f = db.search_embedding(queries[qi], k=K, filters={"label_ge": lo, "label_le": hi})
                                frecs.append(len(set(got_f) & set(gt_f.tolist())) / K)
                            assert min(frecs) == 1.0, f"Server filtered {fmode} recall < 1.0 on {metric} {sel_lbl}"
                            filt_res[sel_lbl] = {"min_recall_at_10": round(float(np.min(frecs)), 6)}
                        m_res[f"filtered_{fmode}"] = filt_res

                db.close()
                results[f"unix_socket_{metric}"] = m_res

            c = _ServerConn(unix_socket=sock_path)
            c.rpc({"cmd": "shutdown"}); c.close()
            proc.wait(timeout=5)
        finally:
            if proc.poll() is None:
                proc.terminate(); proc.wait(timeout=5)

        tcp_port = 29533
        proc2 = subprocess.Popen(
            [server_bin, "--host", "127.0.0.1", "--port", str(tcp_port), "--threads", "4"],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        try:
            wait_ready(proc2)
            db_tcp = ByteVerityVectorDB(
                dim=D, index_prefix=os.path.join(td, "srv_tcp"), metric="L2",
                mode="graph_rabitq4", ef_search=64, rerank_k=64,
                host="127.0.0.1", port=tcp_port, build_flags=8, load_flags=8,
            )
            db_tcp.insert_embeddings(X[:2000], list(range(2000)))
            db_tcp.optimize()
            hits = db_tcp.search_embedding(queries[0], k=5)
            assert len(hits) == 5
            results["tcp_smoke_test"] = {"ok": True, "port": tcp_port, "version": db_tcp.version(), "top5_ids": hits}
            db_tcp._conn.rpc({"cmd": "shutdown"})
            db_tcp.close()
            proc2.wait(timeout=5)
        finally:
            if proc2.poll() is None:
                proc2.terminate(); proc2.wait(timeout=5)

    return results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--server-bin", required=True)
    ap.add_argument("--work-dir", default="/tmp/bv_vdb_v03_qual")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    res = run_e2e(args.server_bin, args.work_dir)
    print(json.dumps(res, indent=2))
    if args.out:
        with open(args.out, "w") as f:
            json.dump(res, f, indent=2)


if __name__ == "__main__":
    main()
