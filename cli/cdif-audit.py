#!/usr/bin/env python3
"""
FAIR Metadata & Unit Auditing (Anomaly Detection).

Compares each column/variable's declared `unit` and `cdif:physicalDataType`
against its top-k neighbors in `codata/cdif-leppard` (plus `pint` dimensional
analysis and QUDT lookup) to flag likely metadata errors:
  - TYPE_MISMATCH: e.g. a numeric measurement tagged as xsd:string
  - UNIT_INCOMPATIBLE: declared unit is dimensionally incompatible with neighbors
  - UNIT_MISSING: no unit declared when neighbors consistently have one
  - DESCRIPTION_MISSING: empty or identical to raw column name

Examples:
  python3 cli/cdif-audit.py \
    --hf-repo codata/cdif-leppard \
    --cdif "https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5W-M3Q3&format=cdif"

  python3 cli/cdif-audit.py \
    --hf-repo codata/cdif-leppard \
    --dataset-url "https://raw.githubusercontent.com/EvidenceN/DataSets/refs/heads/master/Life%20Expectancy%20Data.csv" \
    --output /tmp/audit_report.json
"""

import argparse
import importlib.util
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

_CLI_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_CLI_DIR))

from es_to_gnn import (
    _get_pint_ureg,
    _lookup_qudt_uri,
    _pint_parse_unit,
    _pure_variable_text,
    embed_fastembed,
    fetch_cdif_variables,
    make_session,
)

_spec = importlib.util.spec_from_file_location("cdif_explorer", _CLI_DIR / "cdif-explorer.py")
_exp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_exp)
load_hf_weights = _exp.load_hf_weights
embed_texts_local = _exp.embed_texts_local
fetch_dataset_url_variables = _exp.fetch_dataset_url_variables


def _dtype_family(dt: str) -> str:
    s = (dt or "").strip().lower()
    if not s:
        return ""
    if any(k in s for k in ("float", "double", "decimal", "int", "number", "numeric")):
        return "numeric"
    if any(k in s for k in ("date", "time")):
        return "temporal"
    if "bool" in s:
        return "boolean"
    if any(k in s for k in ("string", "text", "char")):
        return "string"
    return s


def _units_compatible(ureg: Any, u1: str, u2: str) -> Optional[bool]:
    """Return True if dimensionally compatible, False if incompatible, None if unparseable."""
    if not ureg or not u1 or not u2:
        return None
    if u1.strip().lower() == u2.strip().lower():
        return True
    try:
        q1 = ureg.Quantity(1.0, _pint_parse_unit(ureg, u1))
        q2 = ureg.Quantity(1.0, _pint_parse_unit(ureg, u2))
        return bool(q1.dimensionality == q2.dimensionality)
    except Exception:
        return None


def main() -> None:
    p = argparse.ArgumentParser(
        description="Audit CDIF or CSV dataset variables against codata/cdif-leppard neighbors for metadata & unit anomalies."
    )
    p.add_argument("--weights-dir", default="./hf_export/cdif-gnn", help="Local directory with embeddings.safetensors + metadata.parquet")
    p.add_argument("--hf-repo", default="", help="Hugging Face repo ID (e.g. codata/cdif-leppard)")
    p.add_argument("--repo-type", default="model", choices=["model", "dataset"])
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--cdif", help="CDIF JSON-LD URL or local file path")
    src.add_argument("--dataset-url", help="Tabular dataset URL (CSV/TSV)")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"))
    p.add_argument("--neighbors", type=int, default=25, help="Top-k neighbors per variable (default: 25)")
    p.add_argument("--threshold", type=float, default=0.72, help="Min cosine similarity for neighbor consensus (default: 0.72)")
    p.add_argument("--output", default="", help="Optional JSON audit report path")
    args = p.parse_args()

    session = make_session()
    t0 = time.perf_counter()

    # 1. Load input variables
    if args.cdif:
        print(f"[1/3] Loading CDIF {args.cdif}...", flush=True)
        nodes, ds_name = fetch_cdif_variables(session, args.cdif)
        exclude_ds = nodes[0].get("dataset_id", "") if nodes else ""
    else:
        print(f"[1/3] Inspecting dataset {args.dataset_url}...", flush=True)
        nodes, ds_name = fetch_dataset_url_variables(session, args.dataset_url)
        exclude_ds = args.dataset_url

    if not nodes:
        print("Error: No variables found in input.", file=sys.stderr)
        sys.exit(1)

    try:
        H_raw = embed_fastembed(nodes, "nomic-ai/nomic-embed-text-v1.5")
    except Exception:
        H_raw = embed_texts_local(session, [f"search_document: {_pure_variable_text(n)}" for n in nodes], args.ollama_url)
    q_norms = np.linalg.norm(H_raw, axis=1, keepdims=True)
    Q_raw = H_raw / np.where(q_norms == 0, 1.0, q_norms)
    print(f"  Loaded & embedded {len(nodes)} variables from '{ds_name}' in {time.perf_counter()-t0:.2f}s", flush=True)

    # 2. Load reference HF weights
    t1 = time.perf_counter()
    print(f"[2/3] Loading reference variables from {args.hf_repo or args.weights_dir}...", flush=True)
    _, H_ref_raw, ref_meta, _ = load_hf_weights(
        weights_dir=None if args.hf_repo else args.weights_dir,
        hf_repo=args.hf_repo or None,
        repo_type=args.repo_type,
        need_gnn=False,
        need_raw=True,
    )
    ds_ids = ref_meta.col_list("dataset_id")
    dtypes_col = ref_meta.col_list("data_type")
    units_col = ref_meta.col_list("unit")
    node_types = ref_meta.col_list("node_types")
    excl = (exclude_ds or "").strip().rstrip("/")

    valid_idxs = [
        i for i, (did, nt) in enumerate(zip(ds_ids, node_types))
        if (not nt or "InstanceVariable" in nt) and (not excl or (did or "").strip().rstrip("/") != excl)
    ]
    valid_arr = np.asarray(valid_idxs, dtype=np.int64)
    print(f"  Auditing against {len(valid_arr):,} reference InstanceVariables ({time.perf_counter()-t1:.2f}s)", flush=True)

    # 3. Chunked top-k neighbor search for all input variables
    n_q = len(nodes)
    k = min(args.neighbors, len(valid_arr))
    top_sims = np.full((n_q, k), -1.0, dtype=np.float32)
    top_rows = np.full((n_q, k), -1, dtype=np.int64)

    for start in range(0, len(valid_arr), 100_000):
        sl = valid_arr[start : start + 100_000]
        sims = Q_raw @ H_ref_raw[sl].T  # (n_q, chunk)
        ck = min(k, sims.shape[1])
        part_idx = np.argpartition(sims, -ck, axis=1)[:, -ck:]
        part_sims = np.take_along_axis(sims, part_idx, axis=1)
        part_rows = sl[part_idx]

        comb_sims = np.concatenate([top_sims, part_sims], axis=1)
        comb_rows = np.concatenate([top_rows, part_rows], axis=1)
        best_idx = np.argpartition(comb_sims, -k, axis=1)[:, -k:]
        top_sims = np.take_along_axis(comb_sims, best_idx, axis=1)
        top_rows = np.take_along_axis(comb_rows, best_idx, axis=1)

    ureg = _get_pint_ureg()
    findings: List[Dict[str, Any]] = []
    n_errors = 0
    n_warns = 0

    print(f"\n[3/3] FAIR Metadata & Unit Audit Report for '{ds_name}' ({len(nodes)} variables):\n")
    for qi, nd in enumerate(nodes):
        v_name = nd["variable_name"]
        decl_dt = (nd.get("data_type") or "").strip()
        decl_fam = _dtype_family(decl_dt)
        decl_unit = (nd.get("unit") or "").strip()
        decl_desc = (nd.get("description") or "").strip()

        dt_votes: Dict[str, float] = {}
        unit_votes: Dict[str, float] = {}
        n_matched = 0

        for sc, r_i in zip(top_sims[qi], top_rows[qi]):
            if r_i < 0 or float(sc) < args.threshold:
                continue
            n_matched += 1
            nfam = _dtype_family(dtypes_col[int(r_i)] or "")
            if nfam:
                dt_votes[nfam] = dt_votes.get(nfam, 0.0) + float(sc)
            nu = (units_col[int(r_i)] or "").strip()
            if nu:
                unit_votes[nu] = unit_votes.get(nu, 0.0) + float(sc)

        issues: List[Dict[str, str]] = []

        # A. Data-type consensus check
        cons_fam = None
        if dt_votes:
            tot_dt = sum(dt_votes.values())
            cons_fam, top_w = max(dt_votes.items(), key=lambda kv: kv[1])
            conf = top_w / tot_dt if tot_dt > 0 else 0.0
            if decl_fam and cons_fam != decl_fam and conf >= 0.70:
                issues.append({
                    "severity": "ERROR",
                    "code": "TYPE_MISMATCH",
                    "message": f"Declared '{decl_dt}' ({decl_fam}), but {conf*100:.0f}% of GNN neighbors are {cons_fam}",
                })

        # B. Unit compatibility / missing unit check
        cons_unit = None
        if unit_votes:
            cons_unit = max(unit_votes.items(), key=lambda kv: kv[1])[0]
            if not decl_unit and decl_fam in ("numeric", ""):
                issues.append({
                    "severity": "WARN",
                    "code": "UNIT_MISSING",
                    "message": f"No unit declared; GNN neighbors commonly use '{cons_unit}'",
                })
            elif decl_unit:
                compat = _units_compatible(ureg, decl_unit, cons_unit)
                if compat is False:
                    issues.append({
                        "severity": "ERROR",
                        "code": "UNIT_INCOMPATIBLE",
                        "message": f"Declared unit '{decl_unit}' is dimensionally incompatible with neighbor consensus '{cons_unit}'",
                    })

        # C. QUDT standardization check
        if decl_unit and not _lookup_qudt_uri(decl_unit):
            issues.append({
                "severity": "WARN",
                "code": "UNIT_UNSTANDARDIZED",
                "message": f"Unit '{decl_unit}' did not resolve to an official QUDT URI",
            })

        # D. Description check
        if not decl_desc or decl_desc.lower() == v_name.lower():
            issues.append({
                "severity": "WARN",
                "code": "DESCRIPTION_MISSING",
                "message": "Missing human-readable scientific description",
            })

        status = "ERROR" if any(x["severity"] == "ERROR" for x in issues) else ("WARN" if issues else "PASS")
        if status == "ERROR":
            n_errors += 1
        elif status == "WARN":
            n_warns += 1

        if issues:
            print(f"  [{status:5s}] {v_name} (type={decl_dt or 'none'}, unit={decl_unit or 'none'}, neighbors={n_matched})")
            for iss in issues:
                print(f"          - {iss['code']}: {iss['message']}")
        findings.append({
            "variable": v_name,
            "status": status,
            "declared_type": decl_dt or None,
            "declared_unit": decl_unit or None,
            "neighbor_count": n_matched,
            "neighbor_consensus_type": cons_fam,
            "neighbor_consensus_unit": cons_unit,
            "issues": issues,
        })

    n_pass = len(nodes) - n_errors - n_warns
    health = round(100.0 * (n_pass + 0.5 * n_warns) / max(len(nodes), 1), 1)
    print(f"\nSummary: {n_pass} PASS | {n_warns} WARN | {n_errors} ERROR | FAIR Metadata Health: {health}%")

    if args.output:
        out_path = Path(args.output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(
            json.dumps(
                {
                    "dataset": ds_name,
                    "total_variables": len(nodes),
                    "pass": n_pass,
                    "warn": n_warns,
                    "error": n_errors,
                    "fair_health_score": health,
                    "findings": findings,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        print(f"Saved audit report to {out_path}")


if __name__ == "__main__":
    main()
