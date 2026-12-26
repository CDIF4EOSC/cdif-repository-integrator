#!/usr/bin/env python3
"""
Cross-Domain Hypothesis & Confounder Discovery (`cdif-bridge.py`).

Uses `H_gnn` in `codata/cdif-leppard` to discover multi-hop bridging variables
connecting 2+ separate scientific domains (e.g. "climate, hydrology, public health")
by scoring variables that simultaneously sit close to ALL target domains in the
GNN graph. Then uses an Ollama LLM to synthesize testable cross-domain hypotheses
and flag likely confounders or missing covariates.

Examples:
  OLLAMA_HOST=http://10.147.18.19:11435 python3 cli/cdif-bridge.py \
    --hf-repo codata/cdif-leppard \
    --domains "climate, hydrology, public health" \
    --top-bridges 15 \
    --model gemma4:31b-cloud \
    --output /tmp/bridges.json \
    --report-output /tmp/bridge_hypotheses.md
"""

import argparse
import hashlib
import importlib.util
import json
import math
import os
from datetime import datetime, timezone
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote

import numpy as np

_CLI_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_CLI_DIR))

from es_to_gnn import _lookup_qudt_uri, build_cdif_jsonld, build_croissant_jsonld, make_session


def _load_sibling(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, _CLI_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_exp = _load_sibling("cdif_explorer", "cdif-explorer.py")
_gaps = _load_sibling("cdif_gaps", "cdif-gaps.py")
_hfr = _load_sibling("cdif_hf_restore", "cdif-hf-restore.py")

load_hf_weights = _exp.load_hf_weights
embed_texts_local = _exp.embed_texts_local
_norm_label = _gaps._norm_label
_GENERIC_COLS = _gaps._GENERIC_COLS
parse_hf_dataset_id = _hfr.parse_hf_dataset_id
fetch_hf_croissant_fields = _hfr.fetch_hf_croissant_fields


_SPATIAL_RE = re.compile(r"\b(tract|fips|geoid|lat|lon|long|latitude|longitude|coord|coordinate|easting|northing|utm|country|state|region|county|municipality|city|village|site|station|location|postal|zip|basin)\b", re.IGNORECASE)
_TEMPORAL_RE = re.compile(r"\b(date|time|timestamp|year|month|day|quarter|period|wave|season)\b", re.IGNORECASE)
_NON_JOIN_MEASUREMENT_RE = re.compile(r"\b(rate|loss|risk index|score|percent|percentile|ratio|concentration|temperature|income|poverty|expectancy|mortality|number of|count of)\b", re.IGNORECASE)

_GENERIC_BRIDGE_RE = re.compile(
    r"\b(lat|lon|long|latitude|longitude|coord|coordinate|easting|northing|utm|"
    r"date|time|timestamp|year|month|day|hour|minute|second|season|"
    r"id|fid|gid|oid|uuid|code|index|row|num|number|serial|"
    r"site|station|location|place|country|region|county|municipality|city|village|address|"
    r"sample|specimen|replicate|plot|transect|quadrat|observer|author|name|label|title|note|comment|file|url|doi)\b",
    re.IGNORECASE,
)


def load_config(config_path: Optional[str] = None) -> Dict[str, Any]:
    """Load repository/Elasticsearch configuration from config.json."""
    cands = [Path(config_path)] if config_path else [
        Path.cwd() / "config.json",
        _CLI_DIR.parent / "config.json",
    ]
    for p in cands:
        if p.exists():
            try:
                return json.loads(p.read_text(encoding="utf-8"))
            except Exception:
                return {}
    return {}


def expand_es_keywords_with_gnn(
    H_ref_gnn: np.ndarray,
    ref_meta: Any,
    D_vecs: np.ndarray,
    domains: List[str],
    top_k_per_domain: int = 5,
    min_sim: float = 0.58,
) -> Dict[str, List[str]]:
    """Query codata/cdif-leppard H_ref_gnn with each domain vector to select clean,
    high-relevance scientific variable phrases for Elasticsearch query expansion."""
    if top_k_per_domain <= 0 or H_ref_gnn.size == 0 or D_vecs.size == 0:
        return {}
    _bad_kw_re = re.compile(
        r"(^_:|^\d+$|^(yr|year)[\s_-]?\d{4}$|[?:;()]|\d|"
        r"\b(id|code|fips|geoid|lat|lon|date|time|name|type|status|note|comment|index|total|count|number|percent|percentile|share|ratio|rate|level|value|score|var|v|q|g)\b)",
        re.I,
    )
    N = H_ref_gnn.shape[0]
    n_dom = len(domains)
    pool_k = min(60, N)
    # Chunked top-pool_k per domain
    best_sims = np.full((n_dom, pool_k), -1e9, dtype=np.float32)
    best_idxs = np.zeros((n_dom, pool_k), dtype=np.int64)
    chunk_size = 150_000
    for start in range(0, N, chunk_size):
        end = min(start + chunk_size, N)
        sims_c = D_vecs @ H_ref_gnn[start:end].T  # (n_dom, chunk)
        k_c = min(pool_k, end - start)
        p_idx = np.argpartition(-sims_c, k_c - 1, axis=1)[:, :k_c]
        p_sims = np.take_along_axis(sims_c, p_idx, axis=1)
        p_glob = p_idx + start
        comb_s = np.concatenate([best_sims, p_sims], axis=1)
        comb_i = np.concatenate([best_idxs, p_glob], axis=1)
        sel = np.argpartition(-comb_s, pool_k - 1, axis=1)[:, :pool_k]
        best_sims = np.take_along_axis(comb_s, sel, axis=1)
        best_idxs = np.take_along_axis(comb_i, sel, axis=1)

    order = np.argsort(-best_sims, axis=1)
    best_sims = np.take_along_axis(best_sims, order, axis=1)
    best_idxs = np.take_along_axis(best_idxs, order, axis=1)

    existing_doms = {d.strip().lower() for d in domains}
    expanded: Dict[str, List[str]] = {}
    seen_global = set(existing_doms)
    for d_i, dom in enumerate(domains):
        picked: List[str] = []
        for j in range(pool_k):
            if float(best_sims[d_i, j]) < min_sim:
                break
            row = ref_meta[int(best_idxs[d_i, j])] if hasattr(ref_meta, "__getitem__") else {}
            if not isinstance(row, dict):
                continue
            lbl = str(row.get("variable_name") or row.get("variable") or row.get("label") or row.get("name") or "").strip()
            lbl = re.sub(r"\s+", " ", lbl.replace("_", " ")).strip()
            low = lbl.lower()
            words = lbl.split()
            if not lbl or len(lbl) < 4 or len(lbl) > 42 or len(words) > 5:
                continue
            if low in seen_global or _bad_kw_re.search(lbl):
                continue
            if not _NON_JOIN_MEASUREMENT_RE.search(low) and (_SPATIAL_RE.search(low) or _TEMPORAL_RE.search(low)):
                continue
            seen_global.add(low)
            picked.append(lbl)
            if len(picked) >= top_k_per_domain:
                break
        if picked:
            expanded[dom] = picked
    return expanded


def expand_es_keywords_with_llm(
    session: Any,
    ollama_url: str,
    model: str,
    domains: List[str],
    region: str = "",
    top_k_per_domain: int = 5,
) -> Dict[str, List[str]]:
    """Use Ollama LLM to generate clean scientific synonym/indicator phrases per domain for ES query expansion."""
    if top_k_per_domain <= 0 or not domains or not ollama_url or not model:
        return {}
    reg_hint = f" (geographic focus: {region})" if region else ""
    prompt = (
        f"For each scientific domain below{reg_hint}, list {top_k_per_domain} concise, standard scientific dataset "
        f"variable/indicator phrases (2-4 words each, no abbreviations or variable codes) suitable for searching "
        f"scientific data repositories (Dataverse, Hugging Face, Croissant).\n"
        f"Domains: {', '.join(domains)}\n"
        f"Return ONLY valid JSON mapping each exact domain name to a list of strings, e.g. "
        f'{{"income": ["median household income", "poverty rate", "disposable income"]}}.'
    )
    try:
        r = session.post(
            f"{ollama_url.rstrip('/')}/api/chat",
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "format": "json",
                "options": {"temperature": 0.1},
            },
            timeout=30,
        )
        if not r.ok:
            return {}
        content = (r.json().get("message") or {}).get("content") or ""
        obj = json.loads(content)
        if not isinstance(obj, dict):
            return {}
        out: Dict[str, List[str]] = {}
        existing = {d.strip().lower() for d in domains}
        for dom in domains:
            vals = obj.get(dom) or obj.get(dom.lower()) or []
            if not isinstance(vals, list):
                continue
            clean = []
            for v in vals:
                s = re.sub(r"\s+", " ", str(v or "")).strip()
                if s and 3 <= len(s) <= 45 and s.lower() not in existing and s not in clean:
                    clean.append(s)
                if len(clean) >= top_k_per_domain:
                    break
            if clean:
                out[dom] = clean
        return out
    except Exception:
        return {}


def _build_region_conflict_re(region: str) -> Optional[re.Pattern]:
    """Build regex matching explicit conflicting regions/countries when --region is specified."""
    if not region:
        return None
    reg_tokens = {t.strip().lower() for t in re.split(r"[,;/]+", region) if t.strip()}
    _other_regions = [
        "africa", "african", "china", "chinese", "india", "indian", "europe", "european",
        "united kingdom", "britain", "british", "netherlands", "dutch", "dordrecht", "norway", "norwegian",
        "germany", "german", "france", "french", "spain", "spanish", "italy", "italian",
        "brazil", "brazilian", "japan", "japanese", "australia", "australian", "canada", "canadian",
        "nigeria", "kenya", "ghana", "ethiopia", "egypt", "chad", "sudan", "congo", "uganda",
        "tanzania", "zimbabwe", "mozambique", "cameroon", "senegal", "mali", "niger", "benin",
        "burkina", "malawi", "zambia", "angola", "namibia", "botswana", "rwanda", "burundi",
        "somalia", "eritrea", "gambia", "guinea", "liberia", "sierra leone", "togo", "gabon",
        "lesotho", "eswatini", "madagascar", "mauritius", "comoros", "djibouti", "algeria",
        "morocco", "tunisia", "libya", "south africa", "ivory coast", "cote d ivoire", "c te d ivoire",
        "asia", "asian", "latin america", "south america", "middle east", "russia", "russian",
        "mexico", "mexican", "indonesia", "pakistan", "bangladesh", "vietnam", "thailand", "korea",
    ]
    conflict_terms = [r for r in _other_regions if not any(rt in r or r in rt for rt in reg_tokens)]
    return re.compile(r"\b(" + "|".join(re.escape(c) for c in conflict_terms) + r")\b", re.I) if conflict_terms else None


def search_es_datasets(
    session: Any,
    es_url: str,
    indexes: List[str],
    domains: List[str],
    region: str = "",
    exposures: str = "",
    outcome: str = "",
    extra_phrases: Optional[List[str]] = None,
    max_hits: int = 10,
    timeout: int = 15,
) -> Dict[str, Any]:
    """Query configured Elasticsearch indexes (e.g. dataverse, huggingface) for datasets matching domains/exposures/outcome."""
    if not es_url or not indexes:
        return {"es_url": es_url, "by_index": {}, "total_hits": 0}
    base = es_url.rstrip("/")
    if not base.startswith(("http://", "https://")):
        base = f"http://{base}"
    phrases: List[str] = []
    for p in list(domains):
        p = p.strip()
        if p and p not in phrases:
            phrases.append(p)
    if exposures:
        for x in exposures.split(","):
            x = x.strip()
            if x and x not in phrases:
                phrases.append(x)
    if outcome:
        # Strip parenthetical units like "(years)" for cleaner phrase matching
        oc = re.sub(r"\([^)]*\)", "", outcome).strip()
        if oc and oc not in phrases:
            phrases.append(oc)
    for ep in (extra_phrases or []):
        ep = str(ep or "").strip()
        if ep and ep not in phrases:
            phrases.append(ep)
    # Quoted phrase OR query prevents single-word noise (e.g. "life" matching medieval archaeology)
    q_str = " | ".join(f'"{p}"' for p in phrases) if phrases else " ".join(domains)
    _es_stop = {"life", "with", "from", "that", "this", "data", "file", "study", "birth", "rate", "level", "per"}
    q_phrases_low = [p.lower() for p in phrases]
    q_terms = [
        t.lower() for p in phrases for t in re.split(r"[\s,/()_-]+", p)
        if len(t) >= 4 and t.lower() not in _es_stop
    ]
    _meta_file_noise = {"dataset.xml", "emd.xml", "files.xml", "manifest.txt", "readme.txt", "readme.md"}
    _es_var_noise = {
        "split", "url", "uri", "link", "href", "id", "row_id", "index", "idx",
        "filename", "file_name", "path", "filepath", "image", "img", "audio", "video",
        "text", "content", "prompt", "completion", "messages", "instruction", "input", "output",
        "unnamed", "unnamed: 0", "unnamed_0", "src", "source",
    }
    _reg_conflict_re = _build_region_conflict_re(region)
    by_index: Dict[str, Any] = {}
    total_hits = 0
    for idx in indexes:
        body = {
            "size": max_hits,
            "track_total_hits": True,
            "_source": [
                "name", "title", "url", "doi", "id", "@id", "description", "keywords",
                "recordSet",
                "ore:describes.title", "ore:describes.@id", "ore:describes.citation:keyword",
                "ore:describes.citation:dsDescription",
                "ore:describes.variableMeasured", "ore:describes.ore:aggregates",
            ],
            "query": {
                "simple_query_string": {
                    "query": q_str,
                    "fields": [
                        "name^3", "title^3", "ore:describes.title^3",
                        "description^4", "ore:describes.citation:dsDescription.citation:dsDescriptionValue^4",
                        "recordSet.field.name^5", "recordSet.field.description^3",
                        "ore:describes.variableMeasured.name^5", "ore:describes.variableMeasured.schema:name^5",
                        "keywords^2", "ore:describes.citation:keyword.citation:keywordValue^2",
                        "*",
                    ],
                    "default_operator": "or",
                }
            },
        }
        try:
            r = session.post(f"{base}/{idx}/_search", json=body, timeout=timeout)
            if not r.ok:
                by_index[idx] = {"total": 0, "hits": [], "error": f"HTTP {r.status_code}"}
                continue
            data = r.json().get("hits") or {}
            tot_obj = data.get("total", 0)
            tot = int(tot_obj.get("value", 0)) if isinstance(tot_obj, dict) else int(tot_obj or 0)
            total_hits += tot
            items = []
            for h in (data.get("hits") or []):
                src = h.get("_source") or {}
                ore = src.get("ore:describes") if isinstance(src.get("ore:describes"), dict) else {}
                title = str(
                    src.get("name")
                    or src.get("title")
                    or ore.get("title")
                    or h.get("_id")
                    or ""
                ).strip()
                url = _norm_url(str(
                    src.get("url")
                    or src.get("doi")
                    or ore.get("@id")
                    or src.get("@id")
                    or h.get("_id")
                    or ""
                ).strip())

                # Extract variables/fields from Croissant recordSet or Dataverse ORE metadata
                raw_vars: List[str] = []
                rsets = src.get("recordSet")
                if isinstance(rsets, list):
                    for rs in rsets:
                        if not isinstance(rs, dict) or rs.get("dataType") == "cr:Split":
                            continue
                        flds = rs.get("field") or []
                        if isinstance(flds, dict):
                            flds = [flds]
                        for fl in flds:
                            if not isinstance(fl, dict):
                                continue
                            fn = str(fl.get("name") or fl.get("@id") or "").strip()
                            if "/" in fn:
                                fn = fn.rsplit("/", 1)[-1]
                            if fn and fn.lower() not in _es_var_noise and fn not in raw_vars:
                                raw_vars.append(fn)
                if not raw_vars and ore:
                    vm = ore.get("variableMeasured") or []
                    if isinstance(vm, dict):
                        vm = [vm]
                    for v in (vm if isinstance(vm, list) else []):
                        vn = str(v.get("name") or v.get("schema:name") or v) if isinstance(v, dict) else str(v)
                        vn = vn.strip()
                        if vn and vn not in raw_vars:
                            raw_vars.append(vn)
                    if not raw_vars:
                        kws = ore.get("citation:keyword") or []
                        if isinstance(kws, dict):
                            kws = [kws]
                        for kw in (kws if isinstance(kws, list) else []):
                            kn = str(kw.get("citation:keywordValue") or kw) if isinstance(kw, dict) else str(kw)
                            kn = kn.strip()
                            if kn and kn not in raw_vars:
                                raw_vars.append(kn)
                    if not raw_vars:
                        aggs = ore.get("ore:aggregates") or []
                        for ag in (aggs if isinstance(aggs, list) else [])[:15]:
                            if isinstance(ag, dict):
                                an = str(ag.get("schema:name") or "").strip()
                                if an and an.lower() not in _meta_file_noise and an not in raw_vars:
                                    raw_vars.append(an)

                desc_raw = src.get("description") or ""
                if not desc_raw and ore:
                    ds_desc = ore.get("citation:dsDescription")
                    if isinstance(ds_desc, list) and ds_desc:
                        first = ds_desc[0]
                        desc_raw = first.get("citation:dsDescriptionValue", "") if isinstance(first, dict) else str(first)
                    elif isinstance(ds_desc, dict):
                        desc_raw = ds_desc.get("citation:dsDescriptionValue", "")
                    elif isinstance(ds_desc, str):
                        desc_raw = ds_desc
                desc_clean = re.sub(r"<[^>]+>", " ", str(desc_raw or ""))
                desc_clean = re.sub(r"\s+", " ", desc_clean).strip()
                if len(desc_clean) > 160:
                    desc_clean = desc_clean[:157].rstrip() + "..."
                if _reg_conflict_re is not None:
                    hit_blob = re.sub(r"[_\-/]+", " ", f"{title} {url} {desc_clean}")
                    if _reg_conflict_re.search(hit_blob):
                        continue

                rel_vars = [
                    v for v in raw_vars
                    if any(ph in v.lower().replace("_", " ") for ph in q_phrases_low)
                    or any(t in v.lower() for t in q_terms)
                ]
                es_raw_score = float(h.get("_score") or 0.0)
                desc_low = desc_clean.lower()
                desc_phrase_hits = sum(1 for ph in q_phrases_low if ph in desc_low)
                desc_term_hits = sum(1 for t in q_terms if t in desc_low)
                var_bonus = min(60.0, 15.0 * len(rel_vars))
                desc_bonus = min(40.0, 10.0 * desc_phrase_hits + 3.0 * desc_term_hits)
                combined_score = round(es_raw_score + var_bonus + desc_bonus, 2)
                items.append({
                    "id": str(h.get("_id") or ""),
                    "title": title[:160],
                    "url": url,
                    "description": desc_clean,
                    "score": combined_score,
                    "es_score": round(es_raw_score, 2),
                    "variables": raw_vars[:20],
                    "relevant_variables": rel_vars[:10],
                })
            items.sort(key=lambda x: x["score"], reverse=True)
            by_index[idx] = {"total": tot, "hits": items}
        except Exception as exc:
            by_index[idx] = {"total": 0, "hits": [], "error": str(exc)}
    return {"es_url": base, "by_index": by_index, "total_hits": total_hits}


def enrich_kaggle_es_hits_via_croissant(
    session: Any,
    es_results: Dict[str, Any],
    max_datasets: int = 10,
    timeout: int = 15,
) -> int:
    """For top Kaggle ES hits lacking indexed variables, fetch official Kaggle Croissant JSON-LD
    (/croissant/download, supporting KGAT_ Bearer tokens or KAGGLE_USERNAME/KAGGLE_KEY) to populate variables."""
    kg_data = (es_results.get("by_index") or {}).get("kaggle")
    if not kg_data or kg_data.get("error"):
        return 0
    kg_user = os.environ.get("KAGGLE_USERNAME", "").strip()
    kg_key = os.environ.get("KAGGLE_KEY", "").strip()
    if not kg_key:
        kj = Path.home() / ".kaggle" / "kaggle.json"
        if kj.exists():
            try:
                kobj = json.loads(kj.read_text(encoding="utf-8"))
                kg_user = str(kobj.get("username") or "").strip()
                kg_key = str(kobj.get("key") or "").strip()
            except Exception:
                pass
    headers = {"Authorization": f"Bearer {kg_key}"} if kg_key.startswith("KGAT_") else {}
    auth = (kg_user, kg_key) if (kg_user and kg_key and not kg_key.startswith("KGAT_")) else None

    enriched = 0
    for h in (kg_data.get("hits") or [])[:max_datasets]:
        if h.get("variables"):
            continue
        u = str(h.get("url") or "")
        m = re.match(r"https?://(?:www\.)?kaggle\.com/datasets/([^/?#]+/[^/?#]+)", u)
        if not m:
            continue
        slug = m.group(1)
        try:
            r = session.get(
                f"https://www.kaggle.com/datasets/{slug}/croissant/download",
                headers=headers,
                auth=auth,
                timeout=timeout,
            )
            if not r.ok:
                continue
            cr = r.json()
            vars_found: List[str] = []
            for rs in (cr.get("recordSet") or []):
                if not isinstance(rs, dict):
                    continue
                for fl in (rs.get("field") or []):
                    if not isinstance(fl, dict):
                        continue
                    fn = str(fl.get("name") or fl.get("@id") or "").strip()
                    if "/" in fn:
                        fn = fn.rsplit("/", 1)[-1]
                    if fn and fn not in vars_found:
                        vars_found.append(fn)
            if vars_found:
                h["variables"] = vars_found[:20]
                enriched += 1
        except Exception:
            continue
    return enriched


def inspect_hf_es_hits(
    session: Any,
    es_results: Dict[str, Any],
    domain_vecs: np.ndarray,
    domains: List[str],
    ollama_url: str,
    min_relevance: float = 0.60,
    max_datasets: int = 5,
    existing_labels: Optional[set] = None,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Fetch Croissant columns for top Hugging Face datasets discovered via Elasticsearch,
    embed & score them against `domains`, and return (hf_bridges, hf_structural_vars).
    """
    hf_hits = ((es_results.get("by_index") or {}).get("huggingface") or {}).get("hits") or []
    if not hf_hits:
        return [], []

    cand_fields: List[Dict[str, Any]] = []
    for h in hf_hits[:max_datasets]:
        u = h.get("url") or ""
        if "huggingface.co/datasets/" not in u:
            continue
        repo_id = parse_hf_dataset_id(u)
        try:
            flds, ds_name, ds_url = fetch_hf_croissant_fields(session, repo_id)
            for f in flds:
                f["dataset_name"] = ds_name
                f["dataset_id"] = ds_url
                cand_fields.append(f)
        except Exception:
            continue

    if not cand_fields:
        return [], []

    texts = [
        f"search_document: Name: {f['original_field']} | Dataset: {f['dataset_name']}"
        + (f" | Description: {f['existing_description'][:200]}" if f.get("existing_description") else "")
        for f in cand_fields
    ]
    vecs = embed_texts_local(session, texts, ollama_url)
    sims = vecs @ domain_vecs.T  # (n_fields, n_dom)

    hf_bridges: List[Dict[str, Any]] = []
    hf_struct: List[Dict[str, Any]] = []
    seen = set(existing_labels or set())

    for i, f in enumerate(cand_fields):
        lbl = (f["original_field"] or "").strip()
        if not lbl or len(lbl) > 65:
            continue
        n_lbl = _norm_label(lbl)
        if not n_lbl or len(n_lbl) <= 1:
            continue
        if not _NON_JOIN_MEASUREMENT_RE.search(n_lbl) and (_SPATIAL_RE.search(n_lbl) or _TEMPORAL_RE.search(n_lbl)):
            role = "spatial" if _SPATIAL_RE.search(n_lbl) else "temporal"
            hf_struct.append({
                "@type": ["cdi:DimensionComponent", "schema:PropertyValue"],
                "schema:name": lbl,
                "cdif:structuralRole": role,
                "cdif:datasetCount": 1,
                "prov:wasDerivedFrom": [f["dataset_id"]],
            })
            continue
        if n_lbl in _GENERIC_COLS or _GENERIC_BRIDGE_RE.search(n_lbl) or n_lbl in seen:
            continue
        max_sc = float(sims[i].max())
        if max_sc < min_relevance:
            continue
        seen.add(n_lbl)
        b_dom = int(sims[i].argmax())
        hf_bridges.append({
            "rank": 0,
            "variable": lbl,
            "primary_domain": domains[b_dom],
            "description": f.get("existing_description") or "",
            "dataset_name": f["dataset_name"],
            "bridge_score": round(max_sc, 4),
            "domain_scores": {d: round(float(sims[i, di]), 3) for di, d in enumerate(domains)},
            "unit": None,
            "unit_code": None,
            "data_type": f.get("data_type") or "xsd:double",
            "dataset_id": f["dataset_id"],
            "source_repo": "huggingface",
        })
    hf_bridges.sort(key=lambda x: x["bridge_score"], reverse=True)
    return hf_bridges[:10], hf_struct


def _norm_url(url: str) -> str:
    return (url or "").replace("ai.now.museum", "ai.codata.org")


def _extract_year(ts: str) -> Optional[int]:
    m = re.search(r"\b(19\d{2}|20\d{2})\b", ts or "")
    return int(m.group(1)) if m else None


def find_bridging_variables(
    H_ref_gnn: np.ndarray,
    ref_meta: Any,
    domain_vecs: np.ndarray,
    domains: List[str],
    top_bridges: int = 15,
    region: str = "",
    start_date: str = "",
    end_date: str = "",
    suitable_threshold: float = 0.55,
    dataset_filter: str = "",
    min_relevance: float = 0.60,
    single_dataset: bool = False,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """
    Find InstanceVariables in H_gnn that maximize simultaneous similarity across ALL
    target domains (with optional spatial region & temporal window filters):
      bridge_score = 0.6 * min_k(s_k) + 0.4 * geom_mean(s_k).
    Returns (bridges, coverage_stats).
    """
    node_types = ref_meta.col_list("node_types")
    var_names = ref_meta.col_list("variable_name")
    ds_ids = ref_meta.col_list("dataset_id")
    ds_names = ref_meta.col_list("dataset_name")
    units_col = ref_meta.col_list("unit")
    valid_at_col = ref_meta.col_list("valid_at")
    texts_col = ref_meta.col_list("text")

    reg_terms = [t.strip().lower() for t in region.split(",") if t.strip()] if region else []
    ds_filter_low = (dataset_filter or "").strip().lower()
    start_yr = _extract_year(start_date) if start_date else None
    end_yr = _extract_year(end_date) if end_date else None

    valid_idxs = []
    scope_datasets: Dict[str, str] = {}
    for i, (nt, did, dname, vat, txt) in enumerate(zip(node_types, ds_ids, ds_names, valid_at_col, texts_col)):
        if (nt and "InstanceVariable" not in nt) or not (isinstance(did, str) and did.startswith(("http://", "https://"))):
            continue
        if ds_filter_low and ds_filter_low not in did.lower() and ds_filter_low not in (dname or "").lower():
            continue
        if reg_terms:
            hay = f"{dname or ''} {txt or ''}".lower()
            if not any(rt in hay for rt in reg_terms):
                continue
        if start_yr is not None or end_yr is not None:
            yr = _extract_year(vat or "") or _extract_year(dname or "")
            if yr is None:
                continue
            if start_yr is not None and yr < start_yr:
                continue
            if end_yr is not None and yr > end_yr:
                continue
        valid_idxs.append(i)
        if did not in scope_datasets or (not scope_datasets[did] and dname):
            scope_datasets[did] = (dname or "").strip()
    empty_stats = {
        "total_variables_in_scope": 0,
        "total_datasets_in_scope": 0,
        "suitable_datasets_count": 0,
        "suitable_threshold": suitable_threshold,
        "per_domain_datasets": {d: 0 for d in domains},
        "suitable_datasets": [],
        "structural_variables": [],
    }
    if not valid_idxs:
        return [], empty_stats

    valid_arr = np.asarray(valid_idxs, dtype=np.int64)
    n_dom = domain_vecs.shape[0]
    suitable_datasets = set()
    per_domain_ds = [set() for _ in range(n_dom)]

    # 1. Score every dataset by its best-matching variable for EACH domain (dataset-level bridge):
    #    a true bridging dataset measures BOTH/ALL domains (e.g. an income column AND a life expectancy column).
    ds_list = sorted(scope_datasets.keys())
    ds_to_idx = {did: idx for idx, did in enumerate(ds_list)}
    ds_best = np.full((len(ds_list), n_dom), -1.0, dtype=np.float32)

    # Also track per-variable best domain score and per-variable domain scores
    var_max_sim = np.full(len(valid_arr), -1.0, dtype=np.float32)
    var_best_dom = np.zeros(len(valid_arr), dtype=np.int32)
    var_dom_sims = np.zeros((len(valid_arr), n_dom), dtype=np.float32)

    for start in range(0, len(valid_arr), 100_000):
        sl = valid_arr[start : start + 100_000]
        sims = H_ref_gnn[sl] @ domain_vecs.T  # (chunk, n_dom)
        var_dom_sims[start : start + len(sl)] = sims
        var_max_sim[start : start + len(sl)] = sims.max(axis=1)
        var_best_dom[start : start + len(sl)] = sims.argmax(axis=1)

        d_idx_chunk = np.asarray([ds_to_idx[ds_ids[int(r)]] for r in sl], dtype=np.int64)
        np.maximum.at(ds_best, d_idx_chunk, sims)

        for di in range(n_dom):
            for loc_i in np.flatnonzero(sims[:, di] >= suitable_threshold):
                per_domain_ds[di].add(ds_ids[int(sl[loc_i])])

    ds_min = ds_best.min(axis=1)
    ds_bridge_score = 0.60 * ds_min + 0.40 * ds_best.mean(axis=1)
    for d_i in np.flatnonzero(ds_min >= suitable_threshold):
        suitable_datasets.add(ds_list[int(d_i)])

    # If --single-dataset (or --dataset) is set, lock to the single top-scoring dataset (one unit of analysis per output)
    primary_ds = ""
    if (single_dataset or ds_filter_low) and len(ds_list) > 0:
        best_ds_idx = int(np.argmax(ds_bridge_score))
        primary_ds = ds_list[best_ds_idx]
        suitable_datasets = {primary_ds}

    # Rank variables by: dataset's multi-domain bridge score + variable's own max domain relevance
    ds_score_per_var = np.asarray([ds_bridge_score[ds_to_idx[ds_ids[int(r)]]] for r in valid_arr], dtype=np.float32)
    combined_var_score = 0.50 * ds_score_per_var + 0.50 * var_max_sim
    order = np.argsort(-combined_var_score)

    bridges: List[Dict[str, Any]] = []
    seen = set()
    # Balanced selection across domains so every domain gets its top indicator variables
    per_dom_cap = max(3, (top_bridges + n_dom - 1) // n_dom)
    dom_counts = [0] * n_dom

    for loc in order:
        r_i = int(valid_arr[loc])
        if len(bridges) >= top_bridges:
            break
        if primary_ds and ds_ids[r_i] != primary_ds:
            continue
        if float(var_max_sim[loc]) < min_relevance:
            continue
        b_dom = int(var_best_dom[loc])
        if dom_counts[b_dom] >= per_dom_cap and sum(dom_counts) < top_bridges:
            continue
        lbl = (var_names[r_i] or "").strip()
        if not lbl or len(lbl) > 65 or ";" in lbl:
            continue
        n_lbl = _norm_label(lbl)
        if not n_lbl or len(n_lbl) <= 2 or n_lbl in _GENERIC_COLS or _GENERIC_BRIDGE_RE.search(n_lbl) or n_lbl in seen:
            continue
        seen.add(n_lbl)
        dom_counts[b_dom] += 1
        u_str = (units_col[r_i] or "").strip()
        raw_txt = texts_col[r_i] or ""
        desc_str = ""
        m_d = re.search(r"Description:\s*([^\n]+)", raw_txt)
        if m_d and m_d.group(1).strip().lower() != lbl.lower():
            desc_str = m_d.group(1).strip()[:280]
        ds_title = (ds_names[r_i] or "").strip()
        bridges.append({
            "rank": len(bridges) + 1,
            "variable": lbl,
            "primary_domain": domains[b_dom],
            "description": desc_str,
            "dataset_name": ds_title,
            "bridge_score": round(float(combined_var_score[loc]), 4),
            "domain_scores": {d: round(float(var_dom_sims[loc, di]), 3) for di, d in enumerate(domains)},
            "unit": u_str or None,
            "unit_code": _lookup_qudt_uri(u_str) if u_str else None,
            "dataset_id": _norm_url(ds_ids[r_i]),
        })

    # Collect structural integration variables (spatial, temporal, identifier) from suitable datasets
    struct_map: Dict[str, Dict[str, Any]] = {}
    for r_i in valid_idxs:
        did = ds_ids[r_i]
        if did not in suitable_datasets:
            continue
        lbl = (var_names[r_i] or "").strip()
        if not lbl or len(lbl) > 65 or ";" in lbl:
            continue
        n_lbl = _norm_label(lbl)
        if _NON_JOIN_MEASUREMENT_RE.search(n_lbl):
            continue
        if not (_SPATIAL_RE.search(n_lbl) or _TEMPORAL_RE.search(n_lbl)):
            continue
        role = "spatial" if _SPATIAL_RE.search(n_lbl) else "temporal"
        key = f"{role}:{n_lbl}"
        e = struct_map.get(key)
        if e is None:
            e = {"name": lbl, "role": role, "datasets": set()}
            struct_map[key] = e
        e["datasets"].add(did)

    structural_vars = [
        {
            "@type": ["cdi:IdentifierComponent" if e["role"] == "identifier" else "cdi:DimensionComponent", "schema:PropertyValue"],
            "schema:name": e["name"],
            "cdif:structuralRole": e["role"],
            "cdif:datasetCount": len(e["datasets"]),
            "prov:wasDerivedFrom": [_norm_url(u) for u in sorted(e["datasets"])[:20]],
        }
        for e in sorted(struct_map.values(), key=lambda x: (x["role"], -len(x["datasets"]), x["name"]))
    ]

    suitable_ds_list = [
        {"dataset_id": _norm_url(did), "dataset_name": _norm_url(scope_datasets.get(did) or did)}
        for did in sorted(suitable_datasets)
    ]
    cov_stats = {
        "total_variables_in_scope": len(valid_arr),
        "total_datasets_in_scope": len(scope_datasets),
        "suitable_datasets_count": len(suitable_datasets),
        "suitable_threshold": suitable_threshold,
        "per_domain_datasets": {d: len(per_domain_ds[di]) for di, d in enumerate(domains)},
        "suitable_datasets": suitable_ds_list,
        "structural_variables": structural_vars,
    }
    return bridges, cov_stats


def enrich_bridges_with_llm(
    session: Any,
    ollama_url: str,
    model: str,
    domains: List[str],
    bridges: List[Dict[str, Any]],
) -> None:
    """Call Ollama to produce precise canonical names, 1-sentence descriptions, units, and XSD types for each bridging variable."""
    if not bridges:
        return
    chain = " -> ".join(domains)
    lines = [
        f"- `{b['variable']}`"
        + (f" (dataset: {b['dataset_name'][:120]})" if b.get("dataset_name") else "")
        + (f" [existing unit: {b['unit']}]" if b.get("unit") else "")
        for b in bridges
    ]
    prompt = (
        f"You are a strict scientific data curator auditing candidate variables for a cross-domain study ({chain}).\n"
        "CRITICAL RULES:\n"
        "1. Determine each variable's TRUE meaning strictly from its column name and its dataset title (do NOT force-fit unrelated psychology, survey, or biomedical variables into ecology/climate!).\n"
        "2. Set \"is_relevant\": true ONLY if the variable genuinely measures a phenomenon relevant to at least one of the target domains (" + chain + "); set \"is_relevant\": false for off-topic variables (e.g., infant temperament, child eating behavior, survey items when studying glaciers/hydrology).\n"
        "3. Never invent meanings for abbreviations if uncertain—state the true domain meaning from the dataset context.\n\n"
        "For EVERY variable below, return ONLY a valid JSON array of objects with keys:\n"
        '  - "original_field": exact variable string as given\n'
        '  - "is_relevant": boolean (true only if genuinely relevant to the target domains)\n'
        '  - "canonical_variable": clean, accurate scientific variable name\n'
        '  - "description": accurate 1-sentence definition grounded strictly in the dataset context\n'
        '  - "unit": standard scientific unit of measure (e.g. "°C", "mm", "g", "mg/L", "m/s", "%"), or "" if dimensionless/categorical\n'
        '  - "data_type": XSD data type ("xsd:double", "xsd:integer", or "xsd:string")\n\n'
        "Variables:\n" + "\n".join(lines) + "\n\nJSON array:"
    )
    try:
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
        if not m:
            return
        items = json.loads(m.group(0))
        by_orig = {str(it.get("original_field") or "").strip().lower(): it for it in items if isinstance(it, dict)}
        for b in bridges:
            it = by_orig.get(b["variable"].lower())
            if not it:
                continue
            b["is_relevant"] = bool(it.get("is_relevant", True))
            if it.get("canonical_variable"):
                b["canonical_variable"] = str(it["canonical_variable"]).strip()
            if it.get("description"):
                b["description"] = str(it["description"]).strip()
            if not b.get("unit") and it.get("unit"):
                u = str(it["unit"]).strip()
                if u.lower() not in ("none", "n/a", "dimensionless", ""):
                    b["unit"] = u
                    b["unit_code"] = _lookup_qudt_uri(u)
            if it.get("data_type"):
                b["data_type"] = str(it["data_type"]).strip()
    except Exception as exc:
        print(f"  [WARN] LLM variable description enrichment failed: {exc}", file=sys.stderr)


def propose_required_outcome(
    session: Any,
    ollama_url: str,
    model: str,
    domains: List[str],
    uncovered_domains: List[str],
    region: str = "",
    explicit_outcome: str = "",
) -> Optional[Dict[str, Any]]:
    """Dynamically define a domain-dependent required external outcome variable (never hardcoded)."""
    chain = " -> ".join(domains)
    target_dom = ", ".join(uncovered_domains) if uncovered_domains else domains[-1]
    reg_ctx = f" in {region}" if region else ""
    hint = f"\nUser-specified outcome hint: \"{explicit_outcome}\"\n" if explicit_outcome else ""
    prompt = (
        f"You are a scientific study methodologist designing a cross-domain study: {chain}{reg_ctx}.\n"
        f"The index has no measured outcome variable for the target domain(s): {target_dom}.{hint}\n"
        "Define ONE concrete, measurable external outcome variable that must be sourced from an external registry or dataset to test this study.\n"
        "Return ONLY a single valid JSON object with keys:\n"
        '  - "name": concise, specific measurable outcome variable name\n'
        '  - "description": concise 1-sentence scientific definition including population/spatial unit and suggested external data source\n'
        '  - "unit": standard unit of measure (e.g. "cases/week", "mg/L", "kg/ha", "%")\n'
        '  - "data_type": XSD data type ("xsd:integer" or "xsd:double")\n\n'
        "JSON object:"
    )
    try:
        r = session.post(
            f"{ollama_url.rstrip('/')}/api/chat",
            json={
                "model": model,
                "think": False,
                "stream": False,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=(10, 120),
        )
        r.raise_for_status()
        raw = r.json().get("message", {}).get("content", "").strip()
        m = re.search(r"\{.*\}", raw, re.DOTALL)
        if not m:
            return None
        it = json.loads(m.group(0))
        if isinstance(it, dict) and it.get("name"):
            return {
                "name": str(it["name"]).strip(),
                "description": str(it.get("description") or it["name"]).strip(),
                "unit": str(it.get("unit") or "").strip(),
                "data_type": str(it.get("data_type") or "xsd:double").strip(),
                "target_domain": target_dom,
            }
    except Exception as exc:
        print(f"  [WARN] Required outcome proposal failed: {exc}", file=sys.stderr)
    return None


def propose_triz_variables(
    session: Any,
    ollama_url: str,
    model: str,
    domains: List[str],
    bridges: List[Dict[str, Any]],
    count: int = 5,
) -> List[Dict[str, Any]]:
    """Use TRIZ (Contradictions + 40 Inventive Principles) to propose new mediating/derived variables."""
    chain = " -> ".join(domains)
    bridge_lines = "\n".join(
        f"- {b.get('canonical_variable') or b['variable']}"
        + (f" [{b['unit']}]" if b.get("unit") else "")
        + f" (bridge={b['bridge_score']:.3f})"
        for b in bridges[:15]
    )
    prompt = (
        f"You are a TRIZ scientific inventor analyzing cross-domain bridges across: {chain}.\n\n"
        f"Existing GNN-discovered bridging variables:\n{bridge_lines}\n\n"
        f"Apply TRIZ (Technical/Physical Contradictions, Separation Principles, and the 40 Inventive Principles) "
        f"to propose {count} NEW concrete, measurable mediating or derived scientific variables that resolve "
        f"contradictions between these domains.\n"
        "Return ONLY a valid JSON array of objects, each with keys:\n"
        '  - "name": concise scientific variable name (e.g. "Meltwater nitrate dilution ratio")\n'
        '  - "triz_principle": specific TRIZ principle applied (e.g. "#35 Parameter Change", "#15 Dynamization", "#23 Feedback")\n'
        '  - "contradiction": 1-sentence description of the contradiction resolved\n'
        '  - "description": concise 1-sentence scientific definition of what is measured\n'
        '  - "unit": standard scientific unit (e.g. "°C", "mg/L", "W/m2", "dimensionless")\n'
        '  - "data_type": XSD data type ("xsd:double", "xsd:integer", or "xsd:string")\n\n'
        "JSON array:"
    )
    try:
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
        if not m:
            return []
        items = json.loads(m.group(0))
        return [it for it in items if isinstance(it, dict) and it.get("name")]
    except Exception as exc:
        print(f"  [WARN] TRIZ variable proposal failed: {exc}", file=sys.stderr)
        return []


def verify_triz_variables_in_gnn(
    session: Any,
    H_ref_raw: np.ndarray,
    ref_meta: Any,
    triz_vars: List[Dict[str, Any]],
    ollama_url: str,
    validate_threshold: float = 0.80,
    top_k: int = 3,
) -> List[Dict[str, Any]]:
    """
    Query H_raw (pure concept embeddings) in codata/cdif-leppard for EVERY newly proposed
    TRIZ variable to check whether someone already measured it. Only attaches matches
    above `validate_threshold` (0.80) as schema:sameAs to prevent false equivalences.
    """
    if not triz_vars or H_ref_raw.size == 0:
        return triz_vars

    node_types = ref_meta.col_list("node_types")
    var_names = ref_meta.col_list("variable_name")
    ds_ids = ref_meta.col_list("dataset_id")
    ds_names = ref_meta.col_list("dataset_name")
    units_col = ref_meta.col_list("unit")

    valid_idxs = [
        i for i, (nt, did) in enumerate(zip(node_types, ds_ids))
        if (not nt or "InstanceVariable" in nt) and isinstance(did, str) and did.startswith(("http://", "https://"))
    ]
    if not valid_idxs:
        return triz_vars

    valid_arr = np.asarray(valid_idxs, dtype=np.int64)
    q_texts = [f"search_query: {v['name']} — {v.get('description', '')}" for v in triz_vars]
    Q_vecs = embed_texts_local(session, q_texts, ollama_url)

    n_q = len(triz_vars)
    k = min(top_k * 5, len(valid_arr))
    top_sims = np.full((n_q, k), -1.0, dtype=np.float32)
    top_rows = np.full((n_q, k), -1, dtype=np.int64)

    for start in range(0, len(valid_arr), 100_000):
        sl = valid_arr[start : start + 100_000]
        sims = Q_vecs @ H_ref_raw[sl].T
        ck = min(k, sims.shape[1])
        part_idx = np.argpartition(sims, -ck, axis=1)[:, -ck:]
        part_sims = np.take_along_axis(sims, part_idx, axis=1)
        part_rows = sl[part_idx]

        comb_sims = np.concatenate([top_sims, part_sims], axis=1)
        comb_rows = np.concatenate([top_rows, part_rows], axis=1)
        best_idx = np.argpartition(comb_sims, -k, axis=1)[:, -k:]
        top_sims = np.take_along_axis(comb_sims, best_idx, axis=1)
        top_rows = np.take_along_axis(comb_rows, best_idx, axis=1)

    for qi, tv in enumerate(triz_vars):
        order = np.argsort(-top_sims[qi])
        matches = []
        seen_lbl = set()
        for loc in order:
            r_i = int(top_rows[qi, loc])
            sc = float(top_sims[qi, loc])
            if r_i < 0 or sc < validate_threshold:
                continue
            lbl = (var_names[r_i] or "").strip()
            if not lbl or len(lbl) > 80 or lbl.lower() in seen_lbl:
                continue
            seen_lbl.add(lbl.lower())
            src_url = _norm_url(ds_ids[r_i])
            matches.append({
                "@id": f"{src_url.split('#')[0]}#{re.sub(r'[^a-zA-Z0-9_.-]+', '_', lbl)}",
                "name": lbl,
                "unit": (units_col[r_i] or "").strip() or None,
                "source": src_url,
                "dataset_name": _norm_url((ds_names[r_i] or "").strip()),
                "score": round(sc, 3),
            })
            if len(matches) >= top_k:
                break
        best_sc = round(float(top_sims[qi, order[0]]), 3) if len(order) > 0 and top_rows[qi, order[0]] >= 0 else 0.0
        tv["gnn_status"] = "FOUND_IN_INDEX" if matches else "NOT_FOUND_IN_INDEX"
        tv["best_gnn_score"] = best_sc
        tv["gnn_matches"] = matches
    return triz_vars


def synthesize_hypotheses(
    session: Any,
    ollama_url: str,
    model: str,
    domains: List[str],
    bridges: List[Dict[str, Any]],
    use_triz: bool = False,
) -> str:
    """Use Ollama to synthesize cross-domain causal pathways, hypotheses, confounders, and optional TRIZ contradiction analysis."""
    chain = " -> ".join(domains)
    bridge_lines = "\n".join(
        f"- {b['variable']}"
        + (f" [{b['unit']}]" if b.get("unit") else "")
        + f" (bridge={b['bridge_score']:.3f}, scores={b['domain_scores']}, DOI: {b['dataset_id']})"
        for b in bridges
    )
    triz_section = (
        "\n5. **TRIZ Contradiction & Inventive Problem-Solving Analysis**:\n"
        "   - **Technical & Physical Contradictions**: Identify 2–3 concrete trade-offs between the bridging variables (where improving one variable worsens another, or where measurement scale/resolution conflicts).\n"
        "   - **Separation Principles (Space / Time / Scale / Condition)**: Show how to separate conflicting phenomena using spatial/temporal structural variables.\n"
        "   - **TRIZ Inventive Principles**: Apply 3–5 specific TRIZ 40 Inventive Principles (e.g., #1 Segmentation, #13 The Other Way Round, #15 Dynamization, #23 Feedback, #35 Parameter Change) to propose novel cross-domain hypotheses, derived variables, or study interventions.\n"
        "   - **Ideal Final Result (IFR)**: Define the ideal harmonized measurement/dataset state that resolves the contradiction with minimal bias."
        if use_triz
        else ""
    )
    prompt = (
        f"You are an interdisciplinary research scientist analyzing cross-domain links across: {chain}.\n\n"
        f"A Graph Neural Network (codata/cdif-leppard) identified these top bridging variables connecting all domains:\n"
        f"{bridge_lines}\n\n"
        f"Output a clear Markdown report with {'5' if use_triz else '4'} sections:\n"
        f"1. **Multi-Hop Pathways ({chain})**: How these bridging variables mechanically link the domains.\n"
        "2. **Testable Cross-Domain Hypotheses**: 3–4 concrete, falsifiable scientific hypotheses.\n"
        "3. **Likely Confounders & Missing Covariates**: Key confounding variables or collider biases to control for.\n"
        "4. **Reusable Datasets**: Cite the exact DOIs/URLs from the bridging variables above."
        f"{triz_section}"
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


_LIMITATIONS_DISCLAIMER_MD = """
> **Automated Discovery Draft — Not a Validated Study Design:**
> - **GNN discovery score ≠ scientific evidence:** The GNN score is a **cross-domain metadata relevance score (GNN-based discovery score)**, **not** statistical correlation or scientific evidence. The GNN discovers candidate variables; statistical analysis subsequently tests their relationships.
> - **Hypotheses, not discoveries:** Proposed pathways (e.g., *Income → Median Value of Owner-Occupied Housing → Life Expectancy*) are **hypotheses to be tested**, not established discoveries. Human domain review is required.
> - **Unverified source files:** Source Dataverse/repository records have not been opened or checksum-verified; confirm exact column names, versions, licenses, and observation periods before analysis.
> - **Reproducibility prerequisites:** A verified join key (e.g., census tract / FIPS / country code), file checksums, missing-data rules, and a pre-registered analysis plan are required before running statistical models.
> - **Temporal & causal caveats:** Search window filters (`--start-date`/`--end-date`) do **not** guarantee temporal ordering of underlying survey waves. Area-level associations are subject to ecological fallacy, confounding (education, demographics, healthcare access, environment), and reverse causality.
"""

_VARIABLE_INTEGRATION_GUIDE_MD = """
---

## Variable Integration Guide (CDIF 1.1 + QUDT + GNN)

### 1. Best-Fit Scientific Variables (Full GNN + Unit + Ontology Support)

| Category | Example Variables | Supported Standards / Units |
| :--- | :--- | :--- |
| **Climate & Meteorology** | Air temperature, precipitation, atmospheric pressure, wind speed, solar irradiance, humidity | `°C`/`K`/`°F`, `mm`, `hPa`/`Pa`/`bar`, `m/s`/`km/h`, `W/m²`, `%` · **CF Standard Names**, **QUDT** |
| **Hydrology & Water Quality** | Water temperature, dissolved oxygen, pH, turbidity, conductivity, river discharge, nitrate/phosphate, CH₄/CO₂ flux | `°C`, `mg/L`/`µg/L`/`ng/L`, `NTU`, `µS/cm`/`mS/cm`, `m³/s`/`L/s` · **CF**, **QUDT** |
| **Soil & Earth Observation** | Soil organic carbon (SOC), clay/sand fraction, bulk density, soil pH, NDVI, elevation, slope | `%`, `g/kg`, `m`, `°` · **QUDT**, **CF** |
| **Biodiversity & Ecology** | Chlorophyll-a, biomass, species richness, abundance, taxon/species name, habitat type | `µg/L`, `g/m²`, counts · **Darwin Core (DwC)**, **CF** |
| **Public Health & Socio-Economic** | Life expectancy, mortality rate, BMI, GDP, schooling years, population, expenditure | `yr`, `kg/m²`, `USD`, `%`, `per 1000` · **QUDT**, **CDIF 1.1** |
| **ML / Benchmark & Tabular Fields** | Any structured CSV/TSV, Croissant 1.0 (`recordSet.field`), or Hugging Face dataset column | `xsd:double`, `xsd:integer`, `xsd:boolean`, `xsd:string` |

### 2. Structural / Index Columns (Filtered Out of Scientific Bridges)
- **Identifiers:** `ID`, `FID`, `UUID`, `Sample_ID`, `Station_Code`
- **Coordinates & Time:** `Latitude`, `Longitude`, `Date`, `Year`, `Timestamp` *(represented as `schema:spatialCoverage` and `schema:temporalCoverage`)*
- **Admin / Free-text:** `Country`, `Region`, `Site`, `Observer`, `Notes`

### 3. Minimum Requirements for CDIF 1.1 Integration
- **Required:** Column/variable name (`schema:name`) + source dataset URL/DOI (`prov:wasDerivedFrom`).
- **Auto-restored if missing:** `cdif:physicalDataType`, `schema:description`, `schema:unitText`, QUDT `schema:unitCode`, `pint` unit equivalents (`schema:additionalProperty`), `schema:propertyID` (CF / QUDT QuantityKind / Darwin Core), and `schema:sameAs` (`codata/cdif-leppard`).
"""


_GEO_LEVEL_SPECS = [
    (
        "country",
        0,
        "ISO 3166-1 (alpha-2 / alpha-3 / numeric)",
        re.compile(r"\b(country|nation|iso[\s_-]?3166|iso[\s_-]?[23]|country[\s_-]?code|country[\s_-]?name)\b", re.I),
    ),
    (
        "state_province",
        1,
        "US State FIPS (2-digit) / ISO 3166-2",
        re.compile(r"\b(state|province|territory|state[\s_-]?fips|statefp|usps|admin1|region)\b", re.I),
    ),
    (
        "county_municipality",
        2,
        "US County FIPS (5-digit) / LAU-NUTS",
        re.compile(r"\b(county|municipality|borough|parish|district|county[\s_-]?fips|countyfp|admin2)\b", re.I),
    ),
    (
        "census_tract_block",
        3,
        "Census Tract GEOID (11-digit, TIGER/Line vintage)",
        re.compile(r"\b(census[\s_-]?tract|tract|geoid|block[\s_-]?group|zcta|zip[\s_-]?code|postal|fips)\b", re.I),
    ),
    (
        "point_coordinate",
        4,
        "WGS84 / EPSG:4326 (Spatial Geometry)",
        re.compile(r"\b(lat|lon|lng|latitude|longitude|coord|geom|wkt|point)\b", re.I),
    ),
]


def _classify_geo_entity(name: str) -> Dict[str, Any]:
    """Classify a spatial variable into geographic hierarchy level, role, identifier scheme, and boundary vintage."""
    low = re.sub(r"[_\-]+", " ", (name or "").strip())
    vintage_m = re.search(r"\b(19\d{2}|20\d{2})\b", low)
    vintage = vintage_m.group(1) if vintage_m else "unspecified"
    is_code = bool(re.search(r"\b(id|code|fips|geoid|iso|fp|num|number)\b", low, re.I))
    rep_type = "code" if is_code else "name_or_label"

    # G-01 & G-02: distinguish observation_location / geographic_identifier from origin/prior-residence & contextual measurements
    if re.search(r"\b(native|birth|born|mother|father|parent|previous|prior|former|origin|ancestry|citizenship|nationality)\b", low, re.I):
        geo_role = "origin_or_prior_residence"
    elif re.search(r"(\?|does the|is there|at least|percentage|percent|number of|share of|abandoned|acres|disadvantaged|weeks worked|live in this house|employment)", low, re.I):
        geo_role = "contextual_measurement"
    elif re.search(r"\b(urban|rural|metro|region|division|zone|tribal|quartile|tier|class|category|stratum)\b", low, re.I):
        geo_role = "geographic_classification"
    elif is_code:
        geo_role = "geographic_identifier"
    else:
        geo_role = "observation_location"

    for level, rank, standard, rx in _GEO_LEVEL_SPECS:
        if rx.search(low):
            return {
                "variable": name,
                "geo_level": level,
                "geo_role": geo_role,
                "hierarchy_rank": rank,
                "standard_scheme": standard,
                "representation": rep_type,
                "boundary_vintage": vintage,
            }
    return {
        "variable": name,
        "geo_level": "unspecified_spatial",
        "geo_role": geo_role,
        "hierarchy_rank": None,
        "standard_scheme": "Unclassified spatial attribute",
        "representation": rep_type,
        "boundary_vintage": vintage,
    }


def validate_geographic_harmonization(
    struct_list: List[Dict[str, Any]],
    sem_pairs: List[Tuple[float, str, str, str]],
    start_date: str = "",
    end_date: str = "",
) -> Dict[str, Any]:
    """Geography-aware semantic validation layer distinguishing related geographic concepts from valid integration keys."""
    spatial_vars = [sv for sv in (struct_list or []) if sv.get("cdif:structuralRole") == "spatial"]
    classified = [_classify_geo_entity(sv.get("schema:name", "")) for sv in spatial_vars]
    by_name = {c["variable"]: c for c in classified}

    # Check temporal span for boundary vintage drift (e.g. 2000 -> 2010 -> 2020 US Census redistricting)
    temporal_warnings: List[str] = []
    try:
        y0 = int(str(start_date)[:4]) if start_date else None
        y1 = int(str(end_date)[:4]) if end_date else None
    except ValueError:
        y0, y1 = None, None
    if y0 and y1:
        crossed = [y for y in (2000, 2010, 2020) if y0 < y <= y1]
        if crossed:
            temporal_warnings.append(
                f"Query window ({y0}–{y1}) crosses census boundary revision year(s) {', '.join(map(str, crossed))}: "
                "Census tract GEOIDs and county/state boundaries may split, merge, or change codes across vintages."
            )
    if any(c["geo_level"] == "country" for c in classified):
        temporal_warnings.append(
            "Country-level entities require temporal validity checks against ISO 3166-1/3166-3 historical changes "
            "(e.g., country splits, mergers, or name changes across the observation period)."
        )

    pair_validations: List[Dict[str, Any]] = []
    seen_pairs = set()

    # Evaluate semantic cross-name spatial pairs
    for sc, a, b, role in (sem_pairs or []):
        if role != "spatial":
            continue
        key = tuple(sorted((a, b)))
        if key in seen_pairs:
            continue
        seen_pairs.add(key)
        ca = by_name.get(a) or _classify_geo_entity(a)
        cb = by_name.get(b) or _classify_geo_entity(b)
        ra, rb = ca["hierarchy_rank"], cb["hierarchy_rank"]
        role_a, role_b = ca.get("geo_role", "observation_location"), cb.get("geo_role", "observation_location")

        if "origin_or_prior_residence" in (role_a, role_b) or "contextual_measurement" in (role_a, role_b):
            verdict = "FAIL_GEOGRAPHIC_ROLE_MISMATCH"
            valid_key = False
            action = (
                f"Geographic-role incompatibility ({role_a} vs {role_b}): birthplace, native-country, previous residence, "
                "or tract-level contextual questions are analytical attributes, NOT valid direct observation-location join keys."
            )
        elif ra == 4 or rb == 4:
            verdict = "SPATIAL_JOIN_REQUIRED"
            valid_key = False
            action = "Use point-in-polygon spatial join (WGS84/EPSG:4326) rather than attribute key equality."
        elif ra is not None and rb is not None and ra != rb:
            verdict = "NOT_INTERCHANGEABLE_HIERARCHY_MISMATCH"
            valid_key = False
            action = (
                f"Semantically related ({ca['geo_level']} vs {cb['geo_level']}) but NOT interchangeable 1-to-1 keys. "
                "Link only via explicit geographic hierarchy roll-up/aggregation (Country > State > County > Census Tract)."
            )
        elif ra is not None and ra == rb:
            va, vb = ca["boundary_vintage"], cb["boundary_vintage"]
            if va != "unspecified" and vb != "unspecified" and va != vb:
                verdict = "REQUIRES_VINTAGE_CROSSWALK"
                valid_key = False
                action = f"Same level ({ca['geo_level']}) but conflicting boundary vintages ({va} vs {vb}); apply official Census/FIPS relationship crosswalk."
            elif ca["representation"] != cb["representation"]:
                verdict = "REQUIRES_IDENTIFIER_NORMALIZATION"
                valid_key = False
                action = f"Normalize name/code mismatch to {ca['standard_scheme']} before joining."
            else:
                verdict = "CANDIDATE_DIRECT_KEY_PENDING_VINTAGE_CHECK"
                valid_key = True
                action = f"Compatible level ({ca['geo_level']}); verify identical {ca['standard_scheme']} coding and temporal validity."
        else:
            verdict = "MANUAL_GEOGRAPHIC_REVIEW_REQUIRED"
            valid_key = False
            action = "Geographic granularity could not be inferred automatically; confirm entity level and coding standard."

        pair_validations.append({
            "left": a,
            "right": b,
            "gnn_similarity": round(float(sc), 3),
            "left_level": ca["geo_level"],
            "right_level": cb["geo_level"],
            "verdict": verdict,
            "is_valid_direct_integration_key": valid_key,
            "required_action": action,
        })

    # Build Markdown section
    lines = [
        "\n---\n\n## Harmonization & Geography-Aware Semantic Validation\n",
        "> **Principle:** Semantically related geographical variables (for example, `State` and `Country`) share a domain concept, "
        "but that does **not** make their values interchangeable or technically valid 1-to-1 integration keys.\n",
        "**Validation Layer Standards Applied:**",
        "- **ISO 3166-1 / 3166-3:** Country identifiers and historical entity validity.",
        "- **US State FIPS (2-digit) / ISO 3166-2:** Sub-national state/territory codes.",
        "- **Census Tract GEOIDs (11-digit) & Boundary Vintages:** TIGER/Line vintage alignment (e.g., 2010 vs. 2020 tracts).",
        "- **Explicit Geographic Hierarchy:** `Country (0) > State/Province (1) > County/Municipality (2) > Census Tract/Block (3) > Point Coordinates (4)`.",
        "- **Temporal Validity of Geographical Entities:** Boundary redistricting, splits, mergers, and code retirements across time.\n",
    ]

    if classified:
        lines.append("### Detected Spatial Variables & Geographic Granularity\n")
        lines.append("| Variable | Geo Level | Standard Identifier Scheme | Representation | Boundary Vintage |")
        lines.append("|---|---|---|---|---|")
        for c in classified[:15]:
            lines.append(
                f"| `{c['variable']}` | `{c['geo_level']}` | {c['standard_scheme']} | {c['representation']} | {c['boundary_vintage']} |"
            )
        lines.append("")

    if pair_validations:
        lines.append("### Candidate Join Pair Validation (Semantic Similarity vs. Technical Validity)\n")
        lines.append("| Candidate Pair | GNN Sim | Levels | Verdict | Valid Direct Key? | Required Harmonization Action |")
        lines.append("|---|---:|---|---|---|---|")
        for pv in pair_validations[:12]:
            ok = "Yes (verify vintage)" if pv["is_valid_direct_integration_key"] else "**No**"
            lines.append(
                f"| `{pv['left']}` ↔ `{pv['right']}` | {pv['gnn_similarity']:.2f} | "
                f"`{pv['left_level']}` ↔ `{pv['right_level']}` | `{pv['verdict']}` | {ok} | {pv['required_action']} |"
            )
        lines.append("")
    else:
        lines.append(
            "- **Pairwise Cross-Name Spatial Validation:** No cross-name spatial join pairs exceeded the semantic similarity threshold; "
            "any cross-dataset geographic join must still be harmonized to a shared level (`ISO 3166`, `US State FIPS`, or matching `Census Tract GEOID` vintage).\n"
        )

    if temporal_warnings:
        lines.append("### Temporal Validity Warnings for Geographical Entities")
        for w in temporal_warnings:
            lines.append(f"- {w}")
        lines.append("")

    return {
        "standards": [
            "ISO 3166-1 / 3166-3 (Country identifiers & historical validity)",
            "US State FIPS (2-digit) / ISO 3166-2",
            "Census Tract GEOIDs (11-digit) & TIGER/Line boundary vintages",
            "Explicit geographic hierarchy (Country > State > County > Census Tract > Point)",
            "Temporal validity of geographical entities",
        ],
        "spatial_entities": classified[:20],
        "pair_validations": pair_validations,
        "temporal_warnings": temporal_warnings,
        "markdown": "\n".join(lines) + "\n",
    }


def build_join_key_taxonomy(struct_list: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Classify detected candidate join-key variables into distinct categories:
    1. Entity / Geographic identifiers (true coded IDs)
    2. Temporal dimensions (Year, Date, Survey Wave)
    3. Observation-location geographic attributes (State, Country, County Name)
    4. Geographic classifications (Urban/Rural, Region, Quartile)
    5. Survey questions & analytical/origin attributes (birthplace, employment, tract questions)
    6. Spatial coordinates (Lat/Lon/Geometry)
    """
    _coord_re = re.compile(r"\b(lat|lon|lng|latitude|longitude|coord|geom|wkt|easting|northing)\b", re.I)
    _temporal_dim_re = re.compile(r"^(year|yr|date|month|quarter|period|timestamp|survey[\s_-]?year|obs[\s_-]?year)$", re.I)
    _survey_q_re = re.compile(
        r"(\?|does the|is there|at least|percentage|percent|number of|rate|expected|loss|score|index|risk|"
        r"question|survey|response|self[\s_-]?report|enroll|how many|do you|abandoned|acres|disadvantaged|"
        r"weeks worked|live in this house|employment|marital|native|birth|born|previous residence|mother|father)",
        re.I,
    )
    _entity_id_re = re.compile(r"\b(geoid|fips|tract.*id|iso[\s_-]?3166|iso[\s_-]?[23]|uuid|identifier)\b|(^id$|[\s_-]id$)", re.I)
    _geo_class_re = re.compile(
        r"\b(urban|rural|metro|micropolitan|region|division|zone|tribal|quartile|tier|class|category|stratum)\b",
        re.I,
    )
    _geo_attr_re = re.compile(
        r"\b(country|state|province|county|municipality|borough|parish|city|town|village|place|location|territory|nation)\b",
        re.I,
    )

    buckets: Dict[str, List[Dict[str, Any]]] = {
        "1. Entity / Geographic identifiers": [],
        "2. Temporal dimensions": [],
        "3. Geographic attributes (observation location)": [],
        "4. Geographic classifications": [],
        "5. Survey questions & analytical attributes": [],
        "6. Spatial coordinates": [],
    }
    suitability = {
        "1. Entity / Geographic identifiers": ("Primary join-key candidate", "Verify identical coding standard, boundary vintage, and 1-to-1 cardinality."),
        "2. Temporal dimensions": ("Temporal alignment key", "Verify identical granularity (year/wave) and exposure-before-outcome ordering."),
        "3. Geographic attributes (observation location)": ("Requires normalization", "Standardize labels to ISO 3166 / FIPS codes and confirm observation-location role."),
        "4. Geographic classifications": ("**Not a 1-to-1 join key**", "Use only for stratification, filtering, or many-to-many grouping."),
        "5. Survey questions & analytical attributes": ("**Not a join key**", "Analytical, contextual, or origin/birthplace item — never use as a cross-file linkage key."),
        "6. Spatial coordinates": ("Spatial join only", "Requires point-in-polygon or distance join (WGS84 / EPSG:4326), not string equality."),
    }

    seen = set()
    for sv in (struct_list or []):
        name = str(sv.get("schema:name") or "").strip()
        if not name or name.lower() in seen:
            continue
        seen.add(name.lower())
        norm = re.sub(r"[_\-]+", " ", name).strip()
        if _coord_re.search(norm):
            cat = "6. Spatial coordinates"
        elif _survey_q_re.search(norm):
            cat = "5. Survey questions & analytical attributes"
        elif _temporal_dim_re.match(norm):
            cat = "2. Temporal dimensions"
        elif _entity_id_re.search(norm):
            cat = "1. Entity / Geographic identifiers"
        elif _geo_class_re.search(norm):
            cat = "4. Geographic classifications"
        elif _geo_attr_re.search(norm):
            cat = "3. Geographic attributes (observation location)"
        elif sv.get("cdif:structuralRole") == "temporal":
            cat = "2. Temporal dimensions"
        else:
            cat = "5. Survey questions & analytical attributes"
        buckets[cat].append({
            "variable": name,
            "role": sv.get("cdif:structuralRole", ""),
            "dataset_count": int(sv.get("cdif:datasetCount", 1)),
        })

    lines = [
        "\n---\n\n## Initial Join-Key Detection & Variable Taxonomy\n",
        "To prevent false cross-file linkage, initial join-key detection separates candidate structural fields into five distinct classes:\n",
        "| Category | Join-Key Suitability | Detected Variables | Recommended Handling |",
        "|---|---|---|---|",
    ]
    for cat, items in buckets.items():
        suit, handling = suitability[cat]
        v_list = ", ".join(f"`{it['variable']}`" for it in items[:8]) if items else "*(none detected)*"
        if len(items) > 8:
            v_list += f" *(+{len(items) - 8} more)*"
        lines.append(f"| **{cat}** | {suit} | {v_list} | {handling} |")

    return {
        "categories": buckets,
        "markdown": "\n".join(lines) + "\n",
    }


def build_gold_standard_from_es(
    es_results: Dict[str, Any],
    domains: List[str],
    exposures: str = "",
    outcome: str = "",
    max_gold: int = 30,
) -> Optional[Dict[str, Any]]:
    """Dynamically construct a gold-standard evaluation set from human-curated Elasticsearch
    dataset metadata (published variables/fields across dataverse, huggingface, croissant, etc.)."""
    if not es_results or not es_results.get("by_index"):
        return None
    _file_ext_re = re.compile(r"\.(pdf|xml|zip|tar|gz|jpg|jpeg|png|tif|tiff|doc|docx|xls|xlsx|txt|md|html)$", re.I)
    _year_col_re = re.compile(r"^((yr|year)[\s_-]?)?(18|19|20)\d{2}$", re.I)
    _unsuitable_ds_re = re.compile(r"\b(synthetic|toy[\s_-]?dataset|dummy|entrepreneur[\s_-]?readiness)\b", re.I)

    # Count frequency and relevance of author-curated variables across ES datasets
    var_stats: Dict[str, Dict[str, Any]] = {}
    source_datasets: set = set()
    for idx_name, idx_data in (es_results.get("by_index") or {}).items():
        if idx_data.get("error"):
            continue
        for h in (idx_data.get("hits") or [])[:25]:
            ds_id = str(h.get("url") or h.get("id") or "").strip()
            rel_set = set(h.get("relevant_variables") or [])
            all_v = list(h.get("relevant_variables") or []) + [
                v for v in (h.get("variables") or []) if v not in rel_set
            ]
            for v in all_v:
                v = str(v or "").strip()
                if not v or len(v) < 2 or _file_ext_re.search(v):
                    continue
                n_lbl = _norm_label(v)
                if not n_lbl or len(n_lbl) <= 1:
                    continue
                if not _NON_JOIN_MEASUREMENT_RE.search(n_lbl) and (_SPATIAL_RE.search(n_lbl) or _TEMPORAL_RE.search(n_lbl)):
                    continue
                if n_lbl in _GENERIC_COLS or _GENERIC_BRIDGE_RE.search(n_lbl):
                    continue
                is_rel = v in rel_set
                if not is_rel:
                    continue
                source_datasets.add(ds_id)
                if n_lbl not in var_stats:
                    var_stats[n_lbl] = {
                        "name": v,
                        "aliases": [v],
                        "datasets": {ds_id},
                        "indexes": {idx_name},
                        "relevance_grade": 3 if len(domains) > 0 and any(d.lower() in n_lbl for d in domains) else 2,
                    }
                else:
                    var_stats[n_lbl]["datasets"].add(ds_id)
                    var_stats[n_lbl]["indexes"].add(idx_name)
                    if v not in var_stats[n_lbl]["aliases"]:
                        var_stats[n_lbl]["aliases"].append(v)
                    if len(var_stats[n_lbl]["datasets"]) >= 2:
                        var_stats[n_lbl]["relevance_grade"] = 3

    if not var_stats:
        return None

    # Rank gold variables by (relevance_grade, dataset_frequency)
    ordered = sorted(
        var_stats.values(),
        key=lambda x: (x["relevance_grade"], len(x["datasets"])),
        reverse=True,
    )[:max_gold]

    expected_vars = []
    for item in ordered:
        n_lbl = _norm_label(item["name"])
        matched_dom = next((d for d in domains if any(w in n_lbl for w in d.lower().split() if len(w) >= 4)), "cross-domain")
        expected_vars.append({
            "name": item["name"],
            "aliases": item["aliases"],
            "domain_role": matched_dom,
            "relevance_grade": item["relevance_grade"],
            "source_indexes": sorted(item["indexes"]),
            "dataset_support": len(item["datasets"]),
        })

    default_neg_controls = [
        "archaeology",
        "ship name",
        "tomato yield",
        "infant temperament",
        "prison",
        "pottery",
        "stratigraphy",
        "fussy difficult",
    ]
    return {
        "id": "es-metadata-gold-standard",
        "domains": list(domains),
        "curator_status": f"derived_from_es_metadata ({len(source_datasets)} curated datasets)",
        "expected_variables": expected_vars,
        "negative_controls": default_neg_controls,
    }


def evaluate_gnn_predictions(
    bridges: List[Dict[str, Any]],
    domains: List[str],
    es_results: Optional[Dict[str, Any]] = None,
    gold_path: str = "",
) -> Optional[Dict[str, Any]]:
    """Evaluate ranked GNN bridge predictions against a gold-standard set derived from
    human-curated Elasticsearch metadata (or an explicit --eval-gold JSON file).
    Computes Precision@k, Recall@k, NDCG@k, MRR, MAP, and cross-domain performance.
    """
    best_bm = None
    source_label = "CODATA Knowledge Base curated metadata"
    if gold_path:
        gp = Path(gold_path)
        if gp.exists():
            try:
                data = json.loads(gp.read_text(encoding="utf-8"))
                dom_set = {d.strip().lower() for d in domains}
                best_ov = -1
                for bm in (data.get("benchmarks") or []):
                    bm_doms = {d.strip().lower() for d in (bm.get("domains") or [])}
                    ov = len(dom_set & bm_doms)
                    if ov > best_ov:
                        best_ov = ov
                        best_bm = bm
                if best_bm and best_ov > 0:
                    source_label = gold_path
                else:
                    best_bm = None
            except Exception:
                best_bm = None

    if best_bm is None and es_results:
        best_bm = build_gold_standard_from_es(es_results, domains)
        source_label = "CODATA Knowledge Base"

    if not best_bm:
        return None

    expected = best_bm.get("expected_variables") or []
    neg_controls = [n.strip().lower() for n in (best_bm.get("negative_controls") or []) if n.strip()]
    if not expected:
        return None

    def _match_gold(pred_name: str) -> Optional[Tuple[int, Dict[str, Any]]]:
        pn = _norm_label(pred_name)
        pn_tokens = set(pn.split())
        for idx, g in enumerate(expected):
            aliases = [g.get("name", "")] + list(g.get("aliases") or [])
            for al in aliases:
                an = _norm_label(al)
                if not an:
                    continue
                if an == pn or an in pn or pn in an:
                    return idx, g
                at = set(an.split())
                if len(at) >= 2 and len(pn_tokens & at) / max(1, len(at)) >= 0.75:
                    return idx, g
        return None

    ranked = sorted(bridges, key=lambda b: float(b.get("bridge_score", 0.0)), reverse=True)
    rels: List[int] = []
    matched_gold_idxs: set = set()
    matched_details: List[Dict[str, Any]] = []
    neg_hits: List[str] = []

    for rank_i, b in enumerate(ranked, 1):
        vname = str(b.get("variable") or "")
        vn = _norm_label(vname)
        if any(nc in vn for nc in neg_controls):
            neg_hits.append(vname)
        m = _match_gold(vname)
        if m is not None:
            g_idx, g_obj = m
            grade = int(g_obj.get("relevance_grade", 2))
            if g_idx not in matched_gold_idxs:
                matched_gold_idxs.add(g_idx)
                rels.append(grade)
                matched_details.append({
                    "rank": rank_i,
                    "predicted": vname,
                    "gold": g_obj.get("name"),
                    "role": g_obj.get("domain_role", ""),
                    "grade": grade,
                    "bridge_score": b.get("bridge_score", 0.0),
                })
            else:
                # Duplicate hit for an already-matched gold concept counts as 0 for recall/unique precision
                rels.append(0)
        else:
            rels.append(0)

    n_gold = len(expected)

    def _p_at(k: int) -> float:
        top = rels[:k]
        return round(sum(1 for r in top if r > 0) / max(1, k), 4)

    def _r_at(k: int) -> float:
        top = rels[:k]
        return round(sum(1 for r in top if r > 0) / max(1, n_gold), 4)

    def _ndcg_at(k: int) -> float:
        dcg = sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(rels[:k]) if r > 0)
        ideal = sorted((int(g.get("relevance_grade", 2)) for g in expected), reverse=True)[:k]
        idcg = sum((2 ** r - 1) / math.log2(i + 2) for i, r in enumerate(ideal) if r > 0)
        return round(dcg / idcg, 4) if idcg > 0 else 0.0

    # MRR & MAP
    mrr = 0.0
    ap_sum = 0.0
    hits_so_far = 0
    for i, r in enumerate(rels, 1):
        if r > 0:
            hits_so_far += 1
            if mrr == 0.0:
                mrr = round(1.0 / i, 4)
            ap_sum += hits_so_far / i
    map_score = round(ap_sum / max(1, n_gold), 4)

    # Cross-domain role coverage
    all_roles = sorted({str(g.get("domain_role") or "other") for g in expected})
    covered_roles = sorted({str(expected[idx].get("domain_role") or "other") for idx in matched_gold_idxs})
    role_cov = round(len(covered_roles) / max(1, len(all_roles)), 4)
    n_neg = len(neg_controls)
    neg_reject = round(1.0 - (len(neg_hits) / n_neg), 4) if n_neg > 0 else None
    missed_gold = [expected[i]["name"] for i in range(n_gold) if i not in matched_gold_idxs]
    matched_in_top_5 = sum(1 for r in rels[:5] if r > 0)
    matched_in_top_10 = sum(1 for r in rels[:10] if r > 0)
    matched_in_top_20 = sum(1 for r in rels[:20] if r > 0)
    matched_below_20 = len(matched_gold_idxs) - matched_in_top_20

    metrics = {
        "benchmark_id": best_bm.get("id"),
        "curator_status": best_bm.get("curator_status", "unknown"),
        "gold_total": n_gold,
        "gold_matched": len(matched_gold_idxs),
        "gold_matched_top_5": matched_in_top_5,
        "gold_matched_top_10": matched_in_top_10,
        "gold_matched_top_20": matched_in_top_20,
        "gold_matched_below_20": matched_below_20,
        "total_predictions_evaluated": len(ranked),
        "precision_at_5": _p_at(5),
        "precision_at_10": _p_at(10),
        "precision_at_20": _p_at(20),
        "recall_at_5": _r_at(5),
        "recall_at_10": _r_at(10),
        "recall_at_20": _r_at(20),
        "ndcg_at_10": _ndcg_at(10),
        "ndcg_at_20": _ndcg_at(20),
        "mrr": mrr,
        "map": map_score,
        "cross_domain_role_coverage": role_cov,
        "covered_roles": covered_roles,
        "expected_roles": all_roles,
        "negative_controls_tested": n_neg,
        "negative_control_rejection": neg_reject,
        "negative_control_hits": neg_hits,
        "matched_variables": matched_details,
        "missed_variables": missed_gold,
    }

    if n_neg > 0:
        neg_passed = n_neg - len(neg_hits)
        neg_line = (
            f"- **Negative-Control Rejection Rate:** **{neg_passed} / {n_neg} ({neg_reject:.1%})** "
            + (f"*(flagged: {', '.join(neg_hits)})*" if neg_hits else f"*(0 false-positive controls out of {n_neg} tested)*")
        )
    else:
        neg_line = "- **Negative-Control Rejection Rate:** **N/A** *(0 negative controls configured)*"

    below_20_note = (
        f"; {matched_below_20} matched below rank 20 (hence Recall@20 = {matched_in_top_20}/{n_gold} = {metrics['recall_at_20']:.3f})"
        if matched_below_20 > 0 else f" (Recall@20 = {matched_in_top_20}/{n_gold} = {metrics['recall_at_20']:.3f})"
    )

    lines = [
        f"\n---\n\n## GNN Prediction Validation (Gold-Standard Benchmark: `{metrics['benchmark_id']}`)\n",
        f"- **Gold-Standard Source:** `{source_label}` (`{metrics['curator_status']}`)",
        f"- **Gold-Standard Denominator (`N = {n_gold}`):** Unique non-structural scientific variables selected into the benchmark (capped at 30). `Recall@k = (unique gold variables in top-k) / {n_gold}`.",
        f"- **Gold Variables Matched:** **{metrics['gold_matched']} / {n_gold}** across all {len(ranked)} ranked predictions (**{matched_in_top_20} / {n_gold}** within top-20{below_20_note})",
        f"- **Cross-Domain Coverage:** **{metrics['cross_domain_role_coverage']:.1%}** ({', '.join(covered_roles) or 'none'} of {', '.join(all_roles)})",
        neg_line + "\n",
        "| Metric | @5 | @10 | @20 |",
        "|---|---:|---:|---:|",
        f"| **Precision@k** | {metrics['precision_at_5']:.3f} ({matched_in_top_5}/5) | {metrics['precision_at_10']:.3f} ({matched_in_top_10}/10) | {metrics['precision_at_20']:.3f} ({matched_in_top_20}/20) |",
        f"| **Recall@k** | {metrics['recall_at_5']:.3f} ({matched_in_top_5}/{n_gold}) | {metrics['recall_at_10']:.3f} ({matched_in_top_10}/{n_gold}) | {metrics['recall_at_20']:.3f} ({matched_in_top_20}/{n_gold}) |",
        f"| **NDCG@k (Ranking Quality)** | — | {metrics['ndcg_at_10']:.3f} | {metrics['ndcg_at_20']:.3f} |",
        f"\n- **MRR (Mean Reciprocal Rank):** `{metrics['mrr']:.3f}` | **MAP (Mean Average Precision):** `{metrics['map']:.3f}`\n",
        "**Benchmark Scope, Selection & Independence Note:**",
        f"- *Selection:* Top {n_gold} unique non-structural variables from published Elasticsearch metadata (`relevant_variables` matching query phrases/terms, ranked by graded relevance and multi-dataset support).",
        "- *Relevance Judgment:* Automated proxy grading (`grade 3` for multi-dataset support `>= 2` or direct domain-term match; `grade 2` for single-dataset curated match). Independent human expert adjudication is recommended for formal evaluation.",
        "- *Training Independence:* `codata/cdif-leppard` is trained on Dataverse/RDF graphs (Hugging Face/Croissant ES records are out-of-index); however, because ES variables are also projected into the candidate pool during `[2/4]`, these metrics measure **in-pipeline retrieval & ranking quality** rather than a strictly held-out blind test set.\n",
    ]
    if matched_details:
        lines.append("**Matched Gold-Standard Variables:** " + ", ".join(
            f"`{m['predicted']}` → *{m['gold']}* (rank #{m['rank']}, role=`{m['role']}`)" for m in matched_details
        ))
    if missed_gold:
        lines.append("\n**Missed Gold-Standard Variables (Coverage Gaps):** " + ", ".join(f"`{g}`" for g in missed_gold))

    metrics["markdown"] = "\n".join(lines) + "\n"
    return metrics


def evaluate_join_compatibility(
    bridges: List[Dict[str, Any]],
    struct_list: List[Dict[str, Any]],
    sem_pairs: List[Tuple[float, str, str, str]],
    start_date: str = "",
    end_date: str = "",
) -> Dict[str, Any]:
    """Separate semantic similarity from technical join compatibility via 3 strict gates:
    1. Strict Identifier Validation
    2. Temporal Alignment Check
    3. Unit Compatibility Check
    """
    ontopic_ds = sorted({b["dataset_id"] for b in (bridges or []) if b.get("dataset_id")})
    sp_exact = [sv for sv in (struct_list or []) if sv.get("cdif:structuralRole") == "spatial" and int(sv.get("cdif:datasetCount", 0)) >= 2]
    tm_exact = [sv for sv in (struct_list or []) if sv.get("cdif:structuralRole") == "temporal" and int(sv.get("cdif:datasetCount", 0)) >= 2]

    # Gate 1: Strict Identifier Validation
    id_checks: List[Dict[str, Any]] = []
    for sc, a, b, role in (sem_pairs or []):
        ca = _classify_geo_entity(a) if role == "spatial" else {"geo_level": "temporal", "hierarchy_rank": 0, "representation": "time", "boundary_vintage": "unspecified", "standard_scheme": "ISO 8601"}
        cb = _classify_geo_entity(b) if role == "spatial" else {"geo_level": "temporal", "hierarchy_rank": 0, "representation": "time", "boundary_vintage": "unspecified", "standard_scheme": "ISO 8601"}
        if role == "spatial":
            role_a, role_b = ca.get("geo_role", "observation_location"), cb.get("geo_role", "observation_location")
            same_lvl = ca["hierarchy_rank"] is not None and ca["hierarchy_rank"] == cb["hierarchy_rank"] and ca["hierarchy_rank"] != 4
            same_rep = ca["representation"] == cb["representation"]
            vintage_ok = ca["boundary_vintage"] == cb["boundary_vintage"] or "unspecified" in (ca["boundary_vintage"], cb["boundary_vintage"])
            if "origin_or_prior_residence" in (role_a, role_b) or "contextual_measurement" in (role_a, role_b):
                compat = "FAIL_GEOGRAPHIC_ROLE_MISMATCH"
                reason = f"Geographic-role mismatch ({role_a} vs {role_b}): birthplace/native-country/previous-residence or tract questions are NOT observation-location join keys."
            elif same_lvl and same_rep and vintage_ok and ca["representation"] == "code":
                compat = "CONDITIONAL_PASS"
                reason = f"Same level ({ca['geo_level']}) & coded ID; verify identical {ca['standard_scheme']} vintage."
            elif same_lvl:
                compat = "FAIL_NORMALIZATION_REQUIRED"
                reason = f"Same level ({ca['geo_level']}) but representation/vintage mismatch ({ca['representation']}/{ca['boundary_vintage']} vs {cb['representation']}/{cb['boundary_vintage']})."
            else:
                compat = "FAIL_INCOMPATIBLE_ENTITIES"
                reason = f"Semantically similar (sim={sc:.2f}) but incompatible join entities ({ca['geo_level']} vs {cb['geo_level']})."
        else:
            compat = "CONDITIONAL_PASS"
            reason = "Temporal fields; verify identical granularity (year/quarter/month) and survey wave alignment."
        id_checks.append({
            "pair": f"{a} <-> {b}",
            "role": role,
            "semantic_similarity": round(float(sc), 3),
            "join_compatibility": compat,
            "reason": reason,
        })

    # Gate 2: Temporal Alignment Check
    if len(ontopic_ds) <= 1:
        temporal_status = "PASS_SINGLE_DATASET"
        temporal_note = "Single source dataset — no cross-file temporal alignment required."
    elif tm_exact:
        temporal_status = "CONDITIONAL_PASS"
        temporal_note = (
            f"Shared temporal key(s) detected ({', '.join(sv['schema:name'] for sv in tm_exact[:4])}); "
            "verify that observation years/survey waves overlap and exposure precedes outcome."
        )
    else:
        temporal_status = "FAIL_NO_SHARED_TEMPORAL_KEY"
        temporal_note = (
            f"No exact shared temporal key across {len(ontopic_ds)} datasets "
            f"(query window: {start_date or '..'}–{end_date or '..'}); align observation years/vintages before joining."
        )

    # Gate 3: Unit Compatibility Check across bridging variables per primary domain
    units_by_domain: Dict[str, set] = {}
    missing_units = 0
    for b in (bridges or []):
        dom = str(b.get("primary_domain") or "general")
        u = str(b.get("unit") or "").strip()
        if not u:
            missing_units += 1
        else:
            units_by_domain.setdefault(dom, set()).add(u)
    unit_conflicts = {d: sorted(us) for d, us in units_by_domain.items() if len(us) > 1}
    if unit_conflicts:
        unit_status = "FAIL_UNIT_HARMONIZATION_REQUIRED"
        unit_note = (
            "Multiple incompatible units detected within the same domain ("
            + "; ".join(f"{d}: {', '.join(us)}" for d, us in unit_conflicts.items())
            + ") — normalize via QUDT/Pint before statistical modeling."
        )
    elif missing_units > 0:
        unit_status = "CONDITIONAL_MISSING_UNITS"
        unit_note = f"{missing_units}/{len(bridges or [])} bridging variables lack explicit units; verify QUDT unit codes before integration."
    else:
        unit_status = "PASS"
        unit_note = "All bridging variables have consistent explicit units within each domain."

    lines = [
        "\n---\n\n## Semantic Integration & Join Compatibility Gates\n",
        "> **Key Distinction:** High GNN semantic similarity measures *conceptual relatedness*, **not** technical join compatibility. "
        "Before joining cross-file observations, CDIF Bridges distinguishes seven independent dimensions:\n"
        "1. **Same entity type** (e.g., person vs. household vs. census tract vs. country)\n"
        "2. **Same geographic level** (e.g., Country vs. State vs. County vs. Census Tract)\n"
        "3. **Same geographic identifier system** (e.g., ISO 3166-1 vs. US State FIPS vs. Census Tract GEOID)\n"
        "4. **Same boundary vintage** (e.g., 2010 vs. 2020 TIGER/Line census tracts)\n"
        "5. **Same temporal reference** (e.g., identical observation year, survey wave, and exposure-before-outcome ordering)\n"
        "6. **Same observation unit** (e.g., individual-level microdata vs. area-level aggregate)\n"
        "7. **Compatible measurement definitions** (e.g., matching numerator/denominator, scale, and QUDT unit of measure)\n",
        "| Integration Gate | Status | Assessment & Required Action |",
        "|---|---|---|",
        f"| **1. Strict Identifier Validation** | `{'CONDITIONAL_PASS' if sp_exact else ('FAIL_NO_SHARED_ID' if len(ontopic_ds) > 1 else 'PASS_SINGLE_DATASET')}` | "
        + (f"{len(sp_exact)} exact shared spatial key(s); {len(id_checks)} cross-name pair(s) evaluated below." if sp_exact else f"0 exact shared spatial keys across {len(ontopic_ds)} dataset(s); {len(id_checks)} cross-name pair(s) evaluated below.") + " |",
        f"| **2. Temporal Alignment** | `{temporal_status}` | {temporal_note} |",
        f"| **3. Unit Compatibility** | `{unit_status}` | {unit_note} |",
    ]
    if id_checks:
        lines.append("\n### Semantic Similarity vs. Technical Join Compatibility\n")
        lines.append("| Candidate Pair | Role | Semantic Similarity (GNN) | Technical Join Compatibility | Validation Detail |")
        lines.append("|---|---|---:|---|---|")
        for ic in id_checks[:10]:
            lines.append(
                f"| `{ic['pair']}` | `{ic['role']}` | {ic['semantic_similarity']:.2f} | `{ic['join_compatibility']}` | {ic['reason']} |"
            )

    return {
        "identifier_validation": id_checks,
        "temporal_alignment": {"status": temporal_status, "detail": temporal_note},
        "unit_compatibility": {"status": unit_status, "detail": unit_note, "conflicts": unit_conflicts, "missing_units": missing_units},
        "markdown": "\n".join(lines) + "\n",
    }


def _canonical_concept_uri(name: str) -> str:
    """Deterministic canonical CDIF concept URI shared between schema.cdif.jsonld and mappings.sssom.tsv."""
    slug = re.sub(r"[^A-Za-z0-9_]+", "_", (name or "").strip()).strip("_").lower() or "concept"
    return f"cdif:concept/{slug}"


def build_sssom_mappings(
    bridges: List[Dict[str, Any]],
    sem_pairs: List[Tuple[float, str, str, str]],
    model_id: str = "codata/cdif-leppard",
) -> Dict[str, Any]:
    """Generate SSSOM (Simple Standard for Sharing Ontological Mappings) rows, TSV, and Markdown section."""
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    rows: List[Dict[str, Any]] = []

    for b in (bridges or []):
        vname = str(b.get("variable") or "").strip()
        canon = str(b.get("canonical_variable") or vname).strip()
        ds_id = str(b.get("dataset_id") or "").strip()
        var_slug = re.sub(r"[^A-Za-z0-9_]+", "_", vname).strip("_") or "var"
        subj_id = f"{ds_id}#{var_slug}" if ds_id else f"#{var_slug}"
        canon_uri = _canonical_concept_uri(canon)
        same_as = str(b.get("same_as") or "").strip()
        sim = float(b.get("gnn_neighbor_sim") or b.get("bridge_score") or 0.0)
        desc_snip = re.sub(r"\s+", " ", str(b.get("description") or "")).strip()[:140]
        evidence_ref = f"{ds_id} | {desc_snip}" if (ds_id and desc_snip) else (ds_id or desc_snip or "source_metadata_pending")
        if same_as:
            # Conservative predicate policy: raw similarity determines ranking, NOT semantic equivalence.
            # Promote to skos:closeMatch / skos:exactMatch only after human review of source definitions.
            pred = "skos:relatedMatch"
            rows.append({
                "subject_id": subj_id,
                "subject_label": vname,
                "predicate_id": pred,
                "object_id": canon_uri,
                "object_label": canon,
                "mapping_justification": "cdif:AIPredictionMatching",
                "similarity_score": round(sim, 4),
                "similarity_measure": "cdif-leppard:appnp_gnn_cosine",
                "confidence": "",
                "confidence_calibration_status": "uncalibrated_pending_independent_expert_evaluation",
                "review_status": "machine_predicted",
                "reviewer_id": "",
                "source_evidence": f"{evidence_ref} | gnn_sameAs={same_as}",
                "mapping_tool": model_id,
                "mapping_date": today,
                "comment": "automated_gnn_neighbor_mapping",
            })
        else:
            rows.append({
                "subject_id": subj_id,
                "subject_label": vname,
                "predicate_id": "skos:relatedMatch",
                "object_id": canon_uri,
                "object_label": canon,
                "mapping_justification": "cdif:AIPredictionMatching",
                "similarity_score": round(float(b.get("bridge_score") or 0.0), 4),
                "similarity_measure": "cdif-leppard:appnp_gnn_bridge",
                "confidence": "",
                "confidence_calibration_status": "uncalibrated_pending_independent_expert_evaluation",
                "review_status": "machine_predicted",
                "reviewer_id": "",
                "source_evidence": evidence_ref,
                "mapping_tool": model_id,
                "mapping_date": today,
                "comment": "candidate_cross_domain_gnn_bridge",
            })

    for sc, a, b_name, role in (sem_pairs or [])[:10]:
        rows.append({
            "subject_id": f"local:{re.sub(r'[^A-Za-z0-9_]+', '_', a).strip('_')}",
            "subject_label": a,
            "predicate_id": "skos:relatedMatch",
            "object_id": f"local:{re.sub(r'[^A-Za-z0-9_]+', '_', b_name).strip('_')}",
            "object_label": b_name,
            "mapping_justification": "semapv:SemanticSimilarityThresholdMatching",
            "similarity_score": round(float(sc), 4),
            "similarity_measure": "nomic-embed-text:cosine",
            "confidence": "",
            "confidence_calibration_status": "uncalibrated_pending_independent_expert_evaluation",
            "review_status": "machine_predicted",
            "reviewer_id": "",
            "source_evidence": f"structural_{role}_header_pair; verify_data_dictionary_before_joining",
            "mapping_tool": model_id,
            "mapping_date": today,
            "comment": f"structural_{role}_candidate",
        })

    cols = [
        "subject_id", "subject_label", "predicate_id", "object_id", "object_label",
        "mapping_justification", "similarity_score", "similarity_measure",
        "confidence", "confidence_calibration_status",
        "review_status", "reviewer_id", "source_evidence",
        "mapping_tool", "mapping_date", "comment",
    ]
    tsv_lines = [
        f"#curie_map:",
        f"#  skos: http://www.w3.org/2004/02/skos/core#",
        f"#  semapv: https://w3id.org/semapv/vocab/",
        f"#  cdif: https://w3id.org/cdif/core#",
        f"#  cdif-leppard: https://huggingface.co/codata/cdif-leppard#",
        f"#mapping_set_id: https://w3id.org/cdif/mappings/automated-draft",
        f"#mapping_date: {today}",
        f"#license: https://creativecommons.org/licenses/by/4.0/",
        "\t".join(cols),
    ]
    for r in rows:
        tsv_lines.append("\t".join(str(r.get(c, "")).replace("\t", " ").replace("\n", " ") for c in cols))

    md_lines = [
        "\n---\n\n## SSSOM (Simple Standard for Sharing Ontological Mappings)\n",
        f"Exported **{len(rows)}** candidate mappings in [SSSOM](https://mapping-commons.github.io/sssom/) format "
        f"(all `machine_predicted` mappings default conservatively to `skos:relatedMatch`; "
        f"GNN predictions use dedicated `cdif:AIPredictionMatching`, reserving `semapv:LexicalMatching` strictly for lexical algorithms).\n",
        "- **Conservative Predicate Policy:** Raw similarity scores determine **ranking, not semantic equivalence**. Mappings may be promoted to `skos:closeMatch` or `skos:exactMatch` only after reviewing source definitions (`source_verified` / `expert_reviewed` -> `accepted`).",
        "- **Review Status Convention (Semantic Croissant Proposal):** Structured `review_status` (`machine_predicted` | `source_verified` | `expert_reviewed` | `accepted` | `rejected`) + `reviewer_id` (ORCID upon expert curation), applied to both variable descriptions and mappings.",
        "- **Confidence Calibration:** Raw `similarity_score` is preserved; `confidence` remains blank (`uncalibrated_pending_independent_expert_evaluation`) until calibrated against an independent expert-annotated benchmark.",
        "- **Evidence References:** Each mapping records `source_evidence` (source DOI/URL and variable definition) to disambiguate terms such as `GDP`, `income`, and `mortality`.\n",
    ]
    if rows:
        md_lines.append("| Subject Label | Predicate | Object Label / Target | Raw Sim | Review Status | Justification | Evidence Reference |")
        md_lines.append("|---|---|---|---:|---|---|---|")
        for r in rows[:15]:
            ev = str(r.get("source_evidence") or "").replace("|", "\\|")[:90]
            md_lines.append(
                f"| `{r['subject_label']}` | `{r['predicate_id']}` | `{r['object_label']}` | "
                f"{r['similarity_score']:.3f} | `{r['review_status']}` | `{r['mapping_justification']}` | {ev} |"
            )
    else:
        md_lines.append("*(No ontological mappings generated for this run.)*")

    return {
        "rows": rows,
        "tsv": "\n".join(tsv_lines) + "\n",
        "markdown": "\n".join(md_lines) + "\n",
    }


def predict_missing_data_with_llm(
    session: Any,
    ollama_url: str,
    model: str,
    domains: List[str],
    bridges: List[Dict[str, Any]],
    es_results: Dict[str, Any],
    question: str = "",
    region: str = "",
    start_date: str = "",
    end_date: str = "",
) -> Dict[str, Any]:
    """Ask the LLM to predict useful variables that are missing or not yet in consideration,
    given all currently selected bridging variables and all available discovered datasets."""
    if not ollama_url or not model:
        return {"items": [], "markdown": ""}

    current_vars = [b.get("variable", "") for b in (bridges or [])[:30]]
    ds_summaries: List[str] = []
    for idx_name, idx_data in (es_results.get("by_index") or {}).items():
        if idx_data.get("error"):
            continue
        for h in (idx_data.get("hits") or [])[:8]:
            v_snip = ", ".join((h.get("variables") or [])[:8])
            ds_summaries.append(f"[{idx_name}] {h.get('title', '')[:70]} (vars: {v_snip or 'none'})")

    scope_str = f"Domains: {' -> '.join(domains)}"
    if question:
        scope_str += f"\nResearch Question: {question}"
    if region:
        scope_str += f"\nRegion: {region}"
    if start_date or end_date:
        scope_str += f"\nTime Window: {start_date or '..'}–{end_date or '..'}"

    prompt = (
        f"You are a senior scientific data integration specialist.\n{scope_str}\n\n"
        f"Currently selected bridging variables ({len(current_vars)}): {', '.join(current_vars)}\n\n"
        f"Sample of available discovered datasets:\n" + "\n".join(ds_summaries[:15]) + "\n\n"
        "Identify 5 to 8 scientifically important variables that are USEFUL for testing this research question "
        "but are either missing, unverified, or not yet properly integrated.\n"
        "Return ONLY valid JSON with key \"missing_variables\" containing a list of objects, each with:\n"
        "- \"variable\": concise scientific variable name\n"
        "- \"role\": e.g. \"Confounder\", \"Exposure\", \"Mediator\", \"Outcome\", \"Outcome component\", \"Control\"\n"
        "- \"status\": one of \"Found, unverified\", \"Definition unclear\", \"Needed\"\n"
        "- \"source_and_column\": e.g. \"life-expectancy: Schooling\" if present in discovered datasets above, else \"To be identified\"\n"
        "- \"action\": concise concrete action (e.g. \"Check years and countries\", \"Verify the unit and denominator\", \"Don't adjust for it\", \"Find county or country data\")"
    )

    items: List[Dict[str, Any]] = []
    try:
        r = session.post(
            f"{ollama_url.rstrip('/')}/api/chat",
            json={
                "model": model,
                "messages": [{"role": "user", "content": prompt}],
                "stream": False,
                "format": "json",
                "options": {"temperature": 0.2},
            },
            timeout=45,
        )
        if r.ok:
            content = (r.json().get("message") or {}).get("content") or ""
            obj = json.loads(content)
            raw_list = obj.get("missing_variables") if isinstance(obj, dict) else (obj if isinstance(obj, list) else [])
            for it in (raw_list or [])[:10]:
                if not isinstance(it, dict) or not it.get("variable"):
                    continue
                items.append({
                    "variable": str(it.get("variable", "")).strip(),
                    "role": str(it.get("role", "Confounder")).strip(),
                    "status": str(it.get("status", "Needed")).strip(),
                    "source_and_column": str(it.get("source_and_column", "To be identified")).strip(),
                    "action": str(it.get("action", "")).strip(),
                    "curation_status": "machine_predicted",
                })
    except Exception:
        pass

    # Part B: Missing values audit scaffold (one row per analysis variable in bridges)
    missing_values_rows: List[Dict[str, Any]] = []
    for b in (bridges or [])[:25]:
        ds_short = (str(b.get("dataset_id") or "").rstrip("/").rsplit("/", 1)[-1] or "source file")
        missing_values_rows.append({
            "variable": str(b.get("variable") or "").strip(),
            "percent_missing": "To be computed from source file",
            "years_and_areas_covered": f"To be computed from `{ds_short}`",
            "likely_reason": "Verify in source documentation",
            "handling": "Define drop, impute, or keep rule prior to modeling",
        })

    if not items and not missing_values_rows:
        return {"items": [], "missing_values": [], "markdown": ""}

    md_lines = [
        "\n---\n\n## Missing Data\n",
        f"> *Status: `machine_predicted` (`{model}`).* Distinguishes **(A) variables you lack or still need to verify** "
        "from **(B) missing-value gaps inside the analysis variables you have**.\n",
        "### A. Missing variables\n",
        "| Variable | Role | Status | Source and column | Action |",
        "|---|---|---|---|---|",
    ]
    if items:
        for it in items:
            v = it["variable"].replace("|", "\\|")
            sc = it["source_and_column"].replace("|", "\\|")
            act = it["action"].replace("|", "\\|")
            md_lines.append(f"| `{v}` | {it['role']} | `{it['status']}` | {sc} | {act} |")
    else:
        md_lines.append("| *(none predicted)* | — | — | — | — |")

    md_lines.extend([
        "\n### B. Missing values\n",
        "| Variable | % missing | Years and areas covered | Likely reason | Handling |",
        "|---|---|---|---|---|",
    ])
    for mv in missing_values_rows:
        v = mv["variable"].replace("|", "\\|")
        md_lines.append(
            f"| `{v}` | {mv['percent_missing']} | {mv['years_and_areas_covered']} | {mv['likely_reason']} | {mv['handling']} |"
        )

    return {
        "items": items,
        "missing_values": missing_values_rows,
        "markdown": "\n".join(md_lines) + "\n",
    }


def score_es_variables_with_gnn(
    session: Any,
    es_results: Dict[str, Any],
    hf_bridges: List[Dict[str, Any]],
    H_ref_gnn: np.ndarray,
    H_ref_raw: np.ndarray,
    ref_meta: Any,
    D_vecs: np.ndarray,
    domains: List[str],
    ollama_url: str,
    min_relevance: float = 0.60,
    top_k_neighbors: int = 5,
    max_es_vars: int = 120,
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Project all extracted Elasticsearch variables (huggingface, croissant, dataverse, openml) through
    codata/cdif-leppard H_ref_gnn (k-NN graph propagation + GNN bridge scoring + schema:sameAs linking)."""
    _file_ext_re = re.compile(r"\.(pdf|xml|zip|tar|gz|jpg|jpeg|png|tif|tiff|doc|docx|xls|xlsx|txt|md|html)$", re.I)
    _year_col_re = re.compile(r"^((yr|year)[\s_-]?)?(18|19|20)\d{2}$", re.I)
    _unsuitable_ds_re = re.compile(r"\b(synthetic|toy[\s_-]?dataset|dummy|entrepreneur[\s_-]?readiness)\b", re.I)

    candidates: List[Dict[str, Any]] = []
    seen_keys = set()

    # 1. Seed from hf_bridges (Croissant API inspected variables)
    for hb in (hf_bridges or []):
        vname = str(hb.get("variable") or "").strip()
        ds_id = str(hb.get("dataset_id") or "").strip()
        if not vname or _file_ext_re.search(vname):
            continue
        key = (ds_id, _norm_label(vname))
        if key in seen_keys:
            continue
        seen_keys.add(key)
        candidates.append({
            "variable": vname,
            "dataset_id": ds_id,
            "dataset_name": str(hb.get("dataset_name") or ds_id),
            "source_index": "huggingface",
            "unit": str(hb.get("unit") or ""),
            "description": str(hb.get("description") or ""),
        })

    # 2. Gather extracted variables from ALL Elasticsearch indexes with a fair per-index quota
    # so the first index (e.g. huggingface) never starves later indexes (e.g. croissant, kaggle).
    active_indexes = [
        (idx_name, idx_data)
        for idx_name, idx_data in (es_results.get("by_index") or {}).items()
        if not idx_data.get("error") and (idx_data.get("hits") or [])
    ]
    per_idx_cap = max(40, max_es_vars // max(1, len(active_indexes)))
    for idx_name, idx_data in active_indexes:
        idx_added = 0
        for h in (idx_data.get("hits") or [])[:25]:
            ds_id = str(h.get("url") or h.get("id") or "").strip()
            ds_title = str(h.get("title") or ds_id).strip()
            ds_desc = str(h.get("description") or "")
            if _unsuitable_ds_re.search(f"{ds_title} {ds_id} {ds_desc}"):
                continue
            # Prefer relevant_variables first, then remaining variables
            v_pool = list(h.get("relevant_variables") or []) + [
                v for v in (h.get("variables") or []) if v not in (h.get("relevant_variables") or [])
            ]
            for vname in v_pool:
                vname = str(vname or "").strip()
                if not vname or len(vname) < 2 or _file_ext_re.search(vname) or _year_col_re.match(vname):
                    continue
                key = (ds_id, _norm_label(vname))
                if key in seen_keys:
                    continue
                seen_keys.add(key)
                candidates.append({
                    "variable": vname,
                    "dataset_id": ds_id,
                    "dataset_name": ds_title,
                    "source_index": idx_name,
                    "unit": "",
                    "description": "",
                })
                idx_added += 1
                if idx_added >= per_idx_cap:
                    break
            if idx_added >= per_idx_cap:
                break

    if not candidates or H_ref_gnn.size == 0 or H_ref_raw.size == 0:
        return [], []

    # Separate structural (space/time/ID) variables from scientific candidate variables
    sci_cands: List[Dict[str, Any]] = []
    es_struct: List[Dict[str, Any]] = []
    struct_by_lbl: Dict[str, Dict[str, Any]] = {}
    for c in candidates:
        n_lbl = _norm_label(c["variable"])
        if not n_lbl or len(n_lbl) <= 1:
            continue
        s_role = ""
        if not _NON_JOIN_MEASUREMENT_RE.search(n_lbl) and (_SPATIAL_RE.search(n_lbl) or _TEMPORAL_RE.search(n_lbl)):
            s_role = "spatial" if _SPATIAL_RE.search(n_lbl) else "temporal"
        if s_role:
            nl = n_lbl
            if nl not in struct_by_lbl:
                struct_by_lbl[nl] = {
                    "@id": f"#{re.sub(r'[^A-Za-z0-9_]+', '_', c['variable']).strip('_') or 'var'}",
                    "@type": ["cdi:DimensionComponent", "schema:PropertyValue"],
                    "schema:name": c["variable"],
                    "cdif:structuralRole": s_role,
                    "prov:wasDerivedFrom": [c["dataset_id"]],
                    "cdif:datasetCount": 1,
                }
            else:
                if c["dataset_id"] not in struct_by_lbl[nl]["prov:wasDerivedFrom"]:
                    struct_by_lbl[nl]["prov:wasDerivedFrom"].append(c["dataset_id"])
                    struct_by_lbl[nl]["cdif:datasetCount"] = len(struct_by_lbl[nl]["prov:wasDerivedFrom"])
        elif n_lbl not in _GENERIC_COLS and not _GENERIC_BRIDGE_RE.search(n_lbl):
            sci_cands.append(c)
    es_struct = list(struct_by_lbl.values())

    if not sci_cands:
        return [], es_struct

    # 3. Embed all scientific ES variables via Ollama
    q_texts = [f"search_document: {c['variable']} ({c['dataset_name']})" for c in sci_cands]
    Q_raw = embed_texts_local(session, q_texts, ollama_url)
    M = Q_raw.shape[0]
    N = H_ref_raw.shape[0]
    k = min(top_k_neighbors, N)

    # 4. Chunked top-k nearest neighbor lookup in codata/cdif-leppard H_ref_raw
    best_sims = np.full((M, k), -1e9, dtype=np.float32)
    best_idxs = np.zeros((M, k), dtype=np.int64)
    chunk_size = 100_000
    for start in range(0, N, chunk_size):
        end = min(start + chunk_size, N)
        sims_chunk = Q_raw @ H_ref_raw[start:end].T  # (M, chunk)
        k_c = min(k, end - start)
        part_idx = np.argpartition(-sims_chunk, k_c - 1, axis=1)[:, :k_c]
        part_sims = np.take_along_axis(sims_chunk, part_idx, axis=1)
        part_global = part_idx + start

        comb_sims = np.concatenate([best_sims, part_sims], axis=1)
        comb_idxs = np.concatenate([best_idxs, part_global], axis=1)
        top_sel = np.argpartition(-comb_sims, k - 1, axis=1)[:, :k]
        best_sims = np.take_along_axis(comb_sims, top_sel, axis=1)
        best_idxs = np.take_along_axis(comb_idxs, top_sel, axis=1)

    # Sort each row's top-k descending
    order = np.argsort(-best_sims, axis=1)
    best_sims = np.take_along_axis(best_sims, order, axis=1)
    best_idxs = np.take_along_axis(best_idxs, order, axis=1)

    # 5. k-NN GNN propagation (APPNP-style residual blend with top-k H_ref_gnn neighbors)
    H_es_gnn = np.zeros_like(Q_raw, dtype=np.float32)
    for i in range(M):
        w = np.clip(best_sims[i], 0.0, 1.0)
        w_sum = float(w.sum())
        if w_sum > 1e-6:
            neigh_gnn = (w[:, None] * H_ref_gnn[best_idxs[i]]).sum(axis=0) / w_sum
            vec = 0.5 * Q_raw[i] + 0.5 * neigh_gnn
        else:
            vec = Q_raw[i]
        norm = float(np.linalg.norm(vec))
        H_es_gnn[i] = vec / norm if norm > 1e-9 else vec

    # 6. Score GNN-propagated ES variables against domain vectors D_vecs
    dom_sims = H_es_gnn @ D_vecs.T  # (M, num_domains)
    gnn_es_bridges: List[Dict[str, Any]] = []
    for i, c in enumerate(sci_cands):
        s_row = dom_sims[i]
        max_s = float(np.max(s_row))
        if max_s < min_relevance:
            continue
        min_s = float(np.min(s_row))
        pos_s = np.clip(s_row, 1e-6, 1.0)
        gmean_s = float(np.exp(np.mean(np.log(pos_s))))
        b_score = round(0.60 * min_s + 0.40 * gmean_s, 4)

        top_raw_sim = float(best_sims[i, 0])
        top_ref_idx = int(best_idxs[i, 0])
        ref_row = ref_meta[top_ref_idx] if hasattr(ref_meta, "__getitem__") else {}
        same_as = ""
        unit = c["unit"]
        if isinstance(ref_row, dict):
            if top_raw_sim >= 0.80:
                same_as = str(ref_row.get("node_id") or ref_row.get("uri") or ref_row.get("dataset_id") or "")
            if not unit and top_raw_sim >= 0.72:
                unit = str(ref_row.get("unit") or "")

        p_idx = int(np.argmax(s_row))
        gnn_es_bridges.append({
            "rank": 0,
            "variable": c["variable"],
            "unit": unit,
            "dataset_id": c["dataset_id"],
            "dataset_name": c["dataset_name"],
            "source_index": c["source_index"],
            "description": c["description"],
            "bridge_score": b_score,
            "domain_scores": {domains[d]: round(float(s_row[d]), 4) for d in range(len(domains))},
            "primary_domain": domains[p_idx],
            "gnn_scored": True,
            "gnn_neighbor_sim": round(top_raw_sim, 3),
            "same_as": same_as,
        })

    gnn_es_bridges.sort(key=lambda x: x["bridge_score"], reverse=True)
    return gnn_es_bridges, es_struct


def filter_bridges_by_region(
    bridges: List[Dict[str, Any]],
    region: str,
) -> Tuple[List[Dict[str, Any]], int]:
    """Filter out variables/datasets that explicitly belong to a conflicting geographic region
    when --region is specified (e.g. --region 'US,United States' excludes Africa, China, Europe, etc.)."""
    if not region or not bridges:
        return bridges, 0
    conflict_re = _build_region_conflict_re(region)
    if not conflict_re:
        return bridges, 0

    kept: List[Dict[str, Any]] = []
    removed = 0
    for b in bridges:
        blob = re.sub(r"[_\-/]+", " ", f"{b.get('dataset_name', '')} {b.get('dataset_id', '')} {b.get('variable', '')} {b.get('description', '')}")
        if conflict_re.search(blob):
            removed += 1
            continue
        kept.append(b)
    for idx, b in enumerate(kept, 1):
        b["rank"] = idx
    return kept, removed


def main() -> None:
    p = argparse.ArgumentParser(
        description="Discover multi-hop bridging variables across scientific domains using GNN (codata/cdif-leppard) and synthesize hypotheses & confounders."
    )
    p.add_argument("--domains", "-d", required=True, help="Comma-separated scientific domains (e.g. 'climate, hydrology, public health')")
    p.add_argument("--region", "--spatial", dest="region", default="", help="Optional spatial/geographic filter (e.g. 'Norway' or 'Norway,Nordic')")
    p.add_argument("--dataset", default="", help="Optional dataset DOI or ID substring to lock analysis to one dataset (e.g. 'B6ULET')")
    p.add_argument("--single-dataset", action="store_true", help="Lock output to the single best-matching dataset (one unit of analysis per output)")
    p.add_argument("--min-relevance", type=float, default=0.60, help="Minimum cosine similarity to at least one target domain (default: 0.60)")
    p.add_argument("--start-date", default="", help="Optional temporal window start year/ISO date (e.g. '2018' or '2018-01-01')")
    p.add_argument("--end-date", default="", help="Optional temporal window end year/ISO date (e.g. '2026' or '2026-12-31')")
    p.add_argument("--weights-dir", default="./hf_export/cdif-gnn", help="Local HF weights directory")
    p.add_argument("--hf-repo", default="", help="Hugging Face repo ID (e.g. codata/cdif-leppard)")
    p.add_argument("--repo-type", default="model", choices=["model", "dataset"])
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"))
    p.add_argument("--model", default="gemma4:e2b", help="Ollama chat model (default: gemma4:e2b)")
    p.add_argument("--top-bridges", type=int, default=15, help="Number of bridging variables to discover (default: 15)")
    p.add_argument("--no-llm", action="store_true", help="Skip LLM hypothesis synthesis and print bridging variables only")
    p.add_argument("--triz", action="store_true", help="Extend hypothesis synthesis with TRIZ Contradiction, Separation Principles, Inventive Principles, and Ideal Final Result (IFR)")
    p.add_argument("--outcome", default="", help="Optional explicit required external outcome variable (otherwise auto-derived from uncovered domain)")
    p.add_argument("--exposures", default="", help="Optional comma-separated exposure variables to include (e.g. 'discharge, turbidity, water temperature')")
    p.add_argument("--question", default="", help="Optional explicit scientific research question (e.g. lag between melt peaks and infections)")
    p.add_argument("--no-structural", action="store_true", help="Omit cdif:structuralVariables block from CDIF/Croissant exports")
    p.add_argument("--config", default="", help="Path to config.json with Elasticsearch endpoint & indexes (default: ./config.json)")
    p.add_argument("--es-url", default="", help="Override Elasticsearch URL from config.json (e.g. http://10.147.18.186:9201)")
    p.add_argument("--no-es", action="store_true", help="Skip Elasticsearch repository dataset check")
    p.add_argument("--es-expand-k", type=int, default=5, help="Number of GNN-selected keywords per domain to expand the Elasticsearch query (default: 5; 0 to disable)")
    p.add_argument("--no-inspect-hf", action="store_true", help="Skip fetching & analyzing Croissant columns of top Elasticsearch Hugging Face datasets")
    p.add_argument("--hf-inspect-limit", type=int, default=20, help="Max top Hugging Face datasets from ES to inspect via Croissant API (default: 20)")
    p.add_argument("--github", default="", help="Optional raw GitHub base URL for research/ folder (e.g. https://raw.githubusercontent.com/CDIF4EOSC/cdif-repository-integrator/refs/heads/develop/research)")
    p.add_argument("--eval-gold", default="", help="Optional path to custom gold-standard benchmark JSON (default: auto-derived from Elasticsearch curated metadata)")
    p.add_argument("--cdif-output", default="", help="Optional CDIF 1.1 JSON-LD output path")
    p.add_argument("--croissant-output", default="", help="Optional Semantic Croissant 1.0 JSON-LD export incorporating Markdown report + CDIF output")
    p.add_argument("--output", default="", help="Optional JSON output path")
    p.add_argument("--report-output", default="", help="Optional Markdown hypothesis report path")
    args = p.parse_args()

    domains = [d.strip() for d in args.domains.split(",") if d.strip()]
    if len(domains) < 2:
        p.error("Provide at least 2 comma-separated domains (e.g. --domains 'climate, hydrology, public health')")

    # Default output bundle into ./research/<domains>/ when output paths are omitted
    safe_dir_name = re.sub(r"[/\\:*?\"<>|]+", "_", ", ".join(domains)).strip() or "study"
    default_dir = Path("research") / safe_dir_name
    if not args.report_output:
        args.report_output = str(default_dir / "README.md")
    if not args.cdif_output:
        args.cdif_output = str(default_dir / "schema.cdif.jsonld")
    if not args.croissant_output:
        args.croissant_output = str(default_dir / "dataset.croissant.jsonld")

    session = make_session()
    t0 = time.perf_counter()

    # Step 1: Load GNN weights first so H_ref_gnn can expand Elasticsearch queries AND score all variables
    d_texts = [f"search_query: {d} {args.region} scientific variables measurements observations".strip() for d in domains]
    D_vecs = embed_texts_local(session, d_texts, args.ollama_url)

    t1 = time.perf_counter()
    print(f"[1/4] Loading H_gnn & H_raw weights from {args.hf_repo or args.weights_dir}...", flush=True)
    H_ref_gnn, H_ref_raw, ref_meta, _ = load_hf_weights(
        weights_dir=None if args.hf_repo else args.weights_dir,
        hf_repo=args.hf_repo or None,
        repo_type=args.repo_type,
        need_gnn=True,
        need_raw=True,
    )
    print(f"  Loaded {len(ref_meta):,} vectors in {time.perf_counter()-t1:.2f}s", flush=True)

    # Step 2: Expand ES query via GNN, check Elasticsearch repositories, then run GNN bridging & merge
    es_results: Dict[str, Any] = {}
    hf_bridges: List[Dict[str, Any]] = []
    hf_struct: List[Dict[str, Any]] = []
    gnn_expanded_kw: Dict[str, List[str]] = {}
    llm_expanded_kw: Dict[str, List[str]] = {}
    if not args.no_es:
        cfg = load_config(args.config or None)
        es_cfg = cfg.get("elasticsearch") or {}
        es_url = args.es_url or os.environ.get("ES_URL") or es_cfg.get("url") or ""
        es_indexes = es_cfg.get("indexes") or ["dataverse", "huggingface"]
        if es_url:
            extra_kw_list: List[str] = []
            if args.es_expand_k > 0:
                t_exp = time.perf_counter()
                gnn_expanded_kw = expand_es_keywords_with_gnn(
                    H_ref_gnn, ref_meta, D_vecs, domains, top_k_per_domain=args.es_expand_k
                )
                if not args.no_llm:
                    llm_expanded_kw = expand_es_keywords_with_llm(
                        session, args.ollama_url, args.model, domains,
                        region=args.region, top_k_per_domain=args.es_expand_k,
                    )
                for src_d in (gnn_expanded_kw, llm_expanded_kw):
                    for kws in src_d.values():
                        for kw in kws:
                            if kw not in extra_kw_list:
                                extra_kw_list.append(kw)
                if extra_kw_list:
                    print(
                        f"[2/4] GNN + LLM query expansion ({time.perf_counter()-t_exp:.2f}s) selected {len(extra_kw_list)} keywords: "
                        + ", ".join(f'"{k}"' for k in extra_kw_list[:12]),
                        flush=True,
                    )
            t_es = time.perf_counter()
            print(f"  Checking Elasticsearch ({es_url}) indexes {es_indexes} for datasets...", flush=True)
            es_results = search_es_datasets(
                session, es_url, es_indexes, domains,
                region=args.region,
                exposures=args.exposures,
                outcome=args.outcome,
                extra_phrases=extra_kw_list,
                max_hits=int(es_cfg.get("max_hits_per_index", 10)),
                timeout=int(es_cfg.get("timeout", 15)),
            )
            summary_es = ", ".join(f"{k}={v.get('total', 0):,}" for k, v in (es_results.get("by_index") or {}).items())
            print(f"  Elasticsearch discovery done in {time.perf_counter()-t_es:.2f}s | hits: {summary_es}", flush=True)

            if not args.dataset and (es_results.get("by_index") or {}).get("kaggle"):
                t_kg = time.perf_counter()
                n_kg = enrich_kaggle_es_hits_via_croissant(session, es_results, max_datasets=10)
                if n_kg:
                    print(f"  Enriched {n_kg} Kaggle datasets via Croissant API in {time.perf_counter()-t_kg:.2f}s", flush=True)

            if not args.no_inspect_hf and not args.dataset:
                t_hf = time.perf_counter()
                hf_bridges, hf_struct = inspect_hf_es_hits(
                    session, es_results, D_vecs, domains, args.ollama_url,
                    min_relevance=args.min_relevance,
                    max_datasets=args.hf_inspect_limit,
                )
                if hf_bridges:
                    print(
                        f"  Inspected top-{args.hf_inspect_limit} Hugging Face datasets via Croissant API in "
                        f"{time.perf_counter()-t_hf:.2f}s -> found {len(hf_bridges)} HF variables",
                        flush=True,
                    )

    t2_g = time.perf_counter()
    scope_parts = []
    if args.region:
        scope_parts.append(f"region={args.region}")
    if args.start_date or args.end_date:
        scope_parts.append(f"time={args.start_date or '..'}/{args.end_date or '..'}")
    scope_tag = f" ({', '.join(scope_parts)})" if scope_parts else ""
    print(f"  Discovering GNN bridging variables across {' -> '.join(domains)}{scope_tag}...", flush=True)
    bridges, cov_stats = find_bridging_variables(
        H_ref_gnn, ref_meta, D_vecs, domains,
        top_bridges=args.top_bridges,
        region=args.region,
        start_date=args.start_date,
        end_date=args.end_date,
        dataset_filter=args.dataset,
        min_relevance=args.min_relevance,
        single_dataset=args.single_dataset,
    )
    # Wire ALL extracted Elasticsearch variables (huggingface, croissant, dataverse, openml)
    # through codata/cdif-leppard H_ref_gnn (k-NN propagation + GNN bridge scoring + schema:sameAs)
    if (es_results or hf_bridges) and not args.dataset:
        t_gnn_es = time.perf_counter()
        gnn_es_bridges, gnn_es_struct = score_es_variables_with_gnn(
            session, es_results, hf_bridges,
            H_ref_gnn, H_ref_raw, ref_meta,
            D_vecs, domains, args.ollama_url,
            min_relevance=args.min_relevance,
        )
        print(
            f"  GNN-scored ES variables (k-NN H_ref_gnn propagation + schema:sameAs) in "
            f"{time.perf_counter()-t_gnn_es:.2f}s -> {len(gnn_es_bridges)} bridged variables",
            flush=True,
        )
        if gnn_expanded_kw:
            kw_line = " | ".join(f"{d}: [{', '.join(kws)}]" for d, kws in gnn_expanded_kw.items())
            print(f"  GNN Keyword Expansion (ES): {kw_line}", flush=True)
        if llm_expanded_kw:
            lkw_line = " | ".join(f"{d}: [{', '.join(kws)}]" for d, kws in llm_expanded_kw.items())
            print(f"  LLM Keyword Expansion (ES): {lkw_line}", flush=True)
        existing_lbls = {_norm_label(b["variable"]) for b in bridges}
        existing_suit = {sd["dataset_id"] for sd in cov_stats.get("suitable_datasets", [])}
        for eb in gnn_es_bridges:
            if _norm_label(eb["variable"]) not in existing_lbls:
                existing_lbls.add(_norm_label(eb["variable"]))
                eb["rank"] = len(bridges) + 1
                bridges.append(eb)
            if eb["dataset_id"] not in existing_suit:
                existing_suit.add(eb["dataset_id"])
                src_tag = eb.get("source_index", "ES")
                cov_stats.setdefault("suitable_datasets", []).append({
                    "dataset_id": eb["dataset_id"],
                    "dataset_name": f"{eb['dataset_name']} ({src_tag})",
                })
        cov_stats["suitable_datasets_count"] = len(cov_stats.get("suitable_datasets", []))
        cov_stats.setdefault("structural_variables", []).extend(hf_struct)
        cov_stats.setdefault("structural_variables", []).extend(gnn_es_struct)

    if args.region and bridges:
        before_reg = len(bridges)
        bridges, reg_removed = filter_bridges_by_region(bridges, args.region)
        if reg_removed > 0:
            print(
                f"  Region filter (--region '{args.region}'): kept {len(bridges)}/{before_reg} variables "
                f"(filtered out {reg_removed} out-of-region variables/datasets)",
                flush=True,
            )

    print(
        f"  GNN + ES Coverage: {cov_stats['suitable_datasets_count']:,} / {cov_stats['total_datasets_in_scope']:,} datasets "
        f"suitable for {' -> '.join(domains)} (score >= {cov_stats['suitable_threshold']}) | "
        f"per-domain: {cov_stats['per_domain_datasets']}",
        flush=True,
    )
    print(f"  Found {len(bridges)} bridging variables in {time.perf_counter()-t2_g:.2f}s:\n", flush=True)

    for b in bridges:
        u_tag = f" [{b['unit']}]" if b.get("unit") else ""
        d_str = " | ".join(f"{k}={v:.2f}" for k, v in b["domain_scores"].items())
        print(f"  [{b['rank']:2d}] {b['variable']}{u_tag} (bridge={b['bridge_score']:.3f} | {d_str})")
        print(f"       DOI: {b['dataset_id']}")

    report_md = None
    triz_vars: List[Dict[str, Any]] = []
    required_outcome: Optional[Dict[str, Any]] = None
    if not args.no_llm and bridges:
        t_v = time.perf_counter()
        print(f"\n[3/4] Enriching & relevance-filtering {len(bridges)} bridging variables via {args.model}...", flush=True)
        enrich_bridges_with_llm(session, args.ollama_url, args.model, domains, bridges)
        before_n = len(bridges)
        bridges = [b for b in bridges if b.get("is_relevant", True)]
        print(f"  Kept {len(bridges)}/{before_n} on-topic variables in {time.perf_counter()-t_v:.2f}s", flush=True)

        # Keep true GNN network suitable_datasets_count intact; track selected-variable datasets separately
        cov_stats["gnn_network_suitable_count"] = cov_stats.get("suitable_datasets_count", 0)
        ontopic_ds = {b["dataset_id"] for b in bridges}
        if ontopic_ds:
            cov_stats["selected_datasets"] = [
                sd for sd in cov_stats.get("suitable_datasets", []) if sd["dataset_id"] in ontopic_ds
            ]
            cov_stats["selected_datasets_count"] = len(cov_stats["selected_datasets"])
            filtered_struct = []
            for sv in cov_stats.get("structural_variables", []):
                kept_src = [u for u in (sv.get("prov:wasDerivedFrom") or []) if u in ontopic_ds]
                if kept_src:
                    sv = dict(sv)
                    sv["prov:wasDerivedFrom"] = kept_src
                    sv["cdif:datasetCount"] = len(kept_src)
                    filtered_struct.append(sv)
            cov_stats["structural_variables"] = filtered_struct

        # Flag any requested domain with 0 strong on-topic variables (honest coverage gap)
        missing_domains = [
            d for d in domains
            if not any(b.get("domain_scores", {}).get(d, 0.0) >= 0.60 for b in bridges)
        ]
        cov_stats["uncovered_domains"] = missing_domains
        if missing_domains:
            print(f"  [COVERAGE_GAP] No strong on-topic variables found for domain(s): {', '.join(missing_domains)}", flush=True)

        # Only declare a required external outcome if the outcome domain is uncovered (avoid contradicting linked outcome vars)
        outcome_domain = domains[-1]
        outcome_covered = any(b.get("primary_domain") == outcome_domain for b in bridges)
        if (args.outcome and not outcome_covered) or missing_domains:
            required_outcome = propose_required_outcome(
                session, args.ollama_url, args.model, domains, missing_domains,
                region=args.region, explicit_outcome=args.outcome,
            )
            if required_outcome:
                print(
                    f"  [REQUIRED_OUTCOME] {required_outcome['name']} [{required_outcome['unit'] or 'n/a'}] "
                    f"(domain: {required_outcome['target_domain']})",
                    flush=True,
                )

        if args.triz:
            t_tz = time.perf_counter()
            print(f"[3b/4] TRIZ Invent -> GNN Verify loop ({args.model} + {args.hf_repo or args.weights_dir})...", flush=True)
            triz_vars = propose_triz_variables(session, args.ollama_url, args.model, domains, bridges)
            triz_vars = verify_triz_variables_in_gnn(session, H_ref_raw, ref_meta, triz_vars, args.ollama_url)
            print(f"  Proposed & GNN-verified {len(triz_vars)} TRIZ variables in {time.perf_counter()-t_tz:.2f}s:", flush=True)
            for tv in triz_vars:
                top_m = tv["gnn_matches"][0] if tv.get("gnn_matches") else None
                m_str = f" -> {top_m['name']} ({top_m['score']:.3f}, {top_m['source']})" if top_m else ""
                print(f"    [{tv['gnn_status']:9s}] {tv['name']} ({tv.get('triz_principle', '')}){m_str}")

        t2 = time.perf_counter()
        print(f"[4/4] Synthesizing cross-domain hypotheses{' + TRIZ analysis' if args.triz else ''} via {args.model}...", flush=True)
        report_md = synthesize_hypotheses(session, args.ollama_url, args.model, domains, bridges, use_triz=args.triz)
        print(f"\n{report_md}\n\n(Synthesized in {time.perf_counter()-t2:.2f}s)")
        if args.report_output:
            chain = " -> ".join(domains)
            per_dom_md = "\n".join(f"  - **{d}**: {cnt:,} datasets" for d, cnt in cov_stats["per_domain_datasets"].items())
            suit_list_md = ""
            sel_list = cov_stats.get("selected_datasets") or cov_stats.get("suitable_datasets") or []
            if sel_list:
                items_md = "\n".join(
                    f"  - [{d['dataset_name']}]({d['dataset_id']})"
                    for d in sel_list[:50]
                )
                suit_list_md = f"\n- **Datasets contributing selected top-{len(bridges)} bridging variables ({len(sel_list)}):**\n{items_md}\n"
            triz_verify_md = ""
            if triz_vars:
                t_lines = ["\n---\n\n## TRIZ Invent -> GNN Real-Data Verification\n"]
                for tv in triz_vars:
                    t_lines.append(
                        f"### `{tv['name']}` — **{tv['gnn_status']}** (best GNN sim={tv['best_gnn_score']:.3f})\n"
                        f"- **TRIZ Principle:** {tv.get('triz_principle', '')}\n"
                        f"- **Contradiction Resolved:** {tv.get('contradiction', '')}\n"
                        f"- **Definition:** {tv.get('description', '')} (`{tv.get('unit') or 'dimensionless'}`)\n"
                    )
                    if tv.get("gnn_matches"):
                        t_lines.append("- **Closest Real Variables in `codata/cdif-leppard`:**")
                        for m in tv["gnn_matches"]:
                            t_lines.append(f"  - `{m['name']}` (sim={m['score']:.3f}) — [{m['dataset_name'] or m['source']}]({m['source']})")
                    t_lines.append("")
                triz_verify_md = "\n".join(t_lines) + "\n"
            dom_prose = ", ".join(domains[:-1]) + f" and {domains[-1]}" if len(domains) > 1 else domains[0]
            reg_prose = f" in **{args.region}**" if args.region else ""
            time_prose = f" ({args.start_date or '..'}–{args.end_date or '..'})" if (args.start_date or args.end_date) else ""
            gap_warn_md = ""
            if cov_stats.get("uncovered_domains"):
                gap_warn_md = (
                    f"> **Coverage Gap Warning:** No strong on-topic variables were found in `{args.hf_repo or args.weights_dir}` "
                    f"for domain(s): **{', '.join(cov_stats['uncovered_domains'])}** within this region/time window. "
                    f"The causal chain cannot be tested across those domains without additional datasets.\n\n"
                )
            obj_text = (
                args.question.strip()
                if args.question.strip()
                else f"Checking for potential relationships, correlations, and mediating pathways between **{dom_prose}**{reg_prose}{time_prose} by discovering shared scientific variables and reusable datasets in `{args.hf_repo or args.weights_dir}` that bridge all target domains."
            )
            es_top_summary = ""
            if es_results and es_results.get("by_index"):
                _idx_labels = {
                    "dataverse": "Datasets checked in Dataverse network",
                    "huggingface": "Datasets from Hugging Face",
                    "croissant": "Datasets from Semantic Croissant index",
                    "openml": "Datasets from OpenML",
                    "kaggle": "Datasets from Kaggle",
                }
                sum_lines = []
                for idx_k, idx_v in es_results["by_index"].items():
                    if idx_v.get("error"):
                        continue
                    lbl = _idx_labels.get(idx_k, f"Datasets from `{idx_k}` index")
                    sum_lines.append(f"- **{lbl}:** {idx_v.get('total', 0):,}")
                if sum_lines:
                    es_top_summary = "\n".join(sum_lines) + "\n"
            run_params = [f'--domains "{args.domains}"']
            if args.region:
                run_params.append(f'--region "{args.region}"')
            if args.start_date:
                run_params.append(f'--start-date {args.start_date}')
            if args.end_date:
                run_params.append(f'--end-date {args.end_date}')
            if args.exposures:
                run_params.append(f'--exposures "{args.exposures}"')
            if args.outcome:
                run_params.append(f'--outcome "{args.outcome}"')
            if args.question:
                run_params.append(f'--question "{args.question}"')
            run_params.append(f'--min-relevance {args.min_relevance}')
            run_params.append(f'--top-bridges {args.top_bridges}')
            run_cmd_md = "python3 cli/cdif-bridge.py \\\n  " + " \\\n  ".join(run_params)

            pkg_header = (
                f"# CDIF Bridges Research Package: {chain}\n\n"
                f"This folder is a self-contained, machine-actionable **CDIF Bridges** research package generated by "
                f"[`cdif-repository-integrator`](https://github.com/CDIF4EOSC/cdif-repository-integrator) using "
                f"`{args.hf_repo or args.weights_dir}` (GNN) and `{args.model}` (LLM).\n\n"
                f"### Run Parameters\n\n"
                f"```bash\n{run_cmd_md}\n```\n\n"
                f"### Package Artifacts\n\n"
                f"| Artifact | Format | Description |\n"
                f"|---|---|---|\n"
                f"| [`schema.cdif.jsonld`](schema.cdif.jsonld) | CDIF 1.1 JSON-LD | Harmonized variable schema with structured `cdif:aiPrediction`, `cdif:canonicalConcept`, join-compatibility gates, geographic validation, and missing-data predictions. |\n"
                f"| [`dataset.croissant.jsonld`](dataset.croissant.jsonld) | Semantic Croissant 1.0+ JSON-LD | ML/data-loader package with `RecordSet`s, `Field`s, source distributions, `cdif:curationStatusVocabulary`, and SHA-256 checksums. |\n"
                f"| [`mappings.sssom.tsv`](mappings.sssom.tsv) | SSSOM TSV | Ontological mappings using `cdif:AIPredictionMatching`, conservative `skos:relatedMatch` predicates, structured `review_status`, and shared `cdif:concept/<slug>` URIs. |\n"
                f"| [`README.md`](README.md) | Markdown | This human-readable synthesis report, hypotheses, validation metrics, and integration assessment. |\n\n"
                f"---\n\n"
            )
            cov_header = (
                pkg_header +
                f"## What This Analysis Checks\n\n"
                f"> **Research Objective:** {obj_text}\n\n"
                f"{_LIMITATIONS_DISCLAIMER_MD.strip()}\n\n"
                f"{gap_warn_md}"
                f"- **Target Domains:** `{chain}`\n"
                f"- **Spatial Filter (`--region`):** `{args.region or 'Global (all regions)'}` (matched against dataset title & variable metadata)\n"
                f"- **Temporal Window (`--start-date` / `--end-date`):** `{args.start_date or '..'} / {args.end_date or '..'}` (matched against `valid_at` / dataset year)\n"
                f"- **GNN Scoring:** 2-layer APPNP `H_gnn` embeddings from `{args.hf_repo or args.weights_dir}` — ranks `InstanceVariable`s that simultaneously sit close to **all** target domains (`0.60 * min_k(s_k) + 0.40 * geom_mean(s_k)`, suitability threshold `>= {cov_stats['suitable_threshold']}`)\n"
                f"- **Noise Filtering:** Excludes generic coordinate, timestamp, ID, and administrative columns (`Latitude`, `Longitude`, `Date`, `ID`, `Country`, etc.)\n"
                f"- **LLM Enrichment (`{args.model}`):** Generates clean scientific variable names, 1-sentence descriptions, QUDT units, testable hypotheses, and confounder analysis\n\n"
                f"## GNN Network Dataset Availability (`{args.hf_repo or args.weights_dir}`)\n\n"
                f"{es_top_summary}"
                f"- **Total datasets in scope:** {cov_stats['total_datasets_in_scope']:,} ({cov_stats['total_variables_in_scope']:,} variables)\n"
                f"- **Suitable cross-domain datasets** (bridge score >= {cov_stats['suitable_threshold']}): **{cov_stats['suitable_datasets_count']:,}**\n"
                f"- **Per-domain dataset coverage:**\n{per_dom_md}{suit_list_md}\n---\n\n"
            )
            join_lines = ["\n---\n\n## Join Keys & Cross-File Linkage Status (Space & Time)\n"]
            ontopic_ds_list = sorted({b["dataset_id"] for b in bridges})
            struct_list = cov_stats.get("structural_variables") or []
            min_ds = 2 if len(ontopic_ds_list) >= 2 else 1
            sp_exact = [sv for sv in struct_list if sv.get("cdif:structuralRole") == "spatial" and int(sv.get("cdif:datasetCount", 0)) >= min_ds]
            tm_exact = [sv for sv in struct_list if sv.get("cdif:structuralRole") == "temporal" and int(sv.get("cdif:datasetCount", 0)) >= min_ds]
            if len(ontopic_ds_list) <= 1:
                join_lines.append("- **Unit of Analysis:** Single dataset — no cross-file join required.")
            else:
                join_lines.append(f"- **Source Datasets Referenced ({len(ontopic_ds_list)}):** " + ", ".join(f"`{d.rsplit('/', 1)[-1]}`" for d in ontopic_ds_list))
            join_lines.append(
                "- **Exact Shared Spatial Join Keys:** " + (
                    ", ".join(f"`{sv['schema:name']}` (in {sv['cdif:datasetCount']} dataset(s))" for sv in sp_exact[:10])
                    if sp_exact else "**None detected**"
                )
            )
            join_lines.append(
                "- **Exact Shared Temporal Join Keys:** " + (
                    ", ".join(f"`{sv['schema:name']}` (in {sv['cdif:datasetCount']} dataset(s))" for sv in tm_exact[:10])
                    if tm_exact else "**None detected** — verify that observation years/survey waves align before joining."
                )
            )
            # Check semantic/cross-name join key possibilities across datasets (e.g. GEOID <-> Census tract ID, Year <-> survey_year)
            if len(ontopic_ds_list) >= 2 and struct_list:
                # Per-dataset inventory of all spatial & temporal keys
                by_ds_keys: Dict[str, List[str]] = {d: [] for d in ontopic_ds_list}
                for sv in struct_list:
                    for u in (sv.get("prov:wasDerivedFrom") or []):
                        if u in by_ds_keys:
                            by_ds_keys[u].append(f"`{sv['schema:name']}` ({sv['cdif:structuralRole']})")
                join_lines.append("- **Per-Dataset Available Space/Time Keys (all join possibilities):**")
                for d in ontopic_ds_list:
                    k_list = ", ".join(by_ds_keys[d][:10]) if by_ds_keys[d] else "*(none detected)*"
                    join_lines.append(f"  - `{d.rsplit('/', 1)[-1]}`: {k_list}")

                # Semantic cross-name join pairs via H_raw embedding similarity >= 0.78
                if len(struct_list) >= 2:
                    sk_texts = [f"search_query: {sv['schema:name']} ({sv['cdif:structuralRole']} join key)" for sv in struct_list]
                    sk_vecs = embed_texts_local(session, sk_texts, args.ollama_url)
                    sk_sims = sk_vecs @ sk_vecs.T
                    sem_pairs = []
                    for i in range(len(struct_list)):
                        for j in range(i + 1, len(struct_list)):
                            if struct_list[i]["cdif:structuralRole"] != struct_list[j]["cdif:structuralRole"]:
                                continue
                            ds_i = set(struct_list[i].get("prov:wasDerivedFrom") or [])
                            ds_j = set(struct_list[j].get("prov:wasDerivedFrom") or [])
                            if ds_i == ds_j:
                                continue
                            sc = float(sk_sims[i, j])
                            if sc >= 0.78:
                                sem_pairs.append((sc, struct_list[i]["schema:name"], struct_list[j]["schema:name"], struct_list[i]["cdif:structuralRole"]))
                    sem_pairs.sort(reverse=True)
                    if sem_pairs:
                        p_str = "; ".join(f"`{a}` ↔ `{b}` ({role}, sim={sc:.2f})" for sc, a, b, role in sem_pairs[:8])
                        join_lines.append(f"- **Semantic / Cross-Name Join Key Candidates (GNN):** {p_str}")
            else:
                sem_pairs = []
            join_key_taxonomy = build_join_key_taxonomy(struct_list)
            taxonomy_section_md = join_key_taxonomy["markdown"]
            join_compat = evaluate_join_compatibility(
                bridges=bridges,
                struct_list=struct_list,
                sem_pairs=sem_pairs,
                start_date=args.start_date,
                end_date=args.end_date,
            )
            join_compat_md = join_compat["markdown"]
            sssom_data = build_sssom_mappings(
                bridges=bridges,
                sem_pairs=sem_pairs,
                model_id=args.hf_repo or args.weights_dir or "codata/cdif-leppard",
            )
            sssom_section_md = sssom_data["markdown"]
            missing_data_pred = (
                predict_missing_data_with_llm(
                    session, args.ollama_url, args.model, domains, bridges, es_results,
                    question=args.question, region=args.region,
                    start_date=args.start_date, end_date=args.end_date,
                )
                if not args.no_llm else {"items": [], "markdown": ""}
            )
            missing_data_md = missing_data_pred["markdown"]
            eval_metrics = evaluate_gnn_predictions(bridges, domains, es_results=es_results, gold_path=args.eval_gold)
            eval_section_md = eval_metrics["markdown"] if eval_metrics else ""
            if eval_metrics:
                print(
                    f"  Gold-Standard Validation ({eval_metrics['benchmark_id']}): "
                    f"P@10={eval_metrics['precision_at_10']:.3f}, R@10={eval_metrics['recall_at_10']:.3f}, "
                    f"NDCG@10={eval_metrics['ndcg_at_10']:.3f}, MRR={eval_metrics['mrr']:.3f}, MAP={eval_metrics['map']:.3f}",
                    flush=True,
                )
            geo_validation = validate_geographic_harmonization(
                struct_list=struct_list,
                sem_pairs=sem_pairs,
                start_date=args.start_date,
                end_date=args.end_date,
            )
            harmonization_section_md = geo_validation["markdown"]
            join_lines.append(
                "\n**To Do — Must Be Established Before Joining:**\n"
                "- Whether geographic/census tract identifiers refer to the same boundaries and vintage.\n"
                "- Whether the observations refer to comparable years.\n"
                "- Whether the variables have compatible definitions.\n"
                "- Whether the two records contain independent information or are derived from the same underlying source.\n"
                "- *Note:* The fact that two datasets share a field name does not automatically make that field a valid join key."
            )
            join_section_md = "\n".join(join_lines) + "\n"

            es_section_md = ""
            if es_results and es_results.get("by_index"):
                es_lines = ["\n---\n\n## References — External Repository Discovery (CODATA Knowledge Base)\n"]
                if gnn_expanded_kw:
                    kw_summary = "; ".join(
                        f"**{d}**: " + ", ".join(f"`{k}`" for k in kws)
                        for d, kws in gnn_expanded_kw.items()
                    )
                    es_lines.append(f"- **GNN-Expanded Query Keywords (`codata/cdif-leppard` `H_gnn`):** {kw_summary}")
                if llm_expanded_kw:
                    lkw_summary = "; ".join(
                        f"**{d}**: " + ", ".join(f"`{k}`" for k in kws)
                        for d, kws in llm_expanded_kw.items()
                    )
                    es_lines.append(f"- **LLM-Expanded Query Keywords (`{args.model}`):** {lkw_summary}\n")
                for idx_name, idx_data in es_results["by_index"].items():
                    if idx_data.get("error"):
                        es_lines.append(f"- **`{idx_name}`**: *(unavailable: {idx_data['error']})*")
                        continue
                    hits = idx_data.get("hits") or []
                    es_lines.append(
                        f"\n### `{idx_name}` — **{idx_data.get('total', 0):,}** matching datasets (showing top {len(hits)})\n"
                    )
                    if hits:
                        es_lines.append("| Dataset | Score | Description | Relevant Variables / Fields |")
                        es_lines.append("|---|---:|---|---|")
                        for h in hits:
                            t_clean = str(h.get("title") or h.get("id") or "").replace("|", "\\|")
                            u = str(h.get("url") or "")
                            link = f"[{t_clean}]({u})" if u.startswith(("http://", "https://")) else f"`{t_clean}`"
                            d_clean = str(h.get("description") or "—").replace("|", "\\|")
                            rel_v = h.get("relevant_variables") or []
                            all_v = h.get("variables") or []
                            if rel_v:
                                shown = [f"**`{v}`**" for v in rel_v[:6]]
                                extras = [f"`{v}`" for v in all_v if v not in rel_v][:3]
                                v_str = ", ".join(shown + extras)
                            elif all_v:
                                v_str = ", ".join(f"`{v}`" for v in all_v[:6])
                            else:
                                v_str = "*(no variables indexed in ES metadata)*"
                            v_str = v_str.replace("|", "\\|")
                            es_lines.append(f"| {link} | {h.get('score', 0)} | {d_clean} | {v_str} |")
                es_section_md = "\n".join(es_lines) + "\n"

            r_path = Path(args.report_output)
            r_path.parent.mkdir(parents=True, exist_ok=True)
            r_path.write_text(
                cov_header + report_md + triz_verify_md + missing_data_md + eval_section_md + join_section_md + join_compat_md + taxonomy_section_md + harmonization_section_md + sssom_section_md + "\n\n" + _VARIABLE_INTEGRATION_GUIDE_MD.strip() + "\n" + es_section_md,
                encoding="utf-8",
            )
            sssom_path = r_path.parent / "mappings.sssom.tsv"
            sssom_path.write_text(sssom_data["tsv"], encoding="utf-8")
            print(f"Saved Markdown report to {r_path}")
            print(f"Saved SSSOM mappings ({len(sssom_data['rows'])} rows) to {sssom_path}")

    if args.cdif_output or args.croissant_output:
        chain = " -> ".join(domains)
        design_vars = []
        eval_ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        model_id = args.hf_repo or args.weights_dir or "codata/cdif-leppard"
        for b in bridges:
            base_desc = b.get("description") or (
                f"Variable '{b['variable']}' from dataset '{b['dataset_name']}'." if b.get("dataset_name") else f"Variable '{b['variable']}'."
            )
            p_dom = b.get("primary_domain") or domains[0]
            role_lbl = "Outcome" if p_dom == domains[-1] else "Predictor"
            ds_short = (b["dataset_id"].rstrip("/").rsplit("/", 1)[-1] or "dataset")
            v_dtype = b.get("data_type") or "xsd:double"
            v_unit = str(b.get("unit") or "").strip()
            v_low = b["variable"].lower()
            if "percentile" in v_low:
                v_unit = "percentile"
            elif v_dtype == "xsd:string":
                v_unit = ""
            design_vars.append({
                "group": f"{role_lbl} ({p_dom}) — {ds_short}",
                "original_field": b["variable"],
                "canonical_variable": b.get("canonical_variable") or b["variable"],
                "definition": base_desc,
                "unit": v_unit,
                "data_type": v_dtype,
                "source_dataset": b["dataset_id"],
                "transformation": "None",
                "gnn_prediction": {
                    "cdif:bridgeScore": round(float(b["bridge_score"]), 4),
                    "cdif:domainScores": {k: round(float(v), 4) for k, v in (b.get("domain_scores") or {}).items()},
                    "cdif:modelIdentifier": model_id,
                    "cdif:modelVersion": "appnp-2layer-768d-v1",
                    "cdif:evaluationTimestamp": eval_ts,
                    "cdif:scoreCalibrationStatus": "uncalibrated_cosine_similarity_not_a_probability",
                },
            })
        # Include detected exact shared join key(s) (e.g., Census tract 2010 ID) explicitly in schema:variableMeasured
        _jk_survey_re = re.compile(r"(\?|does the|at least|number of|expected|loss rate|percent)", re.I)
        for sv in (locals().get("sp_exact") or [])[:5]:
            jk_name = str(sv.get("schema:name") or "").strip()
            jk_srcs = sv.get("prov:wasDerivedFrom") or []
            if jk_name and jk_srcs and not _jk_survey_re.search(jk_name):
                design_vars.append({
                    "group": "Join Key (Identifier)",
                    "original_field": jk_name,
                    "canonical_variable": jk_name,
                    "definition": f"[JOIN KEY] Shared geographic/entity identifier linking {sv.get('cdif:datasetCount', len(jk_srcs))} dataset(s).",
                    "unit": "",
                    "data_type": "xsd:string",
                    "source_dataset": jk_srcs[0],
                    "transformation": "None",
                    "is_join_key": True,
                })
        for tv in triz_vars:
            # Proposed TRIZ variables are conceptual/unmeasured: do NOT set source_dataset
            # (so prov:wasDerivedFrom is not falsely emitted as an existing dataset column).
            # Only attach schema:sameAs when H_raw similarity >= 0.80 (true equivalence).
            design_vars.append({
                "group": f"TRIZ {tv['gnn_status']} ({tv.get('triz_principle', 'TRIZ')})",
                "original_field": tv["name"],
                "canonical_variable": tv["name"],
                "definition": f"[PROPOSED / UNMEASURED] {tv.get('description', '')} (TRIZ: {tv.get('triz_principle', '')}; best H_raw sim={tv['best_gnn_score']:.3f})",
                "unit": tv.get("unit") or "",
                "data_type": tv.get("data_type") or "xsd:double",
                "source_dataset": "",
                "transformation": tv.get("triz_principle") or "TRIZ",
                "qdrant_matches": tv.get("gnn_matches") or [],
                "is_proposed": True,
            })

        if args.exposures:
            bridge_text_pool = [
                _norm_label(f"{b.get('variable', '')} {b.get('canonical_variable', '')} {b.get('description', '')}")
                for b in bridges
            ]
            for exp_name in [x.strip() for x in args.exposures.split(",") if x.strip()]:
                exp_tokens = [t for t in _norm_label(exp_name).split() if len(t) >= 3 and t not in {"per", "capita", "the", "and"}]
                # Skip emitting an unlinked ConceptualVariable if a real column in bridges already covers this exposure
                if exp_tokens and any(
                    all(t in bt for t in exp_tokens[:2]) or (exp_tokens[0] in {"gdp", "schooling", "education", "expenditure"} and exp_tokens[0] in bt)
                    for bt in bridge_text_pool
                ):
                    continue
                design_vars.append({
                    "group": "Exposure Variable",
                    "original_field": exp_name,
                    "canonical_variable": exp_name,
                    "definition": f"[STUDY EXPOSURE] User-specified exposure/predictor variable '{exp_name}' for {chain}.",
                    "unit": "",
                    "data_type": "xsd:double",
                    "source_dataset": "",
                    "transformation": "External / harmonized exposure variable",
                    "variable_status": "required_exposure",
                })

        if required_outcome:
            design_vars.append({
                "group": f"Required External Outcome ({required_outcome['target_domain']})",
                "original_field": required_outcome["name"],
                "canonical_variable": required_outcome["name"],
                "definition": f"[REQUIRED EXTERNAL OUTCOME — not found in index] {required_outcome['description']}",
                "unit": required_outcome.get("unit") or "",
                "data_type": required_outcome.get("data_type") or "xsd:double",
                "source_dataset": "",
                "transformation": "External registry / surveillance data required",
                "variable_status": "required_external_outcome",
            })

        payload_for_export = {
            "query": f"Cross-Domain Bridges: {chain}",
            "study_design_variables": design_vars,
            "study_design_markdown": report_md,
        }

        if args.cdif_output:
            cdif_doc = build_cdif_jsonld(payload_for_export)
            # Define column & transformation in @context so standard JSON-LD processors preserve them
            ctx = cdif_doc.setdefault("@context", {})
            if isinstance(ctx, dict):
                ctx.setdefault("column", "cdif:sourceColumn")
                ctx.setdefault("transformation", "cdif:transformation")
            cdif_doc["schema:name"] = f"Automated Candidate Variable Discovery (Unreviewed Draft): {chain}"
            cdif_doc["schema:creativeWorkStatus"] = "Draft"
            cdif_doc["cdif:curationStatus"] = "automated_draft_unreviewed"
            cdif_doc["cdif:manualReviewRequired"] = True
            cdif_doc["cdif:reviewStatus"] = "pending_human_review"
            _absurd_time_units = {"second", "seconds", "minute", "minutes", "hour", "hours", "day", "days", "s", "min", "h", "d"}
            for v_obj, dv in zip(cdif_doc.get("schema:variableMeasured", []), design_vars):
                canon_name = dv.get("canonical_variable") or dv.get("original_field") or ""
                if canon_name:
                    v_obj["cdif:canonicalConcept"] = _canonical_concept_uri(canon_name)
                v_obj["cdif:descriptionStatus"] = "machine_predicted"
                v_obj["cdif:mappingStatus"] = "machine_predicted"
                if dv.get("gnn_prediction"):
                    v_obj["cdif:aiPrediction"] = dv["gnn_prediction"]
                if dv.get("is_join_key"):
                    v_obj["@type"] = ["cdi:IdentifierComponent", "cdi:InstanceVariable", "schema:PropertyValue"]
                    v_obj["cdif:variableRole"] = "join_key"
                elif dv.get("is_proposed") or dv.get("variable_status"):
                    v_obj["@type"] = ["cdi:ConceptualVariable", "schema:PropertyValue"]
                    v_obj["cdif:variableStatus"] = dv.get("variable_status") or "proposed_unmeasured"
                # Remove absurd Pint time conversions (seconds/minutes/hours/days) from year-based variables
                u_txt = str(v_obj.get("schema:unitText") or "").lower()
                if u_txt in {"year", "years", "yr", "yrs"} and isinstance(v_obj.get("schema:additionalProperty"), list):
                    v_obj["schema:additionalProperty"] = [
                        ap for ap in v_obj["schema:additionalProperty"]
                        if str(ap.get("schema:name") or "").lower() not in _absurd_time_units
                        and str(ap.get("schema:unitText") or "").lower() not in _absurd_time_units
                    ]
                    if not v_obj["schema:additionalProperty"]:
                        v_obj.pop("schema:additionalProperty", None)
                if u_txt == "percentile" and str(v_obj.get("schema:unitCode") or "") == "unit:PERCENT":
                    v_obj.pop("schema:unitCode", None)
            # Keep ONLY distributions actually referenced by schema:variableMeasured (no 200 cluttered ES files)
            used_ds_ids = {dv["source_dataset"] for dv in design_vars if dv.get("source_dataset")}
            cdif_doc["schema:distribution"] = [
                d for d in cdif_doc.get("schema:distribution", [])
                if d.get("@id") in used_ds_ids or d.get("schema:contentUrl") in used_ds_ids
            ]
            existing_dist_ids = {d.get("@id") for d in cdif_doc.get("schema:distribution", [])}
            suit_map = {sd["dataset_id"]: sd["dataset_name"] for sd in cov_stats.get("suitable_datasets", [])}
            for u in sorted(used_ds_ids):
                if u not in existing_dist_ids:
                    existing_dist_ids.add(u)
                    cdif_doc["schema:distribution"].append({
                        "@type": "schema:DataDownload",
                        "@id": u,
                        "schema:name": suit_map.get(u, u),
                        "schema:contentUrl": u,
                    })
            if args.region:
                cdif_doc["schema:spatialCoverage"] = {"@type": "schema:Place", "schema:name": args.region}
            if args.start_date or args.end_date:
                cdif_doc["cdif:queryTemporalFilter"] = f"{args.start_date or '..'}/{args.end_date or '..'}"
            if not args.no_structural and cov_stats.get("structural_variables"):
                cdif_doc["cdif:structuralVariables"] = cov_stats["structural_variables"]
            if "eval_metrics" in locals() and eval_metrics:
                cdif_doc["cdif:aiValidationMetrics"] = {
                    k: v for k, v in eval_metrics.items() if k != "markdown"
                }
            if "join_compat" in locals() and join_compat:
                cdif_doc["cdif:joinCompatibilityChecks"] = {
                    k: v for k, v in join_compat.items() if k != "markdown"
                }
            if "join_key_taxonomy" in locals() and join_key_taxonomy:
                cdif_doc["cdif:joinKeyTaxonomy"] = join_key_taxonomy["categories"]
            if gnn_expanded_kw or llm_expanded_kw:
                cdif_doc["cdif:aiExpandedQueryKeywords"] = {
                    **({"gnn": gnn_expanded_kw} if gnn_expanded_kw else {}),
                    **({"llm": llm_expanded_kw} if llm_expanded_kw else {}),
                }
            if "missing_data_pred" in locals() and missing_data_pred.get("items"):
                cdif_doc["cdif:missingDataPredictions"] = missing_data_pred["items"]
            if "sssom_data" in locals() and sssom_data:
                cdif_doc["cdif:sssomMappings"] = sssom_data["rows"]
            if "geo_validation" in locals() and geo_validation:
                cdif_doc["cdif:harmonizationValidation"] = {
                    k: v for k, v in geo_validation.items() if k != "markdown"
                }
            c_path = Path(args.cdif_output)
            c_path.parent.mkdir(parents=True, exist_ok=True)
            c_path.write_text(json.dumps(cdif_doc, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Saved CDIF 1.1 JSON-LD ({len(design_vars)} variables) to {c_path}")

        if args.croissant_output:
            cr_path = Path(args.croissant_output)
            cr_doc = build_croissant_jsonld(payload_for_export)
            cr_doc["name"] = f"Automated Candidate Variable Discovery (Unreviewed Draft): {chain}"
            cr_doc["creativeWorkStatus"] = "Draft"
            cr_doc["cdif:curationStatus"] = "machine_predicted"
            cr_doc["cdif:curationStatusVocabulary"] = {
                "machine_predicted": "Suggested by GNN or LLM",
                "source_verified": "Confirmed against the original dataset documentation",
                "expert_reviewed": "Reviewed by a domain expert",
                "accepted": "Approved for use in the curated mapping",
                "rejected": "Found to be incorrect",
            }
            cr_doc["cdif:manualReviewRequired"] = True
            cr_doc["cdif:reviewStatus"] = "pending_human_review"
            cr_doc.setdefault("license", "https://creativecommons.org/licenses/by/4.0/")
            cr_doc.setdefault("url", "https://github.com/CDIF4EOSC/cdif-repository-integrator")
            cr_doc.setdefault("creator", {
                "@type": "Organization",
                "name": "CDIF4EOSC / CODATA",
                "url": "https://github.com/CDIF4EOSC/cdif-repository-integrator",
            })
            dist = cr_doc.setdefault("distribution", [])
            gh_base = args.github.rstrip("/") if args.github else ""
            folder_enc = quote(cr_path.parent.name, safe="")
            if args.report_output:
                rp = Path(args.report_output)
                if gh_base:
                    rel_rp = f"{gh_base}/{folder_enc}/{quote(rp.name, safe='')}"
                else:
                    rel_rp = rp.name if rp.parent.resolve() == cr_path.parent.resolve() else str(rp)
                rp_sha = hashlib.sha256(rp.read_bytes()).hexdigest() if rp.exists() else ""
                dist.append({
                    "@type": "cr:FileObject",
                    "@id": "triz-hypotheses-report-md",
                    "name": rp.name,
                    "description": f"TRIZ & GNN Cross-Domain Hypothesis Report ({chain})",
                    "contentUrl": rel_rp,
                    "encodingFormat": "text/markdown",
                    **({"sha256": rp_sha} if rp_sha else {}),
                })
            if args.cdif_output:
                cp = Path(args.cdif_output)
                if gh_base:
                    rel_cp = f"{gh_base}/{folder_enc}/{quote(cp.name, safe='')}"
                else:
                    rel_cp = cp.name if cp.parent.resolve() == cr_path.parent.resolve() else str(cp)
                cp_sha = hashlib.sha256(cp.read_bytes()).hexdigest() if cp.exists() else ""
                dist.append({
                    "@type": "cr:FileObject",
                    "@id": "cdif-bridge-schema-jsonld",
                    "name": cp.name,
                    "description": f"CDIF 1.1 JSON-LD Variable Schema ({len(design_vars)} variables)",
                    "contentUrl": rel_cp,
                    "encodingFormat": "application/ld+json",
                    "conformsTo": "https://w3id.org/cdif/core/1.1",
                    **({"sha256": cp_sha} if cp_sha else {}),
                })
            if args.region:
                cr_doc["spatialCoverage"] = {"@type": "Place", "name": args.region}
            if args.start_date or args.end_date:
                cr_doc["cdif:queryTemporalFilter"] = f"{args.start_date or '..'}/{args.end_date or '..'}"
            if not args.no_structural and cov_stats.get("structural_variables"):
                cr_doc["cdif:structuralVariables"] = cov_stats["structural_variables"]
            cr_path.parent.mkdir(parents=True, exist_ok=True)
            cr_path.write_text(json.dumps(cr_doc, indent=2, ensure_ascii=False), encoding="utf-8")
            print(f"Saved Semantic Croissant 1.0 JSON-LD ({len(cr_doc.get('recordSet', []))} recordSets, {len(dist)} distributions) to {cr_path}")

    if args.output:
        o_path = Path(args.output)
        o_path.parent.mkdir(parents=True, exist_ok=True)
        o_path.write_text(
            json.dumps(
                {
                    "domains": domains,
                    "coverage_stats": cov_stats,
                    "bridging_variables": bridges,
                    "elasticsearch_datasets": es_results,
                    "triz_variables": triz_vars,
                    "hypotheses_markdown": report_md,
                },
                indent=2,
                ensure_ascii=False,
            ),
            encoding="utf-8",
        )
        print(f"Saved JSON results to {o_path}")


if __name__ == "__main__":
    main()
