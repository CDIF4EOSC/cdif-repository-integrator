#!/usr/bin/env python3
"""
Interactive Study & Data-Collection Designer (`cdif-hypothesis.py`).

Given a scientific research question (e.g. "How does urban heat affect freshwater
dissolved oxygen?"):
  1. LLM decomposes the question into core independent, dependent, and confounding variables.
  2. GNN (`codata/cdif-leppard`) retrieves real datasets (DOIs/URLs) measuring those
     variables via MaxSim and mines commonly co-measured covariates from peer datasets.
  3. LLM drafts a complete study & sampling protocol (Markdown) and a ready-to-use
     CDIF 1.1 JSON-LD schema with QUDT unitCodes, pint unit equivalents, and real dataset links.

Examples:
  OLLAMA_HOST=http://10.147.18.19:11435 python3 cli/cdif-hypothesis.py \
    --hf-repo codata/cdif-leppard \
    --question "How does urban heat affect freshwater dissolved oxygen?" \
    --model gemma4:31b-cloud \
    --cdif-output /tmp/urban_heat_study.cdif.jsonld \
    --protocol-output /tmp/urban_heat_protocol.md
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

from es_to_gnn import build_cdif_jsonld, build_gnn, make_session


def _load_sibling(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, _CLI_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_exp = _load_sibling("cdif_explorer", "cdif-explorer.py")
_disc = _load_sibling("cdif_discovery", "cdif-discovery.py")
_gaps = _load_sibling("cdif_gaps", "cdif-gaps.py")

load_hf_weights = _exp.load_hf_weights
embed_texts_local = _exp.embed_texts_local
maxsim_reference_datasets = _disc.maxsim_reference_datasets
_norm_label = _gaps._norm_label
_GENERIC_COLS = _gaps._GENERIC_COLS


def decompose_question(session: Any, ollama_url: str, model: str, question: str) -> List[Dict[str, str]]:
    """Use Ollama to extract core independent, dependent, and confounding variables from a research question."""
    prompt = (
        f"You are a senior research methodologist. Given the research question:\n\"{question}\"\n\n"
        "Identify 6 to 10 core measurable scientific variables needed to study this question "
        "(include independent/driver variables, dependent/outcome variables, and key confounders/covariates).\n"
        "Return ONLY a valid JSON array of objects, each with keys:\n"
        '  - "name": concise canonical variable name (e.g. "Water temperature")\n'
        '  - "role": one of "independent", "dependent", "confounder"\n'
        '  - "description": concise 1-sentence scientific definition\n'
        '  - "unit": standard scientific unit (e.g. "°C", "mg/L", "%", "m/s", "dimensionless")\n'
        '  - "data_type": XSD data type ("xsd:double", "xsd:integer", or "xsd:string")\n\n'
        "JSON array:"
    )
    r = session.post(
        f"{ollama_url.rstrip('/')}/api/chat",
        json={
            "model": model,
            "think": False,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=(10, 180),
    )
    r.raise_for_status()
    raw = r.json().get("message", {}).get("content", "").strip()
    m = re.search(r"\[.*\]", raw, re.DOTALL)
    items = json.loads(m.group(0)) if m else []
    out: List[Dict[str, str]] = []
    seen = set()
    for it in items:
        if not isinstance(it, dict):
            continue
        name = str(it.get("name") or "").strip()
        if not name or name.lower() in seen:
            continue
        seen.add(name.lower())
        out.append({
            "name": name,
            "role": str(it.get("role") or "covariate").strip().lower(),
            "description": str(it.get("description") or name).strip(),
            "unit": str(it.get("unit") or "").strip(),
            "data_type": str(it.get("data_type") or "xsd:double").strip(),
        })
    return out


def draft_protocol_markdown(
    session: Any,
    ollama_url: str,
    model: str,
    question: str,
    seed_vars: List[Dict[str, str]],
    peer_datasets: List[Dict[str, Any]],
    covariates: List[Dict[str, Any]],
) -> str:
    """Use Ollama to draft a structured study design, hypotheses, and sampling protocol."""
    var_lines = "\n".join(
        f"- [{v['role'].upper()}] {v['name']} ({v['unit'] or 'dimensionless'}): {v['description']}"
        for v in seed_vars
    )
    cov_lines = "\n".join(
        f"- {c['variable']}" + (f" [{c['unit']}]" if c.get("unit") else "") + f" (co-measured in {c['peer_count']} peer datasets)"
        for c in covariates[:12]
    )
    ds_lines = "\n".join(
        f"- {d['dataset_name'] or d['dataset_id']} (sim={d['similarity']:.3f}, vars={d['variable_count']}) — {d['dataset_id']}"
        for d in peer_datasets[:8]
    )

    prompt = (
        f"You are a scientific study designer. Draft a concise, actionable **Study & Data-Collection Protocol** "
        f"for the research question:\n\"{question}\"\n\n"
        f"Core Variables:\n{var_lines}\n\n"
        f"GNN-Discovered Co-Measured Covariates (from peer datasets in codata/cdif-leppard):\n{cov_lines or '(none)'}\n\n"
        f"Relevant Existing Datasets (Real DOIs/URLs):\n{ds_lines or '(none)'}\n\n"
        "Output clean Markdown with these 5 sections:\n"
        "1. **Testable Hypotheses** (2–3 concrete, falsifiable hypotheses)\n"
        "2. **Variable Roles & Confounding Structure** (Independent, Dependent, Covariates/Confounders)\n"
        "3. **Sampling & Measurement Protocol** (spatial design, temporal frequency, instruments, QA/QC)\n"
        "4. **Recommended Existing Datasets to Reuse** (cite the exact DOIs/URLs above)\n"
        "5. **Unit Harmonization & AI-Readiness Notes**"
    )
    r = session.post(
        f"{ollama_url.rstrip('/')}/api/chat",
        json={
            "model": model,
            "think": False,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=(10, 240),
    )
    r.raise_for_status()
    return r.json().get("message", {}).get("content", "").strip()


def main() -> None:
    p = argparse.ArgumentParser(
        description="Interactive Study & Data-Collection Designer: research question -> GNN dataset/covariate discovery -> CDIF 1.1 schema + sampling protocol."
    )
    p.add_argument("--question", "-q", required=True, help="Scientific research question")
    p.add_argument("--weights-dir", default="./hf_export/cdif-gnn", help="Local HF weights directory")
    p.add_argument("--hf-repo", default="", help="Hugging Face repo ID (e.g. codata/cdif-leppard)")
    p.add_argument("--repo-type", default="model", choices=["model", "dataset"])
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"))
    p.add_argument("--model", default="gemma4:e2b", help="Ollama chat model (default: gemma4:e2b)")
    p.add_argument("--peer-datasets", type=int, default=12, help="Number of peer datasets to retrieve from GNN (default: 12)")
    p.add_argument("--top-covariates", type=int, default=10, help="Max co-measured covariates to add from GNN peers (default: 10)")
    p.add_argument("--cdif-output", default="", help="Optional CDIF 1.1 JSON-LD schema output path")
    p.add_argument("--protocol-output", default="", help="Optional Markdown sampling protocol output path")
    args = p.parse_args()

    session = make_session()
    t0 = time.perf_counter()

    # 1. Decompose research question into core variables
    print(f"[1/4] Decomposing research question via {args.model}...", flush=True)
    seed_vars = decompose_question(session, args.ollama_url, args.model, args.question)
    if not seed_vars:
        print("Error: Could not extract core variables from research question.", file=sys.stderr)
        sys.exit(1)
    print(f"  Identified {len(seed_vars)} core variables in {time.perf_counter()-t0:.2f}s:", flush=True)
    for v in seed_vars:
        print(f"    - [{v['role']}] {v['name']} ({v['unit'] or 'dimensionless'})")

    # 2. Load HF GNN weights & find real peer datasets
    t1 = time.perf_counter()
    print(f"\n[2/4] Searching {args.hf_repo or args.weights_dir} for real datasets & co-measured covariates...", flush=True)
    H_ref_gnn, H_ref_raw, ref_meta, _ = load_hf_weights(
        weights_dir=None if args.hf_repo else args.weights_dir,
        hf_repo=args.hf_repo or None,
        repo_type=args.repo_type,
        need_gnn=True,
        need_raw=True,
    )
    q_texts = [f"search_query: {v['name']} — {v['description']}" for v in seed_vars]
    Q_raw = embed_texts_local(session, q_texts, args.ollama_url)
    seed_nodes = [{"doc_id": f"q#{i}", "dataset_id": "study", "variable_name": v["name"]} for i, v in enumerate(seed_vars)]
    H_q_gnn, _ = build_gnn(Q_raw, seed_nodes)
    query_fp = H_q_gnn.mean(axis=0)
    query_fp = query_fp / (np.linalg.norm(query_fp) or 1.0)

    peers, n_ds = maxsim_reference_datasets(
        H_ref_raw, ref_meta, Q_raw, [v["name"] for v in seed_vars],
        min_vars=3, top_k=args.peer_datasets,
    )
    print(f"  Retrieved {len(peers)} peer datasets across {n_ds:,} datasets in {time.perf_counter()-t1:.2f}s", flush=True)

    # 3. Mine co-measured covariates from peer datasets
    peer_weights = {d["dataset_id"]: d["similarity"] for d in peers}
    ds_ids = ref_meta.col_list("dataset_id")
    var_names = ref_meta.col_list("variable_name")
    units_col = ref_meta.col_list("unit")
    node_types = ref_meta.col_list("node_types")
    seed_labels = {_norm_label(v["name"]) for v in seed_vars}

    cov_map: Dict[str, Dict[str, Any]] = {}
    for i, (did, vname, unit, nt) in enumerate(zip(ds_ids, var_names, units_col, node_types)):
        if did not in peer_weights:
            continue
        if nt and "InstanceVariable" not in nt:
            continue
        lbl = (vname or "").strip()
        if not lbl or len(lbl) > 65 or ";" in lbl:
            continue
        n_lbl = _norm_label(lbl)
        if not n_lbl or len(n_lbl) <= 1 or n_lbl in _GENERIC_COLS or n_lbl in seed_labels:
            continue
        if float((Q_raw @ H_ref_raw[i]).max()) >= 0.82:
            continue
        gnn_rel = float(H_ref_gnn[i] @ query_fp)
        e = cov_map.get(n_lbl)
        if e is None:
            e = {"variable": lbl, "unit": (unit or "").strip(), "gnn_rel": gnn_rel, "datasets": set()}
            cov_map[n_lbl] = e
        e["datasets"].add(did)
        if gnn_rel > e["gnn_rel"]:
            e["gnn_rel"] = gnn_rel
        if not e["unit"] and unit:
            e["unit"] = unit.strip()

    covariates = [
        {"variable": e["variable"], "unit": e["unit"], "peer_count": len(e["datasets"]), "gnn_rel": round(e["gnn_rel"], 3), "source": sorted(e["datasets"])[0]}
        for e in sorted(cov_map.values(), key=lambda x: (len(x["datasets"]), x["gnn_rel"]), reverse=True)[: args.top_covariates]
    ]

    # 4. Draft Study & Sampling Protocol via LLM
    t2 = time.perf_counter()
    print(f"\n[3/4] Drafting Study & Sampling Protocol via {args.model}...", flush=True)
    protocol_md = draft_protocol_markdown(session, args.ollama_url, args.model, args.question, seed_vars, peers, covariates)
    print(f"\n{protocol_md}\n\n(Protocol drafted in {time.perf_counter()-t2:.2f}s)")

    if args.protocol_output:
        p_path = Path(args.protocol_output)
        p_path.parent.mkdir(parents=True, exist_ok=True)
        p_path.write_text(protocol_md, encoding="utf-8")
        print(f"[4/4] Saved sampling protocol to {p_path}")

    if args.cdif_output:
        design_vars = []
        for v in seed_vars:
            design_vars.append({
                "group": f"Core ({v['role']})",
                "original_field": v["name"],
                "canonical_variable": v["name"],
                "definition": v["description"],
                "unit": v["unit"],
                "data_type": v["data_type"],
                "source_dataset": peers[0]["dataset_id"] if peers else "",
                "transformation": "None",
            })
        for c in covariates:
            design_vars.append({
                "group": "GNN Co-Measured Covariate",
                "original_field": c["variable"],
                "canonical_variable": c["variable"],
                "definition": f"Co-measured covariate discovered across {c['peer_count']} peer dataset(s) in codata/cdif-leppard.",
                "unit": c["unit"],
                "data_type": "xsd:double",
                "source_dataset": c["source"],
                "transformation": "None",
            })
        cdif_doc = build_cdif_jsonld({"query": args.question, "study_design_variables": design_vars})
        c_path = Path(args.cdif_output)
        c_path.parent.mkdir(parents=True, exist_ok=True)
        c_path.write_text(json.dumps(cdif_doc, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[4/4] Saved CDIF 1.1 study schema ({len(design_vars)} variables) to {c_path}")


if __name__ == "__main__":
    main()
