#!/usr/bin/env python3
"""
CDIF Integrated Results Explanation (`cdif-explanation.py`).

Reads the outputs of `cdif-workflow.py` (`workflow_audit.json`, `integrated_dataset.csv`,
`sparql_integrated.csv`, and parent `README.md`), computes real empirical summary statistics
and correlations from the integrated data, and uses an Ollama LLM to produce a rigorous,
evidence-grounded scientific explanation (`explanation.md`).

Example:
  OLLAMA_HOST=http://10.147.18.19:11435 python3 cli/cdif-explanation.py \
    --integrated-dir "research/life expectancy, healthcare expenditure, income inequality/integrated" \
    --model gemma4:31b-cloud
"""

import argparse
import csv
import json
import math
import os
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import requests


_EUROPE_18 = {
    "France", "Germany", "Italy", "Spain", "Netherlands", "Belgium", "Austria",
    "Sweden", "Norway", "Denmark", "Finland", "Ireland", "Portugal", "Greece",
    "Poland", "Czechia", "Switzerland", "United Kingdom",
}


def _to_float(v: Any) -> Optional[float]:
    if v in (None, "", "NA", "NaN", "null", "None"):
        return None
    try:
        f = float(v)
        return None if (math.isnan(f) or math.isinf(f)) else f
    except Exception:
        return None


def _pearson(xs: List[float], ys: List[float]) -> Optional[float]:
    n = len(xs)
    if n < 5:
        return None
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((a - mx) * (b - my) for a, b in zip(xs, ys))
    den = math.sqrt(sum((a - mx) ** 2 for a in xs) * sum((b - my) ** 2 for b in ys))
    return round(num / den, 4) if den > 1e-12 else None


def extract_research_question(pkg_dir: Path) -> str:
    """Extract the Research Objective / Question from the parent package README.md if present."""
    readme = pkg_dir / "README.md"
    if not readme.exists():
        return ""
    txt = readme.read_text(encoding="utf-8", errors="replace")
    m = re.search(r"\*\*Research Objective:\*\*\s*(.+)", txt)
    if m:
        return m.group(1).strip()
    m2 = re.search(r'--question\s+"([^"]+)"', txt)
    return m2.group(1).strip() if m2 else ""


def summarize_integrated_csv(csv_path: Path, max_rows: int = 25000) -> Dict[str, Any]:
    """Compute real empirical stats, correlations, and regional comparisons (if country present) from integrated_dataset.csv."""
    if not csv_path.exists():
        return {}
    rows: List[Dict[str, str]] = []
    with csv_path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f)
        cols = list(reader.fieldnames or [])
        for idx, r in enumerate(reader):
            if idx >= max_rows:
                break
            rows.append(r)
    if not rows:
        return {"rows": 0, "columns": cols}

    # Identify numeric columns (excluding pure year/id columns)
    num_vals: Dict[str, List[Optional[float]]] = {}
    for c in cols[:60]:
        vals = [_to_float(r.get(c)) for r in rows]
        non_null = [v for v in vals if v is not None]
        if len(non_null) >= max(10, int(0.1 * len(rows))):
            num_vals[c] = vals

    col_summary = {}
    for c, vals in list(num_vals.items())[:20]:
        nn = [v for v in vals if v is not None]
        col_summary[c] = {
            "n": len(nn),
            "mean": round(sum(nn) / len(nn), 3),
            "min": round(min(nn), 3),
            "max": round(max(nn), 3),
        }

    # Detect primary outcome column (e.g. life_expect*) and compute Pearson correlations
    outcome_col = next((c for c in num_vals if re.search(r"life.?expect|\ble\b", c, re.I)), None)
    correlations: List[Dict[str, Any]] = []
    if outcome_col:
        y_all = num_vals[outcome_col]
        for c, x_all in num_vals.items():
            if c == outcome_col or re.match(r"^(year|yr|id|rank)$", c, re.I):
                continue
            xs, ys = [], []
            for xv, yv in zip(x_all, y_all):
                if xv is not None and yv is not None:
                    xs.append(xv)
                    ys.append(yv)
            r = _pearson(xs, ys)
            if r is not None:
                correlations.append({"variable": c, "n": len(xs), "pearson_r": r, "r_squared": round(r * r, 3)})
        correlations.sort(key=lambda x: abs(x["pearson_r"]), reverse=True)

    # Optional US vs Europe comparison if country + year + outcome_col exist
    country_col = next((c for c in cols if re.match(r"^(country|country.?name)$", c, re.I)), None)
    year_col = next((c for c in cols if re.match(r"^(year|yr)$", c, re.I)), None)
    health_col = next((c for c in num_vals if re.search(r"health.?exp|expenditure", c, re.I)), None)
    regional_cmp: Dict[str, Any] = {}
    if country_col and outcome_col:
        us_le, eu_le, us_he, eu_he = [], [], [], []
        for r in rows:
            if year_col:
                yv = _to_float(r.get(year_col))
                if yv is not None and yv < 2000:
                    continue
            cval = (r.get(country_col) or "").strip()
            le = _to_float(r.get(outcome_col))
            he = _to_float(r.get(health_col)) if health_col else None
            if le is None:
                continue
            if cval == "United States":
                us_le.append(le)
                if he is not None:
                    us_he.append(he)
            elif cval in _EUROPE_18:
                eu_le.append(le)
                if he is not None:
                    eu_he.append(he)
        if us_le and eu_le:
            regional_cmp = {
                "filter": "year >= 2000" if year_col else "all years",
                "outcome_column": outcome_col,
                "health_exp_column": health_col or "",
                "united_states": {
                    "n": len(us_le),
                    "avg_outcome": round(sum(us_le) / len(us_le), 2),
                    "avg_health_exp": round(sum(us_he) / len(us_he), 2) if us_he else None,
                },
                "europe_18": {
                    "n": len(eu_le),
                    "avg_outcome": round(sum(eu_le) / len(eu_le), 2),
                    "avg_health_exp": round(sum(eu_he) / len(eu_he), 2) if eu_he else None,
                },
            }

    return {
        "file": str(csv_path),
        "rows_analyzed": len(rows),
        "total_columns": len(cols),
        "outcome_column": outcome_col or "",
        "column_summary": col_summary,
        "top_correlations": correlations[:10],
        "regional_comparison": regional_cmp,
    }


def explain_with_ollama(
    ollama_url: str,
    model: str,
    context_payload: Dict[str, Any],
) -> str:
    """Ask Ollama LLM to write a structured, evidence-grounded Markdown explanation of the workflow results."""
    prompt = (
        "You are a senior scientific data integration analyst.\n"
        "Write a concise, rigorous Markdown explanation of the CDIF workflow execution and empirical results below.\n"
        "STRICT RULES:\n"
        "1. Cite ONLY the exact numbers, dataset names, join statuses, and statistics provided in the JSON below — NEVER invent numbers.\n"
        "2. Structure your response with these exact sections:\n"
        "   - **1. Harvesting & Join Validation** (datasets harvested vs failed, which join(s) succeeded with cardinality & overlap, which unsafe joins were refused, and SPARQL 1.1 integration summary)\n"
        "   - **2. Empirical Results** (Markdown table of key computed findings/comparisons and top correlations)\n"
        "   - **3. Hypothesis Assessment** (state clearly whether the empirical evidence supports the research question/premise)\n"
        "   - **4. Remaining Data Gaps & Methodological Caveats** (missing variables, temporal/unit caveats, associational vs causal limits)\n\n"
        f"Workflow & Empirical Audit JSON:\n```json\n{json.dumps(context_payload, indent=2, ensure_ascii=False)}\n```"
    )
    r = requests.post(
        f"{ollama_url.rstrip('/')}/api/chat",
        json={
            "model": model,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
            "options": {"temperature": 0.15},
        },
        timeout=120,
    )
    if not r.ok:
        raise RuntimeError(f"Ollama HTTP {r.status_code}: {r.text[:400]}")
    return ((r.json().get("message") or {}).get("content") or "").strip()


def generate_datalegend_sparql_queries(
    int_dir: Path,
    question: str,
    ollama_url: str,
    model: str,
) -> List[Dict[str, str]]:
    """Generate CLARIAH/datalegend-sparql-queries (grlc-annotated) .rq files in
    <int_dir>/sparql_queries/ using the actual predicates present in graph.ttl."""
    q_dir = int_dir / "sparql_queries"
    q_dir.mkdir(parents=True, exist_ok=True)

    # Extract actual cdif:var_* predicates from graph.ttl (fast regex scan)
    ttl_path = int_dir / "graph.ttl"
    sample_preds: List[str] = []
    if ttl_path.exists():
        with ttl_path.open(encoding="utf-8", errors="ignore") as f:
            for line in f:
                if " a rdf:Property ;" in line:
                    m = re.match(r"^(cdif:var_\S+)", line)
                    if m and m.group(1) not in sample_preds:
                        sample_preds.append(m.group(1))
                        if len(sample_preds) >= 40:
                            break

    static_queries: List[Tuple[str, str, str]] = [
        (
            "01_us_vs_europe_life_expectancy_and_spending.rq",
            "Compare US vs. European countries on life expectancy and healthcare expenditure (2000+)",
            """#+ summary: Compare US vs. European countries on life expectancy and healthcare spending (2000+)
#+ description: Aggregates yearly country-level observations from graph.ttl (cdif:geoLevel "country") to compare average life expectancy and healthcare expenditure (% of GDP).
#+ tags:
#+   - cdif
#+   - life-expectancy
#+   - healthcare-expenditure
#+ method: GET
#+ pagination: 100

PREFIX cdif: <https://w3id.org/cdif/core#>
PREFIX geo: <https://w3id.org/cdif/geo/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

SELECT ?geoEntity ?geoLabel
       (COUNT(?year) AS ?years)
       (AVG(?le) AS ?avg_life_expectancy_yr)
       (AVG(?he) AS ?avg_health_exp_pct_gdp)
WHERE {
  VALUES ?geoEntity {
    geo:united_states geo:france geo:germany geo:netherlands geo:sweden
    geo:switzerland geo:spain geo:italy geo:united_kingdom geo:poland
    geo:belgium geo:austria geo:norway geo:denmark geo:finland geo:ireland
    geo:portugal geo:greece geo:czechia geo:slovakia geo:slovenia geo:ukraine
  }
  ?obs a cdif:Observation ;
       cdif:geoEntity ?geoEntity ;
       cdif:geoLevel "country" ;
       cdif:geoLabel ?geoLabel ;
       cdif:observationYear ?year ;
       cdif:var_lifeexpect ?le .
  OPTIONAL { ?obs cdif:var_healthexp ?he }
  FILTER (?year >= "2000"^^xsd:gYear)
}
GROUP BY ?geoEntity ?geoLabel
ORDER BY DESC(?avg_life_expectancy_yr)
""",
        ),
        (
            "02_mortality_indicators_with_descriptions.rq",
            "Country-year mortality and life expectancy observations joined with variable descriptions and units",
            """#+ summary: Mortality indicators and life expectancy with variable descriptions and units
#+ description: Joins cdif:Observation measurements with rdf:Property schema:name, schema:description, and schema:unitText metadata.
#+ tags:
#+   - cdif
#+   - mortality
#+   - metadata
#+ method: GET
#+ pagination: 100

PREFIX cdif: <https://w3id.org/cdif/core#>
PREFIX schema: <https://schema.org/>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>

SELECT ?geoEntity ?geoLabel ?year ?varName ?value ?unit ?varDescription
WHERE {
  VALUES ?prop {
    cdif:var_lifeexpect
    cdif:var_healthexp
    cdif:var_infantmortality
    cdif:var_under5mortality
    cdif:var_maternalmortality
  }
  ?obs a cdif:Observation ;
       cdif:geoEntity ?geoEntity ;
       cdif:geoLevel "country" ;
       cdif:geoLabel ?geoLabel ;
       cdif:observationYear ?year ;
       ?prop ?value .
  ?prop a rdf:Property ;
        schema:name ?varName ;
        schema:description ?varDescription .
  OPTIONAL { ?prop schema:unitText ?unit }
  FILTER (?year >= "2015"^^xsd:gYear)
}
ORDER BY ?geoEntity DESC(?year) ?varName
LIMIT 200
""",
        ),
        (
            "03_cross_dataset_entity_coverage.rq",
            "Count distinct source datasets linked to each canonical country entity",
            """#+ summary: Cross-dataset entity coverage (country-level)
#+ description: Verifies how many distinct source datasets link to each canonical cdif:geoEntity via cdif:EntitySummary.
#+ tags:
#+   - cdif
#+   - provenance
#+   - verification
#+ method: GET
#+ pagination: 100

PREFIX cdif: <https://w3id.org/cdif/core#>
PREFIX prov: <http://www.w3.org/ns/prov#>

SELECT ?geoEntity (SAMPLE(?lbl) AS ?label) (COUNT(DISTINCT ?ds) AS ?dataset_count) (SUM(?obs) AS ?total_observations)
WHERE {
  ?s a cdif:EntitySummary ;
     prov:wasDerivedFrom ?ds ;
     cdif:geoEntity ?geoEntity ;
     cdif:geoLevel "country" ;
     cdif:geoLabel ?lbl ;
     cdif:observationCount ?obs .
}
GROUP BY ?geoEntity
HAVING (COUNT(DISTINCT ?ds) >= 2)
ORDER BY DESC(?dataset_count) DESC(?total_observations)
""",
        ),
        (
            "04_country_profile_by_param.rq",
            "Parameterized grlc query returning all observations and descriptions for a given country (? _country_iri)",
            """#+ summary: Full country profile with variable descriptions and units
#+ description: Parameterized grlc query — pass ?_country_iri (e.g. https://w3id.org/cdif/geo/netherlands) to retrieve all observations across all integrated datasets.
#+ tags:
#+   - cdif
#+   - country-profile
#+ method: GET
#+ pagination: 200

PREFIX cdif: <https://w3id.org/cdif/core#>
PREFIX schema: <https://schema.org/>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

SELECT ?dataset ?year ?varName ?value ?unit ?varDescription
WHERE {
  ?obs a cdif:Observation ;
       prov:wasDerivedFrom ?dataset ;
       cdif:geoEntity ?_country_iri ;
       ?prop ?value .
  ?prop a rdf:Property ;
        schema:name ?varName ;
        schema:description ?varDescription .
  OPTIONAL { ?obs cdif:observationYear ?year }
  OPTIONAL { ?prop schema:unitText ?unit }
}
ORDER BY ?dataset DESC(?year) ?varName
LIMIT 200
""",
        ),
    ]

    generated: List[Dict[str, str]] = []
    for fname, summary, rq_text in static_queries:
        fp = q_dir / fname
        fp.write_text(rq_text.strip() + "\n", encoding="utf-8")
        generated.append({"file": str(fp), "name": fname, "summary": summary})

    # 5. Ask Ollama to synthesize a tailored grlc-annotated SPARQL 1.1 query for the research question
    if question:
        try:
            q_prompt = (
                "Write ONE valid, executable SPARQL 1.1 query in CLARIAH/datalegend-sparql-queries (grlc) format "
                "(with #+ summary:, #+ description:, #+ tags:, #+ method: GET headers) that answers the research question below.\n"
                "Use ONLY these prefixes:\n"
                "  PREFIX cdif: <https://w3id.org/cdif/core#>\n"
                "  PREFIX schema: <https://schema.org/>\n"
                "  PREFIX prov: <http://www.w3.org/ns/prov#>\n"
                "  PREFIX geo: <https://w3id.org/cdif/geo/>\n"
                "  PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\n"
                f"Available observation predicates in graph.ttl: {', '.join(sample_preds[:25])}\n"
                f"Research question: {question}\n"
                "Return ONLY the raw SPARQL query (no markdown fences)."
            )
            r = requests.post(
                f"{ollama_url.rstrip('/')}/api/chat",
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": q_prompt}],
                    "stream": False,
                    "options": {"temperature": 0.1},
                },
                timeout=90,
            )
            if r.ok:
                llm_rq = ((r.json().get("message") or {}).get("content") or "").strip()
                llm_rq = re.sub(r"^```[a-zA-Z]*\n|\n```$", "", llm_rq).strip()
                if "SELECT" in llm_rq.upper():
                    fp5 = q_dir / "05_research_question_custom.rq"
                    fp5.write_text(llm_rq + "\n", encoding="utf-8")
                    generated.append({
                        "file": str(fp5),
                        "name": "05_research_question_custom.rq",
                        "summary": f"LLM-generated SPARQL 1.1 query for: {question[:100]}",
                    })
        except Exception:
            pass

    return generated


def main() -> None:
    p = argparse.ArgumentParser(
        description="Explain CDIF workflow integration & empirical results using Ollama LLM."
    )
    p.add_argument("--integrated-dir", "-i", default="", help="Path to integrated/ folder (e.g. 'research/.../integrated')")
    p.add_argument("--package", "-p", default="", help="Path to parent research package folder (resolves <package>/integrated, or <graph-dir>/<package> when --graph-dir is set)")
    p.add_argument("--graph-dir", default="", help="Base graph/integration directory used with cdif-workflow.py --graph-dir (e.g. '/tmp/cdif')")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"), help="Ollama endpoint URL (default: $OLLAMA_HOST)")
    p.add_argument("--model", default="gemma4:31b-cloud", help="Ollama model (default: gemma4:31b-cloud)")
    p.add_argument("--output", "-o", default="", help="Output Markdown path (default: <integrated-dir>/explanation.md)")
    args = p.parse_args()

    if args.integrated_dir:
        int_dir = Path(args.integrated_dir)
    elif args.graph_dir and args.package:
        pkg_arg = Path(args.package)
        pkg_rel = pkg_arg if not pkg_arg.is_absolute() else Path(pkg_arg.name)
        int_dir = Path(args.graph_dir) / pkg_rel
    elif args.graph_dir:
        int_dir = Path(args.graph_dir)
    elif args.package:
        int_dir = Path(args.package) / "integrated"
    else:
        p.error("Provide --integrated-dir, --graph-dir, or --package")

    audit_path = int_dir / "workflow_audit.json"
    if not audit_path.exists():
        print(f"Error: {audit_path} not found. Run cli/cdif-workflow.py first.", file=sys.stderr)
        sys.exit(1)

    t0 = time.perf_counter()
    audit = json.loads(audit_path.read_text(encoding="utf-8"))
    pkg_dir = Path(args.package) if args.package else (Path(audit["package"]) if audit.get("package") and Path(audit["package"]).exists() else int_dir.parent)
    question = extract_research_question(pkg_dir)

    harvested = []
    failed = []
    for h in (audit.get("harvested_datasets") or []):
        prof = h.get("profile") or {}
        v_list = prof.get("verified_variables") or []
        entry = {
            "source_url": h.get("source_url"),
            "provider": h.get("provider"),
            "status": h.get("status"),
            "rows": prof.get("total_rows_loaded", 0),
            "verified_columns": f"{sum(1 for x in v_list if x.get('exists'))}/{len(v_list)}" if v_list else "—",
            "error": h.get("error", ""),
        }
        if h.get("status") == "harvested":
            harvested.append(entry)
        else:
            failed.append(entry)

    joins_ok = [
        {
            "left": j.get("left"),
            "right": j.get("right"),
            "join_key": j.get("join_key"),
            "cardinality": j.get("cardinality"),
            "overlap_count": j.get("overlap_count"),
            "overlap_pct": j.get("overlap_pct"),
            "reason": j.get("reason"),
        }
        for j in (audit.get("join_validations") or [])
        if j.get("status") == "JOIN_SUCCEEDED"
    ]
    joins_refused = [j for j in (audit.get("join_validations") or []) if j.get("status") != "JOIN_SUCCEEDED"]
    sparql_info = audit.get("cdif:sparqlIntegration") or {}
    sm = audit.get("cdif:starSchemaMerge") or {}
    sm_compact = {
        "row_count": sm.get("row_count"),
        "column_count": sm.get("column_count"),
        "merged_datasets_count": sm.get("merged_datasets_count"),
        "source_aliases": sm.get("source_aliases"),
        "overlapping_concept_warnings_count": sm.get("overlapping_concept_warnings_count"),
    } if sm else None

    print(f"[1/2] Summarizing workflow audit & integrated data in '{int_dir}'...", flush=True)
    csv_stats = summarize_integrated_csv(int_dir / "integrated_dataset.csv")

    payload = {
        "package": audit.get("package", str(pkg_dir)),
        "research_question": question,
        "duration_seconds": audit.get("duration_seconds"),
        "harvested_count": len(harvested),
        "failed_count": len(failed),
        "harvested_datasets": harvested,
        "failed_datasets": failed,
        "joins_succeeded": joins_ok,
        "joins_refused_count": len(joins_refused),
        "sparql_integration": {
            "status": sparql_info.get("status"),
            "approx_triples": sparql_info.get("approx_triples"),
            "result_row_count": sparql_info.get("result_row_count"),
            "star_merge_verification": {
                k: v for k, v in (sparql_info.get("star_merge_verification") or {}).items()
                if k != "sample_verified"
            },
        } if sparql_info else None,
        "star_schema_merge": sm_compact,
        "consistency_audit": audit.get("cdif:consistencyAudit"),
        "empirical_summary": csv_stats,
    }

    print(f"[2/2] Generating scientific explanation & DataLegend SPARQL queries via {args.model} ({args.ollama_url})...", flush=True)
    explanation_md = explain_with_ollama(args.ollama_url, args.model, payload)
    sparql_queries = generate_datalegend_sparql_queries(int_dir, question, args.ollama_url, args.model)
    if sparql_queries:
        q_lines = [
            "\n### 5. Reproducible SPARQL 1.1 Queries (`sparql_queries/`, DataLegend / grlc format)\n",
            "| Query File | Summary |",
            "|---|---|",
        ]
        for sq in sparql_queries:
            q_lines.append(f"| `sparql_queries/{sq['name']}` | {sq['summary']} |")
        explanation_md = explanation_md + "\n" + "\n".join(q_lines)

    out_path = Path(args.output) if args.output else (int_dir / "explanation.md")
    out_path.write_text(explanation_md + "\n", encoding="utf-8")

    print(f"\n{explanation_md}\n")
    print(f"(Generated in {time.perf_counter()-t0:.2f}s) Saved explanation to {out_path} + {len(sparql_queries)} SPARQL queries in {int_dir / 'sparql_queries'}")


if __name__ == "__main__":
    main()
