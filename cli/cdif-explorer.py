#!/usr/bin/env python3
"""
Standalone GNN + CDIF study-design & cross-dataset variable linking CLI powered
by exported Hugging Face weights (embeddings.safetensors + metadata.parquet)
instead of Qdrant or palefire-api.

Examples:
  python3 cli/hf_cdif_gnn.py \
    --weights-dir ./hf_export/cdif-gnn \
    --cdif "https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5W-M3Q3&format=cdif" \
    --cluster \
    --design-study \
    --link-weights \
    --cdif-output /tmp/water_pollution_cdif.cdif.jsonld \
    --model gemma4:31b \
    --top-k 1000 \
    --min-score 0.0
"""

import argparse
import csv
import io
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import unquote, urlparse

import numpy as np
import requests

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from es_to_gnn import (
    _pure_variable_text,
    assess_scientific_validity,
    build_cdif_jsonld,
    build_croissant_jsonld,
    build_gnn,
    cluster_gnn_variables,
    embed_fastembed,
    fetch_cdif_variables,
    make_session,
    parse_study_design_tables,
    print_clean_variables,
    slugify,
    synthesize_study_variables,
)
from live_knowledge import bm25_scores


class _ParquetMeta:
    """Lightweight columnar wrapper over a PyArrow Table (avoids 1.3M-dict .to_pylist() overhead)."""

    def __init__(self, table: Any):
        self._table = table
        self._cols = {name: table.column(name) for name in table.column_names}
        self._n = table.num_rows

    def __len__(self) -> int:
        return self._n

    def __getitem__(self, idx: int) -> Dict[str, Any]:
        return {name: col[idx].as_py() for name, col in self._cols.items()}

    def col_list(self, name: str) -> List[Any]:
        return self._cols[name].to_pylist() if name in self._cols else [""] * self._n


def load_hf_weights(
    weights_dir: Optional[str] = None,
    hf_repo: Optional[str] = None,
    repo_type: str = "model",
    need_gnn: bool = True,
    need_raw: bool = True,
) -> Tuple[np.ndarray, np.ndarray, Any, Dict[str, Any]]:
    """Zero-copy mmap load of H_gnn/H_raw + columnar PyArrow metadata from local dir or HF Hub."""
    from safetensors import safe_open
    import pyarrow.parquet as pq

    if hf_repo and not weights_dir:
        from huggingface_hub import hf_hub_download

        emb_path = Path(hf_hub_download(hf_repo, "embeddings.safetensors", repo_type=repo_type))
        meta_path = Path(hf_hub_download(hf_repo, "metadata.parquet", repo_type=repo_type))
        cfg_path = Path(hf_hub_download(hf_repo, "config.json", repo_type=repo_type))
    else:
        base = Path(weights_dir or "./hf_export/cdif-gnn")
        emb_path = base / "embeddings.safetensors"
        meta_path = base / "metadata.parquet"
        cfg_path = base / "config.json"

    if not emb_path.exists() or not meta_path.exists():
        raise FileNotFoundError(
            f"Expected embeddings.safetensors and metadata.parquet in {emb_path.parent}"
        )

    H_gnn = np.zeros((0, 0), dtype=np.float32)
    H_raw = np.zeros((0, 0), dtype=np.float32)
    with safe_open(str(emb_path), framework="numpy") as f:
        keys = set(f.keys())
        if need_gnn and "H_gnn" in keys:
            H_gnn = f.get_tensor("H_gnn")
        if need_raw:
            H_raw = f.get_tensor("H_raw") if "H_raw" in keys else (H_gnn if H_gnn.size else f.get_tensor("H_gnn"))

    meta = _ParquetMeta(pq.read_table(meta_path))
    config = json.loads(cfg_path.read_text(encoding="utf-8")) if cfg_path.exists() else {}
    return H_gnn, H_raw, meta, config


def embed_texts_local(
    session: requests.Session,
    texts: List[str],
    ollama_url: str,
    embed_model: str = "nomic-ai/nomic-embed-text-v1.5",
) -> np.ndarray:
    """Embed texts using fastembed-gpu if available, otherwise fall back to Ollama /api/embed."""
    try:
        import subprocess
        from fastembed import TextEmbedding
        try:
            import onnxruntime as ort
            avail = set(ort.get_available_providers())
            use_cuda = "CUDAExecutionProvider" in avail
            if use_cuda:
                try:
                    out = subprocess.check_output(
                        ["nvidia-smi", "--query-gpu=compute_cap", "--format=csv,noheader"],
                        stderr=subprocess.DEVNULL,
                        text=True,
                        timeout=3,
                    ).strip()
                    if out and float(out.splitlines()[0].strip()) < 6.0:
                        use_cuda = False
                except Exception:
                    pass
            provs = ["CUDAExecutionProvider", "CPUExecutionProvider"] if use_cuda else ["CPUExecutionProvider"]
        except Exception:
            provs = ["CPUExecutionProvider"]

        try:
            model = TextEmbedding(model_name=embed_model, providers=provs)
            vecs = np.asarray(list(model.embed(texts, batch_size=64)), dtype=np.float32)
        except Exception:
            if "CUDAExecutionProvider" in provs:
                model = TextEmbedding(model_name=embed_model, providers=["CPUExecutionProvider"])
                vecs = np.asarray(list(model.embed(texts, batch_size=64)), dtype=np.float32)
            else:
                raise
    except Exception:
        ollama_embed = "nomic-embed-text" if "nomic" in embed_model.lower() else embed_model
        all_vecs: List[List[float]] = []
        for i in range(0, len(texts), 64):
            r = session.post(
                f"{ollama_url.rstrip('/')}/api/embed",
                json={"model": ollama_embed, "input": texts[i : i + 64]},
                timeout=120,
            )
            r.raise_for_status()
            all_vecs.extend(r.json().get("embeddings") or [])
        vecs = np.asarray(all_vecs, dtype=np.float32)

    norms = np.linalg.norm(vecs, axis=1, keepdims=True)
    return vecs / np.where(norms == 0, 1.0, norms)


def local_gnn_query(
    session: requests.Session,
    H_gnn: np.ndarray,
    nodes: List[Dict[str, Any]],
    query: str,
    ollama_url: str,
    top_k: int = 1000,
    min_score: float = 0.0,
) -> List[Dict[str, Any]]:
    """Rank CDIF nodes locally using hybrid 0.70*GNN_cosine + 0.30*BM25 (no palefire-api required)."""
    q_vec = embed_texts_local(session, [f"search_query: {query}"], ollama_url)[0]
    gnn_sims = H_gnn @ q_vec
    kw_scores = bm25_scores(query, [n["text"] for n in nodes])

    scored = []
    for gs, kw, nd in zip(gnn_sims, kw_scores, nodes):
        hyb = 0.70 * float(gs) + 0.30 * float(kw)
        if hyb >= min_score:
            scored.append((hyb, float(gs), float(kw), nd))

    scored.sort(key=lambda x: x[0], reverse=True)
    results: List[Dict[str, Any]] = []
    for rank, (hyb, gs, kw, nd) in enumerate(scored[:top_k], 1):
        results.append({
            "rank": rank,
            "score": round(hyb, 4),
            "gnn_score": round(gs, 4),
            "bm25_score": round(kw, 4),
            "doc_id": nd["doc_id"],
            "contentUrl": nd.get("_batch_url") or nd.get("dataset_id") or "",
            "snippet": nd["text"].replace("\n", " "),
        })
    return results


def enrich_variables_from_hf_weights(
    session: requests.Session,
    H_ref_raw: np.ndarray,
    ref_meta: List[Dict[str, Any]],
    design_vars: List[Dict[str, Any]],
    ollama_url: str,
    exclude_index: str = "",
    threshold: float = 0.72,
    top_k: int = 20,
) -> int:
    """
    Search exported HF safetensors (H_raw) + metadata.parquet in-memory to find
    synonymous variables with different labels, attaching `aliases` and `qdrant_matches`.
    """
    if not design_vars or len(ref_meta) == 0:
        return 0

    # Pre-filter reference rows to InstanceVariable (and exclude current index if present)
    idx_names = ref_meta.col_list("index_name") if hasattr(ref_meta, "col_list") else [m.get("index_name") for m in ref_meta]
    node_types_col = ref_meta.col_list("node_types") if hasattr(ref_meta, "col_list") else [m.get("node_types") for m in ref_meta]
    valid_idxs = [
        i for i, (iname, nt) in enumerate(zip(idx_names, node_types_col))
        if (not exclude_index or iname != exclude_index) and (not nt or "InstanceVariable" in nt)
    ]
    if not valid_idxs:
        return 0

    ref_mat = H_ref_raw[valid_idxs]
    texts = [
        f"search_query: {v.get('canonical_variable') or v.get('original_field')} — {v.get('definition', '')}"
        for v in design_vars
    ]
    q_vecs = embed_texts_local(session, texts, ollama_url)
    sim_matrix = q_vecs @ ref_mat.T  # shape: (num_vars, num_ref)

    linked_count = 0
    cand_limit = min(top_k * 3, ref_mat.shape[0])

    for row_idx, row in enumerate(design_vars):
        orig = (row.get("original_field") or "").strip().lower()
        canon = (row.get("canonical_variable") or "").strip().lower()
        sims = sim_matrix[row_idx]

        if cand_limit < len(sims):
            top_local = np.argpartition(sims, -cand_limit)[-cand_limit:]
            top_local = top_local[np.argsort(-sims[top_local])]
        else:
            top_local = np.argsort(-sims)

        aliases: List[str] = []
        matches: List[Dict[str, Any]] = []
        seen_labels = {orig, canon}

        for loc_i in top_local:
            score = float(sims[loc_i])
            if score < threshold:
                break
            pl = ref_meta[valid_idxs[int(loc_i)]]
            lbl = (pl.get("variable_name") or "").strip()
            if not lbl:
                m = re.match(r"Name:\s*([^\n]+)", pl.get("text") or "")
                lbl = m.group(1).strip() if m else ""
            if not lbl or lbl.lower() in seen_labels or len(lbl) > 80:
                continue
            seen_labels.add(lbl.lower())

            cand_sources = [pl.get("dataset_id") or "", pl.get("content_url") or "", pl.get("doc_id") or ""]
            http_src = next((u for u in cand_sources if isinstance(u, str) and u.startswith(("http://", "https://"))), "")
            if not http_src:
                continue

            raw_id = pl.get("doc_id") or ""
            if raw_id.startswith(("http://", "https://")):
                match_id = raw_id
            elif "#" in raw_id:
                match_id = f"{http_src.split('#')[0]}#{raw_id.split('#', 1)[1]}"
            else:
                match_id = f"{http_src.split('#')[0]}#{re.sub(r'[^a-zA-Z0-9_.-]+', '_', lbl)}"

            aliases.append(lbl)
            matches.append({
                "@id": match_id,
                "name": lbl,
                "source": http_src,
                "index_name": pl.get("index_name") or "",
                "score": round(score, 3),
            })
            if len(matches) >= top_k:
                break

        if matches:
            row["aliases"] = aliases
            row["qdrant_matches"] = matches
            linked_count += 1

    return linked_count


def predict_units_from_hf_weights(
    session: requests.Session,
    H_ref_raw: np.ndarray,
    ref_meta: Any,
    design_vars: List[Dict[str, Any]],
    ollama_url: str,
    threshold: float = 0.72,
    top_k: int = 20,
) -> int:
    """
    Use top-k H_raw neighbors with known units to:
      1) Predict missing `unit` when a variable has no explicit unit.
      2) Attach `candidate_units` (all units seen in similar GNN variables) so
         `pint` in build_cdif_jsonld converts all dimensionally compatible units.
    """
    if not design_vars or len(ref_meta) == 0 or H_ref_raw.size == 0:
        return 0

    units_col = ref_meta.col_list("unit") if hasattr(ref_meta, "col_list") else [m.get("unit") for m in ref_meta]
    unit_idxs = [i for i, u in enumerate(units_col) if (u or "").strip()]
    if not unit_idxs:
        return 0

    ref_mat = H_ref_raw[unit_idxs]
    texts = [
        f"search_query: {v.get('canonical_variable') or v.get('original_field')} — {v.get('definition', '')}"
        for v in design_vars
    ]
    q_vecs = embed_texts_local(session, texts, ollama_url)
    sim_matrix = q_vecs @ ref_mat.T
    cand_k = min(top_k, ref_mat.shape[0])

    updated = 0
    for row_idx, row in enumerate(design_vars):
        sims = sim_matrix[row_idx]
        if cand_k < len(sims):
            top_local = np.argpartition(sims, -cand_k)[-cand_k:]
            top_local = top_local[np.argsort(-sims[top_local])]
        else:
            top_local = np.argsort(-sims)

        votes: Dict[str, float] = {}
        counts: Dict[str, int] = {}
        for loc_i in top_local:
            sc = float(sims[loc_i])
            if sc < threshold:
                break
            u = (units_col[unit_idxs[int(loc_i)]] or "").strip()
            if not u:
                continue
            votes[u] = votes.get(u, 0.0) + sc
            counts[u] = counts.get(u, 0) + 1

        if votes:
            ranked_units = [u for u, _ in sorted(votes.items(), key=lambda kv: kv[1], reverse=True)]
            row["candidate_units"] = ranked_units
            if not (row.get("unit") or "").strip():
                best_unit = ranked_units[0]
                row["unit"] = best_unit
                updated += 1
                print(
                    f"  [GNN Unit] {row.get('canonical_variable')}: 'none' -> '{best_unit}' "
                    f"(votes={counts[best_unit]}, weight={votes[best_unit]:.2f})",
                    flush=True,
                )
    return updated


def fetch_dataset_url_variables(
    session: requests.Session,
    dataset_url: str,
    max_sample_rows: int = 500,
) -> Tuple[List[Dict[str, Any]], str]:
    """Download a CSV/TSV dataset URL, inspect columns/types/sample stats, and build CDIF variable nodes."""
    r = session.get(dataset_url, timeout=60)
    r.raise_for_status()
    text_data = r.text
    delim = "\t" if dataset_url.lower().endswith((".tsv", ".tab")) else ","
    reader = csv.DictReader(io.StringIO(text_data), delimiter=delim)
    raw_fields = [f for f in (reader.fieldnames or []) if f and f.strip()]
    if not raw_fields:
        return [], ""

    col_vals: Dict[str, List[str]] = {f: [] for f in raw_fields}
    row_count = 0
    for row in reader:
        row_count += 1
        for f in raw_fields:
            v = (row.get(f) or "").strip()
            if v and v.lower() not in ("na", "nan", "null", "none"):
                col_vals[f].append(v)
        if row_count >= max_sample_rows:
            break

    ds_name = unquote(urlparse(dataset_url).path.rsplit("/", 1)[-1]).rsplit(".", 1)[0]
    nodes: List[Dict[str, Any]] = []
    for idx, raw_col in enumerate(raw_fields):
        col = raw_col.strip()
        vals = col_vals[raw_col]
        nums: List[float] = []
        all_int = True
        for v in vals[:200]:
            try:
                fv = float(v)
                nums.append(fv)
                if not fv.is_integer():
                    all_int = False
            except ValueError:
                all_int = False
        if vals and len(nums) >= 0.8 * min(len(vals), 200):
            dtype = "xsd:integer" if all_int else "xsd:double"
            stats_str = f"min={min(nums):.4g}, max={max(nums):.4g}, mean={sum(nums)/len(nums):.4g}"
            sample_val = round(sum(nums) / len(nums), 4)
        else:
            dtype = "xsd:string"
            uniq = list(dict.fromkeys(vals[:50]))[:5]
            stats_str = f"samples={', '.join(uniq)}" if uniq else "empty"
            sample_val = None

        frag = re.sub(r"[^a-zA-Z0-9_.-]+", "_", col).strip("_") or f"col_{idx+1}"
        var_id = f"{dataset_url}#{frag}"
        node_text = f"Name: {col}\nType: InstanceVariable, cr:Field\nDataType: {dtype}\nStats: {stats_str}\nDataset: {ds_name}"
        nodes.append({
            "doc_id": var_id,
            "dataset_id": dataset_url,
            "dataset_name": ds_name,
            "file_name": ds_name,
            "variable_name": col,
            "unit": None,
            "data_type": dtype,
            "sample_stats": stats_str,
            "sample_mean": sample_val,
            "node_types": ["InstanceVariable", "cr:Field"],
            "batch_id": 0,
            "chunk_idx": idx,
            "start_char": 0,
            "end_char": len(node_text),
            "text": node_text,
            "_batch_url": dataset_url,
        })
    return nodes, ds_name


def main() -> None:
    p = argparse.ArgumentParser(
        description="Run CDIF GNN study-design & cross-dataset linking using exported HF safetensors + parquet weights (no Qdrant needed)."
    )
    p.add_argument("--weights-dir", default="./hf_export/cdif-gnn", help="Local directory with embeddings.safetensors + metadata.parquet")
    p.add_argument("--hf-repo", default="", help="Optional Hugging Face repo ID to download weights from (overrides --weights-dir if set)")
    p.add_argument("--repo-type", default="model", choices=["model", "dataset"], help="HF repo type when using --hf-repo")
    p.add_argument("--cdif", default="", help="Optional CDIF JSON-LD URL or local file path (if omitted, searches --hf-repo / --weights-dir directly with --query)")
    p.add_argument("--dataset-url", default="", help="Optional tabular dataset URL (CSV/TSV) to inspect columns and describe as CDIF")
    p.add_argument("--file", default="", help="Optional local text file path (e.g. tests/water.txt) to read text/query from")
    p.add_argument("--query", default="", help="Search query or topic (required if --cdif, --dataset-url, and --file are omitted)")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"))
    p.add_argument("--top-k", type=int, default=0, help="Top-k results to retrieve (default: 1000 with --cdif, 30 with --query only)")
    p.add_argument("--min-score", type=float, default=0.0)
    p.add_argument("--model", default="gemma4:31b")
    p.add_argument("--cluster", action="store_true", help="Cluster GNN embeddings to discover groups of similar variables")
    p.add_argument("--cluster-threshold", type=float, default=0.92)
    p.add_argument("--design-study", action="store_true", help="Synthesize structured variable tables with LLM")
    p.add_argument("--research-question", default="")
    p.add_argument("--llm-chunk-size", type=int, default=40)
    p.add_argument("--link-weights", "--link-qdrant", dest="link_weights", action="store_true", help="Link synonymous variables from the loaded HF weights as alternateName + sameAs")
    p.add_argument("--describe-only", "--no-link", dest="describe_only", action="store_true", help="Describe variables as CDIF 1.1 JSON-LD without linking to other variables (no schema:sameAs)")
    p.add_argument("--predict-units", action="store_true", help="Predict/normalize schema:unitText via similarity-weighted majority vote over GNN neighbors in HF weights")
    p.add_argument("--link-threshold", type=float, default=0.72)
    p.add_argument("--link-top-k", type=int, default=20)
    p.add_argument("--output", default="", help="Optional JSON output path")
    p.add_argument("--croissant-output", default="", help="Optional Croissant 1.0 JSON-LD output path")
    p.add_argument("--cdif-output", default="", help="Optional CDIF 1.1 JSON-LD output path")
    args = p.parse_args()
    if args.file:
        fpath = Path(args.file)
        if not fpath.exists():
            p.error(f"File not found: {args.file}")
        file_text = fpath.read_text(encoding="utf-8", errors="replace").strip()
        if not file_text:
            p.error(f"File is empty: {args.file}")
        if not args.query:
            args.query = file_text
    if not args.cdif and not args.dataset_url and not args.query:
        p.error("Provide at least one of --cdif, --dataset-url, --file, or --query")
    if args.describe_only and not args.link_weights:
        args.link_weights = False
    if args.top_k <= 0:
        args.top_k = 1000 if (args.cdif or args.dataset_url) else 30

    session = make_session()
    t0 = time.perf_counter()

    extract_text_mode = bool((args.describe_only or args.file) and not args.cdif and not args.dataset_url)

    H_ref_gnn = np.zeros((0, 0), dtype=np.float32)
    H_ref_raw = np.zeros((0, 0), dtype=np.float32)
    ref_meta: Any = []
    if not extract_text_mode:
        if args.link_weights or (not args.cdif and not args.dataset_url):
            print(f"[1/4] Loading HF weights from {args.hf_repo or args.weights_dir}...", flush=True)
            H_ref_gnn, H_ref_raw, ref_meta, ref_cfg = load_hf_weights(
                weights_dir=None if args.hf_repo else args.weights_dir,
                hf_repo=args.hf_repo or None,
                repo_type=args.repo_type,
                need_gnn=not args.cdif and not args.dataset_url,
                need_raw=args.link_weights or args.predict_units,
            )
            dim = H_ref_raw.shape[1] if H_ref_raw.size else (H_ref_gnn.shape[1] if H_ref_gnn.size else 0)
            print(f"  Loaded {len(ref_meta):,} reference vectors (dim={dim}) in {time.perf_counter()-t0:.2f}s", flush=True)

    if args.dataset_url:
        t1 = time.perf_counter()
        print(f"[1/3] Inspecting tabular dataset from {args.dataset_url}...", flush=True)
        nodes, ds_name = fetch_dataset_url_variables(session, args.dataset_url)
        if not nodes:
            print("Error: No columns found in dataset URL.", file=sys.stderr)
            sys.exit(1)
        if not args.query:
            args.query = ds_name
        index_name = slugify(args.query)
        print(f"  Discovered {len(nodes)} columns in '{ds_name}' in {time.perf_counter()-t1:.2f}s", flush=True)

        if args.describe_only:
            t2 = time.perf_counter()
            print(f"[2/3] Describing {len(nodes)} columns as CDIF via {args.model}...", flush=True)
            col_lines = [f"- `{n['variable_name']}` ({n['data_type']}, {n['sample_stats']})" for n in nodes]
            prompt = (
                f"You are a scientific data curator describing columns of the dataset \"{ds_name}\".\n"
                "For EVERY column below, return a JSON array of objects with keys:\n"
                '  - "original_field": exact column name\n'
                '  - "canonical_variable": clean scientific variable name\n'
                '  - "description": concise 1-sentence scientific definition\n'
                '  - "unit": standard unit of measure if applicable (e.g. "years", "%", "USD", "kg/m2", "per 1000"), or "" if dimensionless/categorical\n'
                '  - "data_type": XSD data type (e.g. "xsd:double", "xsd:integer", "xsd:string")\n\n'
                "Columns:\n" + "\n".join(col_lines) + "\n\nReturn ONLY a valid JSON array:"
            )
            r = session.post(
                f"{args.ollama_url.rstrip('/')}/api/chat",
                json={
                    "model": args.model,
                    "think": False,
                    "stream": False,
                    "messages": [{"role": "user", "content": prompt}],
                },
                timeout=(10, 300),
            )
            r.raise_for_status()
            raw = r.json().get("message", {}).get("content", "").strip()
            m = re.search(r"\[.*\]", raw, re.DOTALL)
            items = json.loads(m.group(0)) if m else []
            by_col = {str(it.get("original_field") or "").strip().lower(): it for it in items if isinstance(it, dict)}
            design_vars = []
            for nd in nodes:
                it = by_col.get(nd["variable_name"].lower()) or {}
                design_vars.append({
                    "group": "",
                    "original_field": nd["variable_name"],
                    "canonical_variable": str(it.get("canonical_variable") or nd["variable_name"]).strip(),
                    "definition": str(it.get("description") or nd["text"]).strip(),
                    "unit": str(it.get("unit") or "").strip(),
                    "data_type": str(it.get("data_type") or nd["data_type"]).strip(),
                    "source_dataset": args.dataset_url,
                    "transformation": "None",
                })
            H_gnn = np.zeros((0, 0), dtype=np.float32)
            g_stats = {"nodes": len(nodes), "mode": "dataset_url_describe"}
            results = []
            print(f"[3/3] Described {len(design_vars)} variables in {time.perf_counter()-t2:.2f}s", flush=True)
        else:
            t2 = time.perf_counter()
            print(f"[2/3] Embedding {len(nodes)} columns & running 2-layer APPNP GNN...", flush=True)
            try:
                H_raw = embed_fastembed(nodes, "nomic-ai/nomic-embed-text-v1.5")
            except Exception:
                H_raw = embed_texts_local(session, [f"search_document: {_pure_variable_text(n)}" for n in nodes], args.ollama_url)
            H_gnn, g_stats = build_gnn(H_raw, nodes)
            results = local_gnn_query(session, H_gnn, nodes, args.query, args.ollama_url, top_k=args.top_k, min_score=args.min_score)
            print(f"[3/3] GNN done in {time.perf_counter()-t2:.2f}s | stats={g_stats}", flush=True)
    elif extract_text_mode:
        t1 = time.perf_counter()
        index_name = slugify(args.query)
        print(f"[1/2] Describing variables from text via {args.model} (no linking)...", flush=True)
        prompt = (
            "Extract all measurable scientific variables mentioned in the following text.\n"
            "Return ONLY a valid JSON array of objects, each with keys:\n"
            '  - "name": concise canonical variable name (e.g. "Average air temperature")\n'
            '  - "description": concise 1-sentence scientific definition from the text\n'
            '  - "value": the measured data point value if stated in the text (e.g. 23.5), or null if none\n'
            '  - "unit": unit of measure (e.g. "°C"), or "" if none\n'
            '  - "data_type": XSD data type (e.g. "xsd:double", "xsd:integer", "xsd:string")\n\n'
            f"Text:\n{args.query}\n\nJSON array:"
        )
        r = session.post(
            f"{args.ollama_url.rstrip('/')}/api/chat",
            json={
                "model": args.model,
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
        nodes = []
        design_vars = []
        for idx, it in enumerate(items, 1):
            if not isinstance(it, dict):
                continue
            v_name = str(it.get("name") or f"var_{idx}").strip()
            v_desc = str(it.get("description") or v_name).strip()
            v_val = it.get("value")
            v_unit = str(it.get("unit") or "").strip()
            v_dtype = str(it.get("data_type") or ("xsd:double" if isinstance(v_val, (int, float)) else "xsd:string")).strip()
            nodes.append({
                "doc_id": f"text://query#{re.sub(r'[^a-zA-Z0-9_.-]+', '_', v_name)}",
                "dataset_id": "",
                "variable_name": v_name,
                "value": v_val,
                "unit": v_unit or None,
                "data_type": v_dtype,
                "text": v_desc,
                "_batch_url": "",
            })
            design_vars.append({
                "group": "",
                "original_field": v_name,
                "canonical_variable": v_name,
                "definition": v_desc,
                "value": v_val,
                "unit": v_unit,
                "data_type": v_dtype,
                "source_dataset": "",
                "transformation": "None",
            })
        H_gnn = np.zeros((0, 0), dtype=np.float32)
        g_stats = {"nodes": len(nodes), "mode": "describe_only"}
        results = []
        print(f"[2/2] Extracted {len(design_vars)} CDIF variable(s) in {time.perf_counter()-t1:.2f}s", flush=True)
        for dv in design_vars:
            print(f"  - {dv['canonical_variable']} ({dv['unit'] or 'dimensionless'}): {dv['definition']}")
    elif args.cdif:
        t1 = time.perf_counter()
        print(f"[2/4] Loading CDIF JSON-LD from {args.cdif}...", flush=True)
        nodes, cdif_name = fetch_cdif_variables(session, args.cdif)
        if not nodes:
            print("Error: No variables found in CDIF input.", file=sys.stderr)
            sys.exit(1)
        if not args.query:
            args.query = cdif_name or args.cdif.rsplit("/", 1)[-1].replace(".jsonld", "")
        index_name = slugify(args.query)
        print(f"  Loaded {len(nodes)} variables from '{cdif_name}' in {time.perf_counter()-t1:.2f}s", flush=True)

        t2 = time.perf_counter()
        print(f"[3/4] Embedding {len(nodes)} variables & running 2-layer APPNP GNN...", flush=True)
        try:
            H_raw = embed_fastembed(nodes, "nomic-ai/nomic-embed-text-v1.5")
        except Exception:
            H_raw = embed_texts_local(session, [f"search_document: {_pure_variable_text(n)}" for n in nodes], args.ollama_url)
        H_gnn, g_stats = build_gnn(H_raw, nodes)
        print(f"  GNN done in {time.perf_counter()-t2:.2f}s | stats={g_stats}", flush=True)

        t3 = time.perf_counter()
        print(f"[4/4] Ranking locally (top_k={args.top_k}, min_score={args.min_score})...", flush=True)
        results = local_gnn_query(session, H_gnn, nodes, args.query, args.ollama_url, top_k=args.top_k, min_score=args.min_score)
        print(f"  Query done in {time.perf_counter()-t3:.2f}s | hits={len(results)}\n")
    else:
        t1 = time.perf_counter()
        index_name = slugify(args.query)
        print(f"[2/4] Searching {len(ref_meta):,} HF GNN vectors for '{args.query[:80]}' (top_k={args.top_k})...", flush=True)
        q_vec = embed_texts_local(session, [f"search_query: {args.query}"], args.ollama_url)[0]
        nt_col = ref_meta.col_list("node_types") if hasattr(ref_meta, "col_list") else [m.get("node_types") for m in ref_meta]
        var_mask = np.array([bool(nt and "InstanceVariable" in nt) for nt in nt_col], dtype=bool)
        sims = H_ref_gnn @ q_vec
        if var_mask.any():
            sims = np.where(var_mask, sims, -1.0)
        k = min(args.top_k, len(sims))
        top_idx = np.argpartition(sims, -k)[-k:]
        top_idx = top_idx[np.argsort(-sims[top_idx])]

        nodes = []
        selected_vecs = []
        results = []
        for rank, idx in enumerate(top_idx, 1):
            sc = float(sims[idx])
            if sc < args.min_score:
                continue
            m = ref_meta[int(idx)]
            v_name = (m.get("variable_name") or "").strip() or (m.get("doc_id") or f"var_{rank}")
            ds_url = m.get("dataset_id") or m.get("content_url") or m.get("doc_id") or ""
            nd = {
                "doc_id": m.get("doc_id") or f"hf://{rank}",
                "dataset_id": ds_url,
                "dataset_name": m.get("dataset_name") or "",
                "variable_name": v_name,
                "unit": m.get("unit") or None,
                "data_type": m.get("data_type") or "",
                "text": m.get("text") or f"Name: {v_name}",
                "_batch_url": ds_url,
            }
            nodes.append(nd)
            selected_vecs.append(H_ref_gnn[int(idx)])
            results.append({
                "rank": len(results) + 1,
                "score": round(sc, 4),
                "gnn_score": round(sc, 4),
                "bm25_score": 0.0,
                "doc_id": nd["doc_id"],
                "contentUrl": ds_url,
                "snippet": nd["text"].replace("\n", " "),
            })

        if not nodes:
            print("Error: No matching variables found in HF weights.", file=sys.stderr)
            sys.exit(1)
        H_gnn = np.asarray(selected_vecs, dtype=np.float32)
        g_stats = {"nodes": len(nodes), "source_vectors": len(ref_meta), "mode": "hf_query"}
        print(f"  Found {len(results)} matching variables in {time.perf_counter()-t1:.2f}s\n", flush=True)
        for item in results[:15]:
            print(f"  [{item['rank']:2d}] score={item['score']:.3f} | {item['contentUrl']}")
            print(f"       {item['snippet'][:180]}")

    clusters: List[Dict[str, Any]] = []
    if (args.cluster or args.design_study) and len(H_gnn) > 0:
        clusters = cluster_gnn_variables(H_gnn, nodes, threshold=args.cluster_threshold)
        if args.cluster:
            print(f"\n=== GNN Variable Clusters (threshold={args.cluster_threshold}, {len(clusters)} groups) ===")
            for idx, cl in enumerate(clusters, 1):
                print(f"  [{idx:2d}] Concept: {cl['concept']} ({cl['size']} vars, types={cl['data_types']})")
                print(f"       Variables: {', '.join(cl['variables'][:10])}")

    clean_vars: List[Dict[str, Any]] = []
    report: Optional[str] = None
    if "design_vars" not in locals():
        design_vars: List[Dict[str, Any]] = []
    validity_report: Optional[str] = None
    if args.design_study and results:
        clean_vars = print_clean_variables(results, nodes)
        t5 = time.perf_counter()
        print(f"\n=== Study Variable Design ({args.model}) ===", flush=True)
        report = synthesize_study_variables(
            session, args.ollama_url, args.model, args.query, clusters, results, chunk_size=args.llm_chunk_size
        )
        print(report)
        print(f"\n(Synthesized in {time.perf_counter()-t5:.1f}s)")

        design_vars = parse_study_design_tables(report, nodes)
        t6 = time.perf_counter()
        print(f"\n=== Research Question Alignment & Scientific Validity Assessment ({args.model}) ===", flush=True)
        validity_report = assess_scientific_validity(
            session, args.ollama_url, args.model, args.query, args.research_question, design_vars, clusters
        )
        print(validity_report)
        print(f"\n(Assessed in {time.perf_counter()-t6:.1f}s)")

    if args.output or args.croissant_output or args.cdif_output:
        if not design_vars:
            design_vars = parse_study_design_tables(report, nodes)
        if not design_vars and nodes:
            design_vars = [
                {
                    "group": "",
                    "original_field": nd.get("variable_name") or nd.get("doc_id") or f"var_{i}",
                    "canonical_variable": nd.get("variable_name") or nd.get("doc_id") or f"var_{i}",
                    "definition": nd.get("text") or nd.get("variable_name") or "",
                    "unit": nd.get("unit") or "",
                    "source_dataset": nd.get("dataset_id") or nd.get("_batch_url") or "",
                    "transformation": "None",
                }
                for i, nd in enumerate(nodes, 1)
            ]
        if args.predict_units and design_vars:
            if H_ref_raw.size == 0:
                t_u = time.perf_counter()
                print(f"  Lazy-loading HF weights for GNN unit discovery...", flush=True)
                _, H_ref_raw, ref_meta, _ = load_hf_weights(
                    weights_dir=None if args.hf_repo else args.weights_dir,
                    hf_repo=args.hf_repo or None,
                    repo_type=args.repo_type,
                    need_gnn=False,
                    need_raw=True,
                )
                print(f"  Loaded {len(ref_meta):,} vectors in {time.perf_counter()-t_u:.2f}s", flush=True)
            n_units = predict_units_from_hf_weights(
                session, H_ref_raw, ref_meta, design_vars, ollama_url=args.ollama_url
            )
            print(f"  GNN unit discovery complete ({n_units} missing unit(s) predicted; compatible neighbor units converted via pint)")
        if args.link_weights and design_vars:
            if H_ref_raw.size == 0:
                t_l = time.perf_counter()
                print(f"  Lazy-loading HF weights for cross-dataset linking...", flush=True)
                _, H_ref_raw, ref_meta, _ = load_hf_weights(
                    weights_dir=None if args.hf_repo else args.weights_dir,
                    hf_repo=args.hf_repo or None,
                    repo_type=args.repo_type,
                    need_gnn=False,
                    need_raw=True,
                )
                print(f"  Loaded {len(ref_meta):,} vectors in {time.perf_counter()-t_l:.2f}s", flush=True)
            n_linked = enrich_variables_from_hf_weights(
                session, H_ref_raw, ref_meta, design_vars,
                ollama_url=args.ollama_url,
                exclude_index=index_name,
                threshold=args.link_threshold,
                top_k=args.link_top_k,
            )
            print(f"  Linked {n_linked}/{len(design_vars)} variables to synonymous labels from HF weights (threshold={args.link_threshold})")

        payload = {
            "query": args.query,
            "research_question": args.research_question or f"Which variables should be measured to scientifically study {args.query}?",
            "index_name": index_name,
            "model": args.model,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "stats": g_stats,
            "study_design_variables": design_vars,
            "scientific_validity_assessment": validity_report,
            "study_design_markdown": report,
            "clean_variables": clean_vars,
            "clusters": clusters,
        }
        if args.output:
            out_path = Path(args.output)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"\nSaved {len(design_vars)} study-design variables to {out_path}")
        if args.croissant_output:
            cr_path = Path(args.croissant_output)
            cr_path.parent.mkdir(parents=True, exist_ok=True)
            cr_doc = build_croissant_jsonld(payload)
            cr_path.write_text(json.dumps(cr_doc, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Saved Croissant 1.0 JSON-LD ({len(cr_doc['recordSet'])} recordSets, {len(design_vars)} fields) to {cr_path}")
        if args.cdif_output:
            cdif_path = Path(args.cdif_output)
            cdif_path.parent.mkdir(parents=True, exist_ok=True)
            cdif_doc = build_cdif_jsonld(payload)
            cdif_path.write_text(json.dumps(cdif_doc, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Saved CDIF 1.1 JSON-LD ({len(cdif_doc['schema:variableMeasured'])} InstanceVariables) to {cdif_path}")


if __name__ == "__main__":
    main()
