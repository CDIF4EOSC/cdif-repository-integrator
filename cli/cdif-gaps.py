#!/usr/bin/env python3
"""
Co-Measured Variable Recommendation ("Gap Analysis").

Given a partial dataset (CSV/TSV URL, CDIF JSON-LD, or comma-separated list of
variables), finds the most similar peer datasets in `codata/cdif-leppard` and
recommends commonly co-measured variables that are missing from your dataset
(filtering out variables you already measure via H_raw cosine similarity).

Examples:
  python3 cli/cdif-gaps.py \
    --hf-repo codata/cdif-leppard \
    --query "pH, dissolved oxygen" \
    --top-k 15

  python3 cli/cdif-gaps.py \
    --hf-repo codata/cdif-leppard \
    --dataset-url "https://raw.githubusercontent.com/EvidenceN/DataSets/refs/heads/master/Life%20Expectancy%20Data.csv" \
    --top-k 15
"""

import argparse
import importlib.util
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

import numpy as np

_CLI_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_CLI_DIR))

from es_to_gnn import (
    _lookup_qudt_uri,
    _pure_variable_text,
    build_gnn,
    embed_fastembed,
    fetch_cdif_variables,
    make_session,
)

def _load_sibling(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, _CLI_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

_exp = _load_sibling("cdif_explorer", "cdif-explorer.py")
_disc = _load_sibling("cdif_discovery", "cdif-discovery.py")

load_hf_weights = _exp.load_hf_weights
embed_texts_local = _exp.embed_texts_local
fetch_dataset_url_variables = _exp.fetch_dataset_url_variables
maxsim_reference_datasets = _disc.maxsim_reference_datasets


_GENERIC_COLS = {
    "id", "fid", "gid", "oid", "index", "row", "no", "num", "number",
    "lat", "lon", "long", "latitude", "longitude", "x", "y", "z",
    "date", "time", "year", "month", "day", "site", "station", "location",
    "sample", "sample_id", "sampleid", "plot", "replicate", "rep", "notes", "comment",
}


def _norm_label(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def main() -> None:
    p = argparse.ArgumentParser(
        description="Recommend commonly co-measured variables missing from your dataset using codata/cdif-leppard."
    )
    p.add_argument("--weights-dir", default="./hf_export/cdif-gnn", help="Local directory with embeddings.safetensors + metadata.parquet")
    p.add_argument("--hf-repo", default="", help="Hugging Face repo ID (e.g. codata/cdif-leppard)")
    p.add_argument("--repo-type", default="model", choices=["model", "dataset"])
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--dataset-url", help="Tabular dataset URL (CSV/TSV)")
    src.add_argument("--cdif", help="CDIF JSON-LD URL or local file path")
    src.add_argument("--query", help="Comma-separated list of variables you already measure (e.g. 'pH, dissolved oxygen')")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"))
    p.add_argument("--peer-datasets", type=int, default=20, help="Number of top similar peer datasets to mine (default: 20)")
    p.add_argument("--top-k", type=int, default=15, help="Number of missing variable recommendations to return (default: 15)")
    p.add_argument("--exclude-sim", type=float, default=0.82, help="Exclude candidate variables with H_raw cosine >= threshold to any input variable (default: 0.82)")
    p.add_argument("--min-vars", type=int, default=3, help="Minimum variables in a peer dataset (default: 3)")
    p.add_argument("--describe", action="store_true", help="Use Ollama LLM to generate clean scientific descriptions and standard units for recommended variables")
    p.add_argument("--model", default="gemma4:e2b", help="Ollama model used with --describe (default: gemma4:e2b)")
    p.add_argument("--output", default="", help="Optional JSON output file path")
    args = p.parse_args()

    session = make_session()
    t0 = time.perf_counter()

    # 1. Load input variables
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
        print("Error: No input variables found.", file=sys.stderr)
        sys.exit(1)

    try:
        H_raw = embed_fastembed(nodes, "nomic-ai/nomic-embed-text-v1.5")
    except Exception:
        H_raw = embed_texts_local(session, [f"search_document: {_pure_variable_text(n)}" for n in nodes], args.ollama_url)

    q_norms = np.linalg.norm(H_raw, axis=1, keepdims=True)
    Q_raw = H_raw / np.where(q_norms == 0, 1.0, q_norms)
    H_gnn, _ = build_gnn(Q_raw, nodes)
    query_fp = H_gnn.mean(axis=0)
    query_fp = query_fp / (np.linalg.norm(query_fp) or 1.0)
    input_labels = {_norm_label(n["variable_name"]) for n in nodes}
    print(f"  Input '{ds_name}': {len(nodes)} variables embedded in {time.perf_counter()-t0:.2f}s", flush=True)

    # 2. Load HF weights & find top peer datasets
    t1 = time.perf_counter()
    print(f"[2/3] Finding top-{args.peer_datasets} peer datasets in {args.hf_repo or args.weights_dir}...", flush=True)
    H_ref_gnn, H_ref_raw, ref_meta, _ = load_hf_weights(
        weights_dir=None if args.hf_repo else args.weights_dir,
        hf_repo=args.hf_repo or None,
        repo_type=args.repo_type,
        need_gnn=True,
        need_raw=True,
    )
    peers, n_cand_ds = maxsim_reference_datasets(
        H_ref_raw, ref_meta, Q_raw, [n["variable_name"] for n in nodes],
        min_vars=args.min_vars, exclude_dataset=exclude_ds, top_k=args.peer_datasets,
    )
    peer_weights = {p_item["dataset_id"]: p_item["similarity"] for p_item in peers}
    print(f"  Found {len(peers)} peer datasets across {n_cand_ds:,} datasets in {time.perf_counter()-t1:.2f}s", flush=True)

    # 3. Mine co-measured variables from peer datasets, excluding already-present variables
    ds_ids = ref_meta.col_list("dataset_id")
    var_names = ref_meta.col_list("variable_name")
    units_col = ref_meta.col_list("unit")
    texts_col = ref_meta.col_list("text")
    node_types = ref_meta.col_list("node_types")

    candidates: Dict[str, Dict[str, Any]] = {}
    for i, (did, vname, unit, raw_text, nt) in enumerate(zip(ds_ids, var_names, units_col, texts_col, node_types)):
        if did not in peer_weights:
            continue
        if nt and "InstanceVariable" not in nt:
            continue
        lbl = (vname or "").strip()
        if not lbl or len(lbl) > 65 or ";" in lbl:
            continue
        n_lbl = _norm_label(lbl)
        if not n_lbl or len(n_lbl) <= 1 or n_lbl in _GENERIC_COLS or n_lbl in input_labels:
            continue

        # Exclude variables semantically equivalent to any input variable
        v_raw = H_ref_raw[i]
        max_in_sim = float((Q_raw @ v_raw).max())
        if max_in_sim >= args.exclude_sim:
            continue

        # Extract Description: line from metadata text if present
        desc_str = ""
        if raw_text:
            m_d = re.search(r"Description:\s*([^\n]+)", raw_text)
            if m_d:
                cand_d = m_d.group(1).strip()
                if cand_d.lower() != lbl.lower():
                    desc_str = cand_d[:240]

        gnn_rel = float(H_ref_gnn[i] @ query_fp)
        w = peer_weights[did]
        entry = candidates.get(n_lbl)
        if entry is None:
            entry = {
                "variable": lbl,
                "description": desc_str,
                "unit": (unit or "").strip(),
                "peer_weight": 0.0,
                "gnn_relevance": gnn_rel,
                "datasets": set(),
            }
            candidates[n_lbl] = entry
        if did not in entry["datasets"]:
            entry["datasets"].add(did)
            entry["peer_weight"] += w
        if gnn_rel > entry["gnn_relevance"]:
            entry["gnn_relevance"] = gnn_rel
        if not entry["unit"] and unit:
            entry["unit"] = unit.strip()
        if not entry["description"] and desc_str:
            entry["description"] = desc_str

    # Rank by co-occurrence support * GNN relevance
    ranked = sorted(
        candidates.values(),
        key=lambda e: (len(e["datasets"]), e["peer_weight"] * max(e["gnn_relevance"], 0.1)),
        reverse=True,
    )[: args.top_k]

    # Optionally enrich missing descriptions & standard units via Ollama LLM
    if args.describe and ranked:
        var_list = "\n".join(
            f"- {e['variable']}" + (f" (existing unit: {e['unit']})" if e["unit"] else "")
            for e in ranked
        )
        prompt = (
            f"You are a scientific data curator. The user is studying: \"{ds_name}\".\n"
            "For each recommended co-measured variable below, return ONLY a valid JSON array of objects with keys:\n"
            '  - "variable": exact variable name as given\n'
            '  - "description": concise 1-sentence scientific definition\n'
            '  - "unit": standard scientific unit of measure (e.g. "m", "°C", "%", "g/kg", "mg/L", "g C m-2 d-1", or "dimensionless")\n\n'
            f"Variables:\n{var_list}\n\nJSON array:"
        )
        try:
            r_llm = session.post(
                f"{args.ollama_url.rstrip('/')}/api/chat",
                json={
                    "model": args.model,
                    "think": False,
                    "stream": False,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=(10, 180),
            )
            r_llm.raise_for_status()
            raw_llm = r_llm.json().get("message", {}).get("content", "").strip()
            m_arr = re.search(r"\[.*\]", raw_llm, re.DOTALL)
            if m_arr:
                llm_items = json.loads(m_arr.group(0))
                by_v = {str(it.get("variable") or "").strip().lower(): it for it in llm_items if isinstance(it, dict)}
                for e in ranked:
                    it = by_v.get(e["variable"].lower())
                    if it:
                        if it.get("description"):
                            e["description"] = str(it["description"]).strip()
                        if not e["unit"] and it.get("unit"):
                            e["unit"] = str(it["unit"]).strip()
        except Exception as exc:
            print(f"  [WARN] LLM description enrichment failed: {exc}", file=sys.stderr)

    print(f"\n[3/3] Top-{len(ranked)} Recommended Missing Variables for '{ds_name}':\n")
    recs = []
    for rank, e in enumerate(ranked, 1):
        u_str = e["unit"]
        qudt = _lookup_qudt_uri(u_str) if u_str else None
        ds_list = sorted(e["datasets"])
        unit_tag = f" [{u_str}]" if u_str else " [unit: n/a]"
        qudt_tag = f" ({qudt})" if qudt else ""
        print(
            f"  [{rank:2d}] {e['variable']}{unit_tag}{qudt_tag} "
            f"(in {len(ds_list)}/{len(peers)} peer datasets | gnn_rel={e['gnn_relevance']:.3f})"
        )
        if e["description"]:
            print(f"       Desc:    {e['description']}")
        print(f"       Example: {ds_list[0]}")
        recs.append({
            "rank": rank,
            "variable": e["variable"],
            "description": e["description"] or None,
            "unit": u_str or None,
            "unit_code": qudt,
            "peer_dataset_count": len(ds_list),
            "gnn_relevance": round(e["gnn_relevance"], 4),
            "example_datasets": ds_list[:5],
        })

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(
                {
                    "input_dataset": ds_name,
                    "input_variables": [n["variable_name"] for n in nodes],
                    "peer_datasets_analyzed": len(peers),
                    "recommended_missing_variables": recs,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        print(f"\nSaved gap analysis to {out_path}")


if __name__ == "__main__":
    main()
