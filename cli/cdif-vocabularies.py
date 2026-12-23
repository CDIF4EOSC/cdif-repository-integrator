#!/usr/bin/env python3
"""
Controlled Vocabulary & Ontology Grounding (QUDT QuantityKinds, CF Standard Names,
Darwin Core) for CDIF 1.1 variables and raw CSV/TSV datasets.

Downloads and caches official controlled vocabularies, embeds them with
`nomic-embed-text-v1.5` into `~/.cache/sci-cdif/vocabularies/`, and grounds any
CSV column, CDIF variable, or query to standard `schema:propertyID` / `schema:sameAs` URIs.

Examples:
  # Ground a CSV dataset's columns to QUDT QuantityKinds, CF Standard Names, and Darwin Core
  python3 cli/cdif-vocabularies.py \
    --dataset-url "https://raw.githubusercontent.com/EvidenceN/DataSets/refs/heads/master/Life%20Expectancy%20Data.csv" \
    --cdif-output /tmp/life_expectancy_grounded.cdif.jsonld

  # Ground a list of variables
  python3 cli/cdif-vocabularies.py \
    --query "water temperature, dissolved oxygen, salinity, species name, latitude" \
    --top-k 3
"""

import argparse
import csv
import importlib.util
import io
import json
import os
import re
import sys
import time
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np

_CLI_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_CLI_DIR))

from es_to_gnn import build_cdif_jsonld, build_gnn, fetch_cdif_variables, make_session

_spec = importlib.util.spec_from_file_location("cdif_explorer", _CLI_DIR / "cdif-explorer.py")
_exp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_exp)
embed_texts_local = _exp.embed_texts_local
fetch_dataset_url_variables = _exp.fetch_dataset_url_variables


VOCAB_SOURCES = {
    "qudt_qk": "https://qudt.org/vocab/quantitykind/",
    "dwc": "https://raw.githubusercontent.com/tdwg/dwc/master/vocabulary/term_versions.csv",
    "cf": "https://raw.githubusercontent.com/cf-convention/cf-convention.github.io/master/Data/cf-standard-names/current/src/cf-standard-name-table.xml",
}


def _fetch_qudt_quantity_kinds() -> List[Dict[str, str]]:
    print("  Fetching QUDT QuantityKinds...", flush=True)
    req = urllib.request.Request(VOCAB_SOURCES["qudt_qk"], headers={"Accept": "text/turtle"})
    ttl = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", errors="replace")
    terms: List[Dict[str, str]] = []
    for blk in re.split(r"\n(?=quantitykind:[A-Za-z0-9_-]+\s)", ttl):
        m_id = re.match(r"^quantitykind:([A-Za-z0-9_-]+)\s", blk)
        if not m_id:
            continue
        qid = m_id.group(1)
        m_lbl = re.search(r'rdfs:label\s+"([^"]+)"@en', blk)
        m_desc = re.search(r'(?:dcterms:description|qudt:plainTextDescription)\s+"([^"]{1,300})"', blk)
        m_unit = re.search(r'qudt:applicableUnit\s+unit:([A-Za-z0-9_-]+)', blk)
        label = m_lbl.group(1).strip() if m_lbl else qid
        desc = m_desc.group(1).strip() if m_desc else ""
        unit_str = m_unit.group(1) if m_unit else ""
        terms.append({
            "vocab": "QUDT-QuantityKind",
            "uri": f"http://qudt.org/vocab/quantitykind/{qid}",
            "label": label,
            "description": desc,
            "unit": unit_str,
        })
    return terms


def _fetch_darwin_core() -> List[Dict[str, str]]:
    print("  Fetching Darwin Core (DwC) terms...", flush=True)
    raw = urllib.request.urlopen(VOCAB_SOURCES["dwc"], timeout=60).read().decode("utf-8", errors="replace")
    terms: List[Dict[str, str]] = []
    seen = set()
    for row in csv.DictReader(io.StringIO(raw)):
        if (row.get("status") or "").strip().lower() != "recommended":
            continue
        iri = (row.get("term_iri") or "").strip()
        if not iri or iri in seen:
            continue
        seen.add(iri)
        label = (row.get("label") or row.get("term_localName") or "").strip()
        desc = (row.get("definition") or "").strip()[:280]
        terms.append({
            "vocab": "DarwinCore",
            "uri": iri,
            "label": label,
            "description": desc,
            "unit": "",
        })
    return terms


def _fetch_cf_standard_names() -> List[Dict[str, str]]:
    print("  Fetching CF Standard Names...", flush=True)
    xml_bytes = urllib.request.urlopen(VOCAB_SOURCES["cf"], timeout=60).read()
    root = ET.fromstring(xml_bytes)
    terms: List[Dict[str, str]] = []
    for entry in root.findall("entry"):
        cid = (entry.attrib.get("id") or "").strip()
        if not cid:
            continue
        unit = (entry.findtext("canonical_units") or "").strip()
        desc = (entry.findtext("description") or "").strip()[:280]
        terms.append({
            "vocab": "CF-StandardName",
            "uri": f"https://vocab.nerc.ac.uk/standard_name/{cid}/",
            "label": cid.replace("_", " "),
            "description": desc,
            "unit": unit,
        })
    return terms


def _propagate_missing_units_gnn(
    H_vocab: np.ndarray,
    terms: List[Dict[str, str]],
    threshold: float = 0.72,
    top_k: int = 10,
) -> int:
    """Propagate units from unit-bearing vocabulary nodes to unit-less nodes via k-NN GNN neighbors."""
    has_idx = [i for i, t in enumerate(terms) if (t.get("unit") or "").strip()]
    miss_idx = [i for i, t in enumerate(terms) if not (t.get("unit") or "").strip()]
    if not has_idx or not miss_idx:
        return 0

    H_src = H_vocab[has_idx]
    H_dst = H_vocab[miss_idx]
    sims = H_dst @ H_src.T  # (n_miss, n_has)
    k = min(top_k, len(has_idx))
    filled = 0

    for loc_i, term_i in enumerate(miss_idx):
        row_s = sims[loc_i]
        top_loc = np.argpartition(row_s, -k)[-k:]
        top_loc = top_loc[np.argsort(-row_s[top_loc])]
        votes: Dict[str, float] = {}
        for j in top_loc:
            sc = float(row_s[j])
            if sc < threshold:
                break
            u = terms[has_idx[int(j)]]["unit"].strip()
            if u:
                votes[u] = votes.get(u, 0.0) + sc
        if votes:
            terms[term_i]["unit"] = max(votes.items(), key=lambda kv: kv[1])[0]
            terms[term_i]["unit_inferred"] = True
            filled += 1
    return filled


def load_or_build_vocab_index(
    session: Any,
    cache_dir: Path,
    ollama_url: str,
    vocabs: List[str],
    refresh: bool = False,
) -> Tuple[np.ndarray, List[Dict[str, str]]]:
    from safetensors.numpy import load_file, save_file

    cache_dir.mkdir(parents=True, exist_ok=True)
    key = "_".join(sorted(vocabs))
    emb_path = cache_dir / f"vocab_{key}.safetensors"
    meta_path = cache_dir / f"vocab_{key}.json"

    if not refresh and emb_path.exists() and meta_path.exists():
        H = load_file(str(emb_path))["H_vocab"]
        terms = json.loads(meta_path.read_text(encoding="utf-8"))
        return H, terms

    terms: List[Dict[str, str]] = []
    if "qudt_qk" in vocabs:
        terms.extend(_fetch_qudt_quantity_kinds())
    if "dwc" in vocabs:
        terms.extend(_fetch_darwin_core())
    if "cf" in vocabs:
        terms.extend(_fetch_cf_standard_names())

    if not terms:
        raise RuntimeError("No vocabulary terms downloaded.")

    print(f"  Embedding {len(terms):,} controlled vocabulary terms (cached to {cache_dir})...", flush=True)
    texts = [
        f"search_document: {t['label']} | {t['vocab']}" + (f" | Unit: {t['unit']}" if t["unit"] else "") + (f" | {t['description']}" if t["description"] else "")
        for t in terms
    ]
    H = embed_texts_local(session, texts, ollama_url)
    n_filled = _propagate_missing_units_gnn(H, terms)
    print(f"  GNN unit propagation filled {n_filled:,} missing vocabulary units.", flush=True)
    save_file({"H_vocab": H.astype(np.float32)}, str(emb_path))
    meta_path.write_text(json.dumps(terms, ensure_ascii=False), encoding="utf-8")
    return H, terms


def _fetch_url_variables(
    session: Any,
    url: str,
    ollama_url: str,
    model: str,
) -> Tuple[List[Dict[str, Any]], str]:
    """Fetch a webpage (e.g. Wikipedia), extract plain text, and use Ollama to list measurable scientific variables."""
    r = session.get(url, headers={"User-Agent": "cdif-repository-integrator/1.0 (https://github.com/CDIF4EOSC/cdif-repository-integrator)"}, timeout=30)
    r.raise_for_status()
    raw_html = r.text
    m_title = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.IGNORECASE | re.DOTALL)
    title = re.sub(r"\s+", " ", m_title.group(1)).strip() if m_title else url
    cleaned = re.sub(r"<(script|style|noscript|nav|footer)[^>]*>.*?</\1>", " ", raw_html, flags=re.IGNORECASE | re.DOTALL)
    cleaned = re.sub(r"<[^>]+>", " ", cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()[:8000]

    prompt = (
        f"Extract all measurable scientific variables, pollutants, or physical/chemical parameters mentioned in this webpage ({title}).\n"
        "Return ONLY a valid JSON array of objects (up to 30 variables), each with keys:\n"
        '  - "name": concise canonical variable name (e.g. "Dissolved oxygen", "Biochemical oxygen demand", "Water temperature")\n'
        '  - "description": concise 1-sentence scientific definition from the text\n'
        '  - "unit": unit of measure if mentioned (e.g. "mg/L", "°C"), or "" if none\n'
        '  - "data_type": XSD data type (e.g. "xsd:double", "xsd:integer", "xsd:string")\n\n'
        f"Webpage text:\n{cleaned}\n\nJSON array:"
    )
    r_llm = session.post(
        f"{ollama_url.rstrip('/')}/api/chat",
        json={
            "model": model,
            "think": False,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=(10, 180),
    )
    r_llm.raise_for_status()
    raw_llm = r_llm.json().get("message", {}).get("content", "").strip()
    m_arr = re.search(r"\[.*\]", raw_llm, re.DOTALL)
    items = json.loads(m_arr.group(0)) if m_arr else []

    nodes: List[Dict[str, Any]] = []
    seen = set()
    for idx, it in enumerate(items, 1):
        if not isinstance(it, dict):
            continue
        v_name = str(it.get("name") or "").strip()
        if not v_name or v_name.lower() in seen:
            continue
        seen.add(v_name.lower())
        v_desc = str(it.get("description") or "").strip()
        v_unit = str(it.get("unit") or "").strip()
        v_dtype = str(it.get("data_type") or "xsd:double").strip()
        nodes.append({
            "doc_id": f"{url}#{re.sub(r'[^a-zA-Z0-9_.-]+', '_', v_name)}",
            "dataset_id": url,
            "variable_name": v_name,
            "description": v_desc,
            "unit": v_unit,
            "data_type": v_dtype,
            "text": f"Name: {v_name}\nDescription: {v_desc}",
        })
    return nodes, title


def main() -> None:
    p = argparse.ArgumentParser(
        description="Ground CSV/CDIF variables to controlled vocabularies (QUDT QuantityKinds, CF Standard Names, Darwin Core)."
    )
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--dataset-url", help="Tabular dataset URL (CSV/TSV)")
    src.add_argument("--cdif", help="CDIF JSON-LD URL or local file path")
    src.add_argument("--url", help="Webpage URL (e.g. Wikipedia article) to extract scientific variables from and ground")
    src.add_argument("--query", help="Comma-separated variable names to ground")
    p.add_argument("--vocabs", default="qudt_qk,dwc,cf", help="Comma-separated vocabularies: qudt_qk, dwc, cf (default: qudt_qk,dwc,cf)")
    p.add_argument("--cache-dir", default=os.path.expanduser("~/.cache/sci-cdif/vocabularies"), help="Local cache directory for embedded vocabularies")
    p.add_argument("--refresh-vocab", action="store_true", help="Force re-downloading and re-embedding vocabularies")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"))
    p.add_argument("--model", default="gemma4:e2b", help="Ollama model used to extract variables when --url is provided (default: gemma4:e2b)")
    p.add_argument("--top-k", type=int, default=3, help="Top-k vocabulary matches per variable (default: 3)")
    p.add_argument("--threshold", type=float, default=0.60, help="Min cosine similarity threshold (default: 0.60)")
    p.add_argument("--no-gnn", action="store_true", help="Disable 2-layer APPNP GNN context propagation across dataset columns")
    p.add_argument("--gnn-layers", type=int, default=2, help="APPNP GNN message-passing layers (default: 2)")
    p.add_argument("--gnn-alpha", type=float, default=0.65, help="APPNP residual self-weight alpha (default: 0.65)")
    p.add_argument("--cdif-output", default="", help="Optional grounded CDIF 1.1 JSON-LD output file path")
    args = p.parse_args()

    session = make_session()
    t0 = time.perf_counter()
    vocabs = [v.strip() for v in args.vocabs.split(",") if v.strip()]

    print(f"[1/3] Loading controlled vocabularies ({', '.join(vocabs)})...", flush=True)
    H_vocab, vocab_terms = load_or_build_vocab_index(
        session, Path(args.cache_dir), args.ollama_url, vocabs, refresh=args.refresh_vocab
    )
    print(f"  Ready: {len(vocab_terms):,} vocabulary terms in {time.perf_counter()-t0:.2f}s", flush=True)

    # 2. Load input variables
    t1 = time.perf_counter()
    if args.dataset_url:
        nodes, ds_name = fetch_dataset_url_variables(session, args.dataset_url)
    elif args.cdif:
        nodes, ds_name = fetch_cdif_variables(session, args.cdif)
    elif args.url:
        print(f"  Extracting scientific variables from {args.url} via {args.model}...", flush=True)
        nodes, ds_name = _fetch_url_variables(session, args.url, args.ollama_url, args.model)
    else:
        parts = [x.strip() for x in args.query.split(",") if x.strip()]
        ds_name = args.query
        nodes = [
            {"doc_id": f"q#{i}", "dataset_id": "", "variable_name": x, "data_type": "xsd:double", "text": f"Name: {x}"}
            for i, x in enumerate(parts)
        ]

    if not nodes:
        print("Error: No variables found.", file=sys.stderr)
        sys.exit(1)

    q_texts = [f"search_query: {n['variable_name']} {n.get('description') or ''}".strip() for n in nodes]
    Q_raw = embed_texts_local(session, q_texts, args.ollama_url)
    if not args.no_gnn and len(nodes) >= 2:
        Q_gnn, g_stats = build_gnn(Q_raw, nodes, layers=args.gnn_layers, alpha=args.gnn_alpha)
        sim_matrix = 0.65 * (Q_raw @ H_vocab.T) + 0.35 * (Q_gnn @ H_vocab.T)
        gnn_note = f"GNN+raw ({g_stats['total_edges']} edges, layers={args.gnn_layers}, alpha={args.gnn_alpha})"
    else:
        sim_matrix = Q_raw @ H_vocab.T
        gnn_note = "raw embeddings"

    print(f"\n[2/3] Grounded {len(nodes)} variables from '{ds_name}' via {gnn_note} ({time.perf_counter()-t1:.2f}s):\n")
    design_vars: List[Dict[str, Any]] = []
    for i, nd in enumerate(nodes):
        sims = sim_matrix[i]
        k = min(args.top_k, len(sims))
        top_idx = np.argpartition(sims, -k)[-k:]
        top_idx = top_idx[np.argsort(-sims[top_idx])]

        matches = []
        for idx in top_idx:
            sc = float(sims[idx])
            if sc < args.threshold:
                continue
            t = vocab_terms[int(idx)]
            matches.append({
                "@id": t["uri"],
                "name": t["label"],
                "vocab": t["vocab"],
                "score": round(sc, 3),
                **({"unit": t["unit"]} if t["unit"] else {}),
            })

        print(f"  • {nd['variable_name']}")
        if matches:
            for m in matches:
                u_tag = f" [{m['unit']}]" if m.get("unit") else ""
                print(f"      [{m['score']:.3f}] ({m['vocab']}) {m['name']}{u_tag} -> {m['@id']}")
        else:
            print(f"      (no match >= {args.threshold})")

        design_vars.append({
            "group": "",
            "original_field": nd["variable_name"],
            "canonical_variable": matches[0]["name"] if matches else nd["variable_name"],
            "definition": nd.get("description") or (matches[0]["name"] if matches else nd["variable_name"]),
            "unit": nd.get("unit") or (matches[0].get("unit") if matches else "") or "",
            "data_type": nd.get("data_type") or "xsd:string",
            "source_dataset": nd.get("dataset_id") or "",
            "transformation": "None",
            "qdrant_matches": matches,
            "property_id": matches[0]["@id"] if matches else None,
        })

    if args.cdif_output:
        cdif_doc = build_cdif_jsonld({"query": ds_name, "study_design_variables": design_vars})
        for v_obj, dv in zip(cdif_doc.get("schema:variableMeasured", []), design_vars):
            if dv.get("property_id"):
                v_obj["schema:propertyID"] = dv["property_id"]
        out_path = Path(args.cdif_output)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(cdif_doc, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\n[3/3] Saved vocabulary-grounded CDIF 1.1 JSON-LD to {out_path}")


if __name__ == "__main__":
    main()
