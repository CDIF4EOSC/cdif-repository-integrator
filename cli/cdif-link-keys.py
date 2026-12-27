#!/usr/bin/env python3
"""
GNN-Assisted Canonical Authority & Join-Key Predictor (`cdif-link-keys.py`).

Uses `codata/cdif-leppard` (`H_gnn` / `H_raw`) + semantic authority profiles to predict
canonical external authority keys (e.g. GeoNames, ISO 3166-1, US State FIPS, Census GEOID,
GLEIF LEI, ROR, GBIF/NCBI Taxonomy, ChEBI, ISO 8601) for string/identifier columns such as
`Country`, `State`, `City`, `LEI`, `Species`, or `Year`, enabling trustworthy cross-dataset joins.

Example:
  python3 cli/cdif-link-keys.py \
    --query "Country, State, City, LEI, Species, Year" \
    --hf-repo codata/cdif-leppard
"""

import argparse
import importlib.util
import json
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

import numpy as np

_CLI_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(_CLI_DIR))

from es_to_gnn import make_session

_spec = importlib.util.spec_from_file_location("cdif_explorer", _CLI_DIR / "cdif-explorer.py")
_exp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_exp)

load_hf_weights = _exp.load_hf_weights
embed_texts_local = _exp.embed_texts_local


# Canonical Authority & External Identifier Schemes
_AUTHORITY_SCHEMES: List[Dict[str, Any]] = [
    {
        "id": "geonames_country",
        "authority": "GeoNames + ISO 3166-1",
        "uri": "https://www.geonames.org/ontology#Feature",
        "lookup_api": "https://api.geonames.org/searchJSON?featureClass=A&featureCode=PCLI&q=<value>",
        "key_property": "gn:countryCode / iso3166:alpha3",
        "recommended_new_columns": ["country_geonames_id", "country_iso3166_alpha3"],
        "profile_text": "country nation territory sovereign state ISO 3166 country name country code GeoNames PCLI",
        "lexical_re": re.compile(r"\b(country|nation|territory|iso[\s_-]?3166|iso3|iso2)\b", re.I),
    },
    {
        "id": "geonames_admin1_fips",
        "authority": "GeoNames (ADM1) + US State FIPS / ISO 3166-2",
        "uri": "https://www.geonames.org/ontology#A.ADM1",
        "lookup_api": "https://api.geonames.org/searchJSON?featureCode=ADM1&q=<value>",
        "key_property": "fips:stateCode / iso3166-2",
        "recommended_new_columns": ["state_fips_2digit", "state_geonames_id"],
        "profile_text": "state province region territory administrative division ADM1 US state FIPS ISO 3166-2",
        "lexical_re": re.compile(r"\b(state|province|region|admin1|state[\s_-]?fips|usps)\b", re.I),
    },
    {
        "id": "geonames_city_county",
        "authority": "GeoNames (PPL/ADM2) + US County FIPS",
        "uri": "https://www.geonames.org/ontology#A.ADM2",
        "lookup_api": "https://api.geonames.org/searchJSON?featureClass=P&q=<value>",
        "key_property": "gn:geonamesID / fips:countyCode",
        "recommended_new_columns": ["place_geonames_id", "county_fips_5digit"],
        "profile_text": "city town municipality county borough parish district populated place GeoNames ADM2 PPL",
        "lexical_re": re.compile(r"\b(city|town|municipality|county|borough|parish|district|village)\b", re.I),
    },
    {
        "id": "census_tract_geoid",
        "authority": "US Census TIGER/Line GEOID (11-digit, vintage-aware)",
        "uri": "https://www.census.gov/geographies/mapping-files/time-series/geo/tiger-line-file.html",
        "lookup_api": "https://geocoding.geo.census.gov/geocoder/geographies/onelineaddress",
        "key_property": "census:geoid11",
        "recommended_new_columns": ["census_tract_geoid_2010", "census_tract_geoid_2020"],
        "profile_text": "census tract GEOID FIPS block group ZCTA postal code zip code geographic identifier",
        "lexical_re": re.compile(r"\b(tract|geoid|fips|block[\s_-]?group|zcta|zip)\b", re.I),
    },
    {
        "id": "gleif_lei_ror",
        "authority": "GLEIF LEI + ROR + Wikidata Organization",
        "uri": "https://www.gleif.org/ontology/L1/LEI",
        "lookup_api": "https://api.gleif.org/api/v1/lei-records?filter[lei]=<value>",
        "key_property": "gleif:LEI / ror:id",
        "recommended_new_columns": ["organization_lei", "organization_ror_id"],
        "profile_text": "legal entity identifier LEI bank credit institution company firm organization BIC SWIFT ROR",
        "lexical_re": re.compile(r"\b(lei|bic|swift|entity[\s_-]?code|institution|company|firm|organization|bank|ror)\b", re.I),
    },
    {
        "id": "gbif_ncbi_taxon",
        "authority": "GBIF Backbone Taxonomy + NCBI Taxonomy (Darwin Core)",
        "uri": "http://rs.tdwg.org/dwc/terms/taxonID",
        "lookup_api": "https://api.gbif.org/v1/species/match?name=<value>",
        "key_property": "dwc:taxonID / gbif:usageKey",
        "recommended_new_columns": ["gbif_taxon_key", "ncbi_taxon_id"],
        "profile_text": "species taxon scientific name genus family organism biodiversity Darwin Core GBIF NCBI",
        "lexical_re": re.compile(r"\b(species|taxon|scientific[\s_-]?name|genus|organism|bird|fish|plant)\b", re.I),
    },
    {
        "id": "iso8601_temporal",
        "authority": "ISO 8601 / W3C OWL-Time",
        "uri": "http://www.w3.org/2006/time#TemporalEntity",
        "lookup_api": "ISO-8601 standard normalization (YYYY / YYYY-MM-DD)",
        "key_property": "xsd:gYear / xsd:date",
        "recommended_new_columns": ["iso8601_year", "iso8601_date"],
        "profile_text": "year date timestamp period observation year survey wave calendar time ISO 8601",
        "lexical_re": re.compile(r"\b(year|yr|date|timestamp|period|month|quarter)\b", re.I),
    },
]


def predict_authority_keys(
    session: Any,
    variables: List[Dict[str, str]],
    H_ref_gnn: Optional[np.ndarray],
    H_ref_raw: Optional[np.ndarray],
    ollama_url: str,
    min_score: float = 0.66,
) -> List[Dict[str, Any]]:
    """Predict canonical external authority keys (GeoNames, ISO 3166, FIPS, GLEIF LEI, GBIF, ISO 8601)
    by blending query embeddings with codata/cdif-leppard H_ref_gnn k-NN graph context."""
    if not variables:
        return []

    auth_texts = [f"search_document: {a['authority']} {a['profile_text']}" for a in _AUTHORITY_SCHEMES]
    var_texts = [
        f"search_query: {v['name']} ({v.get('data_type', 'xsd:string')}) {v.get('description', '')}".strip()
        for v in variables
    ]
    A_vecs = embed_texts_local(session, auth_texts, ollama_url)
    Q_raw = embed_texts_local(session, var_texts, ollama_url)

    # Optional GNN k-NN residual smoothing using codata/cdif-leppard
    Q_gnn = Q_raw.copy()
    if H_ref_gnn is not None and H_ref_raw is not None and H_ref_raw.size > 0:
        N = H_ref_raw.shape[0]
        M = Q_raw.shape[0]
        k = min(5, N)
        best_s = np.full((M, k), -1e9, dtype=np.float32)
        best_i = np.zeros((M, k), dtype=np.int64)
        for start in range(0, N, 150_000):
            end = min(start + 150_000, N)
            sc = Q_raw @ H_ref_raw[start:end].T
            kc = min(k, end - start)
            pi = np.argpartition(-sc, kc - 1, axis=1)[:, :kc]
            ps = np.take_along_axis(sc, pi, axis=1)
            cs = np.concatenate([best_s, ps], axis=1)
            ci = np.concatenate([best_i, pi + start], axis=1)
            sel = np.argpartition(-cs, k - 1, axis=1)[:, :k]
            best_s = np.take_along_axis(cs, sel, axis=1)
            best_i = np.take_along_axis(ci, sel, axis=1)
        for i in range(M):
            w = np.clip(best_s[i], 0.0, 1.0)
            if float(w.sum()) > 1e-6:
                neigh = (w[:, None] * H_ref_gnn[best_i[i]]).sum(axis=0) / float(w.sum())
                vec = 0.65 * Q_raw[i] + 0.35 * neigh
                nrm = float(np.linalg.norm(vec))
                Q_gnn[i] = vec / nrm if nrm > 1e-9 else vec

    _non_authority_re = re.compile(
        r"^(split|split_name|id|row_id|source_id|url|source_url|link|href|verification|paid_placement|status|notes|comment|text|prompt|label|entity_type|type)$",
        re.I,
    )
    sims = Q_gnn @ A_vecs.T  # (M, num_authorities)
    results: List[Dict[str, Any]] = []
    for i, v in enumerate(variables):
        v_norm = re.sub(r"[\s\-]+", "_", v["name"].strip().lower())
        if _non_authority_re.match(v_norm) or str(v.get("data_type") or "").lower() == "xsd:boolean":
            results.append({
                "variable": v["name"],
                "data_type": v.get("data_type", "xsd:string"),
                "recommended_authority": "None (not a standard external authority key)",
                "authority_uri": "",
                "key_property": "",
                "recommended_new_columns": [],
                "gnn_similarity": 0.0,
                "lookup_api": "",
            })
            continue
        scores = sims[i].copy()
        # Small lexical boost when variable name explicitly matches an authority concept
        for j, auth in enumerate(_AUTHORITY_SCHEMES):
            if auth["lexical_re"].search(v["name"]):
                scores[j] += 0.14
        best_j = int(np.argmax(scores))
        raw_sim = float(sims[i, best_j])
        final_sc = float(scores[best_j])
        if final_sc < min_score:
            results.append({
                "variable": v["name"],
                "data_type": v.get("data_type", "xsd:string"),
                "recommended_authority": "None (not a standard external authority key)",
                "authority_uri": "",
                "key_property": "",
                "recommended_new_columns": [],
                "gnn_similarity": round(raw_sim, 3),
                "lookup_api": "",
            })
            continue
        auth = _AUTHORITY_SCHEMES[best_j]
        results.append({
            "variable": v["name"],
            "data_type": v.get("data_type", "xsd:string"),
            "recommended_authority": auth["authority"],
            "authority_uri": auth["uri"],
            "key_property": auth["key_property"],
            "recommended_new_columns": auth["recommended_new_columns"],
            "gnn_similarity": round(raw_sim, 3),
            "lookup_api": auth["lookup_api"],
        })
    return results


def main() -> None:
    p = argparse.ArgumentParser(
        description="Predict canonical external authority keys (GeoNames, ISO 3166, FIPS, GLEIF LEI, GBIF, ISO 8601) using GNN."
    )
    p.add_argument("--query", "-q", default="", help="Comma-separated variable names (e.g. 'Country, State, LEI, Year')")
    p.add_argument("--cdif", default="", help="Optional path to CDIF JSON-LD file to analyze its string/identifier variables")
    p.add_argument("--hf-repo", default="codata/cdif-leppard", help="GNN weights HF repo (default: codata/cdif-leppard)")
    p.add_argument("--no-gnn", action="store_true", help="Skip loading 1.68M GNN weights (fast embedding-only mode)")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"))
    p.add_argument("--output", "-o", default="", help="Optional JSON output path")
    args = p.parse_args()

    variables: List[Dict[str, str]] = []
    if args.cdif:
        doc = json.loads(Path(args.cdif).read_text(encoding="utf-8"))
        for vm in (doc.get("schema:variableMeasured") or []):
            if isinstance(vm, dict):
                variables.append({
                    "name": str(vm.get("schema:alternateName") or vm.get("schema:name") or "").strip(),
                    "data_type": str(vm.get("cdif:physicalDataType") or "xsd:string"),
                    "description": str(vm.get("schema:description") or ""),
                })
    if args.query:
        for q in [x.strip() for x in args.query.split(",") if x.strip()]:
            variables.append({"name": q, "data_type": "xsd:string", "description": ""})
    if not variables:
        p.error("Provide --query or --cdif")

    session = make_session()
    t0 = time.perf_counter()
    H_gnn = H_raw = None
    if not args.no_gnn and args.hf_repo:
        H_gnn, H_raw, _, _ = load_hf_weights(hf_repo=args.hf_repo, need_gnn=True, need_raw=True)

    preds = predict_authority_keys(session, variables, H_gnn, H_raw, args.ollama_url)
    print(f"| Variable | Type | Recommended Authority | Key Property | Proposed New Join Columns | GNN Sim |")
    print(f"|---|---|---|---|---|---:|")
    for r in preds:
        cols_s = ", ".join(f"`{c}`" for c in r["recommended_new_columns"]) or "—"
        print(
            f"| `{r['variable']}` | `{r['data_type']}` | {r['recommended_authority']} | "
            f"`{r['key_property'] or '—'}` | {cols_s} | {r['gnn_similarity']:.3f} |"
        )
    print(f"\n(Predicted {len(preds)} variable key mappings in {time.perf_counter()-t0:.2f}s)")
    if args.output:
        Path(args.output).write_text(json.dumps(preds, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
