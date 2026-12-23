#!/usr/bin/env python3
"""
Hugging Face Dataset Metadata Restoration (`cdif-hf-restore.py`).

Restores missing scientific column descriptions, units of measure, QUDT URIs,
and CDIF 1.1 JSON-LD metadata for any Hugging Face dataset by combining:
  1. The dataset's Markdown card (README.md from Hugging Face Hub) as rich context
  2. The official Hugging Face Croissant JSON-LD API (`/api/datasets/<id>/croissant`)
  3. Ollama LLM to predict column descriptions using the Markdown context
  4. GNN (`codata/cdif-leppard`) + `pint` + QUDT to predict/normalize units of measure

Examples:
  OLLAMA_HOST=http://10.147.18.19:11435 python3 cli/cdif-hf-restore.py \
    --dataset "https://huggingface.co/datasets/3chat/rho-bench" \
    --hf-repo codata/cdif-leppard \
    --model gemma4:31b-cloud \
    --markdown-output /tmp/rho_bench.md \
    --cdif-output /tmp/rho_bench.cdif.jsonld
"""

import argparse
import importlib.util
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple
from urllib.parse import urlparse

import numpy as np

_CLI_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_CLI_DIR))

from es_to_gnn import build_cdif_jsonld, make_session

_spec = importlib.util.spec_from_file_location("cdif_explorer", _CLI_DIR / "cdif-explorer.py")
_exp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_exp)

load_hf_weights = _exp.load_hf_weights
predict_units_from_hf_weights = _exp.predict_units_from_hf_weights
enrich_variables_from_hf_weights = _exp.enrich_variables_from_hf_weights


def parse_hf_dataset_id(dataset_arg: str) -> str:
    """Extract 'org/dataset' from a Hugging Face dataset URL or pass through repo ID."""
    s = (dataset_arg or "").strip().rstrip("/")
    if s.startswith(("http://", "https://")):
        path = urlparse(s).path.strip("/")
        if path.startswith("datasets/"):
            path = path[len("datasets/"):]
        elif path.startswith("api/datasets/"):
            path = path[len("api/datasets/"):]
            if path.endswith("/croissant"):
                path = path[: -len("/croissant")]
        parts = [p for p in path.split("/") if p]
        return "/".join(parts[:2]) if len(parts) >= 2 else (parts[0] if parts else s)
    return s


def _fmt_bytes(n: int) -> str:
    val = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB", "PB"):
        if val < 1024.0 or unit == "PB":
            return f"{val:.2f} {unit}" if unit != "B" else f"{int(val)} B"
        val /= 1024.0
    return f"{n} B"


def fetch_hf_hub_metadata(session: Any, repo_id: str) -> Dict[str, Any]:
    """Fetch dynamic HF Hub metadata (downloads, likes, rows, total file size, linked arXiv papers)."""
    meta: Dict[str, Any] = {
        "repo_id": repo_id,
        "downloads": None,
        "likes": None,
        "last_modified": None,
        "num_rows": None,
        "num_bytes": None,
        "file_size_human": None,
        "papers": [],
    }
    try:
        r = session.get(f"https://huggingface.co/api/datasets/{repo_id}", timeout=20)
        if r.ok:
            d = r.json()
            meta["downloads"] = d.get("downloads")
            meta["likes"] = d.get("likes")
            meta["last_modified"] = d.get("lastModified")
            papers = []
            seen_p = set()
            for tag in (d.get("tags") or []):
                if isinstance(tag, str) and tag.startswith("arxiv:"):
                    aid = tag.split(":", 1)[1].strip()
                    if aid and aid not in seen_p:
                        seen_p.add(aid)
                        papers.append({
                            "arxiv_id": aid,
                            "hf_paper_url": f"https://huggingface.co/papers/{aid}",
                            "arxiv_url": f"https://arxiv.org/abs/{aid}",
                        })
            meta["papers"] = papers
    except Exception:
        pass

    try:
        rs = session.get(f"https://datasets-server.huggingface.co/size?dataset={repo_id}", timeout=20)
        if rs.ok:
            sz = (rs.json().get("size") or {}).get("dataset") or {}
            if sz.get("num_rows") is not None:
                meta["num_rows"] = int(sz["num_rows"])
            nb = sz.get("num_bytes_original_files") or sz.get("num_bytes_parquet_files")
            if nb is not None:
                meta["num_bytes"] = int(nb)
                meta["file_size_human"] = _fmt_bytes(int(nb))
    except Exception:
        pass
    return meta


def format_hub_metadata_markdown(hub_meta: Dict[str, Any]) -> str:
    """Render Hub metadata as a Markdown header block."""
    lines = [f"# {hub_meta['repo_id']} — Hugging Face Hub Metadata", ""]
    if hub_meta.get("downloads") is not None:
        lines.append(f"- **Downloads last month:** {hub_meta['downloads']:,}")
    if hub_meta.get("likes") is not None:
        lines.append(f"- **Likes:** {hub_meta['likes']:,}")
    if hub_meta.get("num_rows") is not None:
        lines.append(f"- **Number of rows:** {hub_meta['num_rows']:,}")
    if hub_meta.get("file_size_human"):
        lines.append(f"- **Total file size:** {hub_meta['file_size_human']} ({hub_meta['num_bytes']:,} bytes)")
    if hub_meta.get("papers"):
        lines.append("- **Linked Papers:**")
        for p in hub_meta["papers"]:
            lines.append(f"  - [arXiv:{p['arxiv_id']}]({p['hf_paper_url']}) ({p['arxiv_url']})")
    return "\n".join(lines) + "\n\n---\n\n"


def fetch_hf_markdown(session: Any, repo_id: str) -> str:
    """Fetch the dataset's README.md from Hugging Face Hub (with HTML-to-text fallback)."""
    for branch in ("main", "master"):
        raw_url = f"https://huggingface.co/datasets/{repo_id}/raw/{branch}/README.md"
        try:
            r = session.get(raw_url, timeout=30)
            if r.ok and r.text.strip():
                return r.text.strip()
        except Exception:
            pass
    # Fallback: scrape dataset page text
    page_url = f"https://huggingface.co/datasets/{repo_id}"
    r = session.get(page_url, timeout=30)
    r.raise_for_status()
    cleaned = re.sub(r"<(script|style|noscript)[^>]*>.*?</\1>", " ", r.text, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def fetch_hf_croissant_fields(session: Any, repo_id: str) -> Tuple[List[Dict[str, Any]], str, str]:
    """Fetch official HF Croissant JSON-LD and extract all recordSet[].field[] columns."""
    croissant_url = f"https://huggingface.co/api/datasets/{repo_id}/croissant"
    r = session.get(croissant_url, timeout=30)
    r.raise_for_status()
    doc = r.json()

    ds_name = str(doc.get("name") or repo_id).strip()
    ds_url = str(doc.get("url") or f"https://huggingface.co/datasets/{repo_id}").strip()

    rsets = doc.get("recordSet") or []
    if isinstance(rsets, dict):
        rsets = [rsets]

    fields_out: List[Dict[str, Any]] = []
    seen = set()
    for rs in rsets:
        if not isinstance(rs, dict):
            continue
        rs_name = str(rs.get("name") or "").strip()
        flds = rs.get("field") or []
        if isinstance(flds, dict):
            flds = [flds]
        for fld in flds:
            if not isinstance(fld, dict):
                continue
            raw_name = str(fld.get("name") or fld.get("@id") or "").strip()
            col_name = raw_name.split("/")[-1] if "/" in raw_name else raw_name
            if not col_name or col_name.lower() in seen:
                continue
            seen.add(col_name.lower())
            dt = fld.get("dataType") or "sc:Text"
            if isinstance(dt, list):
                dt = dt[0] if dt else "sc:Text"
            desc = str(fld.get("description") or "").strip()
            fields_out.append({
                "record_set": rs_name,
                "original_field": col_name,
                "full_name": raw_name,
                "data_type": str(dt),
                "existing_description": desc,
                "source_dataset": ds_url,
            })
    return fields_out, ds_name, ds_url


def restore_descriptions_with_llm(
    session: Any,
    ollama_url: str,
    model: str,
    ds_name: str,
    markdown_ctx: str,
    fields: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Use the dataset's Markdown card as context for Ollama to predict column descriptions."""
    col_lines = "\n".join(
        f"- `{f['original_field']}` (recordSet={f['record_set']}, dataType={f['data_type']}"
        + (f", existing_desc={f['existing_description'][:120]}" if f["existing_description"] else "")
        + ")"
        for f in fields
    )
    prompt = (
        f"You are a scientific data curator restoring CDIF 1.1 metadata for the Hugging Face dataset \"{ds_name}\".\n\n"
        f"Dataset Documentation (Markdown):\n{markdown_ctx[:6000]}\n\n"
        f"Croissant Columns to Describe:\n{col_lines}\n\n"
        "Using the Markdown documentation above as context, return ONLY a valid JSON array of objects "
        "(one per column above), each with keys:\n"
        '  - "original_field": exact column name as given\n'
        '  - "canonical_variable": clean human-readable scientific variable name\n'
        '  - "description": clear, accurate 1-2 sentence scientific description grounded in the Markdown context\n'
        '  - "unit": unit of measure if explicitly stated or clearly implied (e.g. "°C", "ms", "tokens", "%"), or "" if none\n'
        '  - "data_type": XSD data type ("xsd:double", "xsd:integer", "xsd:boolean", or "xsd:string")\n\n'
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
        timeout=(10, 240),
    )
    r.raise_for_status()
    raw = r.json().get("message", {}).get("content", "").strip()
    m = re.search(r"\[.*\]", raw, re.DOTALL)
    items = json.loads(m.group(0)) if m else []
    by_col = {str(it.get("original_field") or "").strip().lower(): it for it in items if isinstance(it, dict)}

    restored: List[Dict[str, Any]] = []
    for f in fields:
        it = by_col.get(f["original_field"].lower()) or {}
        restored.append({
            "group": f["record_set"] or ds_name,
            "original_field": f["original_field"],
            "canonical_variable": str(it.get("canonical_variable") or f["original_field"]).strip(),
            "definition": str(it.get("description") or f["existing_description"] or f["original_field"]).strip(),
            "unit": str(it.get("unit") or "").strip(),
            "data_type": str(it.get("data_type") or f["data_type"]).strip(),
            "source_dataset": f["source_dataset"],
            "transformation": "Restored from HF README + Croissant + GNN",
        })
    return restored


def main() -> None:
    p = argparse.ArgumentParser(
        description="Restore Hugging Face dataset metadata using README Markdown (LLM descriptions) + Croissant API + GNN (units)."
    )
    p.add_argument("--dataset", "-d", required=True, help="Hugging Face dataset URL or repo ID (e.g. https://huggingface.co/datasets/3chat/rho-bench)")
    p.add_argument("--weights-dir", default="./hf_export/cdif-gnn", help="Local HF GNN weights directory")
    p.add_argument("--hf-repo", default="codata/cdif-leppard", help="Hugging Face GNN weights repo ID (default: codata/cdif-leppard)")
    p.add_argument("--repo-type", default="model", choices=["model", "dataset"])
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"))
    p.add_argument("--model", default="gemma4:e2b", help="Ollama chat model (default: gemma4:e2b)")
    p.add_argument("--link-weights", action="store_true", help="Also attach cross-dataset schema:sameAs links from GNN weights")
    p.add_argument("--link-threshold", type=float, default=0.72)
    p.add_argument("--markdown-output", default="", help="Optional path to save fetched dataset Markdown card")
    p.add_argument("--cdif-output", default="", help="Optional path to save restored CDIF 1.1 JSON-LD")
    args = p.parse_args()

    session = make_session()
    repo_id = parse_hf_dataset_id(args.dataset)
    t0 = time.perf_counter()

    print(f"[1/4] Fetching Hub metadata, Markdown card & Croissant JSON-LD for '{repo_id}'...", flush=True)
    hub_meta = fetch_hf_hub_metadata(session, repo_id)
    md_body = fetch_hf_markdown(session, repo_id)
    md_text = format_hub_metadata_markdown(hub_meta) + md_body
    fields, ds_name, ds_url = fetch_hf_croissant_fields(session, repo_id)
    if not fields:
        print(f"Error: No Croissant recordSet fields found for {repo_id}", file=sys.stderr)
        sys.exit(1)
    print(f"  Fetched README ({len(md_text):,} chars) + {len(fields)} Croissant columns in {time.perf_counter()-t0:.2f}s", flush=True)

    if args.markdown_output:
        m_path = Path(args.markdown_output)
        m_path.parent.mkdir(parents=True, exist_ok=True)
        m_path.write_text(md_text, encoding="utf-8")
        print(f"  Saved Markdown card to {m_path}", flush=True)

    t1 = time.perf_counter()
    print(f"[2/4] Predicting column descriptions from Markdown context via {args.model}...", flush=True)
    design_vars = restore_descriptions_with_llm(session, args.ollama_url, args.model, ds_name, md_text, fields)
    print(f"  Restored {len(design_vars)} column descriptions in {time.perf_counter()-t1:.2f}s", flush=True)

    t2 = time.perf_counter()
    print(f"[3/4] Predicting/normalizing units via GNN ({args.hf_repo or args.weights_dir})...", flush=True)
    _, H_ref_raw, ref_meta, _ = load_hf_weights(
        weights_dir=None if args.hf_repo else args.weights_dir,
        hf_repo=args.hf_repo or None,
        repo_type=args.repo_type,
        need_gnn=False,
        need_raw=True,
    )
    n_units = predict_units_from_hf_weights(session, H_ref_raw, ref_meta, design_vars, ollama_url=args.ollama_url)
    print(f"  GNN unit prediction complete ({n_units} missing unit(s) predicted) in {time.perf_counter()-t2:.2f}s", flush=True)

    if args.link_weights:
        n_linked = enrich_variables_from_hf_weights(
            session, H_ref_raw, ref_meta, design_vars,
            ollama_url=args.ollama_url, threshold=args.link_threshold, top_k=10,
        )
        print(f"  Linked {n_linked}/{len(design_vars)} variables to external datasets via GNN", flush=True)

    print(f"\n[4/4] Restored Columns for '{ds_name}':\n")
    for dv in design_vars:
        u_tag = f" [{dv['unit']}]" if dv.get("unit") else ""
        print(f"  • {dv['original_field']} -> {dv['canonical_variable']}{u_tag} ({dv['data_type']})")
        print(f"    {dv['definition']}")

    if args.cdif_output:
        cdif_doc = build_cdif_jsonld({"query": ds_name, "study_design_variables": design_vars})
        # Attach dynamic HF Hub metadata (downloads, rows, file size, linked papers) to CDIF 1.1 root
        if hub_meta.get("downloads") is not None:
            cdif_doc["schema:interactionStatistic"] = [
                {
                    "@type": "schema:InteractionCounter",
                    "schema:interactionType": "https://schema.org/DownloadAction",
                    "schema:userInteractionCount": hub_meta["downloads"],
                    "schema:description": "Downloads last month on Hugging Face Hub",
                }
            ]
        if hub_meta.get("num_rows") is not None:
            cdif_doc["cdif:numberOfRows"] = hub_meta["num_rows"]
        if hub_meta.get("num_bytes") is not None:
            cdif_doc["dcat:byteSize"] = hub_meta["num_bytes"]
            cdif_doc["schema:contentSize"] = hub_meta["file_size_human"]
        if hub_meta.get("papers"):
            cdif_doc["schema:citation"] = [
                {
                    "@type": "schema:ScholarlyArticle",
                    "@id": p["hf_paper_url"],
                    "schema:identifier": f"arXiv:{p['arxiv_id']}",
                    "schema:url": p["hf_paper_url"],
                    "schema:sameAs": p["arxiv_url"],
                }
                for p in hub_meta["papers"]
            ]
        c_path = Path(args.cdif_output)
        c_path.parent.mkdir(parents=True, exist_ok=True)
        c_path.write_text(json.dumps(cdif_doc, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nSaved restored CDIF 1.1 JSON-LD ({len(design_vars)} variables) to {c_path}")


if __name__ == "__main__":
    main()
