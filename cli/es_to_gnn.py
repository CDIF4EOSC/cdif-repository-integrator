#!/usr/bin/env python3
"""
Elasticsearch Dataverse -> GNN -> Qdrant -> Variable Query pipeline.

1. Queries Elasticsearch `dataverse` index (Croissant JSON-LD datasets) for a topic
   (e.g. "drink water"), retrieving datasets that have `recordSet` variables.
2. Extracts all `recordSet[].field[]` variables (with dataset name, DOI/URL, file name,
   column name, dataType, description) as GNN nodes with dataset-sibling edges + k-NN edges.
3. Embeds on local GPU via fastembed-gpu (nomic-ai/nomic-embed-text-v1.5), runs 2-layer
   APPNP GNN message passing, and upserts into Qdrant under a dedicated index_name.
4. Queries palefire-api (/gnn/query) on that index to list all relevant variables.
"""

import argparse
import html
import json
import os
import re
import sys
import time
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
import requests
from requests.adapters import HTTPAdapter


UNIT_PATTERN = re.compile(
    r"(?:°\s?[CFK]|deg\s?[CF]|mg/L|µg/L|ug/L|ng/L|µS/cm|uS/cm|mS/cm|NTU|FNU|JTU|"
    r"CFU/\d*\s?mL|MPN/\d*\s?mL|ppm|ppb|pH\s?units?|m³/s|m3/s|L/s|L/min|Lpcd|"
    r"mg/L\s?CaCO3|mg/L\s?CaCO₃|mol/L|mmol/L|µmol/L|mV|kPa|hPa|mmHg|m/s|km/h)",
    re.IGNORECASE,
)


def extract_unit(fld: Optional[Dict[str, Any]], name: str, desc: str) -> str:
    """Extract unit of measure from explicit metadata fields first, then from name/description."""
    if isinstance(fld, dict):
        for k in ("unitText", "unitCode", "unitOfMeasure", "hasUnitOfMeasure", "unit", "units"):
            v = fld.get(k)
            if isinstance(v, dict):
                v = v.get("name") or v.get("value") or v.get("@value") or ""
            if isinstance(v, str) and v.strip():
                return html.unescape(v.strip())[:80]
    for txt in (name, desc):
        if txt:
            m = UNIT_PATTERN.search(txt)
            if m:
                return m.group(0).strip()
    return ""


def make_session(pool_size: int = 16) -> requests.Session:
    s = requests.Session()
    adapter = HTTPAdapter(pool_connections=pool_size, pool_maxsize=pool_size)
    s.mount("http://", adapter)
    s.mount("https://", adapter)
    return s


def slugify(text: str) -> str:
    s = re.sub(r"[^a-zA-Z0-9]+", "_", text.strip().lower()).strip("_")
    return f"es_{s[:48]}" if s else "es_query"


def fetch_cdif_variables(
    session: requests.Session,
    cdif_source: str,
) -> Tuple[List[Dict[str, Any]], str]:
    """
    Load a CDIF JSON-LD file (from HTTP URL or local path) and extract all
    schema:variableMeasured / variableMeasured / recordSet.field variables
    with their explicit units (schema:unitText), descriptions, and data types.
    Returns (nodes, dataset_name).
    """
    if cdif_source.startswith(("http://", "https://")):
        r = session.get(cdif_source, timeout=30)
        r.raise_for_status()
        doc = r.json()
    else:
        from pathlib import Path
        doc = json.loads(Path(cdif_source).read_text(encoding="utf-8"))

    ds_name = html.unescape(str(doc.get("schema:name") or doc.get("name") or "")).strip()
    ds_url = str(doc.get("schema:url") or doc.get("url") or doc.get("@id") or cdif_source).strip()
    ds_date = doc.get("schema:dateModified") or doc.get("dateModified") or doc.get("datePublished")

    nodes: List[Dict[str, Any]] = []
    seen = set()

    vm = doc.get("schema:variableMeasured") or doc.get("variableMeasured") or []
    if isinstance(vm, dict):
        vm = [vm]
    for item in vm:
        if not isinstance(item, dict):
            continue
        raw_name = html.unescape(str(item.get("schema:name") or item.get("name") or item.get("@id") or "")).lstrip("\ufeff").strip()
        if not raw_name:
            continue
        # Split semicolon-concatenated CSV headers into individual variable names
        if ";" in raw_name:
            cand_names = [part.lstrip("\ufeff").strip() for part in raw_name.split(";") if part.lstrip("\ufeff").strip()]
        else:
            cand_names = [raw_name]
        raw_desc = html.unescape(str(item.get("schema:description") or item.get("description") or "")).lstrip("\ufeff").strip()
        explicit_unit = html.unescape(str(
            item.get("schema:unitText") or item.get("unitText")
            or item.get("schema:unitCode") or item.get("unitCode")
            or item.get("unitOfMeasure") or ""
        )).strip()
        v_dtype = str(item.get("cdif:physicalDataType") or item.get("physicalDataType") or item.get("dataType") or "").strip()

        for v_name in cand_names:
            if not v_name or v_name.lower() in seen:
                continue
            seen.add(v_name.lower())
            v_desc = "" if len(cand_names) > 1 else raw_desc
            v_unit = (explicit_unit if len(cand_names) == 1 else "") or extract_unit(item if len(cand_names) == 1 else None, v_name, v_desc)
            safe_frag = re.sub(r"[^a-zA-Z0-9_.-]+", "_", v_name)
            var_id = f"{ds_url}#{safe_frag}" if len(cand_names) > 1 else (
                f"{ds_url}{item.get('@id')}" if str(item.get("@id", "")).startswith("#") else (item.get("@id") or f"{ds_url}#{safe_frag}")
            )

            parts = [f"Name: {v_name}", "Type: InstanceVariable, PropertyValue"]
            if v_unit:
                parts.append(f"Unit: {v_unit}")
            if v_desc and v_desc != v_name:
                parts.append(f"Description: {v_desc[:500]}")
            if v_dtype:
                parts.append(f"DataType: {v_dtype}")
            if ds_name:
                parts.append(f"Dataset: {ds_name[:250]}")
            text = "\n".join(parts)[:1800]

            triples = [
                {"subject": var_id, "predicate": "name", "object": v_name},
                {"subject": var_id, "predicate": "dataType", "object": v_dtype},
                {"subject": var_id, "predicate": "dataType", "object": v_dtype or "xsd:string"},
                {"subject": ds_url, "predicate": "variableMeasured", "object": var_id},
            ]
            if v_unit:
                triples.append({"subject": var_id, "predicate": "unitOfMeasure", "object": v_unit})

            nodes.append({
                "doc_id": var_id,
                "dataset_id": ds_url,
                "dataset_name": ds_name,
                "file_name": cdif_source.rsplit("/", 1)[-1],
                "variable_name": v_name,
                "unit": v_unit or None,
                "data_type": v_dtype,
                "node_types": ["InstanceVariable", "PropertyValue"],
                "batch_id": 0,
                "chunk_idx": len(nodes),
                "start_char": 0,
                "end_char": len(text),
                "text": text,
                "valid_at": ds_date,
                "triples": triples,
                "_batch_url": ds_url,
            })

    # Also include any recordSet[].field[] not already covered by variableMeasured
    rsets = doc.get("recordSet") or []
    if isinstance(rsets, dict):
        rsets = [rsets]
    for rs in rsets:
        if not isinstance(rs, dict):
            continue
        fields = rs.get("field") or []
        if isinstance(fields, dict):
            fields = [fields]
        for fld in fields:
            if not isinstance(fld, dict):
                continue
            f_name = html.unescape(str(fld.get("name") or "")).strip()
            if not f_name or f_name.lower() in seen:
                continue
            seen.add(f_name.lower())
            f_desc = html.unescape(str(fld.get("description") or "")).strip()
            f_unit = extract_unit(fld, f_name, f_desc)
            f_dtype = str(fld.get("dataType") or "").strip()
            var_id = f"{ds_url}#{f_name}"
            parts = [f"Name: {f_name}", "Type: InstanceVariable, cr:Field"]
            if f_unit:
                parts.append(f"Unit: {f_unit}")
            if f_desc and f_desc != f_name:
                parts.append(f"Description: {f_desc[:500]}")
            if f_dtype:
                parts.append(f"DataType: {f_dtype}")
            if ds_name:
                parts.append(f"Dataset: {ds_name[:250]}")
            text = "\n".join(parts)[:1800]
            nodes.append({
                "doc_id": var_id,
                "dataset_id": ds_url,
                "dataset_name": ds_name,
                "file_name": cdif_source.rsplit("/", 1)[-1],
                "variable_name": f_name,
                "unit": f_unit or None,
                "data_type": f_dtype,
                "node_types": ["InstanceVariable", "cr:Field"],
                "batch_id": 0,
                "chunk_idx": len(nodes),
                "start_char": 0,
                "end_char": len(text),
                "text": text,
                "valid_at": ds_date,
                "triples": [
                    {"subject": var_id, "predicate": "name", "object": f_name},
                    {"subject": var_id, "predicate": "dataType", "object": f_dtype or "sc:Text"},
                    {"subject": ds_url, "predicate": "variableMeasured", "object": var_id},
                ],
                "_batch_url": ds_url,
            })

    return nodes, ds_name


def fetch_qlever_dataset_variables(
    session: requests.Session,
    qlever_url: str,
    ds_id: str,
    ds_name: str,
    ds_date: Any,
    start_idx: int,
    max_vars: int = 200,
) -> List[Dict[str, Any]]:
    """
    Query QLever SPARQL for all variable triples (InstanceVariable / PropertyValue / variableMeasured)
    associated with a dataset DOI URI (e.g. https://doi.org/10.7910/DVN/IFV6SQ).
    """
    if not qlever_url or not ds_id.startswith("http"):
        return []
    sparql = f"""
    SELECT ?var ?p ?o WHERE {{
      {{ <{ds_id}> <http://schema.org/variableMeasured> ?var . }}
      UNION
      {{ <{ds_id}> <https://schema.org/variableMeasured> ?var . }}
      UNION
      {{ <{ds_id}> <http://schema.org/distribution> ?dist . ?dist ?dp ?var . ?var a <http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/InstanceVariable> . }}
      ?var ?p ?o .
    }} LIMIT {max_vars * 12}
    """
    try:
        r = session.get(
            qlever_url.rstrip("/"),
            params={"query": sparql},
            headers={"Accept": "application/sparql-results+json"},
            timeout=15,
        )
        if not r.ok:
            return []
        bindings = r.json().get("results", {}).get("bindings", [])
    except Exception:
        return []

    by_var: Dict[str, Dict[str, Any]] = {}
    for row in bindings:
        v = row["var"]["value"]
        p = row["p"]["value"]
        o = html.unescape(row["o"]["value"])
        p_short = p.rsplit("#", 1)[-1] if "#" in p else p.rstrip("/").rsplit("/", 1)[-1]
        rec = by_var.setdefault(v, {"name": "", "desc": "", "unit": "", "dtype": "", "triples": [], "literals": []})
        if len(rec["triples"]) < 32:
            rec["triples"].append({"subject": v, "predicate": p_short, "object": o})
        if p_short in ("name", "label", "title") and not rec["name"]:
            rec["name"] = o[:200]
        elif p_short in ("description", "definition", "comment") and not rec["desc"]:
            rec["desc"] = o[:500]
        elif p_short in ("unitText", "unitCode", "unitOfMeasure", "hasUnitOfMeasure", "unit") and not rec["unit"]:
            rec["unit"] = o[:120]
        elif p_short in ("physicalDataType", "dataType") and not rec["dtype"]:
            rec["dtype"] = o[:120]
        elif len(rec["literals"]) < 10 and not o.startswith("http"):
            rec["literals"].append(f"{p_short}: {o[:150]}")

    out: List[Dict[str, Any]] = []
    for var_uri, rec in list(by_var.items())[:max_vars]:
        vname = rec["name"] or var_uri.rsplit("#", 1)[-1]
        parts = [f"Name: {vname}", "Type: InstanceVariable, PropertyValue"]
        if rec["unit"]:
            parts.append(f"Unit: {rec['unit']}")
        if rec["desc"] and rec["desc"] != vname:
            parts.append(f"Description: {rec['desc']}")
        if rec["dtype"]:
            parts.append(f"DataType: {rec['dtype']}")
        if ds_name:
            parts.append(f"Dataset: {ds_name[:250]}")
        if rec["literals"]:
            parts.append(" | ".join(rec["literals"]))
        text = "\n".join(parts)[:1800]
        out.append({
            "doc_id": var_uri,
            "dataset_id": ds_id,
            "dataset_name": ds_name,
            "file_name": "",
            "variable_name": vname,
            "unit": rec["unit"] or None,
            "data_type": rec["dtype"],
            "node_types": ["InstanceVariable", "PropertyValue"],
            "batch_id": 0,
            "chunk_idx": start_idx + len(out),
            "start_char": 0,
            "end_char": len(text),
            "text": text,
            "valid_at": ds_date,
            "triples": rec["triples"] + [{"subject": ds_id, "predicate": "variableMeasured", "object": var_uri}],
            "_batch_url": ds_id,
        })
    return out


def fetch_es_variables(
    session: requests.Session,
    es_url: str,
    es_index: str,
    query: str,
    max_datasets: int = 50,
    max_vars_per_dataset: int = 200,
    qlever_url: str = "",
) -> Tuple[List[Dict[str, Any]], int, int]:
    """Query Elasticsearch for datasets, fetch variable triples from QLever (with ES recordSet fallback)."""
    body = {
        "size": max_datasets,
        "_source": ["name", "url", "description", "datePublished", "dateModified", "recordSet"],
        "query": {
            "bool": {
                "must": [
                    {"query_string": {"query": query, "default_operator": "AND"}},
                    {"exists": {"field": "recordSet.field"}},
                ]
                + ([] if qlever_url else [{"exists": {"field": "recordSet.field"}}])
            }
        },
    }
    r = session.post(f"{es_url.rstrip('/')}/{es_index}/_search", json=body, timeout=30)
    r.raise_for_status()
    hits = r.json().get("hits", {}).get("hits", [])

    nodes: List[Dict[str, Any]] = []
    qlever_hits = 0
    seen_ds = set()
    seen_vars = set()
    for h in hits:
        src = h.get("_source") or {}
        ds_id = src.get("url") or h.get("_id") or ""
        if ds_id in seen_ds:
            continue
        seen_ds.add(ds_id)
        ds_name = html.unescape(str(src.get("name") or "")).strip()
        ds_date = src.get("dateModified") or src.get("datePublished")

        if qlever_url:
            q_nodes = fetch_qlever_dataset_variables(
                session, qlever_url, ds_id, ds_name, ds_date, len(nodes), max_vars=max_vars_per_dataset
            )
            if q_nodes:
                nodes.extend(q_nodes)
                qlever_hits += len(q_nodes)
                continue

        record_sets = src.get("recordSet") or []
        if not isinstance(record_sets, list):
            record_sets = [record_sets]

        ds_var_count = 0
        for rs in record_sets:
            if not isinstance(rs, dict):
                continue
            fields = rs.get("field") or []
            if not isinstance(fields, list):
                fields = [fields]
            for fld in fields:
                if not isinstance(fld, dict):
                    continue
                if ds_var_count >= max_vars_per_dataset:
                    break
                f_name = html.unescape(str(fld.get("name") or "")).strip()
                f_desc = html.unescape(str(fld.get("description") or "")).strip()
                f_type = str(fld.get("dataType") or "").strip()
                f_unit = extract_unit(fld, f_name, f_desc)
                f_src = fld.get("source") or {}
                file_id = ""
                col_name = ""
                if isinstance(f_src, dict):
                    fo = f_src.get("fileObject") or {}
                    file_id = fo.get("@id", "") if isinstance(fo, dict) else str(fo)
                    ex = f_src.get("extract") or {}
                    col_name = ex.get("column", "") if isinstance(ex, dict) else ""

                parts = [f"Name: {f_name or col_name}", "Type: InstanceVariable, cr:Field"]
                if f_unit:
                    parts.append(f"Unit: {f_unit}")
                if f_desc and f_desc != f_name:
                    parts.append(f"Description: {f_desc[:500]}")
                if f_type:
                    parts.append(f"DataType: {f_type}")
                if file_id:
                    parts.append(f"File: {file_id}")
                if ds_name:
                    parts.append(f"Dataset: {ds_name[:250]}")
                text = "\n".join(parts)[:1800]

                var_key = (ds_id, (f_name or col_name).lower())
                if var_key in seen_vars:
                    continue
                seen_vars.add(var_key)
                var_id = f"{ds_id}#{file_id}:{f_name or col_name}" if ds_id else f"{h.get('_id')}#{len(nodes)}"
                triples = [
                    {"subject": var_id, "predicate": "name", "object": f_name or col_name},
                    {"subject": var_id, "predicate": "dataType", "object": f_type},
                    {"subject": ds_id, "predicate": "variableMeasured", "object": var_id},
                ]
                if f_unit:
                    triples.append({"subject": var_id, "predicate": "unitOfMeasure", "object": f_unit})
                nodes.append({
                    "doc_id": var_id,
                    "dataset_id": ds_id,
                    "dataset_name": ds_name,
                    "file_name": file_id,
                    "variable_name": f_name or col_name,
                    "unit": f_unit or None,
                    "data_type": f_type,
                    "node_types": ["InstanceVariable", "cr:Field"],
                    "batch_id": 0,
                    "chunk_idx": len(nodes),
                    "start_char": 0,
                    "end_char": len(text),
                    "text": text,
                    "valid_at": ds_date,
                    "triples": triples,
                    "_batch_url": ds_id,
                })
                ds_var_count += 1
    return nodes, len(hits), qlever_hits


def _pure_variable_text(node: Dict[str, Any]) -> str:
    """Build pure concept text (Name + Unit + Description + DataType, excluding File/Dataset context)."""
    keep = []
    for line in (node.get("text") or "").splitlines():
        if line.startswith(("Name:", "Unit:", "Description:", "DataType:")):
            keep.append(line)
    if not keep:
        keep.append(f"Name: {node.get('variable_name') or node.get('doc_id') or ''}")
    return "\n".join(keep)


def embed_fastembed(nodes: List[Dict[str, Any]], model_name: str, batch_size: int = 256) -> np.ndarray:
    from fastembed import TextEmbedding
    model = TextEmbedding(
        model_name=model_name,
        providers=["CUDAExecutionProvider", "CPUExecutionProvider"],
    )
    texts = [f"search_document: {_pure_variable_text(n)}" for n in nodes]
    vecs = list(model.embed(texts, batch_size=batch_size))
    return np.asarray(vecs, dtype=np.float32)


def build_gnn(
    H0_raw: np.ndarray,
    nodes: List[Dict[str, Any]],
    layers: int = 2,
    alpha: float = 0.5,
    knn: int = 5,
) -> Tuple[np.ndarray, Dict[str, Any]]:
    n = len(nodes)
    norms = np.linalg.norm(H0_raw, axis=1, keepdims=True)
    H0 = H0_raw / np.where(norms == 0, 1.0, norms)

    A = np.zeros((n, n), dtype=np.float32)

    # 1. Structural dataset-sibling sequential edges
    by_ds: Dict[str, List[int]] = {}
    for i, node in enumerate(nodes):
        by_ds.setdefault(node["dataset_id"], []).append(i)
    seq_edges = 0
    for idxs in by_ds.values():
        for pos in range(len(idxs) - 1):
            i, j = idxs[pos], idxs[pos + 1]
            A[i, j] = 1.0
            A[j, i] = 1.0
            seq_edges += 1

    # 2. Semantic k-NN edges
    sim = H0 @ H0.T
    np.fill_diagonal(sim, -1.0)
    k = min(knn, max(0, n - 1))
    sem_edges = 0
    if k > 0:
        top_idx = np.argpartition(sim, -k, axis=1)[:, -k:]
        for i in range(n):
            for j in top_idx[i]:
                s = float(sim[i, j])
                if s >= 0.5:
                    w = 0.6 * s
                    if w > A[i, j]:
                        A[i, j] = w
                        A[j, i] = max(A[j, i], w)
                        sem_edges += 1

    A = np.maximum(A, A.T)
    np.fill_diagonal(A, 1.0)
    deg = A.sum(axis=1)
    inv_sqrt = np.where(deg > 0, 1.0 / np.sqrt(deg), 0.0)
    A_hat = (inv_sqrt[:, None] * A) * inv_sqrt[None, :]

    H = H0.copy()
    for _ in range(layers):
        H = (1.0 - alpha) * (A_hat @ H) + alpha * H0
    out_norms = np.linalg.norm(H, axis=1, keepdims=True)
    H = H / np.where(out_norms == 0, 1.0, out_norms)

    return H, {
        "nodes": n,
        "seq_edges": seq_edges,
        "sem_edges": sem_edges,
        "total_edges": int((np.count_nonzero(A) - n) // 2),
        "layers": layers,
        "alpha": alpha,
        "knn": knn,
    }


def upsert_qdrant(
    session: requests.Session,
    qdrant_url: str,
    index_name: str,
    H_gnn: np.ndarray,
    H_raw: np.ndarray,
    nodes: List[Dict[str, Any]],
    g_stats: Dict[str, Any],
    query: str,
) -> None:
    qurl = qdrant_url.rstrip("/")
    dim = int(H_gnn.shape[1])

    session.post(
        f"{qurl}/collections/gnn_vectors/points/delete?wait=true",
        json={"filter": {"must": [{"key": "index_name", "match": {"value": index_name}}]}},
        timeout=30,
    ).raise_for_status()

    for start in range(0, len(nodes), 256):
        end = min(start + 256, len(nodes))
        pts = []
        for i in range(start, end):
            pl = dict(nodes[i])
            pl["index_name"] = index_name
            pl["_seq_idx"] = i
            pts.append({
                "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"gnn:{index_name}:{i}")),
                "vector": {"gnn": H_gnn[i].tolist(), "raw": H_raw[i].tolist()},
                "payload": pl,
            })
        session.put(
            f"{qurl}/collections/gnn_vectors/points?wait={'true' if end == len(nodes) else 'false'}",
            json={"points": pts},
            timeout=60,
        ).raise_for_status()

    session.put(
        f"{qurl}/collections/gnn_index_meta/points?wait=true",
        json={
            "points": [{
                "id": str(uuid.uuid5(uuid.NAMESPACE_URL, f"meta:{index_name}")),
                "vector": [0.0],
                "payload": {
                    "index_name": index_name,
                    "embed_model": "nomic-embed-text",
                    "croissant_url": f"es://dataverse?q={query}",
                    "g_stats": g_stats,
                    "vector_dim": dim,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                },
            }]
        },
        timeout=15,
    ).raise_for_status()


def cluster_gnn_variables(
    H_gnn: np.ndarray,
    nodes: List[Dict[str, Any]],
    threshold: float = 0.78,
    min_cluster_size: int = 2,
    top_clusters: int = 12,
) -> List[Dict[str, Any]]:
    """
    Fast greedy cosine-similarity clustering on GNN embeddings H_gnn.
    Groups similar/synonymous variables across datasets into measurable variable concepts.
    """
    n = len(nodes)
    if n == 0:
        return []
    sim = H_gnn @ H_gnn.T
    assigned = np.zeros(n, dtype=bool)
    clusters: List[Dict[str, Any]] = []

    # Order seeds by degree (number of neighbors >= threshold) so densest concepts form first
    degrees = (sim >= threshold).sum(axis=1)
    order = np.argsort(-degrees)

    for seed in order:
        if assigned[seed]:
            continue
        members = [int(j) for j in np.where((sim[seed] >= threshold) & (~assigned))[0]]
        if len(members) < min_cluster_size:
            continue
        for j in members:
            assigned[j] = True
        # Pick medoid (highest avg similarity to cluster members)
        sub_sim = sim[np.ix_(members, members)].mean(axis=1)
        medoid_idx = members[int(np.argmax(sub_sim))]
        datasets = sorted({nodes[j]["dataset_name"] or nodes[j]["dataset_id"] for j in members})
        var_names = list(dict.fromkeys(nodes[j]["variable_name"] for j in members))
        data_types = sorted({nodes[j]["data_type"] for j in members if nodes[j].get("data_type")})
        clusters.append({
            "concept": nodes[medoid_idx]["variable_name"],
            "description": nodes[medoid_idx]["text"].splitlines()[0],
            "size": len(members),
            "dataset_count": len(datasets),
            "datasets": datasets[:5],
            "variables": var_names[:15],
            "data_types": data_types,
        })

    clusters.sort(key=lambda c: (c["dataset_count"], c["size"]), reverse=True)
    return clusters[:top_clusters]


def synthesize_study_variables(
    session: requests.Session,
    ollama_url: str,
    model: str,
    query: str,
    clusters: List[Dict[str, Any]],
    top_results: List[Dict[str, Any]],
    chunk_size: int = 40,
) -> str:
    """
    Use LLM in chunks to turn ALL retrieved Dataverse variables into structured
    study-design Markdown tables without dropping variables to context limits.
    """
    if not top_results:
        return ""
    chunks = [top_results[i : i + chunk_size] for i in range(0, len(top_results), chunk_size)]
    reports: List[str] = []
    for c_idx, ch in enumerate(chunks, 1):
        lines = [f"- {r['snippet']} (Source: {r['contentUrl']})" for r in ch]
        context = "\n".join(lines)
        prompt = (
            f"You are a scientific data curator designing an AI-ready Croissant dataset for a study on: \"{query}\" "
            f"(Chunk {c_idx}/{len(chunks)}, {len(ch)} variables).\n\n"
            f"Below are raw source variables retrieved from Dataverse repositories:\n{context}\n\n"
            "Classify EVERY SINGLE source variable above into clear thematic groups (e.g. Water Quality, Water Usage/Flow, "
            "Pollution & Nutrients, Hydrology/Geography, Socio-Economic/Context). Do NOT omit any variable.\n"
            "Clearly distinguish each **Original Field** (exact raw column name from the source file) from its **Canonical Variable** "
            "(clean, human-readable scientific name).\n"
            "For EACH group, output a clean Markdown table with these exact 6 columns:\n"
            "| Original Field | Canonical Variable | Definition | Unit | Source Dataset | Transformation |\n"
            "Rules:\n"
            "- `Original Field`: exact raw column name (e.g. `TDN_load`).\n"
            "- `Canonical Variable`: standardized scientific variable name (e.g. `Total dissolved nitrogen load`).\n"
            "- `Definition`: concise 1-sentence scientific definition of what is measured.\n"
            "- `Unit`: unit of measure (use extracted `Unit:` if present, otherwise standard scientific unit like `kg/year`, `mg/L`, `°C`, or `dimensionless`; NEVER put data types like `sc:Float`).\n"
            "- `Source Dataset`: ALWAYS output the exact dataset URL/DOI (e.g. `https://doi.org/...`) from `(Source: ...)` — never just the title.\n"
            "- `Transformation`: `None` if used directly, or explicitly document any unit conversion/aggregation/normalization needed."
        )
        print(f"  Synthesizing chunk {c_idx}/{len(chunks)} ({len(ch)} vars)...", flush=True)
        r = session.post(
            f"{ollama_url.rstrip('/')}/api/chat",
            json={
                "model": model,
                "think": False,
                "stream": False,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=(10, 300),
        )
        r.raise_for_status()
        part = r.json().get("message", {}).get("content", "").strip()
        if part:
            reports.append(part)
    return "\n\n".join(reports)


def assess_scientific_validity(
    session: requests.Session,
    ollama_url: str,
    model: str,
    query: str,
    research_question: str,
    design_vars: List[Dict[str, str]],
    clusters: List[Dict[str, Any]],
) -> str:
    """
    Separate Research Question Alignment & Scientific Validity assessment
    evaluating the curated variable schema for coverage, gaps, unit harmonization,
    and methodological rigor.
    """
    rq = research_question.strip() or f"Which variables should be measured to scientifically study {query}?"
    var_lines = [
        f"- [{v.get('group', '')}] {v.get('canonical_variable')} (raw: {v.get('original_field')}, "
        f"unit: {v.get('unit')}, transform: {v.get('transformation')}, source: {v.get('source_dataset')})"
        for v in design_vars[:120]
    ]
    cluster_lines = [
        f"- Cluster '{c['concept']}': {c['size']} vars across {c['dataset_count']} dataset(s)"
        for c in clusters[:12]
    ]
    prompt = (
        f"You are a senior research methodologist performing a **Research Question Alignment & Scientific Validity Assessment**.\n\n"
        f"**Research Question:** {rq}\n"
        f"**Topic:** {query}\n"
        f"**Total Curated Variables:** {len(design_vars)}\n\n"
        f"**GNN Variable Clusters:**\n" + "\n".join(cluster_lines) + "\n\n"
        f"**Curated Variables (sample up to 120):**\n" + "\n".join(var_lines) + "\n\n"
        "Provide a structured, rigorous scientific assessment with these exact 4 sections:\n"
        "### 1. Research Question Alignment\n"
        "- Classify the curated variables into: **Primary Outcomes (Dependent)**, **Key Predictors (Independent)**, **Confounders / Covariates**, and **Out-of-Scope / Low-Relevance**.\n"
        "### 2. Scientific Validity & Coverage Gaps\n"
        "- Identify critical domain variables that are **missing** from the retrieved Dataverse datasets and must be added or sourced externally for a valid study.\n"
        "### 3. Unit Harmonization, Scale & Bias Risks\n"
        "- Flag unit incompatibilities, mixed spatial/temporal scales (e.g., basin-level vs. household-level), proxy/measurement errors, and transformation requirements.\n"
        "### 4. AI-Readiness & Study-Design Recommendations\n"
        "- Give 3-5 concrete, actionable steps to turn this Croissant schema into a scientifically valid, AI-ready dataset."
    )
    r = session.post(
        f"{ollama_url.rstrip('/')}/api/chat",
        json={
            "model": model,
            "think": False,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
        },
        timeout=(10, 300),
    )
    r.raise_for_status()
    return r.json().get("message", {}).get("content", "").strip()


def print_clean_variables(results: List[Dict[str, Any]], nodes: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """Print and return a clean deduplicated list of retrieved variables with their units of measure."""
    by_id = {n["doc_id"]: n for n in nodes}
    seen = set()
    rows = []
    for item in results:
        n = by_id.get(item.get("doc_id") or "")
        vname = (n.get("variable_name") if n else "") or (item.get("doc_id") or "").split(":")[-1]
        key = vname.strip().lower()
        if not key or key in seen:
            continue
        seen.add(key)
        unit = (n.get("unit") if n else None) or "—"
        dtype = (n.get("data_type") if n else "") or "—"
        ds = (n.get("dataset_name") if n else "") or item.get("contentUrl") or ""
        ds_url = (n.get("dataset_id") if n else "") or item.get("contentUrl") or ""
        rows.append((unit != "—", float(item.get("score", 0.0)), vname, unit, dtype, ds, ds_url))

    # Put variables with explicit units first, then by GNN+BM25 score
    rows.sort(key=lambda r: (r[0], r[1]), reverse=True)
    with_units = sum(1 for r in rows if r[0])
    print(f"\n=== Clean Variables & Units ({len(rows)} unique, {with_units} with explicit units) ===")
    print("| # | Variable | Unit | DataType | Score | Dataset |")
    print("|---:|---|---|---|---:|---|")
    clean_list = []
    for idx, (_, sc, vname, unit, dtype, ds, ds_url) in enumerate(rows, 1):
        print(f"| {idx} | `{vname}` | {unit} | {dtype} | {sc:.3f} | {ds[:60]} |")
        clean_list.append({
            "rank": idx,
            "variable": vname,
            "unit": None if unit == "—" else unit,
            "data_type": None if dtype == "—" else dtype,
            "score": round(sc, 4),
            "dataset": ds,
            "dataset_url": ds_url,
        })
    return clean_list


def parse_study_design_tables(markdown: Optional[str], nodes: Optional[List[Dict[str, Any]]] = None) -> List[Dict[str, str]]:
    """Parse 6-column Markdown tables (distinguishing source vs curated variables) into structured JSON rows."""
    if not markdown:
        return []
    var_to_info: Dict[str, Dict[str, str]] = {}
    name_to_url: Dict[str, str] = {}
    for n in nodes or []:
        url = n.get("dataset_id") or n.get("_batch_url") or ""
        if not url:
            continue
        vn = (n.get("variable_name") or "").strip().lower()
        if vn and vn not in var_to_info:
            var_to_info[vn] = {"url": url, "file": n.get("file_name") or ""}
        dn = (n.get("dataset_name") or "").strip().lower()
        if dn and dn not in name_to_url:
            name_to_url[dn] = url

    rows: List[Dict[str, str]] = []
    seen_keys = set()
    current_group = ""
    for line in markdown.splitlines():
        s = line.strip()
        if s.startswith("#"):
            current_group = s.lstrip("#").strip()
            continue
        if not (s.startswith("|") and s.endswith("|")):
            continue
        cells = [c.strip().strip("`") for c in s.strip("|").split("|")]
        if len(cells) < 4:
            continue
        if cells[0].lower() in ("original field", "variable", "cluster") or all(set(c) <= set("-: ") for c in cells):
            continue

        if len(cells) >= 6:
            orig_field, canonical_var, definition, unit, src_val, transform = cells[:6]
        else:
            orig_field = cells[0]
            canonical_var = cells[0]
            unit = cells[1]
            definition = cells[2]
            src_val = cells[3]
            transform = "None"

        info = var_to_info.get(orig_field.lower()) or {}
        m_url = re.search(r"https?://[^\s)\]>]+", src_val)
        if m_url:
            src_url = m_url.group(0).rstrip(".,;")
        else:
            src_url = info.get("url", "")
            if not src_url:
                low_src = src_val.lower()
                for dn, u in name_to_url.items():
                    if low_src in dn or dn[:30] in low_src:
                        src_url = u
                        break
            if not src_url:
                src_url = src_val

        dedup_key = (orig_field.lower(), src_url)
        if dedup_key in seen_keys:
            continue
        seen_keys.add(dedup_key)

        rows.append({
            "group": current_group,
            "original_field": orig_field,
            "canonical_variable": canonical_var,
            "definition": definition,
            "unit": unit,
            "source_dataset": src_url,
            "source_file": info.get("file", ""),
            "source_column": orig_field,
            "transformation": transform or "None",
        })
    return rows


def enrich_variables_from_qdrant(
    session: requests.Session,
    qdrant_url: str,
    design_vars: List[Dict[str, Any]],
    exclude_index: str = "",
    threshold: float = 0.80,
    top_k: int = 5,
) -> int:
    """
    Search Qdrant gnn_vectors across all indexed datasets to find synonymous variables
    with different labels, and attach them as `aliases` and `qdrant_matches` on each row.
    """
    if not design_vars or not qdrant_url:
        return 0
    from fastembed import TextEmbedding
    model = TextEmbedding(
        model_name="nomic-ai/nomic-embed-text-v1.5",
        providers=["CUDAExecutionProvider", "CPUExecutionProvider"],
    )
    texts = [
        f"search_query: {v.get('canonical_variable') or v.get('original_field')} — {v.get('definition', '')}"
        for v in design_vars
    ]
    q_vecs = list(model.embed(texts, batch_size=64))
    qurl = qdrant_url.rstrip("/")
    linked_count = 0

    for row, vec in zip(design_vars, q_vecs):
        orig = (row.get("original_field") or "").strip().lower()
        canon = (row.get("canonical_variable") or "").strip().lower()
        body: Dict[str, Any] = {
            "vector": {"name": "raw", "vector": vec.tolist()},
            "limit": top_k * 3,
            "score_threshold": threshold,
            "with_payload": True,
            "with_vector": False,
            "filter": {
                "must": [{"key": "node_types", "match": {"value": "InstanceVariable"}}],
                **({"must_not": [{"key": "index_name", "match": {"value": exclude_index}}]} if exclude_index else {}),
            },
        }
        try:
            r = session.post(f"{qurl}/collections/gnn_vectors/points/search", json=body, timeout=15)
            if not r.ok:
                continue
            hits = r.json().get("result") or []
        except Exception:
            continue

        aliases: List[str] = []
        matches: List[Dict[str, Any]] = []
        seen_labels = {orig, canon}
        for h in hits:
            pl = h.get("payload") or {}
            lbl = (pl.get("variable_name") or "").strip()
            if not lbl:
                m = re.match(r"Name:\s*([^\n]+)", pl.get("text") or "")
                lbl = m.group(1).strip() if m else ""
            if not lbl or lbl.lower() in seen_labels or len(lbl) > 80:
                continue
            seen_labels.add(lbl.lower())
            # Resolve to an http(s) URI; never emit local file:// paths in sameAs
            cand_sources = [
                pl.get("dataset_id") or "",
                *(pl.get("parent_docs") or []),
                pl.get("_batch_url") or "",
                pl.get("doc_id") or "",
            ]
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
                "score": round(float(h.get("score", 0.0)), 3),
            })
            if len(matches) >= top_k:
                break
        if matches:
            row["aliases"] = aliases
            row["qdrant_matches"] = matches
            linked_count += 1
    return linked_count


def build_croissant_jsonld(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Build a valid Croissant 1.0 JSON-LD dataset distinguishing source fields from curated canonical variables."""
    query = payload.get("query", "study")
    design_vars = payload.get("study_design_variables") or []
    clean_map = {
        (v.get("variable") or "").strip().lower(): v
        for v in (payload.get("clean_variables") or [])
    }

    by_group: Dict[str, List[Dict[str, Any]]] = {}
    sources: List[str] = []
    for row in design_vars:
        grp = row.get("group") or "Variables"
        by_group.setdefault(grp, []).append(row)
        src = row.get("source_dataset") or ""
        if src and src not in sources:
            sources.append(src)

    xsd_to_sc = {
        "xsd:double": "sc:Float",
        "xsd:float": "sc:Float",
        "xsd:decimal": "sc:Float",
        "xsd:integer": "sc:Integer",
        "xsd:int": "sc:Integer",
        "xsd:boolean": "sc:Boolean",
        "xsd:date": "sc:Date",
        "xsd:string": "sc:Text",
    }
    distribution = []
    for src in sources:
        is_csv = src.lower().endswith((".csv", ".tsv", ".tab"))
        distribution.append({
            "@type": "cr:FileObject",
            "@id": src,
            "name": src.rsplit("/", 1)[-1] or src,
            "contentUrl": src,
            "encodingFormat": "text/csv" if is_csv else "text/html",
            **({} if is_csv else {"description": "Dataset DOI landing page — resolve downloadable tabular file before loading"}),
        })

    record_sets = []
    for g_idx, (grp_name, grp_rows) in enumerate(by_group.items(), 1):
        fields = []
        for row in grp_rows:
            orig_field = row.get("original_field") or row.get("variable") or ""
            canonical_var = row.get("canonical_variable") or orig_field
            definition = row.get("definition") or row.get("measurement_description") or canonical_var
            unit = row.get("unit") or row.get("unit_of_measure") or ""
            transform = (row.get("transformation") or "None").strip()
            cv = clean_map.get(orig_field.strip().lower()) or {}
            raw_dt = row.get("data_type") or cv.get("data_type") or "sc:Text"
            dtype = xsd_to_sc.get(raw_dt, raw_dt if raw_dt.startswith("sc:") else "sc:Text")
            src = row.get("source_dataset") or ""
            alt_names = [orig_field] + [a for a in (row.get("aliases") or []) if a.lower() != orig_field.lower()]
            fld: Dict[str, Any] = {
                "@type": "cr:Field",
                "@id": f"group_{g_idx}/{re.sub(r'[^a-zA-Z0-9_.-]+', '_', orig_field)}",
                "name": canonical_var,
                "alternateName": alt_names if len(alt_names) > 1 else orig_field,
                "description": definition,
                "dataType": dtype,
            }
            if unit:
                fld["unitText"] = unit
            if src:
                fld["source"] = {
                    "fileObject": {"@id": src},
                    "extract": {"column": orig_field},
                }
            if transform and transform.lower() != "none":
                fld["transform"] = [{"description": transform}]
            if row.get("qdrant_matches"):
                fld["sameAs"] = row["qdrant_matches"]
            fields.append(fld)
        record_sets.append({
            "@type": "cr:RecordSet",
            "@id": f"group_{g_idx}",
            "name": grp_name,
            "description": f"Curated variable group for '{query}': {grp_name}",
            "field": fields,
        })

    return {
        "@context": {
            "@language": "en",
            "@vocab": "https://schema.org/",
            "cr": "http://mlcommons.org/croissant/",
            "dct": "http://purl.org/dc/terms/",
            "sc": "https://schema.org/",
            "conformsTo": "dct:conformsTo",
            "dataType": {"@id": "cr:dataType", "@type": "@vocab"},
            "extract": "cr:extract",
            "field": "cr:field",
            "fileObject": "cr:fileObject",
            "recordSet": "cr:recordSet",
            "source": "cr:source",
        },
        "@type": "sc:Dataset",
        "conformsTo": "http://mlcommons.org/croissant/1.0",
        "name": f"Curated Study Variables: {query}",
        "description": f"GNN-clustered and LLM-curated Croissant 1.0 variable schema for '{query}' ({len(design_vars)} variables across {len(record_sets)} groups).",
        "datePublished": payload.get("created_at") or datetime.now(timezone.utc).isoformat(),
        "keywords": [query, "GNN", "Croissant", "study-design"],
        "distribution": distribution,
        "recordSet": record_sets,
    }


# Linear unit families: family -> list of (canonical_symbol, display_name, qudt_uri, factor_to_base, aliases)
_LINEAR_UNIT_FAMILIES: Dict[str, List[Tuple[str, str, str, float, Tuple[str, ...]]]] = {
    "length": [
        ("mm", "Millimeter", "http://qudt.org/vocab/unit/MilliM", 1e-3, ("mm", "millimeter", "millimeters", "millimetre", "millimetres")),
        ("cm", "Centimeter", "http://qudt.org/vocab/unit/CentiM", 1e-2, ("cm", "centimeter", "centimeters", "centimetre", "centimetres")),
        ("m", "Meter", "http://qudt.org/vocab/unit/M", 1.0, ("m", "meter", "meters", "metre", "metres")),
        ("km", "Kilometer", "http://qudt.org/vocab/unit/KiloM", 1e3, ("km", "kilometer", "kilometers", "kilometre", "kilometres")),
        ("mi", "Mile", "http://qudt.org/vocab/unit/MI", 1609.344, ("mi", "mile", "miles")),
    ],
    "mass": [
        ("µg", "Microgram", "http://qudt.org/vocab/unit/MicroGM", 1e-9, ("µg", "ug", "mcg", "microgram", "micrograms")),
        ("mg", "Milligram", "http://qudt.org/vocab/unit/MilliGM", 1e-6, ("mg", "milligram", "milligrams")),
        ("g", "Gram", "http://qudt.org/vocab/unit/GM", 1e-3, ("g", "gram", "grams")),
        ("kg", "Kilogram", "http://qudt.org/vocab/unit/KiloGM", 1.0, ("kg", "kilogram", "kilograms")),
        ("t", "Metric ton", "http://qudt.org/vocab/unit/TONNE", 1e3, ("t", "tonne", "tonnes", "metric ton", "metric tons")),
    ],
    "volume": [
        ("mL", "Milliliter", "http://qudt.org/vocab/unit/MilliL", 1e-3, ("ml", "milliliter", "milliliters", "millilitre", "millilitres")),
        ("L", "Liter", "http://qudt.org/vocab/unit/L", 1.0, ("l", "liter", "liters", "litre", "litres")),
        ("m³", "Cubic meter", "http://qudt.org/vocab/unit/M3", 1e3, ("m3", "m³", "cubic meter", "cubic meters")),
    ],
    "area": [
        ("m²", "Square meter", "http://qudt.org/vocab/unit/M2", 1.0, ("m2", "m²", "sq m", "square meter", "square meters")),
        ("ha", "Hectare", "http://qudt.org/vocab/unit/HA", 1e4, ("ha", "hectare", "hectares")),
        ("km²", "Square kilometer", "http://qudt.org/vocab/unit/KiloM2", 1e6, ("km2", "km²", "sq km", "square kilometer", "square kilometers")),
    ],
    "pressure": [
        ("Pa", "Pascal", "http://qudt.org/vocab/unit/PA", 1.0, ("pa", "pascal", "pascals")),
        ("hPa", "Hectopascal", "http://qudt.org/vocab/unit/HectoPA", 1e2, ("hpa", "hectopascal", "mbar", "millibar")),
        ("kPa", "Kilopascal", "http://qudt.org/vocab/unit/KiloPA", 1e3, ("kpa", "kilopascal")),
        ("bar", "Bar", "http://qudt.org/vocab/unit/BAR", 1e5, ("bar",)),
        ("atm", "Standard atmosphere", "http://qudt.org/vocab/unit/ATM", 101325.0, ("atm", "atmosphere")),
        ("mmHg", "Millimeter of mercury", "http://qudt.org/vocab/unit/MilliM_HG", 133.322387, ("mmhg", "torr")),
    ],
    "speed": [
        ("m/s", "Meters per second", "http://qudt.org/vocab/unit/M-PER-SEC", 1.0, ("m/s", "m s-1", "mps")),
        ("km/h", "Kilometers per hour", "http://qudt.org/vocab/unit/KiloM-PER-HR", 1.0 / 3.6, ("km/h", "kph", "kmh")),
        ("kn", "Knot", "http://qudt.org/vocab/unit/KN", 0.514444, ("kn", "kt", "knot", "knots")),
    ],
    "flow": [
        ("L/min", "Liters per minute", "http://qudt.org/vocab/unit/L-PER-MIN", 1.0 / 60000.0, ("l/min", "lpm")),
        ("L/s", "Liters per second", "http://qudt.org/vocab/unit/L-PER-SEC", 1e-3, ("l/s", "lps")),
        ("m³/s", "Cubic meters per second", "http://qudt.org/vocab/unit/M3-PER-SEC", 1.0, ("m3/s", "m³/s", "cumecs")),
    ],
    "concentration": [
        ("ng/L", "Nanograms per liter", "http://qudt.org/vocab/unit/NanoGM-PER-L", 1e-6, ("ng/l", "ppt")),
        ("µg/L", "Micrograms per liter", "http://qudt.org/vocab/unit/MicroGM-PER-L", 1e-3, ("µg/l", "ug/l", "ppb")),
        ("mg/L", "Milligrams per liter", "http://qudt.org/vocab/unit/MilliGM-PER-L", 1.0, ("mg/l", "ppm")),
        ("g/L", "Grams per liter", "http://qudt.org/vocab/unit/GM-PER-L", 1e3, ("g/l",)),
    ],
    "conductivity": [
        ("µS/cm", "Microsiemens per centimeter", "http://qudt.org/vocab/unit/MicroS-PER-CentiM", 1e-3, ("µs/cm", "us/cm")),
        ("mS/cm", "Millisiemens per centimeter", "http://qudt.org/vocab/unit/MilliS-PER-CentiM", 1.0, ("ms/cm",)),
    ],
    "time": [
        ("s", "Second", "http://qudt.org/vocab/unit/SEC", 1.0, ("s", "sec", "second", "seconds")),
        ("min", "Minute", "http://qudt.org/vocab/unit/MIN", 60.0, ("min", "minute", "minutes")),
        ("h", "Hour", "http://qudt.org/vocab/unit/HR", 3600.0, ("h", "hr", "hour", "hours")),
        ("d", "Day", "http://qudt.org/vocab/unit/DAY", 86400.0, ("d", "day", "days")),
        ("yr", "Year", "http://qudt.org/vocab/unit/YR", 31557600.0, ("yr", "yrs", "year", "years", "a")),
    ],
    "energy": [
        ("J", "Joule", "http://qudt.org/vocab/unit/J", 1.0, ("j", "joule", "joules")),
        ("kJ", "Kilojoule", "http://qudt.org/vocab/unit/KiloJ", 1e3, ("kj", "kilojoule", "kilojoules")),
        ("MJ", "Megajoule", "http://qudt.org/vocab/unit/MegaJ", 1e6, ("mj", "megajoule", "megajoules")),
        ("kWh", "Kilowatt-hour", "http://qudt.org/vocab/unit/KiloW-HR", 3.6e6, ("kwh", "kilowatt-hour")),
    ],
}


_PINT_UREG = None
_QUDT_CACHE: Optional[Dict[str, str]] = None


def _lookup_qudt_uri(u_str: str) -> Optional[str]:
    """Resolve a unit symbol/label/UCUM code to an official QUDT URI from the local cached vocabulary."""
    global _QUDT_CACHE
    if _QUDT_CACHE is None:
        from pathlib import Path
        cache_path = Path(__file__).resolve().parent / "qudt_units_cache.json"
        if cache_path.exists():
            try:
                _QUDT_CACHE = json.loads(cache_path.read_text(encoding="utf-8"))
            except Exception:
                _QUDT_CACHE = {}
        else:
            _QUDT_CACHE = {}
    if not _QUDT_CACHE or not u_str:
        return None
    exact = _QUDT_CACHE.get("exact") if isinstance(_QUDT_CACHE.get("exact"), dict) else {}
    lower = _QUDT_CACHE.get("lower") if isinstance(_QUDT_CACHE.get("lower"), dict) else _QUDT_CACHE
    raw = u_str.strip()
    exact_cands = [
        raw,
        raw.replace("m3", "m³").replace("m2", "m²").replace("ug", "µg").replace("uS/", "µS/"),
    ]
    if "/" in raw:
        num, den = raw.split("/", 1)
        exact_cands.append(f"{num}.{den}-1")
        if den.endswith("2"):
            exact_cands.append(f"{num}.{den[:-1]}-2")
        if den.endswith("3"):
            exact_cands.append(f"{num}.{den[:-1]}-3")
    for c in exact_cands:
        if c in exact:
            return exact[c]

    low = raw.lower()
    low_cands = [
        low,
        low.rstrip("s") if len(low) > 3 and low.endswith("s") else low,
        low.replace("m3", "m³").replace("m2", "m²").replace("ug", "µg").replace("us/", "µs/"),
        low.replace("°", "deg "),
    ]
    if "/" in low:
        num, den = low.split("/", 1)
        low_cands.append(f"{num}.{den}-1")
        if den.endswith("2"):
            low_cands.append(f"{num}.{den[:-1]}-2")
        if den.endswith("3"):
            low_cands.append(f"{num}.{den[:-1]}-3")
    for c in low_cands:
        if c in lower:
            return lower[c]
    return None


def _get_pint_ureg():
    global _PINT_UREG
    if _PINT_UREG is None:
        try:
            import pint
            _PINT_UREG = pint.UnitRegistry()
        except Exception:
            _PINT_UREG = False
    return _PINT_UREG or None


def _pint_parse_unit(ureg: Any, u_str: str) -> str:
    s = (u_str or "").strip()
    low = s.lower().replace("°", "").strip()
    aliases = {
        "c": "degC", "celsius": "degC", "celcius": "degC", "degc": "degC",
        "f": "degF", "fahrenheit": "degF", "degf": "degF",
        "k": "kelvin", "kelvin": "kelvin", "kalvin": "kelvin",
    }
    return aliases.get(low, s.replace("°", "deg").replace("µ", "u"))


def _normalize_unit_and_equivalents(
    unit: str,
    value: Any = None,
    candidate_units: Optional[List[str]] = None,
) -> Tuple[str, List[Dict[str, Any]]]:
    """Normalize unit spellings and compute equivalent units (built-in QUDT families + pint + GNN candidates)."""
    u_raw = (unit or "").strip()
    if not u_raw:
        return "", []
    u_low = u_raw.lower().replace("°", "").replace("deg", "").strip()
    num: Optional[float] = None
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        num = float(value)

    norm_unit = u_raw
    eqs: List[Dict[str, Any]] = []

    # 1. Affine temperature family: °C <-> K <-> °F
    if u_low in ("c", "celsius", "celcius"):
        norm_unit = "°C"
        eqs = [
            {"@type": "schema:PropertyValue", "schema:name": "Kelvin", "schema:unitText": "K",
             "schema:unitCode": "http://qudt.org/vocab/unit/K",
             **({"schema:value": round(num + 273.15, 4)} if num is not None else {})},
            {"@type": "schema:PropertyValue", "schema:name": "Fahrenheit", "schema:unitText": "°F",
             "schema:unitCode": "http://qudt.org/vocab/unit/DEG_F",
             **({"schema:value": round(num * 9.0 / 5.0 + 32.0, 4)} if num is not None else {})},
        ]
    elif u_low in ("k", "kelvin", "kalvin"):
        norm_unit = "K"
        eqs = [
            {"@type": "schema:PropertyValue", "schema:name": "Celsius", "schema:unitText": "°C",
             "schema:unitCode": "http://qudt.org/vocab/unit/DEG_C",
             **({"schema:value": round(num - 273.15, 4)} if num is not None else {})},
            {"@type": "schema:PropertyValue", "schema:name": "Fahrenheit", "schema:unitText": "°F",
             "schema:unitCode": "http://qudt.org/vocab/unit/DEG_F",
             **({"schema:value": round((num - 273.15) * 9.0 / 5.0 + 32.0, 4)} if num is not None else {})},
        ]
    elif u_low in ("f", "fahrenheit"):
        norm_unit = "°F"
        c_val = (num - 32.0) * 5.0 / 9.0 if num is not None else None
        eqs = [
            {"@type": "schema:PropertyValue", "schema:name": "Celsius", "schema:unitText": "°C",
             "schema:unitCode": "http://qudt.org/vocab/unit/DEG_C",
             **({"schema:value": round(c_val, 4)} if c_val is not None else {})},
            {"@type": "schema:PropertyValue", "schema:name": "Kelvin", "schema:unitText": "K",
             "schema:unitCode": "http://qudt.org/vocab/unit/K",
             **({"schema:value": round(c_val + 273.15, 4)} if c_val is not None else {})},
        ]
    else:
        # 2. Proportional linear families
        u_key = u_raw.lower().strip()
        for members in _LINEAR_UNIT_FAMILIES.values():
            matched = next((m for m in members if u_key in m[4]), None)
            if matched:
                src_sym, _, _, src_factor, _ = matched
                norm_unit = src_sym
                for sym, name, qudt, factor, _ in members:
                    if sym == src_sym:
                        continue
                    entry: Dict[str, Any] = {
                        "@type": "schema:PropertyValue",
                        "schema:name": name,
                        "schema:unitText": sym,
                        "schema:unitCode": qudt,
                    }
                    if num is not None:
                        entry["schema:value"] = round(num * src_factor / factor, 6)
                    eqs.append(entry)
                break

    # 3. Pint dimensional conversion for any GNN-discovered candidate units + SI base fallback
    ureg = _get_pint_ureg()
    if ureg is not None:
        try:
            src_q = ureg.Quantity(num if num is not None else 1.0, _pint_parse_unit(ureg, norm_unit))
            seen_u = {norm_unit.lower()} | {e["schema:unitText"].lower() for e in eqs}

            for cand in (candidate_units or []):
                c_str = (cand or "").strip()
                if not c_str or c_str.lower() in seen_u:
                    continue
                try:
                    target_u = _pint_parse_unit(ureg, c_str)
                    conv = src_q.to(target_u)
                    seen_u.add(c_str.lower())
                    entry = {"@type": "schema:PropertyValue", "schema:name": c_str, "schema:unitText": c_str}
                    q_uri = _lookup_qudt_uri(c_str)
                    if q_uri:
                        entry["schema:unitCode"] = q_uri
                    if num is not None:
                        entry["schema:value"] = round(float(conv.magnitude), 6)
                    eqs.append(entry)
                except Exception:
                    continue

            if not eqs:
                base_q = src_q.to_base_units()
                base_sym = f"{base_q.units:~P}"
                if base_sym and base_sym.lower() not in seen_u:
                    entry = {"@type": "schema:PropertyValue", "schema:name": f"SI base ({base_sym})", "schema:unitText": base_sym}
                    q_uri = _lookup_qudt_uri(base_sym)
                    if q_uri:
                        entry["schema:unitCode"] = q_uri
                    if num is not None:
                        entry["schema:value"] = round(float(base_q.magnitude), 6)
                    eqs.append(entry)
        except Exception:
            pass

    return norm_unit, eqs


def build_cdif_jsonld(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Build a CDIF 1.1 JSON-LD document (DDI-CDI InstanceVariable + Schema.org) from study_design_variables."""
    query = payload.get("query", "study")
    design_vars = payload.get("study_design_variables") or []
    clean_map = {
        (v.get("variable") or "").strip().lower(): v
        for v in (payload.get("clean_variables") or [])
    }
    dtype_map = {
        "sc:Float": "xsd:double",
        "sc:Integer": "xsd:integer",
        "sc:Text": "xsd:string",
        "sc:Boolean": "xsd:boolean",
        "sc:Date": "xsd:date",
    }

    sources: List[str] = []
    variables_measured: List[Dict[str, Any]] = []
    seen_ids = set()

    for idx, row in enumerate(design_vars, 1):
        orig_field = row.get("original_field") or row.get("variable") or f"var_{idx}"
        canonical_var = row.get("canonical_variable") or orig_field
        definition = row.get("definition") or row.get("measurement_description") or canonical_var
        unit = row.get("unit") or row.get("unit_of_measure") or ""
        transform = (row.get("transformation") or "None").strip()
        src = row.get("source_dataset") or ""
        if src and src not in sources:
            sources.append(src)

        cv = clean_map.get(orig_field.strip().lower()) or {}
        raw_dt = row.get("data_type") or cv.get("data_type") or "xsd:string"
        xsd_dt = dtype_map.get(raw_dt, raw_dt if raw_dt.startswith("xsd:") else "xsd:string")

        frag = re.sub(r"[^a-zA-Z0-9_.-]+", "_", orig_field).strip("_") or f"var_{idx}"
        vid = f"#{frag}"
        if vid in seen_ids:
            vid = f"#{frag}_{idx}"
        seen_ids.add(vid)

        alt_names = [orig_field] + [a for a in (row.get("aliases") or []) if a.lower() != orig_field.lower()]
        v_obj: Dict[str, Any] = {
            "@id": vid,
            "@type": ["cdi:InstanceVariable", "schema:PropertyValue"],
            "schema:name": canonical_var,
            "schema:alternateName": alt_names if len(alt_names) > 1 else orig_field,
            "schema:description": definition,
            "cdif:physicalDataType": xsd_dt,
        }
        if row.get("value") is not None and row.get("value") != "":
            v_obj["schema:value"] = row["value"]
        if unit:
            norm_unit, eq_units = _normalize_unit_and_equivalents(unit, row.get("value"), row.get("candidate_units"))
            v_obj["schema:unitText"] = norm_unit
            main_qudt = _lookup_qudt_uri(norm_unit)
            if main_qudt:
                v_obj["schema:unitCode"] = main_qudt
            if eq_units:
                v_obj["schema:additionalProperty"] = eq_units
        if row.get("group"):
            v_obj["schema:isPartOf"] = row["group"]
        if src:
            v_obj["prov:wasDerivedFrom"] = {
                "@id": src,
                "column": orig_field,
                "transformation": transform,
            }
        if row.get("qdrant_matches"):
            v_obj["schema:sameAs"] = row["qdrant_matches"]
        variables_measured.append(v_obj)

    distributions = [
        {
            "@type": "schema:DataDownload",
            "@id": src,
            "schema:name": src.rsplit("/", 1)[-1] or src,
            "schema:contentUrl": src,
        }
        for src in sources
    ]

    return {
        "@context": {
            "schema": "http://schema.org/",
            "cdi": "http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/",
            "cdif": "https://w3id.org/cdif/core/1.1/",
            "semantic_croissant": "https://w3id.org/cdif/semantic_croissant/1.0/",
            "dct": "http://purl.org/dc/terms/",
            "dcat": "http://www.w3.org/ns/dcat#",
            "prov": "http://www.w3.org/ns/prov#",
            "xsd": "http://www.w3.org/2001/XMLSchema#",
        },
        "@type": ["schema:Dataset", "dcat:Dataset"],
        "dct:conformsTo": "https://w3id.org/cdif/core/1.1",
        "schema:name": f"Curated CDIF Study Variables: {query}",
        "schema:description": (
            f"GNN-clustered and LLM-curated CDIF 1.1 variable schema for '{query}' "
            f"({len(variables_measured)} variables)."
        ),
        "schema:dateModified": payload.get("created_at") or datetime.now(timezone.utc).isoformat(),
        "schema:keywords": [query, "CDIF", "GNN", "study-design"],
        "schema:variableMeasured": variables_measured,
        "schema:distribution": distributions,
    }


def main():
    p = argparse.ArgumentParser(description="ES Dataverse -> GNN -> Qdrant -> Variable Query")
    p.add_argument("--query", required=True, help="Search topic (e.g. 'drink water')")
    p = argparse.ArgumentParser(description="ES Dataverse / CDIF -> GNN -> Qdrant -> Variable Query & Study Design")
    p.add_argument("--query", default="", help="Search topic (optional when --cdif is provided; auto-derived from CDIF dataset name)")
    p.add_argument("--cdif", default="", help="CDIF JSON-LD URL or local file path (e.g. https://.../doc_cdif.jsonld)")
    p.add_argument("--index-name", default="", help="Qdrant GNN index name (auto-derived if omitted)")
    p.add_argument("--es-url", default="http://localhost:9205")
    p.add_argument("--es-index", default="dataverse")
    p.add_argument("--qlever-url", default=os.environ.get("QLEVER_SERVER_ENDPOINT", "https://tripleserver.now.museum"), help="QLever SPARQL endpoint for variable triples (falls back to ES recordSet if unreachable)")
    p.add_argument("--max-datasets", type=int, default=30)
    p.add_argument("--qdrant-url", default="http://localhost:6333")
    p.add_argument("--palefire-url", default="http://localhost:8008")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"), help="Ollama base URL (or set OLLAMA_HOST env var)")
    p.add_argument("--top-k", type=int, default=15)
    p.add_argument("--min-score", type=float, default=0.5)
    p.add_argument("--use-llm", action="store_true")
    p.add_argument("--model", default="gemma4:e2b")
    p.add_argument("--cluster", action="store_true", help="Cluster GNN embeddings to discover groups of similar variables to measure")
    p.add_argument("--cluster-threshold", type=float, default=0.92, help="Cosine similarity threshold for GNN variable clustering")
    p.add_argument("--design-study", action="store_true", help="Synthesize a structured multi-group variable table (Original Field | Canonical Variable | Definition | Unit | Source | Transformation)")
    p.add_argument("--research-question", default="", help="Explicit research question for the Research Question Alignment & Scientific Validity assessment")
    p.add_argument("--llm-chunk-size", type=int, default=40, help="Variables per LLM chunk for --design-study (default: 40)")
    p.add_argument("--output", default="", help="Optional JSON output file path (e.g. /tmp/water_pollution.json) to save study-design results")
    p.add_argument("--croissant-output", default="", help="Optional Croissant 1.0 JSON-LD output file path (e.g. /tmp/water_pollution.croissant.jsonld)")
    p.add_argument("--cdif-output", default="", help="Optional CDIF 1.1 JSON-LD output file path (e.g. /tmp/cdif_ocean.jsonld)")
    p.add_argument("--link-qdrant", action="store_true", help="Find synonymous variables with different labels in Qdrant and add them as alternateName + sameAs in Croissant")
    p.add_argument("--link-threshold", type=float, default=0.72, help="Cosine similarity threshold for Qdrant cross-dataset variable linking (default: 0.72)")
    p.add_argument("--link-top-k", type=int, default=20, help="Max synonymous Qdrant labels to attach per variable (default: 20)")
    args = p.parse_args()

    index_name = args.index_name or slugify(args.query)
    if not args.query and not args.cdif:
        p.error("Provide at least one of --query or --cdif")

    session = make_session()
    t0 = time.perf_counter()

    print(f"[1/4] Querying ES {args.es_url}/{args.es_index} (+ QLever {args.qlever_url}) for '{args.query}'...", flush=True)
    nodes, ds_count, qlever_vars = fetch_es_variables(
        session, args.es_url, args.es_index, args.query,
        max_datasets=args.max_datasets, qlever_url=args.qlever_url,
    )
    print(
        f"  Found {len(nodes)} variables ({qlever_vars} from QLever, {len(nodes)-qlever_vars} from ES recordSet) "
        f"across {ds_count} datasets in {time.perf_counter()-t0:.2f}s",
        flush=True,
    )
    if args.cdif:
        print(f"[1/4] Loading CDIF JSON-LD from {args.cdif}...", flush=True)
        nodes, cdif_name = fetch_cdif_variables(session, args.cdif)
        if not args.query:
            args.query = cdif_name or args.cdif.rsplit("/", 1)[-1].replace(".jsonld", "")
        print(f"  Loaded {len(nodes)} variables from CDIF '{cdif_name}' in {time.perf_counter()-t0:.2f}s", flush=True)
    else:
        print(f"[1/4] Querying ES {args.es_url}/{args.es_index} (+ QLever {args.qlever_url}) for '{args.query}'...", flush=True)
        nodes, ds_count, qlever_vars = fetch_es_variables(
            session, args.es_url, args.es_index, args.query,
            max_datasets=args.max_datasets, qlever_url=args.qlever_url,
        )
        print(
            f"  Found {len(nodes)} variables ({qlever_vars} from QLever, {len(nodes)-qlever_vars} from ES recordSet) "
            f"across {ds_count} datasets in {time.perf_counter()-t0:.2f}s",
            flush=True,
        )
    index_name = args.index_name or slugify(args.query)
    if not nodes:
        print("No variables found in Elasticsearch for this query.", file=sys.stderr)
        print("No variables found.", file=sys.stderr)
        sys.exit(1)

    t1 = time.perf_counter()
    print(f"[2/4] Embedding {len(nodes)} variables on local GPU (fastembed-gpu)...", flush=True)
    H_raw = embed_fastembed(nodes, "nomic-ai/nomic-embed-text-v1.5")
    print(f"  Embedded in {time.perf_counter()-t1:.2f}s ({len(nodes)/max(time.perf_counter()-t1,1e-6):.1f} rec/s)", flush=True)

    t2 = time.perf_counter()
    H_gnn, g_stats = build_gnn(H_raw, nodes)
    print(f"[3/4] GNN done in {time.perf_counter()-t2:.2f}s | stats={g_stats}", flush=True)

    t3 = time.perf_counter()
    upsert_qdrant(session, args.qdrant_url, index_name, H_gnn, H_raw, nodes, g_stats, args.query)
    print(f"  Upserted '{index_name}' to Qdrant in {time.perf_counter()-t3:.2f}s", flush=True)

    t4 = time.perf_counter()
    print(f"[4/4] Querying palefire-api /gnn/query on '{index_name}'...", flush=True)
    r = session.post(
        f"{args.palefire_url.rstrip('/')}/gnn/query",
        json={
            "index_name": index_name,
            "query": args.query,
            "top_k": args.top_k,
            "min_score": args.min_score,
            "use_llm": args.use_llm,
            "model": args.model,
            "ollama_url": args.ollama_url,
        },
        timeout=120,
    )
    r.raise_for_status()
    resp = r.json()
    print(f"  Query done in {time.perf_counter()-t4:.2f}s | hits={len(resp.get('results', []))}\n")
    for item in resp.get("results", []):
        print(f"  [{item['rank']:2d}] score={item['score']:.3f} (gnn={item['gnn_score']:.3f}, bm25={item['bm25_score']:.3f}) | {item['contentUrl']}")
        print(f"       {item['snippet'][:180]}")
    if resp.get("answer"):
        print("\n=== LLM Answer ===")
        print(resp["answer"])

    clusters: List[Dict[str, Any]] = []
    if args.cluster or args.design_study:
        clusters = cluster_gnn_variables(H_gnn, nodes, threshold=args.cluster_threshold)
        if args.cluster:
            print(f"\n=== GNN Variable Clusters (threshold={args.cluster_threshold}, {len(clusters)} groups) ===")
            for idx, cl in enumerate(clusters, 1):
                print(
                    f"  [{idx:2d}] Concept: {cl['concept']} "
                    f"({cl['size']} vars across {cl['dataset_count']} dataset(s), types={cl['data_types']})"
                )
                print(f"       Variables: {', '.join(cl['variables'][:10])}")
                print(f"       Datasets:  {'; '.join(cl['datasets'][:3])}")

    clean_vars: List[Dict[str, Any]] = []
    report: Optional[str] = None
    design_vars: List[Dict[str, str]] = []
    validity_report: Optional[str] = None
    if args.design_study:
        clean_vars = print_clean_variables(resp.get("results", []), nodes)
        t5 = time.perf_counter()
        print(f"\n=== Study Variable Design ({args.model}) ===", flush=True)
        report = synthesize_study_variables(
            session, args.ollama_url, args.model, args.query, clusters, resp.get("results", []),
            chunk_size=args.llm_chunk_size,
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
        from pathlib import Path
        if not design_vars:
            design_vars = parse_study_design_tables(report, nodes)
        if args.link_qdrant and design_vars:
            n_linked = enrich_variables_from_qdrant(
                session, args.qdrant_url, design_vars,
                exclude_index=index_name, threshold=args.link_threshold, top_k=args.link_top_k,
            )
            print(f"  Linked {n_linked}/{len(design_vars)} variables to synonymous labels in Qdrant (threshold={args.link_threshold})")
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
