#!/usr/bin/env python3
"""
Dataset Discovery by Variable Profile ("Find Similar Datasets").

Pools the H_gnn vectors of all columns/variables in an input dataset (CSV/TSV URL,
CDIF JSON-LD, or text passage) into a single normalized dataset fingerprint, then
pools H_gnn vectors per dataset in `codata/cdif-leppard` (or local HF weights) to
find other datasets measuring the same scientific phenomena—even when their titles
and abstracts use completely different wording.

Examples:
  python3 cli/cdif-discovery.py \
    --hf-repo codata/cdif-leppard \
    --dataset-url "https://raw.githubusercontent.com/EvidenceN/DataSets/refs/heads/master/Life%20Expectancy%20Data.csv" \
    --top-k 10

  python3 cli/cdif-discovery.py \
    --hf-repo codata/cdif-leppard \
    --cdif "https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5W-M3Q3&format=cdif" \
    --top-k 10
"""

import argparse
import importlib.util
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

# Load helpers from sibling cdif-explorer.py and es_to_gnn.py
_CLI_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_CLI_DIR))

from es_to_gnn import (
    _pure_variable_text,
    build_gnn,
    embed_fastembed,
    fetch_cdif_variables,
    make_session,
)

_spec = importlib.util.spec_from_file_location("cdif_explorer", _CLI_DIR / "cdif-explorer.py")
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
load_hf_weights = _mod.load_hf_weights
embed_texts_local = _mod.embed_texts_local
fetch_dataset_url_variables = _mod.fetch_dataset_url_variables


def pool_reference_datasets(
    H_gnn: np.ndarray,
    ref_meta: Any,
    min_vars: int = 2,
    exclude_dataset: str = "",
) -> Tuple[np.ndarray, List[Dict[str, Any]]]:
    """Mean-pool H_gnn vectors per dataset_id into L2-normalized dataset fingerprints."""
    ds_ids = ref_meta.col_list("dataset_id")
    ds_names = ref_meta.col_list("dataset_name")
    var_names = ref_meta.col_list("variable_name")
    node_types = ref_meta.col_list("node_types")

    ds_to_idx: Dict[str, int] = {}
    ds_info: List[Dict[str, Any]] = []
    row_indices: List[int] = []
    ds_indices: List[int] = []

    excl = (exclude_dataset or "").strip().rstrip("/")

    for i, (did, dname, vname, nt) in enumerate(zip(ds_ids, ds_names, var_names, node_types)):
        if not did or not isinstance(did, str) or not did.startswith(("http://", "https://")):
            continue
        if nt and "InstanceVariable" not in nt:
            continue
        if excl and did.strip().rstrip("/") == excl:
            continue
        d_idx = ds_to_idx.get(did)
        if d_idx is None:
            d_idx = len(ds_info)
            ds_to_idx[did] = d_idx
            ds_info.append({
                "dataset_id": did,
                "dataset_name": (dname or "").strip(),
                "var_count": 0,
                "sample_vars": [],
            })
        info = ds_info[d_idx]
        info["var_count"] += 1
        if vname and len(info["sample_vars"]) < 8 and vname not in info["sample_vars"]:
            info["sample_vars"].append(vname)
        if not info["dataset_name"] and dname:
            info["dataset_name"] = dname.strip()
        row_indices.append(i)
        ds_indices.append(d_idx)

    if not ds_info:
        return np.zeros((0, 0), dtype=np.float32), []

    dim = H_gnn.shape[1]
    sums = np.zeros((len(ds_info), dim), dtype=np.float32)
    row_arr = np.asarray(row_indices, dtype=np.int64)
    ds_arr = np.asarray(ds_indices, dtype=np.int64)

    # Chunked vectorized scatter-add to keep peak RAM low
    for start in range(0, len(row_arr), 100_000):
        r_sl = row_arr[start : start + 100_000]
        d_sl = ds_arr[start : start + 100_000]
        np.add.at(sums, d_sl, H_gnn[r_sl])

    # Filter datasets with >= min_vars and L2-normalize each dataset fingerprint
    keep = [idx for idx, info in enumerate(ds_info) if info["var_count"] >= min_vars]
    if not keep:
        return np.zeros((0, 0), dtype=np.float32), []

    keep_arr = np.asarray(keep, dtype=np.int64)
    fp = sums[keep_arr]
    norms = np.linalg.norm(fp, axis=1, keepdims=True)
    fp = fp / np.where(norms == 0, 1.0, norms)
    kept_info = [ds_info[i] for i in keep]
    return fp, kept_info


def maxsim_reference_datasets(
    H_ref: np.ndarray,
    ref_meta: Any,
    Q_vecs: np.ndarray,
    query_var_names: List[str],
    min_vars: int = 2,
    exclude_dataset: str = "",
    top_k: int = 10,
) -> Tuple[List[Dict[str, Any]], int]:
    """
    ColBERT-style MaxSim scoring: for each query variable q_i, find the best-matching
    variable in each dataset D, then average those max similarities.
    """
    ds_ids = ref_meta.col_list("dataset_id")
    ds_names = ref_meta.col_list("dataset_name")
    var_names = ref_meta.col_list("variable_name")
    node_types = ref_meta.col_list("node_types")

    ds_to_idx: Dict[str, int] = {}
    ds_info: List[Dict[str, Any]] = []
    row_indices: List[int] = []
    ds_indices: List[int] = []
    excl = (exclude_dataset or "").strip().rstrip("/")

    for i, (did, dname, vname, nt) in enumerate(zip(ds_ids, ds_names, var_names, node_types)):
        if not did or not isinstance(did, str) or not did.startswith(("http://", "https://")):
            continue
        if nt and "InstanceVariable" not in nt:
            continue
        if excl and did.strip().rstrip("/") == excl:
            continue
        d_idx = ds_to_idx.get(did)
        if d_idx is None:
            d_idx = len(ds_info)
            ds_to_idx[did] = d_idx
            ds_info.append({
                "dataset_id": did,
                "dataset_name": (dname or "").strip(),
                "var_count": 0,
                "sample_vars": [],
            })
        info = ds_info[d_idx]
        info["var_count"] += 1
        if vname and len(info["sample_vars"]) < 8 and vname not in info["sample_vars"]:
            info["sample_vars"].append(vname)
        if not info["dataset_name"] and dname:
            info["dataset_name"] = dname.strip()
        row_indices.append(i)
        ds_indices.append(d_idx)

    if not ds_info:
        return [], 0

    n_ds = len(ds_info)
    n_q = Q_vecs.shape[0]
    best_sim = np.full((n_ds, n_q), -1.0, dtype=np.float32)

    row_arr = np.asarray(row_indices, dtype=np.int64)
    ds_arr = np.asarray(ds_indices, dtype=np.int64)

    for start in range(0, len(row_arr), 100_000):
        r_sl = row_arr[start : start + 100_000]
        d_sl = ds_arr[start : start + 100_000]
        sims = H_ref[r_sl] @ Q_vecs.T  # (chunk, n_q)
        np.maximum.at(best_sim, d_sl, sims)

    keep = [idx for idx, info in enumerate(ds_info) if info["var_count"] >= min_vars]
    if not keep:
        return [], 0

    keep_arr = np.asarray(keep, dtype=np.int64)
    scores = best_sim[keep_arr].mean(axis=1)
    k = min(top_k, len(scores))
    top_local = np.argpartition(scores, -k)[-k:]
    top_local = top_local[np.argsort(-scores[top_local])]
    top_ds_set = {int(keep_arr[loc]) for loc in top_local}

    # Second quick pass only for the top-k winning datasets to record exact matched column names
    best_match_names: Dict[int, List[Tuple[float, str]]] = {
        d_idx: [(-1.0, "") for _ in range(n_q)] for d_idx in top_ds_set
    }
    for r_i, d_i in zip(row_indices, ds_indices):
        if d_i not in top_ds_set:
            continue
        v_vec = H_ref[r_i]
        v_sims = Q_vecs @ v_vec
        v_lbl = (var_names[r_i] or "").strip()
        cur = best_match_names[d_i]
        for qi in range(n_q):
            sc = float(v_sims[qi])
            if sc > cur[qi][0]:
                cur[qi] = (sc, v_lbl)

    matches: List[Dict[str, Any]] = []
    for rank, loc in enumerate(top_local, 1):
        d_idx = int(keep_arr[loc])
        info = ds_info[d_idx]
        matched_pairs = [
            {"query_var": qv, "matched_var": mv, "score": round(sc, 3)}
            for qv, (sc, mv) in zip(query_var_names, best_match_names[d_idx])
        ]
        matches.append({
            "rank": rank,
            "similarity": round(float(scores[loc]), 4),
            "dataset_id": info["dataset_id"],
            "dataset_name": info["dataset_name"],
            "variable_count": info["var_count"],
            "sample_variables": info["sample_vars"],
            "matched_variables": matched_pairs,
        })
    return matches, len(keep)


def main() -> None:
    p = argparse.ArgumentParser(
        description="Find similar datasets in codata/cdif-leppard by pooling H_gnn column embeddings into a dataset fingerprint."
    )
    p.add_argument("--weights-dir", default="./hf_export/cdif-gnn", help="Local directory with embeddings.safetensors + metadata.parquet")
    p.add_argument("--hf-repo", default="", help="Hugging Face repo ID (e.g. codata/cdif-leppard)")
    p.add_argument("--repo-type", default="model", choices=["model", "dataset"])
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--dataset-url", help="Tabular dataset URL (CSV/TSV)")
    src.add_argument("--cdif", help="CDIF JSON-LD URL or local file path")
    src.add_argument("--query", help="Comma-separated variable names or topic description")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"))
    p.add_argument("--top-k", type=int, default=10, help="Number of similar datasets to return (default: 10)")
    p.add_argument("--min-vars", type=int, default=2, help="Minimum variables required for a candidate dataset (default: 2)")
    p.add_argument("--scoring", choices=("maxsim", "mean"), default="maxsim", help="Scoring method: maxsim (per-variable best match, default) or mean (pooled dataset fingerprint)")
    p.add_argument("--output", default="", help="Optional JSON output file path")
    args = p.parse_args()

    session = make_session()
    t0 = time.perf_counter()

    # 1. Build query dataset fingerprint
    exclude_ds = ""
    if args.dataset_url:
        print(f"[1/3] Inspecting dataset {args.dataset_url}...", flush=True)
        nodes, ds_name = fetch_dataset_url_variables(session, args.dataset_url)
        exclude_ds = args.dataset_url
    elif args.cdif:
        print(f"[1/3] Loading CDIF {args.cdif}...", flush=True)
        nodes, ds_name = fetch_cdif_variables(session, args.cdif)
        exclude_ds = nodes[0].get("dataset_id", "") if nodes else ""
    else:
        parts = [x.strip() for x in args.query.split(",") if x.strip()]
        ds_name = args.query
        nodes = [
            {"doc_id": f"q#{i}", "dataset_id": "query", "variable_name": p_txt, "text": f"Name: {p_txt}"}
            for i, p_txt in enumerate(parts)
        ]

    if not nodes:
        print("Error: No variables found in input.", file=sys.stderr)
        sys.exit(1)

    try:
        H_raw = embed_fastembed(nodes, "nomic-ai/nomic-embed-text-v1.5")
    except Exception:
        H_raw = embed_texts_local(session, [f"search_document: {_pure_variable_text(n)}" for n in nodes], args.ollama_url)

    H_gnn, g_stats = build_gnn(H_raw, nodes)
    query_fp = H_gnn.mean(axis=0)
    q_norm = np.linalg.norm(query_fp)
    if q_norm > 0:
        query_fp = query_fp / q_norm
    print(f"  Built dataset fingerprint for '{ds_name}' from {len(nodes)} variables in {time.perf_counter()-t0:.2f}s", flush=True)

    # 2. Load & score reference datasets from HF weights
    t1 = time.perf_counter()
    print(f"[2/3] Loading & scoring datasets from {args.hf_repo or args.weights_dir} (scoring={args.scoring})...", flush=True)
    H_ref_gnn, H_ref_raw, ref_meta, _ = load_hf_weights(
        weights_dir=None if args.hf_repo else args.weights_dir,
        hf_repo=args.hf_repo or None,
        repo_type=args.repo_type,
        need_gnn=(args.scoring == "mean"),
        need_raw=(args.scoring == "maxsim"),
    )

    if args.scoring == "maxsim":
        # Normalize H_raw query vectors for per-variable MaxSim matching
        q_norms = np.linalg.norm(H_raw, axis=1, keepdims=True)
        Q_norm = H_raw / np.where(q_norms == 0, 1.0, q_norms)
        matches, n_cand_ds = maxsim_reference_datasets(
            H_ref_raw, ref_meta, Q_norm, [n["variable_name"] for n in nodes],
            min_vars=args.min_vars, exclude_dataset=exclude_ds, top_k=args.top_k,
        )
        print(f"  Scored {n_cand_ds:,} datasets ({len(ref_meta):,} vectors) in {time.perf_counter()-t1:.2f}s", flush=True)
    else:
        ref_fps, ref_ds = pool_reference_datasets(H_ref_gnn, ref_meta, min_vars=args.min_vars, exclude_dataset=exclude_ds)
        n_cand_ds = len(ref_ds)
        print(f"  Pooled {n_cand_ds:,} datasets ({len(ref_meta):,} vectors) in {time.perf_counter()-t1:.2f}s", flush=True)
        if not ref_ds:
            matches = []
        else:
            sims = ref_fps @ query_fp
            k = min(args.top_k, len(sims))
            top_idx = np.argpartition(sims, -k)[-k:]
            top_idx = top_idx[np.argsort(-sims[top_idx])]
            matches = [
                {
                    "rank": rank,
                    "similarity": round(float(sims[idx]), 4),
                    "dataset_id": ref_ds[int(idx)]["dataset_id"],
                    "dataset_name": ref_ds[int(idx)]["dataset_name"],
                    "variable_count": ref_ds[int(idx)]["var_count"],
                    "sample_variables": ref_ds[int(idx)]["sample_vars"],
                }
                for rank, idx in enumerate(top_idx, 1)
            ]

    if not matches:
        print("No reference datasets found.", file=sys.stderr)
        sys.exit(1)

    print(f"\n[3/3] Top-{len(matches)} Similar Datasets to '{ds_name}' (scoring={args.scoring}):\n")
    for m in matches:
        title = m["dataset_name"] or m["dataset_id"]
        print(f"  [{m['rank']:2d}] sim={m['similarity']:.3f} | vars={m['variable_count']:4d} | {title[:80]}")
        print(f"       URL:  {m['dataset_id']}")
        if m.get("matched_variables"):
            pairs = " | ".join(f"{p['query_var']} -> {p['matched_var']} ({p['score']:.2f})" for p in m["matched_variables"][:6])
            print(f"       Matches: {pairs}\n")
        else:
            print(f"       Vars: {', '.join(m['sample_variables'][:6])}\n")

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(
                {
                    "query_dataset": ds_name,
                    "scoring": args.scoring,
                    "query_variables": [n["variable_name"] for n in nodes],
                    "candidate_datasets_searched": n_cand_ds,
                    "matches": matches,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        print(f"Saved results to {out_path}")


if __name__ == "__main__":
    main()
