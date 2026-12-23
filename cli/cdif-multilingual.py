#!/usr/bin/env python3
"""
Cross-Lingual Scientific Variable Harmonization (`cdif-multilingual.py`).

Harmonizes non-English or mixed-language column headers (e.g. Wassertemperatur,
Température de l'eau, Температура воды, Sauerstoffgehalt) into standardized
English CDIF 1.1 scientific variables with multilingual `schema:alternateName`
labels, QUDT unitCodes, `pint` unit conversions, and `codata/cdif-leppard` GNN
`schema:sameAs` links.

Examples:
  OLLAMA_HOST=http://10.147.18.19:11435 python3 cli/cdif-multilingual.py \
    --hf-repo codata/cdif-leppard \
    --query "Wassertemperatur, Température de l'eau, Температура воды, Sauerstoffgehalt, Leitfähigkeit" \
    --model gemma4:31b-cloud \
    --cdif-output /tmp/multilingual.cdif.jsonld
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

from es_to_gnn import build_cdif_jsonld, build_gnn, fetch_cdif_variables, make_session

_spec = importlib.util.spec_from_file_location("cdif_explorer", _CLI_DIR / "cdif-explorer.py")
_exp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_exp)

load_hf_weights = _exp.load_hf_weights
embed_texts_local = _exp.embed_texts_local
fetch_dataset_url_variables = _exp.fetch_dataset_url_variables
enrich_variables_from_hf_weights = _exp.enrich_variables_from_hf_weights


def harmonize_multilingual_variables(
    session: Any,
    ollama_url: str,
    model: str,
    nodes: List[Dict[str, Any]],
    target_languages: List[str],
) -> List[Dict[str, Any]]:
    """Use Ollama to detect source language, standardize to English, and generate multilingual alternateName labels."""
    col_lines = "\n".join(
        f"- `{n['variable_name']}`" + (f" (type={n.get('data_type')}, {n.get('sample_stats')})" if n.get("sample_stats") else "")
        for n in nodes
    )
    langs_str = ", ".join(target_languages)
    prompt = (
        "You are a multilingual scientific data curator harmonizing variable headers into CDIF 1.1.\n"
        f"For EVERY variable below, return ONLY a valid JSON array of objects with keys:\n"
        '  - "original_field": exact original header as given\n'
        '  - "source_language": ISO 639-1 code of the original header (e.g. "de", "fr", "ru", "uk", "nl", "en")\n'
        '  - "canonical_variable": standardized English scientific variable name (e.g. "Water temperature")\n'
        '  - "description": concise 1-sentence standardized English scientific definition\n'
        '  - "unit": standard scientific unit of measure (e.g. "°C", "mg/L", "µS/cm"), or "" if none\n'
        '  - "data_type": XSD data type ("xsd:double", "xsd:integer", or "xsd:string")\n'
        f'  - "multilingual_labels": array of equivalent scientific labels in [{langs_str}]\n\n'
        f"Variables:\n{col_lines}\n\nJSON array:"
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
    raw = r.json().get("message", {}).get("content", "").strip()
    m = re.search(r"\[.*\]", raw, re.DOTALL)
    items = json.loads(m.group(0)) if m else []
    by_orig = {str(it.get("original_field") or "").strip().lower(): it for it in items if isinstance(it, dict)}

    harmonized: List[Dict[str, Any]] = []
    for nd in nodes:
        orig = nd["variable_name"]
        it = by_orig.get(orig.lower()) or {}
        canon = str(it.get("canonical_variable") or orig).strip()
        desc = str(it.get("description") or nd.get("description") or canon).strip()
        unit = str(it.get("unit") or nd.get("unit") or "").strip()
        dtype = str(it.get("data_type") or nd.get("data_type") or "xsd:double").strip()
        ml_labels = [str(x).strip() for x in (it.get("multilingual_labels") or []) if str(x).strip()]

        # Deduplicate aliases preserving order
        aliases: List[str] = []
        seen = {orig.lower()}
        for lbl in [canon, *ml_labels]:
            if lbl and lbl.lower() not in seen:
                seen.add(lbl.lower())
                aliases.append(lbl)

        harmonized.append({
            "group": f"Source ({it.get('source_language') or 'auto'})",
            "original_field": orig,
            "canonical_variable": canon,
            "definition": desc,
            "unit": unit,
            "data_type": dtype,
            "source_dataset": nd.get("dataset_id") or "",
            "transformation": "Cross-lingual harmonization",
            "aliases": aliases,
            "source_language": str(it.get("source_language") or "auto"),
        })
    return harmonized


def main() -> None:
    p = argparse.ArgumentParser(
        description="Cross-Lingual Scientific Variable Harmonization with GNN linking (codata/cdif-leppard) and LLM."
    )
    p.add_argument("--weights-dir", default="./hf_export/cdif-gnn", help="Local HF weights directory")
    p.add_argument("--hf-repo", default="", help="Hugging Face repo ID (e.g. codata/cdif-leppard)")
    p.add_argument("--repo-type", default="model", choices=["model", "dataset"])
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--dataset-url", help="Tabular dataset URL (CSV/TSV)")
    src.add_argument("--cdif", help="CDIF JSON-LD URL or local file path")
    src.add_argument("--query", help="Comma-separated non-English / mixed-language variable names")
    p.add_argument("--languages", default="en,de,fr,es,nl", help="Target languages for schema:alternateName labels (default: en,de,fr,es,nl)")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"))
    p.add_argument("--model", default="gemma4:e2b", help="Ollama chat model (default: gemma4:e2b)")
    p.add_argument("--no-link", action="store_true", help="Skip GNN cross-dataset schema:sameAs linking")
    p.add_argument("--link-threshold", type=float, default=0.72)
    p.add_argument("--link-top-k", type=int, default=10)
    p.add_argument("--cdif-output", default="", help="Optional harmonized CDIF 1.1 JSON-LD output path")
    args = p.parse_args()

    session = make_session()
    t0 = time.perf_counter()

    # 1. Load input columns/variables
    if args.dataset_url:
        nodes, ds_name = fetch_dataset_url_variables(session, args.dataset_url)
    elif args.cdif:
        nodes, ds_name = fetch_cdif_variables(session, args.cdif)
    else:
        parts = [x.strip() for x in args.query.split(",") if x.strip()]
        ds_name = args.query
        nodes = [
            {"doc_id": f"ml#{i}", "dataset_id": "", "variable_name": x, "data_type": "xsd:double", "text": f"Name: {x}"}
            for i, x in enumerate(parts)
        ]

    if not nodes:
        print("Error: No input variables found.", file=sys.stderr)
        sys.exit(1)

    target_langs = [x.strip() for x in args.languages.split(",") if x.strip()]
    print(f"[1/3] Harmonizing {len(nodes)} variables across languages ({', '.join(target_langs)}) via {args.model}...", flush=True)
    design_vars = harmonize_multilingual_variables(session, args.ollama_url, args.model, nodes, target_langs)
    print(f"  Harmonized in {time.perf_counter()-t0:.2f}s:", flush=True)
    for dv in design_vars:
        print(f"    • [{dv['source_language']}] {dv['original_field']} -> {dv['canonical_variable']} ({dv['unit'] or 'dimensionless'})")
        print(f"      Labels: {', '.join(dv['aliases'][:6])}")

    # 2. GNN cross-dataset linking via codata/cdif-leppard
    if not args.no_link and (args.hf_repo or Path(args.weights_dir).exists()):
        t1 = time.perf_counter()
        print(f"\n[2/3] Linking harmonized variables via GNN weights ({args.hf_repo or args.weights_dir})...", flush=True)
        _, H_ref_raw, ref_meta, _ = load_hf_weights(
            weights_dir=None if args.hf_repo else args.weights_dir,
            hf_repo=args.hf_repo or None,
            repo_type=args.repo_type,
            need_gnn=False,
            need_raw=True,
        )
        # Preserve multilingual aliases while appending GNN-discovered aliases
        saved_aliases = [list(dv.get("aliases") or []) for dv in design_vars]
        n_linked = enrich_variables_from_hf_weights(
            session, H_ref_raw, ref_meta, design_vars,
            ollama_url=args.ollama_url,
            threshold=args.link_threshold,
            top_k=args.link_top_k,
        )
        for dv, prev in zip(design_vars, saved_aliases):
            merged = list(prev)
            seen = {x.lower() for x in merged}
            for a in (dv.get("aliases") or []):
                if a.lower() not in seen:
                    seen.add(a.lower())
                    merged.append(a)
            dv["aliases"] = merged
        print(f"  Linked {n_linked}/{len(design_vars)} variables to external datasets in {time.perf_counter()-t1:.2f}s", flush=True)

    # 3. Export CDIF 1.1 JSON-LD
    if args.cdif_output:
        cdif_doc = build_cdif_jsonld({"query": ds_name, "study_design_variables": design_vars})
        out_path = Path(args.cdif_output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(cdif_doc, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n[3/3] Saved multilingual CDIF 1.1 JSON-LD ({len(design_vars)} variables) to {out_path}")


if __name__ == "__main__":
    main()
