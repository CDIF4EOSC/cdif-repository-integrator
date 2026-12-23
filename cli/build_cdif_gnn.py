#!/usr/bin/env python3
"""
Resumable streaming/sharded GNN index builder for large RDF N-Triples files
(e.g. 450 GB /nas/slava/cdif.nt).

Processes records in streaming shards (default 20,000 records/shard):
  1. Stream N-Triples from exact byte offset (low RAM, <2 GB)
  2. Embed shard in parallel via Ollama
  3. Run sparse APPNP GNN message passing (RDF edges + tiled semantic k-NN)
  4. Upsert shard to Qdrant (appending) + update gnn_index_meta so it is
     immediately queryable while indexing continues
  5. Save checkpoint JSON ({output_dir}/{index_name}.checkpoint.json) for pause/resume
"""

import argparse
import gzip
import html
import json
import os
import re
import sys
import time
import uuid
from collections import OrderedDict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Tuple

import numpy as np
import requests
from requests.adapters import HTTPAdapter

NT_LINE_RE = re.compile(
    r'^\s*(<[^>]+>|_:[A-Za-z0-9_.-]+)\s+<([^>]+)>\s+(.+?)\s*\.\s*$'
)
LITERAL_RE = re.compile(r'^"((?:[^"\\]|\\.)*)"(?:@[a-zA-Z-]+|\^\^<[^>]+>)?$')

VARIABLE_TYPES = {
    "InstanceVariable",
    "PropertyValue",
    "RepresentedVariable",
    "Variable",
    "StatisticalVariable",
    "Field",
}


def make_session(pool_size: int = 32) -> requests.Session:
    s = requests.Session()
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    return s


def short_pred(uri: str) -> str:
    if "#" in uri:
        return uri.rsplit("#", 1)[-1]
    return uri.rstrip("/").rsplit("/", 1)[-1]


def clean_term(term: str) -> Tuple[str, bool]:
    term = term.strip()
    if term.startswith("<") and term.endswith(">"):
        return term[1:-1], True
    if term.startswith("_:"):
        return term, True
    m = LITERAL_RE.match(term)
    if m:
        val = m.group(1).replace('\\"', '"').replace("\\n", " ").replace("\\t", " ").replace("\\\\", "\\")
        return html.unescape(val), False
    return term, False


def _finalize_shard(
    records: "OrderedDict[str, Dict[str, Any]]",
    only_variables: bool,
    start_seq_idx: int,
) -> List[Dict[str, Any]]:
    # Build reverse index: target_node -> list of (parent_subj, pred)
    incoming: Dict[str, List[Tuple[str, str]]] = {}
    for p_subj, p_rec in records.items():
        for tr in p_rec["triples"]:
            obj = tr["object"]
            if obj in records and obj != p_subj:
                incoming.setdefault(obj, []).append((p_subj, tr["predicate"]))

    out = []
    for subj, rec in records.items():
        if only_variables:
            if not rec["is_var"]:
                continue
        elif rec["is_bnode"]:
            if not (rec["name"] or rec["description"] or rec["is_var"] or rec["literals"]):
                continue

        merged_triples = list(rec["triples"])
        merged_literals = list(rec["literals"])
        unit = rec.get("unit") or ""
        valid_at = rec.get("valid_at")
        parent_names: List[str] = []
        parent_ids: List[str] = []

        # 1. Expand 1-hop outgoing linked nodes (e.g. unitOfMeasure, hasPhysicalMapping, hasValueDomain)
        for target in rec["links"]:
            child = records.get(target)
            if not child or child["is_var"]:
                continue
            if child.get("unit") and not unit:
                unit = child["unit"]
            for tr in child["triples"]:
                if len(merged_triples) < 64:
                    merged_triples.append(tr)
            for lit in child["literals"]:
                if len(merged_literals) < 24:
                    merged_literals.append(lit)

        # 2. Attach incoming parent Dataset / DataDownload context
        for p_subj, p_pred in incoming.get(subj, [])[:4]:
            parent = records.get(p_subj)
            if not parent:
                continue
            if not parent["is_bnode"]:
                parent_ids.append(p_subj)
            if parent.get("name"):
                parent_names.append(parent["name"])
            if not valid_at and parent.get("valid_at"):
                valid_at = parent["valid_at"]
            if len(merged_triples) < 64:
                merged_triples.append({"subject": p_subj, "predicate": p_pred, "object": subj})

        dtype = rec.get("data_type") or "xsd:string"
        if not any(tr.get("predicate") in ("dataType", "physicalDataType") for tr in merged_triples):
            merged_triples.append({"subject": subj, "predicate": "dataType", "object": dtype})

        http_parents = [u for u in dict.fromkeys(parent_ids) if u.startswith(("http://", "https://"))]
        dataset_id = http_parents[0] if http_parents else (subj if subj.startswith(("http://", "https://")) else "")

        parts = []
        if rec["name"]:
            parts.append(f"Name: {rec['name']}")
        if rec["types"]:
            parts.append(f"Type: {', '.join(sorted(set(rec['types'])))}")
        if unit:
            parts.append(f"Unit: {unit}")
        if rec["description"]:
            parts.append(f"Description: {rec['description']}")
        parts.append(f"DataType: {dtype}")
        if parent_names:
            parts.append(f"Dataset: {'; '.join(dict.fromkeys(parent_names))[:300]}")
        if merged_literals:
            parts.append(" | ".join(dict.fromkeys(merged_literals))[:1000])
        if not parts:
            parts.append(subj)
        text = "\n".join(parts)[:2400]
        out.append({
            "doc_id": subj,
            "dataset_id": dataset_id,
            "variable_name": rec["name"] or subj.rsplit("#", 1)[-1],
            "data_type": dtype,
            "parent_docs": list(dict.fromkeys(parent_ids)),
            "node_types": sorted(set(rec["types"])),
            "unit": unit or None,
            "batch_id": 0,
            "chunk_idx": start_seq_idx + len(out),
            "start_char": 0,
            "end_char": len(text),
            "text": text,
            "valid_at": valid_at,
            "triples": merged_triples,
            "_links": list(rec["links"]) + parent_ids,
            "_batch_url": dataset_id or (parent_ids[0] if parent_ids else subj),
        })
    return out


def iter_record_shards(
    path: Path,
    shard_size: int = 20000,
    only_variables: bool = False,
    start_byte_offset: int = 0,
    start_line: int = 0,
    start_seq_idx: int = 0,
    max_buffered: int = 1_000_000,
) -> Iterator[Tuple[List[Dict[str, Any]], int, int]]:
    """
    Yield (shard_records, byte_offset, lines_in_shard) one shard at a time.
    Uses binary file reading for uncompressed .nt so f.seek(byte_offset) is O(1).
    """
    is_gz = str(path).endswith(".gz")
    records: "OrderedDict[str, Dict[str, Any]]" = OrderedDict()
    var_count = 0
    lines_in_shard = 0
    seq_idx = start_seq_idx

    if is_gz:
        f = gzip.open(path, "rt", encoding="utf-8", errors="replace")
        if start_line > 0:
            for _ in range(start_line):
                if not f.readline():
                    break
    else:
        f = open(path, "rb")
        if start_byte_offset > 0:
            f.seek(start_byte_offset)

    try:
        while True:
            raw_line = f.readline()
            if not raw_line:
                break
            lines_in_shard += 1
            if lines_in_shard % 1_000_000 == 0:
                gb_pos = (0 if is_gz else f.tell()) / (1024 ** 3)
                print(
                    f"  [SCAN] lines={lines_in_shard:,}, buffered={len(records):,}, vars={var_count:,}, offset={gb_pos:.2f} GB",
                    flush=True,
                )
            line = raw_line if is_gz else raw_line.decode("utf-8", errors="replace")
            if not line or line[0] == "#":
                continue
            m = NT_LINE_RE.match(line)
            if not m:
                continue
            subj_raw, pred_uri, obj_raw = m.group(1), m.group(2), m.group(3)
            is_bnode = subj_raw.startswith("_:")
            subj = subj_raw[1:-1] if subj_raw.startswith("<") else subj_raw

            if subj not in records:
                # Flush shard when full (or cap total buffered subjects to stay within --ram budget)
                buf_cap = max(shard_size * 5, max_buffered)
                count_now = var_count if only_variables else len(records)
                if count_now >= shard_size or (only_variables and len(records) >= buf_cap):
                    shard = _finalize_shard(records, only_variables, seq_idx)
                    byte_pos = 0 if is_gz else f.tell() - len(raw_line)
                    if not is_gz:
                        f.seek(byte_pos)
                    if shard:
                        yield shard, byte_pos, lines_in_shard - 1
                        seq_idx += len(shard)
                    records.clear()
                    var_count = 0
                    lines_in_shard = 0
                    # Re-read this line on next iteration if uncompressed, else process now
                    if not is_gz:
                        continue
                records[subj] = {
                    "doc_id": subj,
                    "is_bnode": is_bnode,
                    "is_var": False,
                    "triples": [],
                    "links": set(),
                    "literals": [],
                    "name": "",
                    "description": "",
                    "unit": "",
                    "types": [],
                    "valid_at": None,
                }

            rec = records[subj]
            obj_val, is_ref = clean_term(obj_raw)
            p_short = short_pred(pred_uri)

            if len(rec["triples"]) < 24:
                rec["triples"].append({"subject": subj, "predicate": p_short, "object": obj_val})

            if is_ref:
                if p_short == "type":
                    t_short = short_pred(obj_val)
                    rec["types"].append(t_short)
                    if t_short in VARIABLE_TYPES and not rec["is_var"]:
                        rec["is_var"] = True
                        var_count += 1
                else:
                    rec["links"].add(obj_val)
            else:
                if p_short in ("name", "title", "label", "identifier") and not rec["name"]:
                    rec["name"] = obj_val[:200]
                elif p_short in ("description", "abstract", "comment", "definition") and not rec["description"]:
                    rec["description"] = obj_val[:600]
                elif p_short in ("unitText", "unitCode", "unitOfMeasure", "hasUnitOfMeasure", "unit") and not rec["unit"]:
                    rec["unit"] = obj_val[:120]
                elif p_short in ("physicalDataType", "dataType") and not rec.get("data_type"):
                    rec["data_type"] = obj_val[:80]
                elif p_short in ("dateModified", "datePublished", "dateCreated") and not rec["valid_at"]:
                    rec["valid_at"] = obj_val
                if len(rec["literals"]) < 14:
                    rec["literals"].append(f"{p_short}: {obj_val[:200]}")

        if records:
            shard = _finalize_shard(records, only_variables, seq_idx)
            if shard:
                byte_pos = 0 if is_gz else f.tell()
                yield shard, byte_pos, lines_in_shard
    finally:
        f.close()


_FASTEMBED_MODEL = None


def _get_fastembed_model(model_name: str, cuda: bool = True):
    global _FASTEMBED_MODEL
    if _FASTEMBED_MODEL is None:
        from fastembed import TextEmbedding
        providers = ["CUDAExecutionProvider", "CPUExecutionProvider"] if cuda else ["CPUExecutionProvider"]
        _FASTEMBED_MODEL = TextEmbedding(model_name=model_name, providers=providers)
    return _FASTEMBED_MODEL


def _pure_variable_text(rec: Dict[str, Any]) -> str:
    """Build pure concept text (Name + Unit + Description + DataType, excluding Dataset context)."""
    keep = []
    for line in (rec.get("text") or "").splitlines():
        if line.startswith(("Name:", "Unit:", "Description:", "DataType:")):
            keep.append(line)
    if not keep:
        keep.append(f"Name: {rec.get('variable_name') or rec.get('doc_id') or ''}")
    return "\n".join(keep)


def embed_records_fastembed(
    records: List[Dict[str, Any]],
    model_name: str = "nomic-ai/nomic-embed-text-v1.5",
    batch_size: int = 256,
    cuda: bool = True,
) -> np.ndarray:
    model = _get_fastembed_model(model_name, cuda=cuda)
    total = len(records)
    texts = [f"search_document: {_pure_variable_text(r)}" for r in records]
    t0 = time.perf_counter()
    vecs = []
    for i, v in enumerate(model.embed(texts, batch_size=batch_size), 1):
        vecs.append(v)
        if i % (batch_size * 10) == 0 or i == total:
            elapsed = max(time.perf_counter() - t0, 1e-6)
            print(f"    Embedded {i:,}/{total:,} ({i/elapsed:.1f} rec/s) [fastembed-gpu]", flush=True)
    return np.asarray(vecs, dtype=np.float32)


def embed_records(
    session: requests.Session,
    records: List[Dict[str, Any]],
    ollama_url: str,
    embed_model: str,
    batch_size: int = 128,
    workers: int = 4,
) -> np.ndarray:
    total = len(records)
    batches = [records[start : start + batch_size] for start in range(0, total, batch_size)]
    results: List[Optional[np.ndarray]] = [None] * len(batches)
    done_count = 0
    t0 = time.perf_counter()

    def _embed_one(idx_and_batch):
        b_idx, batch = idx_and_batch
        texts = [
            f"search_document: {r['text']}" if "nomic-embed" in embed_model else r["text"]
            for r in batch
        ]
        r = session.post(
            f"{ollama_url.rstrip('/')}/api/embed",
            json={"model": embed_model, "input": texts},
            timeout=180,
        )
        r.raise_for_status()
        embs = r.json().get("embeddings", [])
        if len(embs) != len(batch):
            raise RuntimeError(f"Expected {len(batch)} embeddings, got {len(embs)}")
        return b_idx, np.asarray(embs, dtype=np.float32)

    with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
        for b_idx, arr in ex.map(_embed_one, enumerate(batches)):
            results[b_idx] = arr
            done_count += arr.shape[0]
            if done_count % (batch_size * 10) < batch_size or done_count == total:
                elapsed = max(time.perf_counter() - t0, 1e-6)
                print(
                    f"    Embedded {done_count:,}/{total:,} ({done_count/elapsed:.1f} rec/s)",
                    flush=True,
                )

    return np.vstack(results)


def build_gnn_embeddings_sparse(
    H0_raw: np.ndarray,
    records: List[Dict[str, Any]],
    layers: int = 2,
    alpha: float = 0.5,
    knn: int = 5,
    rdf_weight: float = 1.0,
    sem_weight: float = 0.6,
    sem_threshold: float = 0.5,
    block_size: int = 1024,
) -> Tuple[np.ndarray, Dict[str, Any]]:
    n = len(records)
    norms = np.linalg.norm(H0_raw, axis=1, keepdims=True)
    H0 = H0_raw / np.where(norms == 0, 1.0, norms)

    src_parts: List[np.ndarray] = [np.arange(n, dtype=np.int32)]
    dst_parts: List[np.ndarray] = [np.arange(n, dtype=np.int32)]
    w_parts: List[np.ndarray] = [np.ones(n, dtype=np.float32)]

    id_to_idx = {r["doc_id"]: i for i, r in enumerate(records)}
    rdf_src, rdf_dst = [], []
    for i, r in enumerate(records):
        for target in r.get("_links") or []:
            j = id_to_idx.get(target)
            if j is not None and j != i:
                rdf_src.append(i)
                rdf_dst.append(j)
    rdf_edges = len(rdf_src)
    if rdf_edges > 0:
        rs = np.asarray(rdf_src, dtype=np.int32)
        rd = np.asarray(rdf_dst, dtype=np.int32)
        rw = np.full(rdf_edges, rdf_weight, dtype=np.float32)
        src_parts.extend([rs, rd])
        dst_parts.extend([rd, rs])
        w_parts.extend([rw, rw])

    k = min(knn, max(0, n - 1))
    sem_edges = 0
    if k > 0:
        for b0 in range(0, n, block_size):
            b1 = min(b0 + block_size, n)
            sims = H0[b0:b1] @ H0.T
            rows = np.arange(b1 - b0)
            sims[rows, b0 + rows] = -1.0
            top_idx = np.argpartition(sims, -k, axis=1)[:, -k:]
            top_vals = np.take_along_axis(sims, top_idx, axis=1)
            mask = top_vals >= sem_threshold
            if np.any(mask):
                r_local, _ = np.where(mask)
                s_nodes = (b0 + r_local).astype(np.int32)
                d_nodes = top_idx[mask].astype(np.int32)
                ew = (sem_weight * top_vals[mask]).astype(np.float32)
                sem_edges += len(s_nodes)
                src_parts.extend([s_nodes, d_nodes])
                dst_parts.extend([d_nodes, s_nodes])
                w_parts.extend([ew, ew])

    src = np.concatenate(src_parts)
    dst = np.concatenate(dst_parts)
    w = np.concatenate(w_parts)

    deg = np.bincount(src, weights=w, minlength=n).astype(np.float32)
    inv_sqrt_deg = np.where(deg > 0, 1.0 / np.sqrt(deg), 0.0)
    w_hat = (w * inv_sqrt_deg[src] * inv_sqrt_deg[dst]).astype(np.float32)

    H = H0.copy()
    edge_chunk = 100_000
    for _ in range(max(0, layers)):
        H_agg = np.zeros_like(H)
        for e0 in range(0, len(src), edge_chunk):
            e1 = min(e0 + edge_chunk, len(src))
            np.add.at(H_agg, src[e0:e1], H[dst[e0:e1]] * w_hat[e0:e1, None])
        H = (1.0 - alpha) * H_agg + alpha * H0

    out_norms = np.linalg.norm(H, axis=1, keepdims=True)
    H = H / np.where(out_norms == 0, 1.0, out_norms)

    return H, {
        "nodes": n,
        "rdf_edges": rdf_edges,
        "sem_edges": sem_edges,
        "total_edges": rdf_edges + sem_edges,
        "layers": layers,
        "alpha": alpha,
        "knn": knn,
    }


def qdrant_ensure_collections(
    session: requests.Session,
    qdrant_url: str,
    dim: int,
    collection: str = "gnn_vectors",
    meta_collection: str = "gnn_index_meta",
) -> None:
    qurl = qdrant_url.rstrip("/")
    if session.get(f"{qurl}/collections/{meta_collection}", timeout=10).status_code == 404:
        session.put(
            f"{qurl}/collections/{meta_collection}",
            json={"vectors": {"size": 1, "distance": "Cosine"}},
            timeout=15,
        ).raise_for_status()

    if session.get(f"{qurl}/collections/{collection}", timeout=10).status_code == 404:
        session.put(
            f"{qurl}/collections/{collection}",
            json={
                "vectors": {
                    "gnn": {"size": dim, "distance": "Cosine"},
                    "raw": {"size": dim, "distance": "Cosine"},
                }
            },
            timeout=15,
        ).raise_for_status()
        for field in ("index_name", "doc_id", "node_types"):
            session.put(
                f"{qurl}/collections/{collection}/index",
                json={"field_name": field, "field_schema": "keyword"},
                timeout=15,
            )


def qdrant_clear_index(
    session: requests.Session,
    qdrant_url: str,
    index_name: str,
    collection: str = "gnn_vectors",
) -> None:
    qurl = qdrant_url.rstrip("/")
    session.post(
        f"{qurl}/collections/{collection}/points/delete?wait=true",
        json={"filter": {"must": [{"key": "index_name", "match": {"value": index_name}}]}},
        timeout=60,
    ).raise_for_status()


def qdrant_upsert_shard(
    session: requests.Session,
    qdrant_url: str,
    index_name: str,
    H_gnn: np.ndarray,
    H_raw: np.ndarray,
    records: List[Dict[str, Any]],
    embed_model: str,
    source_path: str,
    cumulative_stats: Dict[str, Any],
    workers: int = 8,
    collection: str = "gnn_vectors",
    meta_collection: str = "gnn_index_meta",
) -> None:
    qurl = qdrant_url.rstrip("/")
    dim = int(H_gnn.shape[1])
    batch_size = 512
    ranges = [(s, min(s + batch_size, len(records))) for s in range(0, len(records), batch_size)]

    H_gnn_clean = np.nan_to_num(H_gnn, nan=0.0, posinf=0.0, neginf=0.0)
    H_raw_clean = np.nan_to_num(H_raw, nan=0.0, posinf=0.0, neginf=0.0)

    def _put_batch(rng):
        start, end = rng
        pts = []
        for i in range(start, end):
            pl = {k: v for k, v in records[i].items() if k != "_links"}
            seq_i = pl["chunk_idx"]
            pl["index_name"] = index_name
            pl["_seq_idx"] = seq_i
            pts.append({
                "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"gnn:{index_name}:{seq_i}")),
                "vector": {"gnn": H_gnn_clean[i].tolist(), "raw": H_raw_clean[i].tolist()},
                "payload": pl,
            })
        r = session.put(
            f"{qurl}/collections/{collection}/points?wait=false",
            json={"points": pts},
            timeout=120,
        )
        if not r.ok:
            raise RuntimeError(f"Qdrant upsert {r.status_code}: {r.text[:300]}")

    with ThreadPoolExecutor(max_workers=min(8, max(1, workers))) as ex:
        list(ex.map(_put_batch, ranges))

    meta_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"meta:{index_name}"))
    session.put(
        f"{qurl}/collections/{meta_collection}/points?wait=true",
        json={
            "points": [{
                "id": meta_id,
                "vector": [0.0],
                "payload": {
                    "index_name": index_name,
                    "embed_model": embed_model,
                    "croissant_url": f"file://{source_path}",
                    "g_stats": cumulative_stats,
                    "vector_dim": dim,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                },
            }]
        },
        timeout=15,
    ).raise_for_status()


def main():
    p = argparse.ArgumentParser(description="Resumable streaming/sharded GNN index builder for CDIF N-Triples")
    p.add_argument("--input", default="/nas/slava/cdif.nt", help="Input .nt or .nt.gz file")
    p.add_argument("--output-dir", default="/nas/slava/gnn", help="Directory for checkpoints (and optional shard .npz)")
    p.add_argument("--index-name", default="cdif", help="Target GNN index name in Qdrant")
    p.add_argument("--shard-size", type=int, default=20000, help="Records per streaming shard (default: 20000)")
    p.add_argument("--max-shards", type=int, default=0, help="Stop after N shards in this run (0 = until EOF)")
    p.add_argument("--only-variables", action="store_true", help="Index only variable nodes (InstanceVariable, PropertyValue, etc.)")
    p.add_argument("--embed-backend", choices=("fastembed", "ollama"), default="fastembed", help="Embedding backend (default: fastembed on local GPU)")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST") or os.environ.get("OLLAMA_EMBED_URL", "http://10.147.18.24:11434"), help="Ollama base URL (or set OLLAMA_HOST env var)")
    p.add_argument("--embed-model", default=os.environ.get("GNN_EMBED_MODEL", "nomic-ai/nomic-embed-text-v1.5"))
    p.add_argument("--batch-size", type=int, default=256)
    p.add_argument("--workers", type=int, default=24, help="Parallel embedding/upsert streams (default: 24)")
    p.add_argument("--gnn-layers", type=int, default=2)
    p.add_argument("--gnn-alpha", type=float, default=0.5)
    p.add_argument("--knn", type=int, default=5)
    p.add_argument("--qdrant-url", default=os.environ.get("QDRANT_URL", "http://localhost:6333"))
    p.add_argument("--save-npz", action="store_true", help="Also save per-shard .npz files to --output-dir")
    p.add_argument("--ram", type=float, default=4.0, help="RAM budget in GB for buffering RDF subjects during scanning (default: 4.0)")
    p.add_argument("--reset", action="store_true", help="Ignore existing checkpoint and clear Qdrant index before starting")
    args = p.parse_args()

    in_path = Path(args.input)
    if not in_path.exists():
        print(f"ERROR: Input file not found: {in_path}", file=sys.stderr)
        sys.exit(1)

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = out_dir / f"{args.index_name}.checkpoint.json"

    ckpt: Dict[str, Any] = {
        "index_name": args.index_name,
        "input": str(in_path),
        "byte_offset": 0,
        "total_lines": 0,
        "total_records": 0,
        "total_rdf_edges": 0,
        "total_sem_edges": 0,
        "shards_done": 0,
    }
    if ckpt_path.exists() and not args.reset:
        ckpt = json.loads(ckpt_path.read_text(encoding="utf-8"))
        print(
            f"[RESUME] Loaded checkpoint {ckpt_path}: "
            f"shards={ckpt['shards_done']}, records={ckpt['total_records']:,}, "
            f"byte_offset={ckpt['byte_offset']:,}",
            flush=True,
        )

    session = make_session(pool_size=max(32, args.workers * 4))
    session = make_session(pool_size=max(64, args.workers * 4))
    qdrant_ready = False
    shards_this_run = 0
    t_run = time.perf_counter()

    max_buffered = max(args.shard_size * 5, int(max(0.5, args.ram) * 250_000))
    for shard_records, next_byte_offset, lines_in_shard in iter_record_shards(
        in_path,
        shard_size=args.shard_size,
        only_variables=args.only_variables,
        start_byte_offset=ckpt["byte_offset"],
        start_line=ckpt["total_lines"],
        start_seq_idx=ckpt["total_records"],
        max_buffered=max_buffered,
    ):
        shard_num = ckpt["shards_done"]
        t_s = time.perf_counter()
        print(
            f"\n[Shard {shard_num}] Parsed {len(shard_records):,} records ({lines_in_shard:,} lines)",
            flush=True,
        )

        if args.embed_backend == "fastembed":
            H_raw = embed_records_fastembed(
                shard_records, model_name=args.embed_model, batch_size=args.batch_size, cuda=True,
            )
            meta_embed_model = "nomic-embed-text" if "nomic-embed-text" in args.embed_model else args.embed_model
        else:
            H_raw = embed_records(
                session, shard_records, args.ollama_url, args.embed_model,
                batch_size=args.batch_size, workers=args.workers,
            )
            meta_embed_model = args.embed_model
        t_gnn = time.perf_counter()
        H_gnn, g_stats = build_gnn_embeddings_sparse(
            H_raw, shard_records, layers=args.gnn_layers, alpha=args.gnn_alpha, knn=args.knn,
        )
        gnn_s = time.perf_counter() - t_gnn

        ckpt["total_records"] += len(shard_records)
        ckpt["total_lines"] += lines_in_shard
        ckpt["byte_offset"] = next_byte_offset
        ckpt["total_rdf_edges"] += g_stats["rdf_edges"]
        ckpt["total_sem_edges"] += g_stats["sem_edges"]
        ckpt["shards_done"] += 1
        ckpt["updated_at"] = datetime.now(timezone.utc).isoformat()

        cum_stats = {
            "nodes": ckpt["total_records"],
            "rdf_edges": ckpt["total_rdf_edges"],
            "sem_edges": ckpt["total_sem_edges"],
            "total_edges": ckpt["total_rdf_edges"] + ckpt["total_sem_edges"],
            "shards": ckpt["shards_done"],
            "layers": args.gnn_layers,
            "alpha": args.gnn_alpha,
            "knn": args.knn,
        }

        if args.qdrant_url:
            if not qdrant_ready:
                qdrant_ensure_collections(session, args.qdrant_url, dim=int(H_gnn.shape[1]))
                if args.reset and shard_num == 0:
                    qdrant_clear_index(session, args.qdrant_url, args.index_name)
                qdrant_ready = True
            t_q = time.perf_counter()
            qdrant_upsert_shard(
                session, args.qdrant_url, args.index_name, H_gnn, H_raw,
                shard_records, meta_embed_model, str(in_path), cum_stats,
                workers=args.workers,
            )
            q_s = time.perf_counter() - t_q
            print(
                f"  GNN={gnn_s:.2f}s | Qdrant upsert={q_s:.2f}s | "
                f"Total indexed={ckpt['total_records']:,} (shard took {time.perf_counter()-t_s:.1f}s)",
                flush=True,
            )

        if args.save_npz:
            np.savez(out_dir / f"{args.index_name}_shard_{shard_num:05d}.npz", H_gnn=H_gnn, H_raw=H_raw)

        ckpt_path.write_text(json.dumps(ckpt, indent=2), encoding="utf-8")
        shards_this_run += 1
        if args.max_shards > 0 and shards_this_run >= args.max_shards:
            print(f"\nReached --max-shards={args.max_shards}. Checkpoint saved at {ckpt_path}.", flush=True)
            break

    print(
        f"\nRUN COMPLETE in {time.perf_counter() - t_run:.1f}s | "
        f"shards_done={ckpt['shards_done']} | total_records={ckpt['total_records']:,} | "
        f"byte_offset={ckpt['byte_offset']:,}"
    )


if __name__ == "__main__":
    main()
