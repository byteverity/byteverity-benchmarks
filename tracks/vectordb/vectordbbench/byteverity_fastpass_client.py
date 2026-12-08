#!/usr/bin/env python3
"""
ByteVerity VectorDB v0.3 Adapter for zilliztech/VectorDBBench (MIT License).

Implements upstream `vectordb_bench.backend.clients.api` (`VectorDB`, `DBConfig`,
`DBCaseConfig`, `IndexType`, `MetricType`, `Filter`/`FilterOp`, `PayloadProfile`)
with graceful standalone fallback when `vectordb_bench` is not installed.

Supports TWO execution transports over the same VectorDBBench `VectorDB` API:
  1. Standalone Server Transport (Recommended for VectorDBBench):
     Speaks the length-prefixed JSON+binary socket protocol to `bv-vectordb-server`
     over Unix domain socket (`unix_socket=...`) or TCP (`host=..., port=...`).
     Fully picklable across `multiprocessing` (`spawn`) workers in
     `ConcurrentInsertRunner` and `MultiProcessingSearchRunner`.
  2. Direct C99 ABI Transport (Offline single-process evaluation):
     Loads `libbv_vectordb.so` (`include/bv_vectordb.h`) directly via ctypes.

Supports:
  - Metrics: COSINE, L2 (Euclidean), IP (Inner Product)
  - Modes:
      * graph_rabitq4 : Compact single-layer navigable graph graph in global 128 RaBitQ-4bit
                        space + multi-entry hub seeding + exact exact-bound
                        exact-bound Tier-2 rerank pruning (0 recall loss vs unpruned).
      * exact         : Certified Recall@K=1.0000 (Rotated SQ8 + Exact Witness + Tier-2 mmap)
      * rabitq4       : 4-bit 128 Extended RaBitQ IVF + exact CS-pruned Tier-2 rerank
      * rabitq1       : 1-bit 128 Extended RaBitQ IVF + Tier-2 rerank (minimum RAM)
  - Native batch search (`supports_batch_search = True`, `search_embeddings`)
  - Upstream VectorDBBench filters via `prepare_filter`:
      * `FilterOp.NonFilter`
      * `FilterOp.NumGE` (`IntFilter` / `NewIntFilter`: `id >= int_value`)
      * `FilterOp.StrEqual` (`LabelFilter`: `labels == label_value`)
    plus explicit dict filters (`label`, `label_ge`/`label_le`, `id`, `bitset`).
"""
from __future__ import annotations

import copy
import ctypes
import hashlib
import json
import os
import socket
import struct
import threading
from contextlib import contextmanager
from enum import Enum
from typing import Any, ClassVar, Dict, Iterable, List, Optional, Tuple, Union

import numpy as np

try:
    from pydantic import BaseModel as _PydanticBaseModel
    from vectordb_bench.backend.clients.api import (
        DBCaseConfig,
        DBConfig,
        EmptyDBCaseConfig,
        IndexType,
        MetricType,
        VectorDB,
    )
    from vectordb_bench.backend.filter import Filter, FilterOp
    from vectordb_bench.backend.payload import PayloadProfile

    _HAS_VECTORDB_BENCH = True
except ImportError:  # pragma: no cover - standalone fallback without vectordb_bench
    _HAS_VECTORDB_BENCH = False

    class MetricType(str, Enum):
        L2 = "L2"
        COSINE = "COSINE"
        IP = "IP"
        DP = "DP"

    class IndexType(str, Enum):
        HNSW = "HNSW"
        IVF_RABITQ = "IVF_RABITQ"
        IVFSQ8 = "IVF_SQ8"
        Flat = "FLAT"

    class FilterOp(str, Enum):
        NumGE = "NumGE"
        StrEqual = "Label"
        NonFilter = "NonFilter"

    class PayloadProfile(str, Enum):
        IDS_ONLY = "ids_only"

    class Filter:
        type: FilterOp = FilterOp.NonFilter

    class _PydanticBaseModel:
        def __init__(self, **kwargs):
            for k, v in kwargs.items():
                setattr(self, k, v)

    class DBConfig(_PydanticBaseModel):
        db_label: str = ""
        version: str = ""
        note: str = ""
        _extra_empty_skip: ClassVar[frozenset[str]] = frozenset()

        def to_dict(self) -> dict:
            raise NotImplementedError

    class DBCaseConfig:
        def index_param(self) -> dict:
            raise NotImplementedError

        def search_param(self) -> dict:
            raise NotImplementedError

    class EmptyDBCaseConfig(_PydanticBaseModel, DBCaseConfig):
        def index_param(self) -> dict:
            return {}

        def search_param(self) -> dict:
            return {}

    class VectorDB:
        supported_filter_types: list[FilterOp] = [FilterOp.NonFilter]
        name: str = ""
        supports_batch_search: bool = False
        thread_safe: bool = True


BV_METRIC_MAP = {
    "IP": 0,
    "DOT": 0,
    "DP": 0,
    "COSINE": 1,
    "ANGULAR": 1,
    "NORMALIZED": 1,
    "L2": 2,
    "EUCLIDEAN": 2,
}
BV_MODE_MAP = {
    "exact": 0,
    "rabitq4": 1,
    "rabitq1": 2,
    "graph_rabitq4": 3,
    "graph_rq4": 3,
    "hnsw": 3,
}
BV_LOAD_FLAGS = {
    "exact": 1,
    "rabitq4": 2,
    "rabitq1": 4,
    "graph_rabitq4": 8,
    "graph_rq4": 8,
    "hnsw": 8,
    "all": 15,
}
_INT32_MIN = -2147483648
_INT32_MAX = 2147483647


def encode_str_label(label: str) -> int:
    """Deterministically map a string label to a signed 32-bit integer across processes."""
    digest = hashlib.blake2b(str(label).encode("utf-8"), digest_size=4).digest()
    return int.from_bytes(digest, byteorder="little", signed=True)


class ByteVerityConfig(DBConfig):
    """VectorDBBench DBConfig for standalone `bv-vectordb-server` or direct C99 ABI."""

    _extra_empty_skip: ClassVar[frozenset[str]] = frozenset(
        {"unix_socket", "host", "index_prefix", "lib_path"}
    )

    unix_socket: str = ""
    host: str = "127.0.0.1"
    port: int = 19530
    index_prefix: str = "/tmp/bv_vdb_index"
    num_threads: int = 0
    lib_path: str = ""

    def to_dict(self) -> dict:
        return {
            "unix_socket": self.unix_socket or None,
            "host": self.host or None,
            "port": int(self.port),
            "index_prefix": self.index_prefix,
            "num_threads": int(self.num_threads),
            "lib_path": self.lib_path or None,
        }


class ByteVerityIndexConfig(_PydanticBaseModel, DBCaseConfig):
    """VectorDBBench DBCaseConfig for ByteVerity VectorDB v0.3."""

    metric_type: Optional[MetricType] = None
    index: IndexType = IndexType.HNSW
    mode: str = "graph_rabitq4"
    nlist: int = 0
    nprobe: int = 64
    ef_search: int = 64
    rerank_k: int = 64
    graph_m: int = 0
    graph_ef_c: int = 96
    rerank_mode: int = 0
    enable_p3_witness: bool = True
    build_flags: Optional[int] = None
    load_flags: Optional[int] = None

    def parse_metric(self) -> str:
        mt = self.metric_type
        if mt is None:
            return "COSINE"
        mt_str = mt.value if isinstance(mt, Enum) else str(mt)
        mt_up = mt_str.upper()
        if mt_up in ("L2", "EUCLIDEAN"):
            return "L2"
        if mt_up in ("IP", "DP", "DOT"):
            return "IP"
        return "COSINE"

    def index_param(self) -> dict:
        idx_str = self.index.value if isinstance(self.index, Enum) else str(self.index)
        mode_l = self.mode.lower()
        lf = int(self.load_flags) if self.load_flags is not None else BV_LOAD_FLAGS.get(mode_l, 15)
        bf = int(self.build_flags) if self.build_flags is not None else lf
        return {
            "index_type": idx_str,
            "metric_type": self.parse_metric(),
            "mode": mode_l,
            "nlist": int(self.nlist),
            "graph_m": int(self.graph_m),
            "graph_ef_c": int(self.graph_ef_c),
            "build_flags": bf,
            "load_flags": lf,
        }

    def search_param(self) -> dict:
        return {
            "mode": self.mode.lower(),
            "nprobe": int(self.nprobe),
            "ef_search": int(self.ef_search),
            "rerank_k": int(self.rerank_k),
            "rerank_mode": int(self.rerank_mode),
            "enable_p3_witness": bool(self.enable_p3_witness),
        }


class ByteVerityGraphRaBitQ4Config(ByteVerityIndexConfig):
    """Compact navigable graph Graph-RaBitQ4 + exact exact-bound pruned Tier-2 FP32 rerank."""

    index: IndexType = IndexType.HNSW
    mode: str = "graph_rabitq4"
    ef_search: int = 64
    nprobe: int = 64
    rerank_k: int = 64
    graph_m: int = 0
    graph_ef_c: int = 96


class ByteVerityExactConfig(ByteVerityIndexConfig):
    """Certified exact SQ8 + Exact Witness mode (`Recall@K = 1.0000`)."""

    index: IndexType = IndexType.IVFSQ8
    mode: str = "exact"
    nprobe: int = 0
    ef_search: int = 0
    rerank_k: int = 0


class ByteVerityRaBitQ4Config(ByteVerityIndexConfig):
    """4-bit Extended RaBitQ IVF + exact CS-pruned out-of-core Tier-2 FP32 rerank."""

    index: IndexType = IndexType.IVF_RABITQ
    mode: str = "rabitq4"
    nprobe: int = 64
    ef_search: int = 0
    rerank_k: int = 150


class ByteVerityRaBitQ1Config(ByteVerityIndexConfig):
    """1-bit Extended RaBitQ IVF + out-of-core Tier-2 FP32 rerank (minimum RAM)."""

    index: IndexType = IndexType.IVF_RABITQ
    mode: str = "rabitq1"
    nprobe: int = 128
    ef_search: int = 0
    rerank_k: int = 512


_byteverity_case_config: Dict[Any, type[DBCaseConfig]] = {
    IndexType.HNSW: ByteVerityGraphRaBitQ4Config,
    IndexType.IVF_RABITQ: ByteVerityRaBitQ4Config,
    IndexType.IVFSQ8: ByteVerityExactConfig,
    IndexType.Flat: ByteVerityExactConfig,
    None: ByteVerityGraphRaBitQ4Config,
}


class _BvBuildParams(ctypes.Structure):
    _fields_ = [
        ("nlist", ctypes.c_uint32),
        ("build_flags", ctypes.c_uint32),
        ("seed", ctypes.c_uint32),
        ("num_threads", ctypes.c_uint32),
        ("graph_m", ctypes.c_uint32),
        ("graph_ef_c", ctypes.c_uint32),
    ]


class _BvSearchParams(ctypes.Structure):
    _fields_ = [
        ("mode", ctypes.c_uint32),
        ("nprobe", ctypes.c_uint32),
        ("rerank_k", ctypes.c_uint32),
        ("enable_p3", ctypes.c_uint32),
        ("num_threads", ctypes.c_uint32),
        ("ef_search", ctypes.c_uint32),
        ("rerank_mode", ctypes.c_uint32),
    ]


class _BvHit(ctypes.Structure):
    _fields_ = [("id", ctypes.c_int32), ("score", ctypes.c_float)]


class _BvQStats(ctypes.Structure):
    _fields_ = [
        ("total_rows", ctypes.c_uint64),
        ("clusters_scanned", ctypes.c_uint64),
        ("clusters_total", ctypes.c_uint64),
        ("tier1_evals", ctypes.c_uint64),
        ("tier2_evals", ctypes.c_uint64),
        ("tier2_rerank_pruned", ctypes.c_uint64),
        ("p3_hits", ctypes.c_uint64),
        ("prefilter_used", ctypes.c_uint64),
        ("elapsed_us", ctypes.c_double),
    ]


class _BvStats(ctypes.Structure):
    _fields_ = [
        ("n_vectors", ctypes.c_uint64),
        ("dim", ctypes.c_uint32),
        ("dim_padded", ctypes.c_uint32),
        ("metric", ctypes.c_uint32),
        ("nlist", ctypes.c_uint32),
        ("loaded_flags", ctypes.c_uint32),
        ("has_labels", ctypes.c_uint32),
        ("tier1_total_bytes", ctypes.c_uint64),
        ("tier1_common_bytes", ctypes.c_uint64),
        ("tier1_sq8_bytes", ctypes.c_uint64),
        ("tier1_rabitq4_bytes", ctypes.c_uint64),
        ("tier1_rabitq1_bytes", ctypes.c_uint64),
        ("tier1_graph_rq4_bytes", ctypes.c_uint64),
        ("tier1_label_bytes", ctypes.c_uint64),
        ("tier2_disk_bytes", ctypes.c_uint64),
        ("p3_anchor_count", ctypes.c_uint32),
        ("graph_max_degree", ctypes.c_uint32),
        ("graph_total_edges", ctypes.c_uint64),
    ]


class _ServerConn:
    """Picklable client connection to standalone `bv-vectordb-server` over Unix socket or TCP."""

    def __init__(self, unix_socket: Optional[str] = None, host: str = "127.0.0.1", port: int = 19530):
        self.unix_socket = unix_socket or None
        self.host = host or "127.0.0.1"
        self.port = int(port)
        self._sock: Optional[socket.socket] = None
        self._lock = threading.Lock()

    def __getstate__(self) -> dict:
        return {
            "unix_socket": self.unix_socket,
            "host": self.host,
            "port": self.port,
        }

    def __setstate__(self, state: dict):
        self.unix_socket = state["unix_socket"]
        self.host = state["host"]
        self.port = state["port"]
        self._sock = None
        self._lock = threading.Lock()

    def connect(self):
        if self._sock is not None:
            return
        if self.unix_socket:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.connect(self.unix_socket)
        else:
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            s.connect((self.host, self.port))
        self._sock = s

    def _recv_exact(self, n: int) -> bytes:
        buf = bytearray()
        while len(buf) < n:
            chunk = self._sock.recv(n - len(buf))
            if not chunk:
                raise ConnectionError("bv-vectordb-server closed connection unexpectedly")
            buf.extend(chunk)
        return bytes(buf)

    def rpc(self, header: dict, payload: bytes = b"") -> Tuple[dict, bytes]:
        with self._lock:
            self.connect()
            hb = json.dumps(header, separators=(",", ":")).encode("utf-8")
            self._sock.sendall(struct.pack("<II", len(hb), len(payload)) + hb + payload)
            hl, bl = struct.unpack("<II", self._recv_exact(8))
            resp_hdr = json.loads(self._recv_exact(hl).decode("utf-8")) if hl > 0 else {}
            resp_bin = self._recv_exact(bl) if bl > 0 else b""
            return resp_hdr, resp_bin

    def close(self):
        with self._lock:
            if self._sock is not None:
                try:
                    self._sock.close()
                finally:
                    self._sock = None


class ByteVerityVectorDB(VectorDB):
    """Upstream-compatible `zilliztech/VectorDBBench` `VectorDB` adapter for ByteVerity VectorDB v0.3."""

    name: str = "ByteVerityVectorDB"
    supports_batch_search: bool = True
    thread_safe: bool = False
    supported_filter_types: list[FilterOp] = [
        FilterOp.NonFilter,
        FilterOp.NumGE,
        FilterOp.StrEqual,
    ]

    @classmethod
    def config_cls(cls) -> type[ByteVerityConfig]:
        return ByteVerityConfig

    @classmethod
    def case_config_cls(cls, index_type: Optional[IndexType] = None) -> type[DBCaseConfig]:
        return _byteverity_case_config.get(index_type, ByteVerityGraphRaBitQ4Config)

    def __init__(
        self,
        dim: int,
        db_config: Optional[Union[dict, ByteVerityConfig]] = None,
        db_case_config: Optional[DBCaseConfig] = None,
        collection_name: str = "bv_vdb_bench",
        drop_old: bool = False,
        with_scalar_labels: bool = False,
        index_prefix: Optional[str] = None,
        metric: Optional[str] = None,
        mode: Optional[str] = None,
        nlist: Optional[int] = None,
        nprobe: Optional[int] = None,
        ef_search: Optional[int] = None,
        rerank_k: Optional[int] = None,
        graph_m: Optional[int] = None,
        graph_ef_c: Optional[int] = None,
        rerank_mode: Optional[int] = None,
        enable_p3_witness: Optional[bool] = None,
        num_threads: Optional[int] = None,
        unix_socket: Optional[str] = None,
        host: Optional[str] = None,
        port: Optional[int] = None,
        lib_path: Optional[str] = None,
        build_flags: Optional[int] = None,
        load_flags: Optional[int] = None,
        **kwargs,
    ) -> None:
        self.dim = int(dim)
        self.collection_name = collection_name
        self.with_scalar_labels = bool(with_scalar_labels)
        self.drop_old = bool(drop_old)

        if isinstance(db_config, ByteVerityConfig):
            cfg = db_config.to_dict()
        elif isinstance(db_config, dict):
            cfg = dict(db_config)
        else:
            cfg = {}
        self.db_config = cfg
        self.case_config = db_case_config

        idx_params = db_case_config.index_param() if db_case_config is not None else {}
        srch_params = db_case_config.search_param() if db_case_config is not None else {}

        eff_unix = unix_socket if unix_socket is not None else cfg.get("unix_socket")
        eff_host = host if host is not None else cfg.get("host")
        eff_port = int(port if port is not None else cfg.get("port", 19530))
        eff_lib = lib_path if lib_path is not None else cfg.get("lib_path")
        eff_prefix = index_prefix if index_prefix is not None else cfg.get("index_prefix")
        if not eff_prefix:
            eff_prefix = f"/tmp/{collection_name}"

        eff_metric = metric if metric is not None else idx_params.get("metric_type", "COSINE")
        eff_mode = mode if mode is not None else srch_params.get("mode", idx_params.get("mode", "graph_rabitq4"))
        eff_nlist = int(nlist if nlist is not None else idx_params.get("nlist", 0))
        eff_nprobe = int(nprobe if nprobe is not None else srch_params.get("nprobe", 64))
        eff_ef = int(ef_search if ef_search is not None else srch_params.get("ef_search", eff_nprobe))
        eff_rerank = int(rerank_k if rerank_k is not None else srch_params.get("rerank_k", 64))
        eff_gm = int(graph_m if graph_m is not None else idx_params.get("graph_m", 0))
        eff_gefc = int(graph_ef_c if graph_ef_c is not None else idx_params.get("graph_ef_c", 96))
        eff_rmode = int(rerank_mode if rerank_mode is not None else srch_params.get("rerank_mode", 0))
        eff_p3 = enable_p3_witness if enable_p3_witness is not None else srch_params.get("enable_p3_witness", True)
        eff_threads = int(num_threads if num_threads is not None else cfg.get("num_threads", 0))
        eff_lf = load_flags if load_flags is not None else idx_params.get("load_flags")
        eff_bf = build_flags if build_flags is not None else idx_params.get("build_flags")

        self.index_prefix = str(eff_prefix)
        self.metric = str(eff_metric).upper()
        self.mode = str(eff_mode).lower()
        self.nlist = eff_nlist
        self.nprobe = eff_nprobe
        self.ef_search = eff_ef
        self.rerank_k = eff_rerank
        self.graph_m = eff_gm
        self.graph_ef_c = eff_gefc
        self.rerank_mode = eff_rmode
        self.enable_p3 = 1 if eff_p3 else 0
        self.num_threads = eff_threads
        self.load_flags = int(eff_lf) if eff_lf is not None else BV_LOAD_FLAGS.get(self.mode, 15)
        self.build_flags = int(eff_bf) if eff_bf is not None else self.load_flags
        self._lib_path = eff_lib or os.environ.get("BV_VECTORDB_LIB", "/opt/byteverity/lib/libbv_vectordb.so")

        effective_drop_old = bool(drop_old) if db_config is not None else bool(drop_old or ("drop_old" not in kwargs))
        if db_config is None and drop_old is False and eff_unix is None and eff_host is None:
            effective_drop_old = True

        self._use_server = bool(eff_unix or eff_host)
        self._unix_socket = eff_unix
        self._host = eff_host or "127.0.0.1"
        self._port = eff_port
        self._conn: Optional[_ServerConn] = (
            _ServerConn(unix_socket=self._unix_socket, host=self._host, port=self._port)
            if self._use_server
            else None
        )

        self._lib = None
        self._idx = None
        self._buf_vecs: List[np.ndarray] = []
        self._buf_ids: List[int] = []
        self._buf_labels: List[int] = []
        self._has_labels = False
        self._id_map: Optional[np.ndarray] = None
        self._prepared_filter: Optional[dict] = None
        self._last_stats: Optional[dict] = None

        if self._use_server:
            init_conn = _ServerConn(unix_socket=self._unix_socket, host=self._host, port=self._port)
            try:
                if effective_drop_old or db_config is None:
                    resp, _ = init_conn.rpc(
                        {
                            "cmd": "create",
                            "dim": self.dim,
                            "metric": self.metric,
                            "index_prefix": self.index_prefix,
                            "nlist": self.nlist,
                            "graph_m": self.graph_m,
                            "graph_ef_c": self.graph_ef_c,
                            "build_flags": self.build_flags,
                            "drop_old": 1 if (effective_drop_old or db_config is None) else 0,
                        }
                    )
                    if not resp.get("ok"):
                        raise RuntimeError(f"bv-vectordb-server create failed: {resp}")
                else:
                    health, _ = init_conn.rpc({"cmd": "health"})
                    if not health.get("ready"):
                        if os.path.exists(self.index_prefix + ".tier1.bvdb"):
                            resp, _ = init_conn.rpc(
                                {
                                    "cmd": "open",
                                    "index_prefix": self.index_prefix,
                                    "load_flags": self.load_flags,
                                }
                            )
                            if not resp.get("ok"):
                                raise RuntimeError(f"bv-vectordb-server open failed: {resp}")
                        else:
                            resp, _ = init_conn.rpc(
                                {
                                    "cmd": "create",
                                    "dim": self.dim,
                                    "metric": self.metric,
                                    "index_prefix": self.index_prefix,
                                    "nlist": self.nlist,
                                    "graph_m": self.graph_m,
                                    "graph_ef_c": self.graph_ef_c,
                                    "build_flags": self.build_flags,
                                    "drop_old": 0,
                                }
                            )
                            if not resp.get("ok"):
                                raise RuntimeError(f"bv-vectordb-server create failed: {resp}")
            finally:
                init_conn.close()
        else:
            self._ensure_c_lib()
            if effective_drop_old:
                for ext in (".tier1.bvdb", ".tier2.f32"):
                    p = self.index_prefix + ext
                    if os.path.exists(p):
                        os.unlink(p)

    def __getstate__(self) -> dict:
        state = self.__dict__.copy()
        state["_lib"] = None
        state["_idx"] = None
        return state

    def __setstate__(self, state: dict):
        self.__dict__.update(state)
        self._lib = None
        self._idx = None

    def copy_for_thread(self) -> "ByteVerityVectorDB":
        cloned = copy.copy(self)
        cloned._conn = (
            _ServerConn(unix_socket=self._unix_socket, host=self._host, port=self._port)
            if self._use_server
            else None
        )
        cloned._lib = None
        cloned._idx = None
        return cloned

    def _ensure_c_lib(self):
        if self._lib is None:
            self._lib = ctypes.CDLL(self._lib_path)
            self._bind_c_api()

    def _bind_c_api(self):
        L = self._lib
        L.bv_vdb_build_file.argtypes = [
            ctypes.POINTER(ctypes.c_float), ctypes.c_uint64, ctypes.c_uint32,
            ctypes.c_int, ctypes.POINTER(ctypes.c_int32),
            ctypes.POINTER(_BvBuildParams), ctypes.c_char_p,
        ]
        L.bv_vdb_build_file.restype = ctypes.c_int
        L.bv_vdb_open.argtypes = [ctypes.c_char_p, ctypes.c_uint32]
        L.bv_vdb_open.restype = ctypes.c_void_p
        L.bv_vdb_evict_tier2_cache.argtypes = [ctypes.c_void_p]
        L.bv_vdb_evict_tier2_cache.restype = ctypes.c_int
        L.bv_vdb_search.argtypes = [
            ctypes.c_void_p, ctypes.POINTER(ctypes.c_float), ctypes.c_uint32,
            ctypes.POINTER(_BvSearchParams), ctypes.POINTER(_BvHit), ctypes.POINTER(_BvQStats),
        ]
        L.bv_vdb_search.restype = ctypes.c_int
        L.bv_vdb_search_batch.argtypes = [
            ctypes.c_void_p, ctypes.POINTER(ctypes.c_float), ctypes.c_uint32, ctypes.c_uint32,
            ctypes.POINTER(_BvSearchParams), ctypes.POINTER(_BvHit), ctypes.POINTER(_BvQStats),
        ]
        L.bv_vdb_search_batch.restype = ctypes.c_int
        L.bv_vdb_search_filtered_label.argtypes = [
            ctypes.c_void_p, ctypes.POINTER(ctypes.c_float), ctypes.c_uint32,
            ctypes.c_int32, ctypes.c_int32, ctypes.POINTER(_BvSearchParams),
            ctypes.POINTER(_BvHit), ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(_BvQStats),
        ]
        L.bv_vdb_search_filtered_label.restype = ctypes.c_int
        L.bv_vdb_search_filtered_label_batch.argtypes = [
            ctypes.c_void_p, ctypes.POINTER(ctypes.c_float), ctypes.c_uint32, ctypes.c_uint32,
            ctypes.c_int32, ctypes.c_int32, ctypes.POINTER(_BvSearchParams),
            ctypes.POINTER(_BvHit), ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(_BvQStats),
        ]
        L.bv_vdb_search_filtered_label_batch.restype = ctypes.c_int
        L.bv_vdb_search_filtered_bitset.argtypes = [
            ctypes.c_void_p, ctypes.POINTER(ctypes.c_float), ctypes.c_uint32,
            ctypes.POINTER(ctypes.c_uint64), ctypes.c_uint64, ctypes.POINTER(_BvSearchParams),
            ctypes.POINTER(_BvHit), ctypes.POINTER(ctypes.c_uint32), ctypes.POINTER(_BvQStats),
        ]
        L.bv_vdb_search_filtered_bitset.restype = ctypes.c_int
        L.bv_vdb_get_stats.argtypes = [ctypes.c_void_p, ctypes.POINTER(_BvStats)]
        L.bv_vdb_close.argtypes = [ctypes.c_void_p]
        L.bv_vdb_version.restype = ctypes.c_char_p

    def need_normalize_cosine(self) -> bool:
        """`bv-vectordb` unit-normalizes COSINE vectors internally."""
        return False

    @contextmanager
    def init(self):
        if self._use_server:
            if self._conn is None:
                self._conn = _ServerConn(unix_socket=self._unix_socket, host=self._host, port=self._port)
            self._conn.connect()
            try:
                yield
            finally:
                self._conn.close()
        else:
            self._ensure_c_lib()
            opened_here = False
            if self._idx is None and os.path.exists(self.index_prefix + ".tier1.bvdb"):
                self._idx = self._lib.bv_vdb_open(self.index_prefix.encode("utf-8"), self.load_flags)
                opened_here = True
            try:
                yield
            finally:
                if opened_here and self._idx is not None:
                    self._lib.bv_vdb_close(self._idx)
                    self._idx = None

    def prepare_filter(self, filters: Optional[Union[Filter, dict]]):
        if filters is None:
            self._prepared_filter = None
            return
        if isinstance(filters, dict):
            self._prepared_filter = self._parse_filter(filters) if filters else None
            return
        ftype = getattr(filters, "type", None)
        if ftype == FilterOp.NonFilter:
            self._prepared_filter = None
        elif ftype == FilterOp.NumGE:
            lo = int(filters.int_value)
            self._prepared_filter = {
                "filter_type": "label_range",
                "label_lo": lo,
                "label_hi": _INT32_MAX,
            }
        elif ftype == FilterOp.StrEqual:
            code = encode_str_label(filters.label_value)
            self._prepared_filter = {
                "filter_type": "label_eq",
                "label": code,
                "label_lo": code,
                "label_hi": code,
            }
        else:
            raise ValueError(f"Unsupported VectorDBBench filter for ByteVerityVectorDB: {filters}")

    def insert_embeddings(
        self,
        embeddings: Union[Iterable[List[float]], np.ndarray],
        metadata: List[int],
        labels_data: Optional[List[str]] = None,
        tenant_labels_data: Optional[List[str]] = None,
        **kwargs,
    ) -> Tuple[int, Optional[Exception]]:
        del tenant_labels_data
        arr = np.ascontiguousarray(embeddings, dtype=np.float32)
        if arr.size == 0 and len(metadata) == 0:
            return 0, None
        if arr.ndim != 2 or arr.shape[1] != self.dim:
            return 0, ValueError(f"Expected shape (*, {self.dim}), got {arr.shape}")
        if arr.shape[0] != len(metadata):
            return 0, ValueError(f"Mismatch between embeddings ({arr.shape[0]}) and metadata ({len(metadata)})")

        ids_arr = np.ascontiguousarray(metadata, dtype=np.int32)
        legacy_labels = kwargs.get("labels")
        if legacy_labels is not None:
            lbl_arr = np.ascontiguousarray(legacy_labels, dtype=np.int32)
        elif labels_data is not None:
            if len(labels_data) != len(metadata):
                return 0, ValueError(
                    f"Mismatch between labels_data ({len(labels_data)}) and metadata ({len(metadata)})"
                )
            lbl_arr = np.ascontiguousarray([encode_str_label(s) for s in labels_data], dtype=np.int32)
        else:
            lbl_arr = ids_arr

        if self._use_server:
            payload = arr.tobytes() + ids_arr.tobytes() + lbl_arr.tobytes()
            try:
                resp, _ = self._conn.rpc(
                    {
                        "cmd": "insert",
                        "count": int(arr.shape[0]),
                        "has_ids": 1,
                        "has_labels": 1,
                    },
                    payload,
                )
            except Exception as exc:
                return 0, exc
            if not resp.get("ok"):
                return 0, RuntimeError(f"server insert failed: {resp}")
            return len(metadata), None

        self._buf_vecs.append(arr)
        self._buf_ids.extend(int(m) for m in metadata)
        self._has_labels = True
        self._buf_labels.extend(int(x) for x in lbl_arr)
        return len(metadata), None

    def optimize(self, data_size: Optional[int] = None):
        if self._use_server:
            resp, _ = self._conn.rpc(
                {
                    "cmd": "build",
                    "nlist": self.nlist,
                    "graph_m": self.graph_m,
                    "graph_ef_c": self.graph_ef_c,
                    "build_flags": self.build_flags,
                    "load_flags": self.load_flags,
                    "num_threads": self.num_threads,
                }
            )
            if not resp.get("ok"):
                raise RuntimeError(f"bv-vectordb-server build failed: {resp}")
            if data_size is not None and int(resp.get("n", -1)) != int(data_size):
                raise RuntimeError(
                    f"Indexed vector count {resp.get('n')} differs from expected data_size={data_size}"
                )
            return

        self._ensure_c_lib()
        if not self._buf_vecs:
            return
        all_vecs = np.ascontiguousarray(np.vstack(self._buf_vecs), dtype=np.float32)
        if data_size is not None and all_vecs.shape[0] != int(data_size):
            raise RuntimeError(f"Staged vector count {all_vecs.shape[0]} differs from data_size={data_size}")
        self._id_map = np.asarray(self._buf_ids, dtype=np.int64)
        lbl_arr = np.ascontiguousarray(self._buf_labels, dtype=np.int32) if self._has_labels else None
        self._buf_vecs.clear()
        self._buf_ids.clear()
        self._buf_labels.clear()

        bp = _BvBuildParams(self.nlist, self.build_flags, 42, self.num_threads, self.graph_m, self.graph_ef_c)
        lbl_ptr = lbl_arr.ctypes.data_as(ctypes.POINTER(ctypes.c_int32)) if lbl_arr is not None else None
        rc = self._lib.bv_vdb_build_file(
            all_vecs.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            all_vecs.shape[0],
            self.dim,
            BV_METRIC_MAP.get(self.metric, 1),
            lbl_ptr,
            ctypes.byref(bp),
            self.index_prefix.encode("utf-8"),
        )
        if rc != 0:
            raise RuntimeError(f"bv_vdb_build_file failed rc={rc}")
        if self._idx is not None:
            self._lib.bv_vdb_close(self._idx)
        self._idx = self._lib.bv_vdb_open(self.index_prefix.encode("utf-8"), self.load_flags)
        if not self._idx:
            raise RuntimeError("bv_vdb_open failed after build")

    def _parse_filter(self, filters: dict) -> dict:
        if "filter_type" in filters:
            return filters
        if "bitset" in filters:
            return {"filter_type": "bitset", "bitset": np.ascontiguousarray(filters["bitset"], dtype=np.uint64)}
        if "label" in filters:
            raw_v = filters["label"]
            val = encode_str_label(raw_v) if isinstance(raw_v, str) else int(raw_v)
            return {"filter_type": "label_eq", "label": val, "label_lo": val, "label_hi": val}
        if "label_ge" in filters or "label_le" in filters:
            lo = int(filters.get("label_ge", _INT32_MIN))
            hi = int(filters.get("label_le", _INT32_MAX))
            return {"filter_type": "label_range", "label_lo": lo, "label_hi": hi}
        if "id" in filters:
            lo = int(filters["id"])
            return {"filter_type": "label_range", "label_lo": lo, "label_hi": _INT32_MAX}
        raise ValueError(f"Unsupported filter specification: {filters}")

    def _resolve_filter(self, filters: Optional[dict]) -> Optional[dict]:
        if filters:
            return self._parse_filter(filters)
        return self._prepared_filter

    def search_embedding(
        self,
        query: Union[List[float], np.ndarray],
        k: int = 100,
        filters: Optional[dict] = None,
        timeout: Optional[int] = None,
        payload_profile: PayloadProfile = PayloadProfile.IDS_ONLY,
        tenant: Optional[str] = None,
    ) -> List[int]:
        del timeout, tenant
        if payload_profile != PayloadProfile.IDS_ONLY:
            raise NotImplementedError(f"{self.name} does not support payload_profile={payload_profile}")
        q = np.ascontiguousarray(query, dtype=np.float32)
        fspec = self._resolve_filter(filters)

        if self._use_server:
            if fspec is not None:
                payload = q.tobytes()
                req = {
                    "cmd": "filtered_search",
                    "k": int(k),
                    "nq": 1,
                    "mode": self.mode,
                    "nprobe": self.nprobe,
                    "ef_search": self.ef_search,
                    "rerank_k": self.rerank_k,
                    "rerank_mode": self.rerank_mode,
                    "num_threads": self.num_threads,
                    "filter_type": fspec["filter_type"],
                }
                if fspec["filter_type"] == "bitset":
                    payload += fspec["bitset"].tobytes()
                else:
                    req["label"] = fspec.get("label", 0)
                    req["label_lo"] = fspec.get("label_lo", 0)
                    req["label_hi"] = fspec.get("label_hi", 0)
                resp, b = self._conn.rpc(req, payload)
                if not resp.get("ok"):
                    raise RuntimeError(f"server filtered_search failed: {resp}")
                self._last_stats = resp
                ids = np.frombuffer(b[: int(k) * 4], dtype=np.int32)
                cnt = int(np.frombuffer(b[int(k) * 8 : int(k) * 8 + 4], dtype=np.uint32)[0])
                return [int(x) for x in ids[:cnt]]
            resp, b = self._conn.rpc(
                {
                    "cmd": "search",
                    "k": int(k),
                    "nq": 1,
                    "mode": self.mode,
                    "nprobe": self.nprobe,
                    "ef_search": self.ef_search,
                    "rerank_k": self.rerank_k,
                    "rerank_mode": self.rerank_mode,
                    "enable_p3": self.enable_p3,
                    "num_threads": self.num_threads,
                },
                q.tobytes(),
            )
            if not resp.get("ok"):
                raise RuntimeError(f"server search failed: {resp}")
            self._last_stats = resp
            ids = np.frombuffer(b[: int(k) * 4], dtype=np.int32)
            return [int(x) for x in ids]

        sp = _BvSearchParams(
            BV_MODE_MAP.get(self.mode, 3), self.nprobe, self.rerank_k,
            self.enable_p3, self.num_threads, self.ef_search, self.rerank_mode,
        )
        hits = (_BvHit * int(k))()
        st = _BvQStats()
        cnt_val = int(k)
        if fspec is not None:
            oc = ctypes.c_uint32(0)
            if fspec["filter_type"] == "bitset":
                bs = fspec["bitset"]
                rc = self._lib.bv_vdb_search_filtered_bitset(
                    self._idx, q.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), int(k),
                    bs.ctypes.data_as(ctypes.POINTER(ctypes.c_uint64)), bs.shape[0],
                    ctypes.byref(sp), hits, ctypes.byref(oc), ctypes.byref(st),
                )
            else:
                rc = self._lib.bv_vdb_search_filtered_label(
                    self._idx, q.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), int(k),
                    int(fspec["label_lo"]), int(fspec["label_hi"]),
                    ctypes.byref(sp), hits, ctypes.byref(oc), ctypes.byref(st),
                )
            cnt_val = int(oc.value)
        else:
            rc = self._lib.bv_vdb_search(
                self._idx, q.ctypes.data_as(ctypes.POINTER(ctypes.c_float)), int(k),
                ctypes.byref(sp), hits, ctypes.byref(st),
            )
        if rc != 0:
            raise RuntimeError(f"bv_vdb_search failed rc={rc}")
        self._last_stats = {
            "total_rows": int(st.total_rows),
            "clusters_scanned": int(st.clusters_scanned),
            "tier1_evals": int(st.tier1_evals),
            "tier2_evals": int(st.tier2_evals),
            "tier2_rerank_pruned": int(st.tier2_rerank_pruned),
            "p3_hits": int(st.p3_hits),
            "prefilter_used": int(st.prefilter_used),
            "elapsed_us": float(st.elapsed_us),
        }
        if self._id_map is not None:
            return [int(self._id_map[hits[i].id]) for i in range(cnt_val)]
        return [int(hits[i].id) for i in range(cnt_val)]

    def search_embeddings(
        self,
        queries: Union[List[List[float]], np.ndarray],
        k: int = 100,
        payload_profile: PayloadProfile = PayloadProfile.IDS_ONLY,
        tenant: Optional[str] = None,
    ) -> List[List[int]]:
        del tenant
        if payload_profile != PayloadProfile.IDS_ONLY:
            raise NotImplementedError(f"{self.name} does not support payload_profile={payload_profile}")
        Q = np.ascontiguousarray(queries, dtype=np.float32)
        if Q.ndim != 2 or Q.shape[1] != self.dim:
            raise ValueError(f"Expected queries shape (nq, {self.dim}), got {Q.shape}")
        nq = int(Q.shape[0])
        kk = int(k)
        fspec = self._prepared_filter

        if self._use_server:
            if fspec is not None:
                payload = Q.tobytes()
                req = {
                    "cmd": "filtered_search",
                    "k": kk,
                    "nq": nq,
                    "mode": self.mode,
                    "nprobe": self.nprobe,
                    "ef_search": self.ef_search,
                    "rerank_k": self.rerank_k,
                    "rerank_mode": self.rerank_mode,
                    "num_threads": self.num_threads,
                    "filter_type": fspec["filter_type"],
                }
                if fspec["filter_type"] == "bitset":
                    payload += fspec["bitset"].tobytes()
                else:
                    req["label"] = fspec.get("label", 0)
                    req["label_lo"] = fspec.get("label_lo", 0)
                    req["label_hi"] = fspec.get("label_hi", 0)
                resp, b = self._conn.rpc(req, payload)
                if not resp.get("ok"):
                    raise RuntimeError(f"server batch filtered_search failed: {resp}")
                self._last_stats = resp
                total = nq * kk
                ids = np.frombuffer(b[: total * 4], dtype=np.int32).reshape(nq, kk)
                cnts = np.frombuffer(b[total * 8 : total * 8 + nq * 4], dtype=np.uint32)
                return [[int(x) for x in ids[qi, : int(cnts[qi])]] for qi in range(nq)]

            resp, b = self._conn.rpc(
                {
                    "cmd": "search",
                    "k": kk,
                    "nq": nq,
                    "mode": self.mode,
                    "nprobe": self.nprobe,
                    "ef_search": self.ef_search,
                    "rerank_k": self.rerank_k,
                    "rerank_mode": self.rerank_mode,
                    "enable_p3": self.enable_p3,
                    "num_threads": self.num_threads,
                },
                Q.tobytes(),
            )
            if not resp.get("ok"):
                raise RuntimeError(f"server batch search failed: {resp}")
            self._last_stats = resp
            ids = np.frombuffer(b[: nq * kk * 4], dtype=np.int32).reshape(nq, kk)
            return ids.tolist()

        sp = _BvSearchParams(
            BV_MODE_MAP.get(self.mode, 3), self.nprobe, self.rerank_k,
            self.enable_p3, self.num_threads, self.ef_search, self.rerank_mode,
        )
        hits = (_BvHit * (nq * kk))()
        st = _BvQStats()
        if fspec is not None and fspec["filter_type"] != "bitset":
            cnts = (ctypes.c_uint32 * nq)()
            rc = self._lib.bv_vdb_search_filtered_label_batch(
                self._idx, Q.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
                nq, kk, int(fspec["label_lo"]), int(fspec["label_hi"]),
                ctypes.byref(sp), hits, cnts, ctypes.byref(st),
            )
            if rc != 0:
                raise RuntimeError(f"bv_vdb_search_filtered_label_batch failed rc={rc}")
            res: List[List[int]] = []
            for qi in range(nq):
                row = []
                for j in range(int(cnts[qi])):
                    rid = hits[qi * kk + j].id
                    row.append(int(self._id_map[rid]) if self._id_map is not None else int(rid))
                res.append(row)
            return res

        rc = self._lib.bv_vdb_search_batch(
            self._idx, Q.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),
            nq, kk, ctypes.byref(sp), hits, ctypes.byref(st),
        )
        if rc != 0:
            raise RuntimeError(f"bv_vdb_search_batch failed rc={rc}")
        self._last_stats = {
            "total_rows": int(st.total_rows),
            "tier2_evals": int(st.tier2_evals),
            "tier2_rerank_pruned": int(st.tier2_rerank_pruned),
            "p3_hits": int(st.p3_hits),
            "elapsed_us": float(st.elapsed_us),
        }
        out: List[List[int]] = []
        for qi in range(nq):
            row = []
            for j in range(kk):
                rid = hits[qi * kk + j].id
                row.append(int(self._id_map[rid]) if self._id_map is not None else int(rid))
            out.append(row)
        return out

    def batch_search(self, queries: np.ndarray, k: int = 10) -> np.ndarray:
        rows = self.search_embeddings(queries, k=k)
        return np.asarray(rows, dtype=np.int32)

    def memory_stats(self) -> Tuple[int, int]:
        if self._use_server:
            resp, _ = self._conn.rpc({"cmd": "stats"})
            return int(resp.get("tier1_total_bytes", 0)), int(resp.get("tier2_disk_bytes", 0))
        s = _BvStats()
        if self._idx:
            self._lib.bv_vdb_get_stats(self._idx, ctypes.byref(s))
        return int(s.tier1_total_bytes), int(s.tier2_disk_bytes)

    def version(self) -> str:
        if self._use_server:
            resp, _ = self._conn.rpc({"cmd": "health"})
            return str(resp.get("version", "unknown"))
        self._ensure_c_lib()
        return self._lib.bv_vdb_version().decode("utf-8")

    def close(self):
        if self._conn is not None:
            self._conn.close()
        if self._idx is not None:
            self._lib.bv_vdb_close(self._idx)
            self._idx = None


ByteVerityFastPassVectorDB = ByteVerityVectorDB

__all__ = [
    "ByteVerityConfig",
    "ByteVerityExactConfig",
    "ByteVerityFastPassVectorDB",
    "ByteVerityGraphRaBitQ4Config",
    "ByteVerityIndexConfig",
    "ByteVerityRaBitQ1Config",
    "ByteVerityRaBitQ4Config",
    "ByteVerityVectorDB",
    "encode_str_label",
]
