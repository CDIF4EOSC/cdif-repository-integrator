#!/usr/bin/env python3
"""
CDIF Data Integration & Join Validation Workflow (`cdif-workflow.py`).

Accepts a CDIF Bridges research package directory (containing `schema.cdif.jsonld`,
`dataset.croissant.jsonld`, and `mappings.sssom.tsv`) as input, harvests the underlying
tabular data files (Hugging Face Parquet via Datasets Server API, Dataverse API tabular
files, or direct CSV/TSV/Parquet URLs), verifies declared columns & missing-value rates,
validates join keys (overlap, cardinality, geographic role), executes valid joins, and
writes an auditable integration report + integrated dataset.

Example:
  python3 cli/cdif-workflow.py --package "research/income, life expectancy"
  python3 cli/cdif-workflow.py --package "research/income, life expectancy" --dry-run
"""

import argparse
import csv
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from urllib.parse import quote, urlparse

import requests

try:
    import pyarrow.parquet as pq
    HAS_PYARROW = True
except Exception:
    HAS_PYARROW = False

try:
    import rdflib
    HAS_RDFLIB = True
except Exception:
    HAS_RDFLIB = False


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def load_package(pkg_path: Path) -> Dict[str, Any]:
    """Load schema.cdif.jsonld, dataset.croissant.jsonld, and mappings.sssom.tsv from a package directory."""
    if pkg_path.is_file():
        pkg_dir = pkg_path.parent
    else:
        pkg_dir = pkg_path
    cdif_path = pkg_dir / "schema.cdif.jsonld"
    cr_path = pkg_dir / "dataset.croissant.jsonld"
    sssom_path = pkg_dir / "mappings.sssom.tsv"

    if not cdif_path.exists():
        raise FileNotFoundError(f"schema.cdif.jsonld not found in {pkg_dir}")

    cdif_doc = json.loads(cdif_path.read_text(encoding="utf-8"))
    cr_doc = json.loads(cr_path.read_text(encoding="utf-8")) if cr_path.exists() else {}
    sssom_rows: List[Dict[str, str]] = []
    if sssom_path.exists():
        lines = [ln for ln in sssom_path.read_text(encoding="utf-8").splitlines() if ln and not ln.startswith("#")]
        if len(lines) >= 2:
            reader = csv.DictReader(lines, delimiter="\t")
            sssom_rows = list(reader)

    return {
        "dir": pkg_dir,
        "cdif": cdif_doc,
        "croissant": cr_doc,
        "sssom": sssom_rows,
    }


def _safe_fname(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]+", "_", s).strip("_")[:80] or "dataset"


def harvest_dataset(
    session: requests.Session,
    source_url: str,
    raw_dir: Path,
    timeout: int = 30,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Resolve and download the primary tabular data file for a Hugging Face, Dataverse, or direct URL."""
    result: Dict[str, Any] = {
        "source_url": source_url,
        "provider": "unknown",
        "download_url": "",
        "local_path": "",
        "format": "",
        "sha256": "",
        "status": "pending",
        "error": "",
    }
    raw_dir.mkdir(parents=True, exist_ok=True)

    # 1. Hugging Face dataset -> Datasets Server /parquet API
    hf_m = re.match(r"https?://huggingface\.co/datasets/([^/?#]+/[^/?#]+)", source_url)
    if hf_m:
        repo_id = hf_m.group(1)
        result["provider"] = "huggingface"
        try:
            r = session.get(
                f"https://datasets-server.huggingface.co/parquet?dataset={quote(repo_id, safe='/')}",
                timeout=timeout,
            )
            if not r.ok:
                result["status"] = "harvest_failed"
                result["error"] = f"HF parquet API HTTP {r.status_code}"
                return result
            pfiles = (r.json() or {}).get("parquet_files") or []
            if not pfiles:
                result["status"] = "no_tabular_files"
                result["error"] = "No Parquet files exposed by HF Datasets Server"
                return result
            dl_url = pfiles[0].get("url", "")
            result["download_url"] = dl_url
            result["format"] = "parquet"
            if dry_run:
                result["status"] = "dry_run_resolved"
                return result
            out_path = raw_dir / f"{_safe_fname(repo_id)}.parquet"
            if not out_path.exists():
                dr = session.get(dl_url, timeout=timeout, stream=True)
                dr.raise_for_status()
                with out_path.open("wb") as f:
                    for chunk in dr.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
            result["local_path"] = str(out_path)
            result["sha256"] = sha256_file(out_path)
            result["status"] = "harvested"
            return result
        except Exception as exc:
            result["status"] = "harvest_failed"
            result["error"] = str(exc)
            return result

    # 2. Dataverse DOI -> Dataverse native API (supports DATAVERSE_HOST & DATAVERSE_TOKEN)
    dv_m = re.search(r"(10\.7910/DVN/[A-Za-z0-9]+)", source_url)
    if dv_m:
        doi = f"doi:{dv_m.group(1)}"
        dv_host = os.environ.get("DATAVERSE_HOST", "https://dataverse.harvard.edu").rstrip("/")
        dv_token = os.environ.get("DATAVERSE_TOKEN", "").strip()
        dv_headers = {"X-Dataverse-key": dv_token} if dv_token else {}
        result["provider"] = "harvard_dataverse"
        try:
            r = session.get(
                f"{dv_host}/api/datasets/:persistentId/?persistentId={quote(doi, safe=':')}",
                headers=dv_headers,
                timeout=timeout,
            )
            if not r.ok:
                result["status"] = "harvest_failed"
                result["error"] = f"Dataverse API HTTP {r.status_code}"
                return result
            files = (((r.json() or {}).get("data") or {}).get("latestVersion") or {}).get("files") or []
            tab_file = None
            for fobj in files:
                df = fobj.get("dataFile") or {}
                fn = str(df.get("filename") or "").lower()
                if fn.endswith((".tab", ".csv", ".tsv")) or df.get("tabularIngest"):
                    tab_file = df
                    break
            if not tab_file or not tab_file.get("id"):
                result["status"] = "no_tabular_files"
                result["error"] = f"No CSV/TAB files found among {len(files)} Dataverse files"
                return result
            fid = tab_file["id"]
            fn = str(tab_file.get("filename") or f"{fid}.tab")
            dl_url = f"{dv_host}/api/access/datafile/{fid}?format=tab"
            result["download_url"] = dl_url
            result["format"] = "tsv" if fn.lower().endswith((".tab", ".tsv")) else "csv"
            if dry_run:
                result["status"] = "dry_run_resolved"
                return result
            out_path = raw_dir / f"{_safe_fname(dv_m.group(1))}_{_safe_fname(fn)}"
            if not out_path.exists():
                dr = session.get(dl_url, headers=dv_headers, timeout=timeout, stream=True)
                dr.raise_for_status()
                with out_path.open("wb") as f:
                    for chunk in dr.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
            result["local_path"] = str(out_path)
            result["sha256"] = sha256_file(out_path)
            result["status"] = "harvested"
            return result
        except Exception as exc:
            result["status"] = "harvest_failed"
            result["error"] = str(exc)
            return result

    # 3. Kaggle dataset URL -> download & unzip primary CSV/TSV/Parquet using KAGGLE_USERNAME/KAGGLE_KEY or ~/.kaggle/kaggle.json
    kg_m = re.match(r"https?://(?:www\.)?kaggle\.com/datasets/([^/?#]+/[^/?#]+)", source_url)
    if kg_m:
        slug = kg_m.group(1)
        result["provider"] = "kaggle"
        dl_url = f"https://www.kaggle.com/api/v1/datasets/download/{slug}"
        result["download_url"] = dl_url

        kg_user = os.environ.get("KAGGLE_USERNAME", "").strip()
        kg_key = os.environ.get("KAGGLE_KEY", "").strip()
        if not (kg_user and kg_key):
            kj = Path.home() / ".kaggle" / "kaggle.json"
            if kj.exists():
                try:
                    kobj = json.loads(kj.read_text(encoding="utf-8"))
                    kg_user = str(kobj.get("username") or "").strip()
                    kg_key = str(kobj.get("key") or "").strip()
                except Exception:
                    pass

        if not kg_key:
            result["status"] = "metadata_only_kaggle_auth_required"
            result["error"] = "Set KAGGLE_KEY (KGAT_ token or legacy KAGGLE_USERNAME+KAGGLE_KEY / ~/.kaggle/kaggle.json) to download raw Kaggle files"
            return result

        if dry_run:
            result["status"] = "dry_run_resolved"
            return result

        try:
            extract_dir = raw_dir / f"kaggle_{_safe_fname(slug)}"
            extract_dir.mkdir(parents=True, exist_ok=True)
            zip_path = raw_dir / f"kaggle_{_safe_fname(slug)}.zip"
            if not zip_path.exists():
                if kg_key.startswith("KGAT_"):
                    dr = session.get(dl_url, headers={"Authorization": f"Bearer {kg_key}"}, timeout=timeout, stream=True)
                else:
                    dr = session.get(dl_url, auth=(kg_user, kg_key), timeout=timeout, stream=True)
                dr.raise_for_status()
                with zip_path.open("wb") as f:
                    for chunk in dr.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
            # Extract tabular files from the downloaded zip archive
            tabular_files: List[Path] = []
            with zipfile.ZipFile(zip_path, "r") as zf:
                for member in zf.namelist():
                    low_m = member.lower()
                    if low_m.endswith((".csv", ".tsv", ".tab", ".parquet")) and not member.startswith("__MACOSX"):
                        target = extract_dir / Path(member).name
                        if not target.exists():
                            with zf.open(member) as src, target.open("wb") as dst:
                                dst.write(src.read())
                        tabular_files.append(target)
            if not tabular_files:
                result["status"] = "no_tabular_files"
                result["error"] = "Downloaded Kaggle zip contains no CSV/TSV/Parquet files"
                return result
            # Pick the largest tabular file as primary table
            primary = max(tabular_files, key=lambda p: p.stat().st_size)
            ext = primary.suffix.lower().lstrip(".")
            result["format"] = "tsv" if ext in ("tsv", "tab") else ext
            result["local_path"] = str(primary)
            result["sha256"] = sha256_file(primary)
            result["status"] = "harvested"
            return result
        except Exception as exc:
            result["status"] = "harvest_failed"
            result["error"] = str(exc)
            return result

    # 4. Direct CSV/TSV/Parquet URL
    low_u = source_url.lower()
    if low_u.startswith(("http://", "https://")) and any(low_u.endswith(ext) for ext in (".csv", ".tsv", ".tab", ".parquet")):
        result["provider"] = "direct_url"
        ext = low_u.rsplit(".", 1)[-1]
        result["format"] = "tsv" if ext in ("tsv", "tab") else ext
        result["download_url"] = source_url
        if dry_run:
            result["status"] = "dry_run_resolved"
            return result
        try:
            out_path = raw_dir / _safe_fname(Path(urlparse(source_url).path).name or f"file.{ext}")
            if not out_path.exists():
                dr = session.get(source_url, timeout=timeout, stream=True)
                dr.raise_for_status()
                with out_path.open("wb") as f:
                    for chunk in dr.iter_content(chunk_size=65536):
                        if chunk:
                            f.write(chunk)
            result["local_path"] = str(out_path)
            result["sha256"] = sha256_file(out_path)
            result["status"] = "harvested"
            return result
        except Exception as exc:
            result["status"] = "harvest_failed"
            result["error"] = str(exc)
            return result

    result["status"] = "unsupported_source"
    result["error"] = "Landing page or repository API not yet supported for automated tabular download"
    return result


def load_tabular(path: Path, fmt: str, max_rows: int = 50000) -> Tuple[List[str], List[Dict[str, Any]]]:
    """Load up to max_rows rows from a harvested Parquet, CSV, or TSV file."""
    if fmt == "parquet":
        if not HAS_PYARROW:
            raise RuntimeError("pyarrow is required to read Parquet files")
        table = pq.read_table(path)
        if table.num_rows > max_rows:
            table = table.slice(0, max_rows)
        cols = list(table.column_names)
        pydict = table.to_pydict()
        n = len(pydict[cols[0]]) if cols else 0
        rows = [{c: pydict[c][i] for c in cols} for i in range(n)]
        return cols, rows

    delim = "\t" if fmt == "tsv" else ","
    rows = []
    with path.open("r", encoding="utf-8", errors="replace", newline="") as f:
        reader = csv.DictReader(f, delimiter=delim)
        cols = list(reader.fieldnames or [])
        for idx, row in enumerate(reader):
            if idx >= max_rows:
                break
            rows.append(row)
    return cols, rows


def _norm_col(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (s or "").strip().lower())


# Canonical US State Name <-> USPS 2-letter <-> 2-digit FIPS crosswalk
_US_STATES_TABLE = [
    ("01", "al", "alabama"), ("02", "ak", "alaska"), ("04", "az", "arizona"), ("05", "ar", "arkansas"),
    ("06", "ca", "california"), ("08", "co", "colorado"), ("09", "ct", "connecticut"), ("10", "de", "delaware"),
    ("11", "dc", "district of columbia"), ("12", "fl", "florida"), ("13", "ga", "georgia"), ("15", "hi", "hawaii"),
    ("16", "id", "idaho"), ("17", "il", "illinois"), ("18", "in", "indiana"), ("19", "ia", "iowa"),
    ("20", "ks", "kansas"), ("21", "ky", "kentucky"), ("22", "la", "louisiana"), ("23", "me", "maine"),
    ("24", "md", "maryland"), ("25", "ma", "massachusetts"), ("26", "mi", "michigan"), ("27", "mn", "minnesota"),
    ("28", "ms", "mississippi"), ("29", "mo", "missouri"), ("30", "mt", "montana"), ("31", "ne", "nebraska"),
    ("32", "nv", "nevada"), ("33", "nh", "new hampshire"), ("34", "nj", "new jersey"), ("35", "nm", "new mexico"),
    ("36", "ny", "new york"), ("37", "nc", "north carolina"), ("38", "nd", "north dakota"), ("39", "oh", "ohio"),
    ("40", "ok", "oklahoma"), ("41", "or", "oregon"), ("42", "pa", "pennsylvania"), ("44", "ri", "rhode island"),
    ("45", "sc", "south carolina"), ("46", "sd", "south dakota"), ("47", "tn", "tennessee"), ("48", "tx", "texas"),
    ("49", "ut", "utah"), ("50", "vt", "vermont"), ("51", "va", "virginia"), ("53", "wa", "washington"),
    ("54", "wv", "west virginia"), ("55", "wi", "wisconsin"), ("56", "wy", "wyoming"), ("72", "pr", "puerto rico"),
]
_US_STATE_TO_FIPS: Dict[str, str] = {}
for _fips, _usps, _name in _US_STATES_TABLE:
    _US_STATE_TO_FIPS[_fips] = f"us_state_{_fips}"
    _US_STATE_TO_FIPS[str(int(_fips))] = f"us_state_{_fips}"
    _US_STATE_TO_FIPS[_usps] = f"us_state_{_fips}"
    _US_STATE_TO_FIPS[_name] = f"us_state_{_fips}"


import unicodedata

try:
    import pycountry  # type: ignore
    HAS_PYCOUNTRY = True
except Exception:
    HAS_PYCOUNTRY = False

_GEO_ALIAS_TO_CANONICAL: Dict[str, str] = {}
_WB_SUFFIX_RE = re.compile(
    r",?\s*\b(arab\s+rep\.?|islamic\s+rep\.?|dem\.?\s*people'?s\s+rep\.?|dem\.?\s+rep\.?|"
    r"rep\.?|rb|fed\.?\s+sts\.?|sar,?\s*china|the)\s*$",
    re.I,
)


def _ascii_fold(s: str) -> str:
    """Fold Unicode diacritics to ASCII (e.g. 'España' -> 'espana', 'België' -> 'belgie')."""
    nfkd = unicodedata.normalize("NFKD", s)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def _slugify_geo(s: str) -> str:
    return re.sub(r"[^a-z0-9_]+", "_", _ascii_fold(s).lower()).strip("_")


# Populate universal ISO 3166-1 lookup (all 249 countries: alpha_2, alpha_3, name, official_name, common_name)
if HAS_PYCOUNTRY:
    for _c in pycountry.countries:
        _canon_name = getattr(_c, "common_name", None) or _c.name
        _canon_slug = _slugify_geo(_canon_name)
        for _attr in ("alpha_2", "alpha_3", "name", "official_name", "common_name"):
            _val = getattr(_c, _attr, None)
            if _val:
                _GEO_ALIAS_TO_CANONICAL[_ascii_fold(_val).lower()] = _canon_slug
                _GEO_ALIAS_TO_CANONICAL[_slugify_geo(_val)] = _canon_slug


def register_dynamic_geo_aliases(loaded_tables: List[Tuple[str, List[str], List[Dict[str, Any]]]]) -> None:
    """Automatically learn ISO-code <-> country-name aliases from harvested tables that
    contain both a country name column and an ISO code column (zero hardcoding)."""
    _name_re = re.compile(r"^(country|country[\s_-]?name|entity)$", re.I)
    _code_re = re.compile(r"^(iso3|iso_?3|country[\s_-]?iso3|country[\s_-]?code|code)$", re.I)
    for _ds_url, cols, rows in loaded_tables:
        nc = next((c for c in cols if _name_re.match(c.strip())), None)
        cc = next((c for c in cols if _code_re.match(c.strip())), None)
        if not nc or not cc:
            continue
        for r in rows:
            nv = str(r.get(nc) or "").strip()
            cv = str(r.get(cc) or "").strip()
            if not nv or not cv or nv.upper() in ("NA", "NAN", "NULL") or cv.upper() in ("NA", "NAN", "NULL"):
                continue
            canon = _normalize_geo_value(nc, nv)
            if canon:
                _GEO_ALIAS_TO_CANONICAL[_ascii_fold(cv).lower()] = canon
                _GEO_ALIAS_TO_CANONICAL[_slugify_geo(cv)] = canon


def _detect_geo_representation(values: List[str]) -> str:
    """Inspect observed string values to detect their actual representation
    (iso3166_alpha3, iso3166_alpha2, numeric_geo_code, or country_or_place_name_text)
    regardless of what the column header is named."""
    sample = [str(v).strip() for v in values if str(v).strip() and str(v).strip().upper() not in ("NA", "NAN", "NONE", "NULL")][:500]
    if not sample:
        return "unknown"
    n = len(sample)
    if sum(1 for v in sample if re.fullmatch(r"[A-Z]{3}", v)) / n >= 0.9:
        return "iso3166_alpha3"
    if sum(1 for v in sample if re.fullmatch(r"[A-Z]{2}", v)) / n >= 0.9:
        return "iso3166_alpha2"
    if sum(1 for v in sample if re.fullmatch(r"\d{2,11}", v)) / n >= 0.9:
        return "numeric_geo_code"
    return "country_or_place_name_text"


def _normalize_geo_value(col_name: str, val: Any) -> str:
    """Universal geographic key normalizer:
    1. US State Name / USPS / FIPS -> us_state_<fips>
    2. ISO 3166-1 alpha-2/alpha-3/official/common names via pycountry (all 249 countries)
       + dynamically learned code<->name pairs from harvested datasets
    3. Unicode NFKD diacritic folding + algorithmic World Bank suffix stripping
       (e.g. 'Egypt, Arab Rep.' -> 'egypt', 'Venezuela, RB' -> 'venezuela')
    """
    raw = str(val if val is not None else "").strip()
    if not raw or raw.lower() in ("na", "nan", "none", "null"):
        return ""
    folded = _ascii_fold(raw).lower()
    if re.search(r"\bstate\b", col_name or "", re.I):
        if folded in _US_STATE_TO_FIPS:
            return _US_STATE_TO_FIPS[folded]
    if folded in _GEO_ALIAS_TO_CANONICAL:
        return _GEO_ALIAS_TO_CANONICAL[folded]
    # Algorithmic World Bank suffix stripping
    stripped = _WB_SUFFIX_RE.sub("", folded).strip(" ,")
    if stripped and stripped in _GEO_ALIAS_TO_CANONICAL:
        return _GEO_ALIAS_TO_CANONICAL[stripped]
    slug = _slugify_geo(stripped or folded)
    if slug in _GEO_ALIAS_TO_CANONICAL:
        return _GEO_ALIAS_TO_CANONICAL[slug]
    # Fallback to pycountry fuzzy lookup for multilingual/variant spellings (cached in _GEO_ALIAS_TO_CANONICAL)
    if HAS_PYCOUNTRY and len(raw) >= 4 and not re.search(r"(income|world|region|area|oecd|ibrd|ida|excluding|europe &|sub-saharan|latin america)", folded):
        try:
            hit = pycountry.countries.search_fuzzy(raw)
            if hit:
                canon = _slugify_geo(getattr(hit[0], "common_name", None) or hit[0].name)
                _GEO_ALIAS_TO_CANONICAL[folded] = canon
                return canon
        except Exception:
            pass
    return slug


def build_sssom_dimension_crosswalk(
    loaded_tables: List[Tuple[str, List[str], List[Dict[str, Any]]]],
    out_dir: Path,
) -> Dict[str, Any]:
    """Build a canonical SSSOM dimension crosswalk (`dim_geo.sssom.tsv`) mapping observed
    geographic values across harvested datasets to canonical `object_id` Foreign Keys
    (`cdif_geo:<slug>` / `fips:us_state_<fips>`)."""
    _geo_col_re = re.compile(r"^(state|country|country.?name|county|geoid|fips|census[\s_-]?tract.*id|tract)$", re.I)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    seen_pairs = set()
    rows: List[Dict[str, str]] = []
    val_to_fk: Dict[str, str] = {}

    for ds_url, cols, data_rows in loaded_tables:
        geo_col = next((c for c in cols if _geo_col_re.match(c.strip())), None)
        if not geo_col:
            continue
        is_state = bool(re.search(r"\bstate\b", geo_col, re.I))
        for r in data_rows:
            raw_v = str(r.get(geo_col) or "").strip()
            if not raw_v or raw_v.lower() in ("na", "nan", "none", "null"):
                continue
            norm_v = _normalize_geo_value(geo_col, raw_v)
            if not norm_v:
                continue
            obj_id = f"fips:{norm_v}" if (is_state and norm_v.startswith("us_state_")) else f"cdif_geo:{norm_v}"
            subj_slug = re.sub(r"[^A-Za-z0-9_]+", "_", raw_v).strip("_") or "val"
            subj_id = f"local:{subj_slug}"
            val_to_fk[raw_v.lower()] = obj_id
            val_to_fk[norm_v] = obj_id
            pair_k = (subj_id, obj_id)
            if pair_k in seen_pairs:
                continue
            seen_pairs.add(pair_k)
            rows.append({
                "subject_id": subj_id,
                "subject_label": raw_v,
                "predicate_id": "skos:exactMatch" if (is_state and norm_v.startswith("us_state_")) else "skos:relatedMatch",
                "object_id": obj_id,
                "object_label": norm_v,
                "mapping_justification": "semapv:ExactStringMatching" if (is_state and norm_v.startswith("us_state_")) else "semantic_croissant:AIPredictionMatching",
                "review_status": "source_verified" if (is_state and norm_v.startswith("us_state_")) else "machine_predicted",
                "mapping_date": today,
            })

    cols_out = [
        "subject_id", "subject_label", "predicate_id", "object_id", "object_label",
        "mapping_justification", "review_status", "mapping_date",
    ]
    tsv_lines = [
        "#curie_map:",
        "#  local: https://w3id.org/cdif/local/",
        "#  fips: https://w3id.org/cdif/fips/",
        "#  cdif_geo: https://w3id.org/cdif/geo/",
        "#  skos: http://www.w3.org/2004/02/skos/core#",
        "#  semapv: https://w3id.org/semapv/vocab/",
        "#  cdif: https://w3id.org/cdif/core#",
        f"#mapping_set_id: https://w3id.org/cdif/dimensions/dim_geo",
        f"#mapping_date: {today}",
        "\t".join(cols_out),
    ]
    for r in rows:
        tsv_lines.append("\t".join(r[c].replace("\t", " ").replace("\n", " ") for c in cols_out))

    sssom_path = out_dir / "dim_geo.sssom.tsv"
    sssom_path.write_text("\n".join(tsv_lines) + "\n", encoding="utf-8")
    return {
        "sssom_path": str(sssom_path),
        "sssom_sha256": sha256_file(sssom_path),
        "mappings_count": len(rows),
        "val_to_fk": val_to_fk,
    }


def restore_hf_dataset_cached(
    source_url: str,
    cache_dir: Path,
    hf_repo: str = "codata/cdif-leppard",
    model: str = "gemma4:31b-cloud",
    ollama_url: str = "",
) -> Dict[str, Any]:
    """Check persistent cache for cdif-hf-restore.py output for a Hugging Face or Kaggle dataset; run & cache on miss."""
    hf_m = re.match(r"https?://huggingface\.co/datasets/([^/?#]+/[^/?#]+)", source_url)
    kg_m = re.match(r"https?://(?:www\.)?kaggle\.com/datasets/([^/?#]+/[^/?#]+)", source_url)
    if hf_m:
        repo_id = f"hf__{hf_m.group(1)}"
    elif kg_m:
        repo_id = f"kaggle__{kg_m.group(1)}"
    else:
        return {"status": "skipped_unsupported_provider"}
    slug = _safe_fname(repo_id.replace("/", "__"))
    cache_dir.mkdir(parents=True, exist_ok=True)
    cdif_cache = cache_dir / f"{slug}.cdif.jsonld"
    md_cache = cache_dir / f"{slug}.md"

    def _extract_vars(doc: Dict[str, Any]) -> List[Dict[str, str]]:
        out = []
        for vm in (doc.get("schema:variableMeasured") or []):
            if not isinstance(vm, dict):
                continue
            vname = str(vm.get("schema:name") or vm.get("schema:alternateName") or "").strip()
            vunit = str(vm.get("schema:unitText") or vm.get("schema:unitCode") or "").strip()
            vdesc = str(vm.get("schema:description") or "").strip()[:100]
            if vname:
                out.append({"name": vname, "unit": vunit, "description": vdesc})
        return out

    if cdif_cache.exists():
        try:
            doc = json.loads(cdif_cache.read_text(encoding="utf-8"))
            rvars = _extract_vars(doc)
            return {
                "status": "cache_hit",
                "cdif_path": str(cdif_cache),
                "md_path": str(md_cache) if md_cache.exists() else "",
                "variables_count": len(rvars),
                "restored_variables": rvars,
            }
        except Exception:
            pass

    restore_script = Path(__file__).resolve().parent / "cdif-hf-restore.py"
    if not restore_script.exists():
        return {"status": "restore_script_missing"}

    cmd = [
        sys.executable, str(restore_script),
        "--dataset", source_url,
        "--hf-repo", hf_repo,
        "--model", model,
        "--markdown-output", str(md_cache),
        "--cdif-output", str(cdif_cache),
    ]
    if ollama_url:
        cmd.extend(["--ollama-url", ollama_url])
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
        if proc.returncode == 0 and cdif_cache.exists():
            doc = json.loads(cdif_cache.read_text(encoding="utf-8"))
            rvars = _extract_vars(doc)
            return {
                "status": "restored_and_cached",
                "cdif_path": str(cdif_cache),
                "md_path": str(md_cache) if md_cache.exists() else "",
                "variables_count": len(rvars),
                "restored_variables": rvars,
            }
        return {"status": "restore_failed", "error": (proc.stderr or proc.stdout or "")[-200:]}
    except Exception as exc:
        return {"status": "restore_failed", "error": str(exc)}


def profile_columns(
    cols: List[str],
    rows: List[Dict[str, Any]],
    expected_cols: List[str],
) -> Dict[str, Any]:
    """Verify expected CDIF columns exist in the harvested table and compute exact missing-value rates."""
    col_set = set(cols)
    norm_map = {_norm_col(c): c for c in cols}
    n_rows = len(rows)
    col_stats: List[Dict[str, Any]] = []
    for ec in expected_cols:
        if ec in col_set:
            ci_match = ec
        else:
            ci_match = next((c for c in cols if c.lower() == ec.lower()), None) or norm_map.get(_norm_col(ec))
        if ci_match and n_rows > 0:
            missing = sum(1 for r in rows if r.get(ci_match) in (None, "", "NA", "NaN", "null", "None"))
            pct_missing = round(100.0 * missing / n_rows, 2)
            uniq = len({str(r.get(ci_match)) for r in rows if r.get(ci_match) not in (None, "", "NA", "NaN")})
            col_stats.append({
                "expected_column": ec,
                "matched_column": ci_match,
                "exists": True,
                "row_count": n_rows,
                "missing_count": missing,
                "percent_missing": pct_missing,
                "unique_non_null": uniq,
            })
        else:
            col_stats.append({
                "expected_column": ec,
                "matched_column": "",
                "exists": False,
                "row_count": n_rows,
                "missing_count": n_rows,
                "percent_missing": 100.0 if n_rows > 0 else None,
                "unique_non_null": 0,
            })
    return {
        "total_rows_loaded": n_rows,
        "total_columns": len(cols),
        "columns_preview": cols[:20],
        "verified_variables": col_stats,
    }


def validate_and_execute_join(
    left_name: str,
    left_cols: List[str],
    left_rows: List[Dict[str, Any]],
    right_name: str,
    right_cols: List[str],
    right_rows: List[Dict[str, Any]],
    preferred_keys: List[str],
) -> Dict[str, Any]:
    """Validate candidate join keys across two harvested tables (overlap & cardinality) and execute inner join if valid."""
    _bad_join_re = re.compile(
        r"(\?|does the|is there|native|birth|previous residence|mother|father|split|url|prompt|text|"
        r"\b(age|sex|gender|race|education|income|occupation|marital|workclass|hours|capital|fnlwgt|relationship|quartile|le|se)\b)",
        re.I,
    )
    _valid_join_key_re = re.compile(
        r"\b(id|geoid|fips|tract|iso|country|state|county|municipality|zip|zcta|year|date|code|key|identifier)\b",
        re.I,
    )
    _geo_country_re = re.compile(r"^(country|country.?name|entity|location)$", re.I)
    _geo_iso3_re = re.compile(r"^(iso3|iso.?3|code|country.?code|iso3166.*)$", re.I)
    _geo_state_re = re.compile(r"^(state|state.?name|state.?fips)$", re.I)
    _yr_col_re = re.compile(r"^(year|yr|survey.?year|obs.?year)$", re.I)

    def _find_col(cols_list: List[str], rx: re.Pattern) -> Optional[str]:
        return next((c for c in cols_list if rx.match(c.strip()) and not _bad_join_re.search(c)), None)

    # 1. Detect semantic geo pairs (ISO3 <-> Code, Country <-> Entity, State <-> state) and temporal pair (Year <-> year)
    geo_pair: Optional[Tuple[str, str]] = None
    for rx in (_geo_iso3_re, _geo_country_re, _geo_state_re):
        lc = _find_col(left_cols, rx)
        rc = _find_col(right_cols, rx)
        if lc and rc:
            geo_pair = (lc, rc)
            break
    yr_l, yr_r = _find_col(left_cols, _yr_col_re), _find_col(right_cols, _yr_col_re)
    yr_pair: Optional[Tuple[str, str]] = (yr_l, yr_r) if (yr_l and yr_r) else None

    # 2. Build ordered candidate join specs: composite (geo, year) first, then geo_pair, then exact/normalized shared keys
    candidate_specs: List[List[Tuple[str, str]]] = []
    if geo_pair and yr_pair:
        candidate_specs.append([geo_pair, yr_pair])
    if geo_pair:
        candidate_specs.append([geo_pair])

    r_norm_map = {_norm_col(c): c for c in right_cols}
    pref_norm = {_norm_col(k) for k in preferred_keys}
    shared_pairs: List[Tuple[str, str]] = []
    for lc in left_cols:
        rc = lc if lc in set(right_cols) else r_norm_map.get(_norm_col(lc))
        if not rc or _bad_join_re.search(lc) or _bad_join_re.search(rc):
            continue
        if lc in preferred_keys or rc in preferred_keys or _valid_join_key_re.search(lc):
            if [ (lc, rc) ] not in candidate_specs:
                shared_pairs.append((lc, rc))
    for p in ([p for p in shared_pairs if _norm_col(p[0]) in pref_norm] + [p for p in shared_pairs if _norm_col(p[0]) not in pref_norm]):
        candidate_specs.append([p])

    if not candidate_specs:
        return {
            "left": left_name,
            "right": right_name,
            "status": "JOIN_REFUSED",
            "reason": "No valid shared join-key column found between harvested tables.",
            "join_key": "",
            "overlap_count": 0,
            "joined_rows": [],
        }

    def _make_key(row: Dict[str, Any], key_cols: List[str]) -> Optional[Tuple[str, ...]]:
        vals = []
        for kc in key_cols:
            v = _normalize_geo_value(kc, row.get(kc))
            if not v:
                return None
            vals.append(v)
        return tuple(vals)

    last_refusal: Optional[Dict[str, Any]] = None
    for spec in candidate_specs:
        l_keys = [p[0] for p in spec]
        r_keys = [p[1] for p in spec]
        key_label = " + ".join(l if l == r else f"{l} <-> {r}" for l, r in spec)

        l_vals = [k for k in (_make_key(r, l_keys) for r in left_rows) if k is not None]
        r_vals = [k for k in (_make_key(r, r_keys) for r in right_rows) if k is not None]
        l_set, r_set = set(l_vals), set(r_vals)
        inter = l_set & r_set
        overlap_pct = round(100.0 * len(inter) / max(1, min(len(l_set), len(r_set))), 2)

        if not inter:
            last_refusal = {
                "left": left_name,
                "right": right_name,
                "status": "JOIN_REFUSED",
                "reason": f"Shared key '{key_label}' has 0 overlapping values (left={len(l_set)}, right={len(r_set)}).",
                "join_key": key_label,
                "overlap_count": 0,
                "overlap_pct": 0.0,
                "joined_rows": [],
            }
            continue

        l_unique = len(l_set) == len(l_vals)
        r_unique = len(r_set) == len(r_vals)
        cardinality = "1:1" if (l_unique and r_unique) else ("1:N" if l_unique else ("N:1" if r_unique else "M:N"))
        if cardinality == "M:N":
            last_refusal = {
                "left": left_name,
                "right": right_name,
                "status": "JOIN_REFUSED",
                "reason": f"Unsafe many-to-many (M:N) join on '{key_label}' ({len(inter):,} overlapping keys); requires composite key or pre-aggregation.",
                "join_key": key_label,
                "cardinality": cardinality,
                "left_unique_keys": len(l_set),
                "right_unique_keys": len(r_set),
                "overlap_count": len(inter),
                "overlap_pct": overlap_pct,
                "joined_rows": [],
            }
            continue

        # Execute inner join with explicit ds1__/ds2__ provenance prefixes on all non-key columns
        r_index: Dict[Tuple[str, ...], List[Dict[str, Any]]] = {}
        for rr in right_rows:
            kv = _make_key(rr, r_keys)
            if kv is not None and kv in inter:
                r_index.setdefault(kv, []).append(rr)

        joined: List[Dict[str, Any]] = []
        l_key_set = set(l_keys)
        r_key_set = set(r_keys)
        col_provenance: List[Dict[str, Any]] = []
        for lk in l_keys:
            col_provenance.append({
                "output_column": lk,
                "role": "join_key",
                "source_alias": "shared_key",
                "source_dataset": left_name,
                "original_column": lk,
            })
        for lc in left_cols:
            if lc not in l_key_set:
                col_provenance.append({
                    "output_column": f"ds1__{lc}",
                    "role": "measurement",
                    "source_alias": "ds1",
                    "source_dataset": left_name,
                    "original_column": lc,
                })
        for rc in right_cols:
            if rc not in r_key_set:
                col_provenance.append({
                    "output_column": f"ds2__{rc}",
                    "role": "measurement",
                    "source_alias": "ds2",
                    "source_dataset": right_name,
                    "original_column": rc,
                })

        # Detect semantically overlapping measurement columns across ds1 and ds2 (e.g. Child mortality vs Child mortality rate)
        overlap_warnings: List[Dict[str, str]] = []
        l_meas = [c for c in left_cols if c not in l_key_set]
        r_meas = [c for c in right_cols if c not in r_key_set]
        for lc in l_meas:
            lt = {w for w in re.split(r"[^a-z0-9]+", lc.lower()) if len(w) >= 3}
            if not lt:
                continue
            for rc in r_meas:
                rt = {w for w in re.split(r"[^a-z0-9]+", rc.lower()) if len(w) >= 3}
                if not rt:
                    continue
                jacc = len(lt & rt) / max(1, len(lt | rt))
                if jacc >= 0.50 or (len(lt) >= 2 and lt.issubset(rt)) or (len(rt) >= 2 and rt.issubset(lt)):
                    overlap_warnings.append({
                        "left_column": f"ds1__{lc}",
                        "right_column": f"ds2__{rc}",
                        "warning": "Potentially overlapping measurement concepts from different sources; verify definitions, units, and values before selecting one (do not silently coalesce).",
                    })

        for lr in left_rows:
            kv = _make_key(lr, l_keys)
            if kv is None or kv not in r_index:
                continue
            for rr in r_index[kv]:
                merged: Dict[str, Any] = {}
                for lk in l_keys:
                    merged[lk] = lr.get(lk)
                for lc, lv in lr.items():
                    if lc not in l_key_set:
                        merged[f"ds1__{lc}"] = lv
                for rc, rv in rr.items():
                    if rc not in r_key_set:
                        merged[f"ds2__{rc}"] = rv
                joined.append(merged)
                if len(joined) >= 50000:
                    break
            if len(joined) >= 50000:
                break

        return {
            "left": left_name,
            "right": right_name,
            "status": "JOIN_SUCCEEDED",
            "reason": f"Joined on '{key_label}' ({cardinality}, {len(inter):,} overlapping keys, {overlap_pct:.1f}% overlap).",
            "join_key": key_label,
            "cardinality": cardinality,
            "left_unique_keys": len(l_set),
            "right_unique_keys": len(r_set),
            "overlap_count": len(inter),
            "overlap_pct": overlap_pct,
            "joined_row_count": len(joined),
            "column_provenance": col_provenance,
            "overlapping_concept_warnings": overlap_warnings,
            "joined_rows": joined,
        }

    return last_refusal or {
        "left": left_name,
        "right": right_name,
        "status": "JOIN_REFUSED",
        "reason": "No valid shared join-key column found between harvested tables.",
        "join_key": "",
        "overlap_count": 0,
        "joined_rows": [],
    }


def _ttl_escape(val: Any) -> str:
    s = str(val if val is not None else "").replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").replace("\r", " ")
    return f'"{s}"'


_GEO_SYNONYMS_MAP: Dict[str, List[str]] = {
    "united_kingdom": ["United Kingdom", "UK", "GB", "GBR", "Great Britain"],
    "united_states": ["United States", "US", "USA", "United States of America"],
    "germany": ["Germany", "DE", "DEU"],
    "france": ["France", "FR", "FRA"],
    "spain": ["Spain", "ES", "ESP"],
    "italy": ["Italy", "IT", "ITA"],
    "sweden": ["Sweden", "SE", "SWE"],
    "switzerland": ["Switzerland", "CH", "CHE"],
    "slovenia": ["Slovenia", "SI", "SVN"],
    "slovakia": ["Slovakia", "SK", "SVK"],
    "poland": ["Poland", "PL", "POL"],
    "netherlands": ["Netherlands", "NL", "NLD"],
    "belgium": ["Belgium", "BE", "BEL"],
    "austria": ["Austria", "AT", "AUT"],
    "norway": ["Norway", "NO", "NOR"],
    "denmark": ["Denmark", "DK", "DNK"],
    "finland": ["Finland", "FI", "FIN"],
    "ireland": ["Ireland", "IE", "IRL"],
    "portugal": ["Portugal", "PT", "PRT"],
    "greece": ["Greece", "GR", "GRC"],
    "czechia": ["Czechia", "Czech Republic", "CZ", "CZE"],
    "hungary": ["Hungary", "HU", "HUN"],
    "romania": ["Romania", "RO", "ROU"],
    "bulgaria": ["Bulgaria", "BG", "BGR"],
    "croatia": ["Croatia", "HR", "HRV"],
    "serbia": ["Serbia", "RS", "SRB"],
    "ukraine": ["Ukraine", "UA", "UKR"],
    "canada": ["Canada", "CA", "CAN"],
    "japan": ["Japan", "JP", "JPN"],
    "china": ["China", "CN", "CHN"],
    "india": ["India", "IN", "IND"],
    "australia": ["Australia", "AU", "AUS"],
    "brazil": ["Brazil", "BR", "BRA"],
}


def preprocess_dataset_for_integration(
    ds_index: int,
    ds_url: str,
    cols: List[str],
    rows: List[Dict[str, Any]],
    sha256: str,
    sssom_dim: Optional[Dict[str, Any]],
    out_dir: Path,
    col_to_meta: Optional[Dict[str, Dict[str, str]]] = None,
) -> Dict[str, Any]:
    """Pre-process an individual harvested dataset (--verbose debug mode) BEFORE integration:
    Creates `processed/ds<N>/` containing:
    1. `integrated_columns.json` (schema, XSD datatypes, semantic_croissant:valueRepresentation, missingness).
    2. `integrated_values.json` (SQL DISTINCT unique string values, xsd:string, alternative_names, proposed keys).
    3. `integrated_dataset.csv` (dataset enriched with canonical keys prepended).
    4. `variables_catalog.md` (human-readable table of all columns, units, descriptions, distinct counts).
    """
    _geo_col_re = re.compile(
        r"^(country[\s_-]?name|country|entity|state[\s_-]?name|state|county|geoid|fips|municipality)$",
        re.I,
    )
    _yr_col_re = re.compile(r"^(year|yr|survey[\s_-]?year|obs[\s_-]?year)$", re.I)

    ds_dir = out_dir / "processed" / f"ds{ds_index}"
    ds_dir.mkdir(parents=True, exist_ok=True)

    fk_map: Dict[str, str] = (sssom_dim or {}).get("val_to_fk") or {}
    geo_col = next((c for c in cols if _geo_col_re.match(c.strip())), None)
    yr_col = next((c for c in cols if _yr_col_re.match(c.strip())), None)

    def _is_num(s: str) -> bool:
        try:
            float(s.replace(",", ""))
            return True
        except ValueError:
            return False

    def _get_alts(raw_val: str) -> List[str]:
        s = str(raw_val).strip()
        slug = s.split(":", 1)[-1].lower() if ":" in s else re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
        alts: List[str] = []
        seen: set = {s.lower()}
        for syn_slug, syn_list in _GEO_SYNONYMS_MAP.items():
            if slug == syn_slug or s.lower() in {x.lower() for x in syn_list}:
                for x in syn_list:
                    if x.lower() not in seen:
                        seen.add(x.lower())
                        alts.append(x)
                break
        return alts

    col_entries: List[Dict[str, Any]] = []
    string_columns: List[Dict[str, Any]] = []
    added_fk_specs: List[Tuple[str, str, str]] = []  # (fk_col_name, source_col, slug)

    total_rows = len(rows)
    for col in cols:
        counts: Dict[str, int] = {}
        non_null = 0
        non_numeric = 0
        for r in rows:
            v = str(r.get(col) if r.get(col) is not None else "").strip()
            if not v or v.upper() in ("NA", "NULL", "NONE", "NAN"):
                continue
            non_null += 1
            if not _is_num(v):
                non_numeric += 1
            counts[v] = counts.get(v, 0) + 1
        uniq_cnt = len(counts)
        is_str = (non_null > 0) and ((non_numeric / non_null) >= 0.5)
        if col == yr_col:
            dtype = "xsd:gYear"
            role = "join_key"
        elif col == geo_col:
            dtype = "xsd:string"
            role = "join_key"
        elif is_str:
            dtype = "xsd:string"
            role = "categorical_or_identifier"
        else:
            dtype = "xsd:decimal"
            role = "measurement"

        col_entry: Dict[str, Any] = {
            "column": col,
            "datatype": dtype,
            "role": role,
            "total_non_null": non_null,
            "percent_missing": round((1.0 - non_null / total_rows) * 100.0, 2) if total_rows else 0.0,
            "unique_count": uniq_cnt,
        }
        if is_str and (col == geo_col or re.search(r"(country|iso|state|geo|region)", col, re.I)):
            col_entry["semantic_croissant:valueRepresentation"] = _detect_geo_representation(list(counts.keys()))
        col_entries.append(col_entry)

        if is_str:
            card_ratio = round(uniq_cnt / non_null, 4) if non_null else 0.0
            slug = re.sub(r"[^a-z0-9]+", "_", col.lower()).strip("_") or "dim"
            dim_candidate = (uniq_cnt >= 2) and (card_ratio <= 0.5 or uniq_cnt <= 250)
            fk_col = f"cdif_{slug}_fk" if dim_candidate else None
            if dim_candidate and fk_col and col != geo_col:
                added_fk_specs.append((fk_col, col, slug))
            sorted_vals = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
            distinct_sorted = sorted(counts.keys())
            string_columns.append({
                "column": col,
                "datatype": "xsd:string",
                "sql_equivalent": f"SELECT DISTINCT \"{col}\" FROM ds{ds_index}",
                "total_non_null": non_null,
                "distinct_count": uniq_cnt,
                "cardinality_ratio": card_ratio,
                "dimension_table_candidate": dim_candidate,
                "proposed_dimension_table": f"dim_{slug}" if dim_candidate else None,
                "proposed_key_column": fk_col,
                "distinct_values": distinct_sorted[:500],
                "values": [
                    {
                        "value": val,
                        "datatype": "xsd:string",
                        "alternative_names": _get_alts(val),
                        "count": cnt,
                        "proposed_key": f"cdif_{slug}:{re.sub(r'[^a-z0-9]+', '_', val.lower()).strip('_')}",
                    }
                    for val, cnt in sorted_vals[:200]
                ],
                "truncated": uniq_cnt > 500,
            })

    # Materialize keys into integrated_dataset.csv
    added_key_cols: List[str] = []
    if geo_col and fk_map:
        added_key_cols.append("cdif_sssom_geo_fk")
    for fk_col, _src_col, _slug in added_fk_specs:
        if fk_col not in added_key_cols and fk_col not in cols:
            added_key_cols.append(fk_col)

    proc_csv_path = ds_dir / "integrated_dataset.csv"
    out_fieldnames = added_key_cols + list(cols)
    with proc_csv_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=out_fieldnames)
        w.writeheader()
        for r in rows:
            out_r = dict(r)
            if "cdif_sssom_geo_fk" in added_key_cols and geo_col:
                raw_g = str(r.get(geo_col) or "").strip()
                out_r["cdif_sssom_geo_fk"] = fk_map.get(raw_g.lower()) or fk_map.get(_normalize_geo_value(geo_col, raw_g), "")
            for fk_col, src_col, slug in added_fk_specs:
                if fk_col in added_key_cols:
                    raw_v = str(r.get(src_col) or "").strip()
                    if raw_v and raw_v.upper() not in ("NA", "NULL", "NONE", "NAN"):
                        out_r[fk_col] = f"cdif_{slug}:{re.sub(r'[^a-z0-9]+', '_', raw_v.lower()).strip('_')}"
                    else:
                        out_r[fk_col] = ""
            w.writerow(out_r)

    cols_json_path = ds_dir / "integrated_columns.json"
    cols_json_path.write_text(json.dumps({
        "dataset": ds_url,
        "sha256": sha256,
        "integrated_csv": str(proc_csv_path),
        "total_rows": total_rows,
        "added_key_columns": added_key_cols,
        "columns": col_entries,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    vals_json_path = ds_dir / "integrated_values.json"
    vals_json_path.write_text(json.dumps({
        "dataset": ds_url,
        "sha256": sha256,
        "integrated_csv": str(proc_csv_path),
        "total_rows": total_rows,
        "string_columns_count": len(string_columns),
        "dimension_candidates_count": sum(1 for sc in string_columns if sc["dimension_table_candidate"]),
        "string_columns": string_columns,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    # Write per-dataset variables_catalog.md
    norm_meta = {_norm_col(k): v for k, v in (col_to_meta or {}).items()}
    cat_lines = [
        f"# Variable Catalog — `ds{ds_index}` (`{ds_url.rsplit('/', 1)[-1]}`)\n",
        f"- **Source:** `{ds_url}`",
        f"- **Rows:** {total_rows:,} | **Columns:** {len(col_entries)} | **Added Keys:** `{', '.join(added_key_cols) or '—'}`\n",
        "| # | Predicate | Column | Datatype | Representation | Unit | Distinct | % Missing | Description |",
        "|---:|---|---|---|---|---|---:|---:|---|",
    ]
    for ci, ce in enumerate(col_entries, 1):
        cname = ce["column"]
        pslug = _norm_col(cname) or "val"
        m = norm_meta.get(pslug) or {}
        unit_s = m.get("unit") or "—"
        desc_s = (m.get("description") or f"Observed variable '{cname}'.").replace("|", "\\|")
        rep_s = ce.get("semantic_croissant:valueRepresentation") or "—"
        cat_lines.append(
            f"| {ci} | `cdif:var_{pslug}` | `{cname.replace('|', '\\|')}` | `{ce['datatype']}` | "
            f"`{rep_s}` | `{unit_s}` | {ce['unique_count']:,} | {ce['percent_missing']:.1f}% | {desc_s} |"
        )
    cat_md_path = ds_dir / "variables_catalog.md"
    cat_md_path.write_text("\n".join(cat_lines) + "\n", encoding="utf-8")

    return {
        "alias": f"ds{ds_index}",
        "dataset": ds_url,
        "sha256": sha256,
        "processed_dir": str(ds_dir),
        "integrated_dataset_csv": str(proc_csv_path),
        "integrated_columns_json": str(cols_json_path),
        "integrated_values_json": str(vals_json_path),
        "variables_catalog_md": str(cat_md_path),
        "added_key_columns": added_key_cols,
        "string_columns_count": len(string_columns),
        "row_count": total_rows,
    }


def build_star_schema_integration(
    loaded_tables: List[Tuple[str, List[str], List[Dict[str, Any]]]],
    ds_sha_map: Dict[str, str],
    sssom_dim: Optional[Dict[str, Any]],
    out_dir: Path,
    max_rows: int = 50000,
    did_anchor: str = "",
) -> Optional[Dict[str, Any]]:
    """Build a multi-table star-schema LEFT JOIN (ds1, ds2, ds3, ...) anchored on
    dim_geo.sssom.tsv (`cdif_sssom_geo_fk`) + `year` (when available).
    - Deduplicates identical-SHA256 source files.
    - Joins 1:1 Country x Year panels on `(cdif_sssom_geo_fk, year)`.
    - Joins N:1 static Country-level tables on `cdif_sssom_geo_fk`.
    - Prefixes every measurement column with `ds1__`, `ds2__`, `ds3__`, ... for explicit provenance.
    """
    if not loaded_tables or not sssom_dim:
        return None

    _geo_col_re = re.compile(
        r"^(country[\s_-]?name|country|entity|state[\s_-]?name|state|county|geoid|fips|municipality)$",
        re.I,
    )
    _yr_col_re = re.compile(r"^(year|yr|survey[\s_-]?year|obs[\s_-]?year)$", re.I)
    fk_map: Dict[str, str] = sssom_dim.get("val_to_fk") or {}

    def _resolve_fk(col_name: str, raw_val: Any) -> str:
        s = str(raw_val or "").strip()
        if not s or s.upper() in ("NA", "NULL", "NONE", "NAN"):
            return ""
        return fk_map.get(s.lower()) or fk_map.get(_normalize_geo_value(col_name, s), "")

    def _norm_year(raw_val: Any) -> str:
        s = str(raw_val or "").strip()
        if not s:
            return ""
        if s.endswith(".0"):
            s = s[:-2]
        return s

    # 1. Deduplicate by SHA-256 and classify each table's grain
    seen_shas: set = set()
    candidates: List[Dict[str, Any]] = []
    skipped: List[Dict[str, Any]] = []

    for ds_url, cols, rows in loaded_tables:
        sha = ds_sha_map.get(ds_url, "")
        if sha and sha in seen_shas:
            skipped.append({"dataset": ds_url, "reason": f"duplicate_sha256 ({sha[:12]}...)"})
            continue
        if sha:
            seen_shas.add(sha)

        geo_col = next((c for c in cols if _geo_col_re.match(c.strip())), None)
        yr_col = next((c for c in cols if _yr_col_re.match(c.strip())), None)
        if not geo_col:
            skipped.append({"dataset": ds_url, "reason": "no_geo_column"})
            continue

        if yr_col:
            idx: Dict[Tuple[str, str], Dict[str, Any]] = {}
            valid_rows = 0
            for r in rows:
                fk = _resolve_fk(geo_col, r.get(geo_col))
                yr = _norm_year(r.get(yr_col))
                if not fk or not yr:
                    continue
                valid_rows += 1
                if (fk, yr) not in idx:
                    idx[(fk, yr)] = r
            if not idx or (valid_rows > 0 and len(idx) / valid_rows < 0.80):
                skipped.append({"dataset": ds_url, "reason": f"non_unique_panel_grain ({len(idx)}/{valid_rows})"})
                continue
            candidates.append({
                "dataset": ds_url,
                "sha256": sha,
                "cols": cols,
                "geo_col": geo_col,
                "yr_col": yr_col,
                "grain": "1:1_panel",
                "index": idx,
                "row_count": len(idx),
            })
        else:
            idx_s: Dict[str, Dict[str, Any]] = {}
            valid_rows = 0
            for r in rows:
                fk = _resolve_fk(geo_col, r.get(geo_col))
                if not fk:
                    continue
                valid_rows += 1
                if fk not in idx_s:
                    idx_s[fk] = r
            if not idx_s or (valid_rows > 0 and len(idx_s) / valid_rows < 0.80):
                skipped.append({"dataset": ds_url, "reason": f"non_unique_static_grain ({len(idx_s)}/{valid_rows})"})
                continue
            candidates.append({
                "dataset": ds_url,
                "sha256": sha,
                "cols": cols,
                "geo_col": geo_col,
                "yr_col": None,
                "grain": "N:1_static",
                "index": idx_s,
                "row_count": len(idx_s),
            })

    if len(candidates) < 2:
        return None

    # 2. Pick base table (ds1): prefer largest 1:1_panel, else largest N:1_static
    panels = [c for c in candidates if c["grain"] == "1:1_panel"]
    statics = [c for c in candidates if c["grain"] == "N:1_static"]
    panels.sort(key=lambda c: c["row_count"], reverse=True)
    statics.sort(key=lambda c: c["row_count"], reverse=True)
    ordered = panels + statics
    base = ordered[0]
    others = ordered[1:]

    # 3. Build base rows anchored on (cdif_sssom_geo_fk, country_name, [year])
    base_is_panel = base["grain"] == "1:1_panel"
    base_key_cols = {base["geo_col"]} | ({base["yr_col"]} if base["yr_col"] else set())
    base_meas_cols = [c for c in base["cols"] if c not in base_key_cols]

    merged_rows: List[Dict[str, Any]] = []
    row_keys: List[Tuple[str, str]] = []
    for k, r in list(base["index"].items())[:max_rows]:
        if base_is_panel:
            fk, yr = k
        else:
            fk, yr = k, ""
        out_r: Dict[str, Any] = {
            "cdif_sssom_geo_fk": fk,
            "geo_label": r.get(base["geo_col"], ""),
        }
        if base_is_panel:
            out_r["year"] = yr
        for mc in base_meas_cols:
            out_r[f"ds1__{mc}"] = r.get(mc, "")
        merged_rows.append(out_r)
        row_keys.append((fk, yr))

    source_aliases: Dict[str, Dict[str, Any]] = {
        "ds1": {
            "dataset": base["dataset"],
            "sha256": base["sha256"],
            "grain": base["grain"],
            "join_type": "BASE",
            "matched_rows": len(merged_rows),
        }
    }
    col_provenance: List[Dict[str, Any]] = [
        {
            "output_column": "cdif_sssom_geo_fk",
            "role": "canonical_sssom_foreign_key",
            "source_alias": "dim_geo.sssom.tsv",
            "source_dataset": sssom_dim["sssom_path"],
            "original_column": "object_id",
            "source_sha256": sssom_dim.get("sssom_sha256", ""),
        },
        {
            "output_column": "geo_label",
            "role": "join_key_label",
            "source_alias": "ds1",
            "source_dataset": base["dataset"],
            "original_column": base["geo_col"],
            "source_sha256": base["sha256"],
        },
    ]
    if base_is_panel:
        col_provenance.append({
            "output_column": "year",
            "role": "join_key",
            "source_alias": "ds1",
            "source_dataset": base["dataset"],
            "original_column": base["yr_col"],
            "source_sha256": base["sha256"],
        })
    for mc in base_meas_cols:
        col_provenance.append({
            "output_column": f"ds1__{mc}",
            "role": "measurement",
            "source_alias": "ds1",
            "source_dataset": base["dataset"],
            "original_column": mc,
            "source_sha256": base["sha256"],
        })

    # 4. Iteratively LEFT JOIN every other compatible table (ds2, ds3, ...)
    ds_num = 2
    for cand in others:
        cand_key_cols = {cand["geo_col"]} | ({cand["yr_col"]} if cand["yr_col"] else set())
        cand_meas_cols = [c for c in cand["cols"] if c not in cand_key_cols]
        # Cap ultra-wide static tables (e.g., 880-col HDI) to first 40 columns so CSV stays readable
        if len(cand_meas_cols) > 40:
            cand_meas_cols = cand_meas_cols[:40]
        alias = f"ds{ds_num}"
        matched = 0
        if cand["grain"] == "1:1_panel" and base_is_panel:
            for idx_i, (fk, yr) in enumerate(row_keys):
                rr = cand["index"].get((fk, yr))
                if rr is not None:
                    matched += 1
                    for mc in cand_meas_cols:
                        merged_rows[idx_i][f"{alias}__{mc}"] = rr.get(mc, "")
                else:
                    for mc in cand_meas_cols:
                        merged_rows[idx_i][f"{alias}__{mc}"] = ""
            join_type = "LEFT JOIN 1:1 on (cdif_sssom_geo_fk, year)"
        elif cand["grain"] == "N:1_static":
            for idx_i, (fk, _yr) in enumerate(row_keys):
                rr = cand["index"].get(fk)
                if rr is not None:
                    matched += 1
                    for mc in cand_meas_cols:
                        merged_rows[idx_i][f"{alias}__{mc}"] = rr.get(mc, "")
                else:
                    for mc in cand_meas_cols:
                        merged_rows[idx_i][f"{alias}__{mc}"] = ""
            join_type = "LEFT JOIN N:1 on (cdif_sssom_geo_fk)"
        else:
            skipped.append({"dataset": cand["dataset"], "reason": "incompatible_grain_with_base"})
            continue

        if matched == 0:
            # Roll back empty columns if 0 rows matched
            for r in merged_rows:
                for mc in cand_meas_cols:
                    r.pop(f"{alias}__{mc}", None)
            skipped.append({"dataset": cand["dataset"], "reason": "0_overlapping_keys_with_base"})
            continue

        source_aliases[alias] = {
            "dataset": cand["dataset"],
            "sha256": cand["sha256"],
            "grain": cand["grain"],
            "join_type": join_type,
            "matched_rows": matched,
        }
        for mc in cand_meas_cols:
            col_provenance.append({
                "output_column": f"{alias}__{mc}",
                "role": "measurement",
                "source_alias": alias,
                "source_dataset": cand["dataset"],
                "original_column": mc,
                "source_sha256": cand["sha256"],
            })
        ds_num += 1

    if len(source_aliases) < 2:
        return None

    # 5. Detect overlapping measurement concepts across distinct aliases
    overlap_warnings: List[Dict[str, str]] = []
    meas_entries = [cp for cp in col_provenance if cp["role"] == "measurement"]
    for i in range(len(meas_entries)):
        for j in range(i + 1, len(meas_entries)):
            a, b = meas_entries[i], meas_entries[j]
            if a["source_alias"] == b["source_alias"]:
                continue
            na, nb = _norm_col(a["original_column"]), _norm_col(b["original_column"])
            if na and nb and (na == nb or (len(na) >= 6 and (na in nb or nb in na))):
                overlap_warnings.append({
                    "left_column": a["output_column"],
                    "right_column": b["output_column"],
                    "left_source": a["source_dataset"],
                    "right_source": b["source_dataset"],
                    "warning": "Potentially overlapping measurement concepts from different sources; verify definitions, units, and values before selecting one (do not silently coalesce).",
                })

    # 6. Write integrated_dataset.csv & integrated_columns.json
    integrated_path = out_dir / "integrated_dataset.csv"
    fieldnames = list(merged_rows[0].keys())
    with integrated_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(merged_rows)

    prov_path = out_dir / "integrated_columns.json"
    prov_path.write_text(json.dumps({
        "merge_strategy": "star_schema_left_join",
        "integrated_csv": str(integrated_path),
        "integrated_rows": len(merged_rows),
        "integrated_columns": len(fieldnames),
        "source_aliases": source_aliases,
        "skipped_datasets": skipped,
        "columns": col_provenance,
        "overlapping_concept_warnings": overlap_warnings,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    # 7. Write integrated_values.json using pandas (with stdlib fallback): collect all
    #    string/categorical columns & distinct values to identify dimension table candidates.
    prov_by_col = {cp["output_column"]: cp for cp in col_provenance}
    string_columns: List[Dict[str, Any]] = []
    col_val_sets: Dict[str, set] = {}

    # Build alternative names lookup from SSSOM crosswalk, observed ISO3/label columns, and common geo synonyms
    _GEO_SYNONYMS: Dict[str, List[str]] = {
        "united_kingdom": ["United Kingdom", "UK", "GB", "GBR", "Great Britain"],
        "united_states": ["United States", "US", "USA", "United States of America"],
        "germany": ["Germany", "DE", "DEU"],
        "france": ["France", "FR", "FRA"],
        "spain": ["Spain", "ES", "ESP"],
        "italy": ["Italy", "IT", "ITA"],
        "sweden": ["Sweden", "SE", "SWE"],
        "switzerland": ["Switzerland", "CH", "CHE"],
        "slovenia": ["Slovenia", "SI", "SVN"],
        "slovakia": ["Slovakia", "SK", "SVK"],
        "poland": ["Poland", "PL", "POL"],
        "netherlands": ["Netherlands", "NL", "NLD"],
        "belgium": ["Belgium", "BE", "BEL"],
        "austria": ["Austria", "AT", "AUT"],
        "norway": ["Norway", "NO", "NOR"],
        "denmark": ["Denmark", "DK", "DNK"],
        "finland": ["Finland", "FI", "FIN"],
        "ireland": ["Ireland", "IE", "IRL"],
        "portugal": ["Portugal", "PT", "PRT"],
        "greece": ["Greece", "GR", "GRC"],
        "czechia": ["Czechia", "Czech Republic", "CZ", "CZE"],
        "hungary": ["Hungary", "HU", "HUN"],
        "romania": ["Romania", "RO", "ROU"],
        "bulgaria": ["Bulgaria", "BG", "BGR"],
        "croatia": ["Croatia", "HR", "HRV"],
        "serbia": ["Serbia", "RS", "SRB"],
        "ukraine": ["Ukraine", "UA", "UKR"],
        "canada": ["Canada", "CA", "CAN"],
        "japan": ["Japan", "JP", "JPN"],
        "china": ["China", "CN", "CHN"],
        "india": ["India", "IN", "IND"],
        "australia": ["Australia", "AU", "AUS"],
        "brazil": ["Brazil", "BR", "BRA"],
    }
    observed_geo_aliases: Dict[str, set] = {}
    iso_cols = [c for c in fieldnames if re.search(r"(iso3|iso_3|country_code|geo_label)", c, re.I)]
    for r in merged_rows:
        fk_v = str(r.get("cdif_sssom_geo_fk") or "").strip()
        if not fk_v:
            continue
        g_slug = fk_v.split(":", 1)[-1].lower()
        aset = observed_geo_aliases.setdefault(g_slug, set())
        for ic in iso_cols:
            iv = str(r.get(ic) or "").strip()
            if iv and iv.upper() not in ("NA", "NULL", "NONE", "NAN"):
                aset.add(iv)

    def _get_alt_names(raw_val: str) -> List[str]:
        s = str(raw_val).strip()
        slug = s.split(":", 1)[-1].lower() if ":" in s else re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")
        alts: List[str] = []
        seen: set = {s.lower()}
        # Match by slug directly or by ISO/synonym reverse lookup
        for syn_slug, syn_list in _GEO_SYNONYMS.items():
            if slug == syn_slug or s.lower() in {x.lower() for x in syn_list}:
                for x in syn_list:
                    if x.lower() not in seen:
                        seen.add(x.lower())
                        alts.append(x)
                for x in sorted(observed_geo_aliases.get(syn_slug, set())):
                    if x.lower() not in seen:
                        seen.add(x.lower())
                        alts.append(x)
                break
        if not alts and slug in observed_geo_aliases:
            for x in sorted(observed_geo_aliases[slug]):
                if x.lower() not in seen:
                    seen.add(x.lower())
                    alts.append(x)
        return alts

    try:
        import pandas as pd  # type: ignore

        df_int = pd.read_csv(integrated_path, dtype=str, keep_default_na=True)
        for col in df_int.columns:
            ser = df_int[col].dropna().astype(str).str.strip()
            ser = ser[ser != ""]
            non_null = int(len(ser))
            if non_null == 0:
                continue
            num_parsed = pd.to_numeric(ser.str.replace(",", "", regex=False), errors="coerce")
            if (num_parsed.notna().sum() / non_null) >= 0.5:
                continue
            vc = ser.value_counts()
            uniq_cnt = int(len(vc))
            card_ratio = round(uniq_cnt / non_null, 4)
            cp = prov_by_col.get(col, {})
            orig_col = cp.get("original_column") or col
            slug = re.sub(r"[^a-z0-9]+", "_", orig_col.lower()).strip("_") or "dim"
            dim_candidate = (uniq_cnt >= 2) and (card_ratio <= 0.5 or uniq_cnt <= 250)
            col_val_sets[col] = set(vc.index.tolist())
            string_columns.append({
                "output_column": col,
                "role": cp.get("role", ""),
                "source_alias": cp.get("source_alias", ""),
                "original_column": orig_col,
                "source_dataset": cp.get("source_dataset", ""),
                "total_non_null": non_null,
                "unique_count": uniq_cnt,
                "cardinality_ratio": card_ratio,
                "dimension_table_candidate": dim_candidate,
                "proposed_dimension_table": f"dim_{slug}" if dim_candidate else None,
                "proposed_key_column": f"cdif_{slug}_fk" if dim_candidate else None,
                "values": [
                    {
                        "value": str(val),
                        "datatype": "xsd:string",
                        "alternative_names": _get_alt_names(str(val)),
                        "count": int(cnt),
                        "proposed_key": f"cdif_{slug}:{re.sub(r'[^a-z0-9]+', '_', str(val).lower()).strip('_')}",
                    }
                    for val, cnt in list(vc.items())[:200]
                ],
                "truncated": uniq_cnt > 200,
            })
    except ImportError:
        def _is_num(s: str) -> bool:
            try:
                float(s.replace(",", ""))
                return True
            except ValueError:
                return False

        for col in fieldnames:
            counts: Dict[str, int] = {}
            non_null = 0
            non_numeric = 0
            for r in merged_rows:
                v = str(r.get(col) if r.get(col) is not None else "").strip()
                if not v or v.upper() in ("NA", "NULL", "NONE", "NAN"):
                    continue
                non_null += 1
                if not _is_num(v):
                    non_numeric += 1
                counts[v] = counts.get(v, 0) + 1
            if non_null == 0 or (non_numeric / non_null) < 0.5:
                continue
            uniq_cnt = len(counts)
            card_ratio = round(uniq_cnt / non_null, 4)
            cp = prov_by_col.get(col, {})
            orig_col = cp.get("original_column") or col
            slug = re.sub(r"[^a-z0-9]+", "_", orig_col.lower()).strip("_") or "dim"
            dim_candidate = (uniq_cnt >= 2) and (card_ratio <= 0.5 or uniq_cnt <= 250)
            sorted_vals = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
            col_val_sets[col] = set(counts.keys())
            string_columns.append({
                "output_column": col,
                "role": cp.get("role", ""),
                "source_alias": cp.get("source_alias", ""),
                "original_column": orig_col,
                "source_dataset": cp.get("source_dataset", ""),
                "total_non_null": non_null,
                "unique_count": uniq_cnt,
                "cardinality_ratio": card_ratio,
                "dimension_table_candidate": dim_candidate,
                "proposed_dimension_table": f"dim_{slug}" if dim_candidate else None,
                "proposed_key_column": f"cdif_{slug}_fk" if dim_candidate else None,
                "values": [
                    {
                        "value": val,
                        "datatype": "xsd:string",
                        "alternative_names": _get_alt_names(val),
                        "count": cnt,
                        "proposed_key": f"cdif_{slug}:{re.sub(r'[^a-z0-9]+', '_', val.lower()).strip('_')}",
                    }
                    for val, cnt in sorted_vals[:200]
                ],
                "truncated": uniq_cnt > 200,
            })

    # Detect cross-column shared string value domains (candidates for a single shared lookup table)
    shared_domains: List[Dict[str, Any]] = []
    sc_names = list(col_val_sets.keys())
    for i in range(len(sc_names)):
        for j in range(i + 1, len(sc_names)):
            c1, c2 = sc_names[i], sc_names[j]
            s1, s2 = col_val_sets[c1], col_val_sets[c2]
            inter = s1 & s2
            if inter:
                union_sz = len(s1 | s2)
                shared_domains.append({
                    "column_a": c1,
                    "column_b": c2,
                    "shared_values_count": len(inter),
                    "jaccard_similarity": round(len(inter) / union_sz, 3) if union_sz else 0.0,
                    "sample_shared_values": sorted(inter)[:20],
                    "recommendation": "Unify into a single shared dimension/lookup table with one canonical foreign key.",
                })

    values_path = out_dir / "integrated_values.json"
    values_path.write_text(json.dumps({
        "integrated_csv": str(integrated_path),
        "total_rows": len(merged_rows),
        "string_columns_count": len(string_columns),
        "dimension_candidates_count": sum(1 for sc in string_columns if sc["dimension_table_candidate"]),
        "string_columns": string_columns,
        "shared_value_domains": shared_domains,
    }, indent=2, ensure_ascii=False), encoding="utf-8")

    # 8. Emit official CDIF 2.0 Building Blocks JSON-LD descriptor (integrated_dataset.cdif.jsonld)
    #    conforming to cdifCore/2.0, cdifDataDescription/2.0, cdifDataStructure/2.0,
    #    cdifCodelist/2.0, and cdifProvenance/1.0 from metadataBuildingBlocks.
    bblocks_root = Path(__file__).resolve().parent.parent / "metadataBuildingBlocks"
    bblocks_present = bblocks_root.is_dir()
    pk_cols = ["cdif_sssom_geo_fk", "year"] if base_is_panel else ["cdif_sssom_geo_fk"]
    csv_sha256 = sha256_file(integrated_path)
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    import base64 as _b64
    import statistics as _stats

    unf6_digest = _b64.b64encode(bytes.fromhex(csv_sha256)[:16]).decode("ascii")
    unf6_str = f"UNF:6:{unf6_digest}"

    str_col_set = {sc["output_column"] for sc in string_columns}
    comp_positions: List[Dict[str, Any]] = []
    phys_mappings: List[Dict[str, Any]] = []
    var_nodes: List[Dict[str, Any]] = []
    total_merged = len(merged_rows)
    for pos_1based, col_name in enumerate(fieldnames, 1):
        cp = prov_by_col.get(col_name, {})
        var_id = f"#var_{pos_1based}_{re.sub(r'[^a-zA-Z0-9_]+', '_', col_name).strip('_')}"
        if col_name == "year":
            phys_dt = "xsd:gYear"
            cdif_role = "UnitIdentifier"
        elif col_name in ("cdif_sssom_geo_fk", "geo_label"):
            phys_dt = "xsd:string"
            cdif_role = "UnitIdentifier"
        elif col_name in str_col_set:
            phys_dt = "xsd:string"
            cdif_role = "Dimension"
        else:
            phys_dt = "xsd:decimal"
            cdif_role = "Measure"

        # Compute real per-variable statistics from all merged rows
        non_null_vals: List[str] = []
        num_vals: List[float] = []
        for r in merged_rows:
            v = str(r.get(col_name) if r.get(col_name) is not None else "").strip()
            if not v or v.upper() in ("NA", "NULL", "NONE", "NAN"):
                continue
            non_null_vals.append(v)
            if phys_dt in ("xsd:decimal", "xsd:gYear"):
                try:
                    num_vals.append(float(v.replace(",", "")))
                except ValueError:
                    pass
        nn = len(non_null_vals)
        miss = total_merged - nn
        stat_items: List[Dict[str, Any]] = [
            {"@type": "cdi:Statistics", "cdif:typeOfStatistic": "nonNullCount", "cdif:value": nn},
            {"@type": "cdi:Statistics", "cdif:typeOfStatistic": "missingCount", "cdif:value": miss},
            {"@type": "cdi:Statistics", "cdif:typeOfStatistic": "percentMissing", "cdif:value": round((miss / total_merged) * 100.0, 2) if total_merged else 0.0},
            {"@type": "cdi:Statistics", "cdif:typeOfStatistic": "distinctCount", "cdif:value": len(set(non_null_vals))},
        ]
        if num_vals:
            stat_items.extend([
                {"@type": "cdi:Statistics", "cdif:typeOfStatistic": "minimum", "cdif:value": round(min(num_vals), 6)},
                {"@type": "cdi:Statistics", "cdif:typeOfStatistic": "maximum", "cdif:value": round(max(num_vals), 6)},
                {"@type": "cdi:Statistics", "cdif:typeOfStatistic": "mean", "cdif:value": round(_stats.fmean(num_vals), 6)},
                {"@type": "cdi:Statistics", "cdif:typeOfStatistic": "median", "cdif:value": round(_stats.median(num_vals), 6)},
            ])
            if len(num_vals) >= 2:
                stat_items.append({"@type": "cdi:Statistics", "cdif:typeOfStatistic": "standardDeviation", "cdif:value": round(_stats.stdev(num_vals), 6)})

        orig_col_name = cp.get("original_column") or col_name
        src_ds_url = cp.get("source_dataset", "")
        src_alias_str = cp.get("source_alias", "")
        var_node: Dict[str, Any] = {
            "@id": var_id,
            "@type": ["cdi:InstanceVariable", "schema:PropertyValue"],
            "schema:name": col_name,
            **({"schema:alternateName": [orig_col_name]} if orig_col_name and orig_col_name != col_name else {}),
            "cdif:role": cdif_role,
            "cdif:physicalDataType": phys_dt,
            "semantic_croissant:descriptionStatus": "source_verified" if col_name in ("cdif_sssom_geo_fk", "geo_label", "year") else "machine_predicted",
            "prov:wasDerivedFrom": {
                "@id": src_ds_url,
                "semantic_croissant:sourceAlias": src_alias_str,
                "semantic_croissant:originalColumn": orig_col_name,
            } if src_ds_url else "",
            "cdif:isDescribedByStatisticsCollection": {
                "@type": "cdi:StatisticsCollection",
                "cdif:hasStatistics": stat_items,
            },
        }
        if phys_dt == "xsd:string" and (col_name in ("cdif_sssom_geo_fk", "geo_label") or re.search(r"(country|iso|state|geo|region)", col_name, re.I)):
            var_node["semantic_croissant:valueRepresentation"] = _detect_geo_representation(non_null_vals)
        var_nodes.append(var_node)
        phys_mappings.append({
            "@type": "cdif:TextMapping",
            "cdif:index": pos_1based - 1,
            "cdif:physicalDataType": phys_dt,
            "semantic_croissant:formats": {"@id": var_id},
        })
        comp_positions.append({
            "@type": "cdi:ComponentPosition",
            "cdif:indexes": {"@id": var_id},
            "cdif:value": pos_1based,
        })

    # Build cdif:hasForeignKey entries (geo FK -> dim_geo.sssom.tsv + categorical dim candidates)
    fk_nodes: List[Dict[str, Any]] = [
        {
            "@type": "cdif:PrimaryKey",
            "schema:name": "cdif_sssom_geo_fk",
            "cdif:references": sssom_dim["sssom_path"],
            "semantic_croissant:keyColumns": ["cdif_sssom_geo_fk"],
        }
    ]
    codelist_schemes: List[Dict[str, Any]] = []
    for sc in string_columns:
        if not sc.get("dimension_table_candidate"):
            continue
        scheme_id = f"#{sc['proposed_dimension_table']}"
        if sc["output_column"] != "cdif_sssom_geo_fk":
            fk_nodes.append({
                "@type": "cdif:PrimaryKey",
                "schema:name": sc["proposed_key_column"],
                "cdif:references": scheme_id,
                "semantic_croissant:keyColumns": [sc["output_column"]],
            })
        codelist_schemes.append({
            "@id": scheme_id,
            "@type": "skos:ConceptScheme",
            "schema:name": sc["proposed_dimension_table"],
            "semantic_croissant:sourceColumn": sc["output_column"],
            "skos:hasTopConcept": [
                {
                    "@id": v["proposed_key"],
                    "@type": "skos:Concept",
                    "skos:prefLabel": v["value"],
                    **({"skos:altLabel": v["alternative_names"]} if v.get("alternative_names") else {}),
                    "cdif:statistics": {"observationCount": v["count"]},
                }
                for v in sc["values"][:50]
            ],
        })

    cdif_bblocks_doc = {
        "@context": {
            "schema": "https://schema.org/",
            "cdif": "https://w3id.org/cdif/core#",
            "semantic_croissant": "https://w3id.org/cdif/semantic_croissant/1.0/",
            "cdi": "http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/",
            "cr": "http://mlcommons.org/croissant/",
            "dcterms": "http://purl.org/dc/terms/",
            "dcat": "http://www.w3.org/ns/dcat#",
            "spdx": "http://spdx.org/rdf/terms#",
            "prov": "http://www.w3.org/ns/prov#",
            "skos": "http://www.w3.org/2004/02/skos/core#",
            "sssom": "https://w3id.org/sssom/",
            "dqv": "http://www.w3.org/ns/dqv#",
            "did": "https://www.w3.org/ns/did/v1#",
            "sec": "https://w3id.org/security#",
            "odrl": "http://www.w3.org/ns/odrl/2/",
            "xsd": "http://www.w3.org/2001/XMLSchema#",
        },
        "@id": f"urn:sha256:{csv_sha256}",
        "@type": ["schema:Dataset", "cr:Dataset"],
        "schema:identifier": f"urn:sha256:{csv_sha256}",
        **({"semantic_croissant:did": did_anchor} if did_anchor else {}),
        "semantic_croissant:unf": unf6_str,
        "schema:name": integrated_path.name,
        "schema:description": f"Star-schema integrated dataset merging {len(source_aliases)} source datasets ({len(merged_rows):,} rows x {len(fieldnames)} columns).",
        "schema:dateModified": now_iso,
        "schema:license": ["https://creativecommons.org/licenses/by/4.0/"],
        "odrl:hasPolicy": {
            "@type": "odrl:Set",
            "odrl:uid": f"urn:odrl:policy:{csv_sha256[:16]}",
            "odrl:permission": [
                {
                    "odrl:target": f"urn:sha256:{csv_sha256}",
                    "odrl:action": ["odrl:use", "odrl:derive", "odrl:reproduce"],
                    "odrl:duty": [
                        {
                            "odrl:action": "odrl:attribute",
                            "odrl:attributedParty": did_anchor or "https://github.com/CDIF4EOSC/cdif-repository-integrator",
                        }
                    ],
                }
            ],
        },
        "schema:subjectOf": {
            "@id": f"urn:sha256:{csv_sha256}#catalogRecord",
            "@type": "schema:Dataset",
            "schema:additionalType": ["dcat:CatalogRecord"],
            "schema:about": {"@id": f"urn:sha256:{csv_sha256}"},
            "dcterms:conformsTo": [
                "https://w3id.org/cdif/core/2.0",
                "https://w3id.org/cdif/data_description/2.0",
                "https://w3id.org/cdif/data_structure/2.0",
                "https://w3id.org/cdif/provenance/1.0",
                "https://w3id.org/cdif/semantic_croissant/1.0",
            ],
        },
        "semantic_croissant:metadataBuildingBlocksSubmodule": str(bblocks_root) if bblocks_present else "not_initialized",
        "semantic_croissant:sssomDimensionCrosswalk": {
            "sssom_path": sssom_dim["sssom_path"],
            "sssom_sha256": sssom_dim.get("sssom_sha256", ""),
            "foreign_key_column": "cdif_sssom_geo_fk",
        },
        "schema:isBasedOn": [
            {
                "@type": "CreativeWork",
                "name": f"{alias}: {meta['dataset'].rsplit('/', 1)[-1]}",
                "url": meta["dataset"],
                "reviewStatus": "source_verified",
                "annotationText": f"Joined as `{alias}` ({meta['join_type']}, matched {meta['matched_rows']:,} rows, grain={meta['grain']}).",
                "odrl:hasPolicy": {
                    "@type": "odrl:Set",
                    "odrl:uid": f"urn:odrl:policy:{alias}:{(meta.get('sha256') or '')[:12]}",
                    "odrl:permission": [
                        {
                            "odrl:target": meta["dataset"],
                            "odrl:action": ["odrl:use", "odrl:derive"],
                            "odrl:duty": [{"odrl:action": "odrl:attribute", "odrl:attributedParty": meta["dataset"]}],
                        }
                    ],
                },
            }
            for alias, meta in source_aliases.items()
        ],
        "cdif:statistics": {
            "rowCount": len(merged_rows),
            "columnCount": len(fieldnames),
            "mergedDatasetsCount": len(source_aliases),
            "stringColumnsCount": len(string_columns),
            "dimensionCandidatesCount": len(codelist_schemes),
        },
        "schema:distribution": [
            {
                "@id": f"file://{integrated_path}",
                "@type": ["schema:DataDownload", "cdi:TabularTextDataSet"],
                "schema:name": integrated_path.name,
                "schema:contentUrl": f"file://{integrated_path}",
                "schema:encodingFormat": ["text/csv"],
                "cdif:characterSet": "UTF-8",
                "cdif:delimiter": ",",
                "cdif:hasHeader": True,
                "cdif:headerRowCount": 1,
                "spdx:checksum": {
                    "@type": "spdx:Checksum",
                    "spdx:algorithm": "spdx:checksumAlgorithm_sha256",
                    "spdx:checksumValue": csv_sha256,
                },
                "cdif:hasPhysicalMapping": phys_mappings,
                "cdif:isStructuredBy": {
                    "@type": "cdi:WideDataStructure",
                    "cdif:hasDataStructureComponent": comp_positions,
                    "cdif:hasPrimaryKey": {
                        "@type": "cdif:PrimaryKey",
                        "semantic_croissant:keyColumns": pk_cols,
                    },
                    "cdif:hasForeignKey": fk_nodes,
                },
            }
        ],
        "schema:variableMeasured": var_nodes,
        "semantic_croissant:codelists": codelist_schemes,
        "prov:wasGeneratedBy": [
            {
                "@type": ["prov:Activity", "schema:Action"],
                "schema:name": "CDIF Star-Schema Multi-Table Integration",
                "schema:actionProcess": "cdif-workflow.py build_star_schema_integration",
                "schema:object": [m["dataset"] for m in source_aliases.values()],
                "prov:used": [m["dataset"] for m in source_aliases.values()],
            }
        ],
    }
    cdif_bblocks_path = out_dir / "integrated_dataset.cdif.jsonld"
    cdif_bblocks_path.write_text(json.dumps(cdif_bblocks_doc, indent=2, ensure_ascii=False), encoding="utf-8")

    # 9. Emit ML-ready Semantic Croissant 1.0 (integrated_dataset.croissant.jsonld)
    #    directly loadable by mlcroissant / PyTorch / Hugging Face datasets for model training.
    cr_fields: List[Dict[str, Any]] = []
    for vn in var_nodes:
        cname = vn["schema:name"]
        pdt = vn.get("cdif:physicalDataType", "xsd:string")
        cr_dt = "sc:Integer" if pdt == "xsd:gYear" else ("sc:Float" if pdt == "xsd:decimal" else "sc:Text")
        prov_obj = vn.get("prov:wasDerivedFrom") if isinstance(vn.get("prov:wasDerivedFrom"), dict) else {}
        cr_fields.append({
            "@type": "cr:Field",
            "@id": f"integrated_records/{cname}",
            "name": cname,
            "description": f"{vn.get('cdif:role', 'Measure')} from {prov_obj.get('semantic_croissant:sourceAlias', 'integrated')} (original column: {prov_obj.get('semantic_croissant:originalColumn', cname)}).",
            "dataType": cr_dt,
            "source": {
                "fileObject": {"@id": "integrated_csv_file"},
                "extract": {"column": cname},
            },
            "cdif:role": vn.get("cdif:role", "Measure"),
            "cdif:physicalDataType": pdt,
            "semantic_croissant:sourceAlias": prov_obj.get("semantic_croissant:sourceAlias", ""),
            "semantic_croissant:originalColumn": prov_obj.get("semantic_croissant:originalColumn", cname),
            "prov:wasDerivedFrom": prov_obj.get("@id", ""),
        })

    croissant_doc: Dict[str, Any] = {
        "@context": {
            "@language": "en",
            "@vocab": "https://schema.org/",
            "sc": "https://schema.org/",
            "cr": "http://mlcommons.org/croissant/",
            "cdif": "https://w3id.org/cdif/core#",
            "semantic_croissant": "https://w3id.org/cdif/semantic_croissant/1.0/",
            "dct": "http://purl.org/dc/terms/",
            "prov": "http://www.w3.org/ns/prov#",
            "odrl": "http://www.w3.org/ns/odrl/2/",
            "conformsTo": "dct:conformsTo",
            "dataType": {"@id": "cr:dataType", "@type": "@vocab"},
            "extract": "cr:extract",
            "field": "cr:field",
            "fileObject": "cr:fileObject",
            "key": "cr:key",
            "recordSet": "cr:recordSet",
            "source": "cr:source",
        },
        "@type": "sc:Dataset",
        "conformsTo": [
            "http://mlcommons.org/croissant/1.1",
            "https://w3id.org/cdif/semantic_croissant/1.0",
        ],
        "version": "1.0.0",
        "name": f"integrated_{integrated_path.parent.name}",
        "description": f"ML-ready Semantic Croissant dataset merging {len(source_aliases)} sources ({len(merged_rows):,} rows x {len(fieldnames)} columns), anchored on canonical SSSOM foreign keys.",
        "license": "https://creativecommons.org/licenses/by/4.0/",
        "odrl:hasPolicy": {
            "@type": "odrl:Set",
            "odrl:uid": f"urn:odrl:policy:{csv_sha256[:16]}",
            "odrl:permission": [
                {
                    "odrl:target": integrated_path.name,
                    "odrl:action": ["odrl:use", "odrl:derive", "odrl:reproduce"],
                    "odrl:duty": [
                        {
                            "odrl:action": "odrl:attribute",
                            "odrl:attributedParty": did_anchor or "https://github.com/CDIF4EOSC/cdif-repository-integrator",
                        }
                    ],
                }
            ],
        },
        "datePublished": now_iso,
        "semantic_croissant:unf": unf6_str,
        **({"semantic_croissant:did": did_anchor} if did_anchor else {}),
        "distribution": [
            {
                "@type": "cr:FileObject",
                "@id": "integrated_csv_file",
                "name": integrated_path.name,
                "contentUrl": integrated_path.name,
                "encodingFormat": "text/csv",
                "sha256": csv_sha256,
            },
            {
                "@type": "cr:FileObject",
                "@id": "dim_geo_sssom_file",
                "name": "dim_geo.sssom.tsv",
                "contentUrl": "dim_geo.sssom.tsv",
                "encodingFormat": "text/tab-separated-values",
                "sha256": sssom_dim.get("sssom_sha256", ""),
            },
            {
                "@type": "cr:FileObject",
                "@id": "workflow_report_markdown",
                "name": "workflow_report.md",
                "contentUrl": "workflow_report.md",
                "encodingFormat": "text/markdown",
            },
            {
                "@type": "cr:FileObject",
                "@id": "variables_catalog_markdown",
                "name": "variables_catalog.md",
                "contentUrl": "variables_catalog.md",
                "encodingFormat": "text/markdown",
            },
        ],
        "recordSet": [
            {
                "@type": "cr:RecordSet",
                "@id": "integrated_records",
                "name": "integrated_records",
                "description": f"Integrated star-schema table ({len(merged_rows):,} rows x {len(fieldnames)} features) ready for ML model training.",
                "key": [{"@id": f"integrated_records/{k}"} for k in pk_cols],
                "field": cr_fields,
            }
        ],
    }
    croissant_path = out_dir / "integrated_dataset.croissant.jsonld"
    croissant_path.write_text(json.dumps(croissant_doc, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "output_csv": str(integrated_path),
        "output_sha256": csv_sha256,
        "column_provenance_json": str(prov_path),
        "integrated_values_json": str(values_path),
        "cdif_bblocks_jsonld": str(cdif_bblocks_path),
        "semantic_croissant_jsonld": str(croissant_path),
        "row_count": len(merged_rows),
        "column_count": len(fieldnames),
        "merged_datasets_count": len(source_aliases),
        "source_aliases": source_aliases,
        "skipped_datasets": skipped,
        "overlapping_concept_warnings_count": len(overlap_warnings),
        "geo_entities": sorted({fk for fk, _ in row_keys if fk}),
    }


def export_rdf_and_sparql(
    loaded_tables: List[Tuple[str, List[str], List[Dict[str, Any]]]],
    ds_to_cols: Dict[str, List[str]],
    sssom_rows: List[Dict[str, str]],
    out_dir: Path,
    sparql_endpoint: str = "",
    max_rdf_rows: int = 2000,
    star_merge: Optional[Dict[str, Any]] = None,
    col_to_unit: Optional[Dict[str, str]] = None,
    sparql_all_rows: bool = False,
    qlever_endpoint: str = "",
    qlever_graph: str = "https://w3id.org/cdif/graph/integrated",
    qlever_token: str = "",
) -> Dict[str, Any]:
    """Export harvested observations + SSSOM mappings to RDF Turtle (graph.ttl),
    generate an auditable SPARQL 1.1 integration query (integrate.rq), and execute it
    via rdflib (local) or a remote SPARQL endpoint (e.g. QLever / Fuseki).
    Emits XSD-typed literals (xsd:gYear, xsd:decimal, xsd:integer), distinguishes
    region aggregates from countries (semantic_croissant:geoLevel), normalizes World Bank country
    names, and declares QUDT units on observation predicates."""
    _geo_col_re = re.compile(r"^(country[\s_-]?name|country|entity|state[\s_-]?name|state|county|geoid|fips|census[\s_-]?tract.*id|tract|municipality)$", re.I)
    _yr_col_re = re.compile(r"^(year|yr|survey[\s_-]?year|obs[\s_-]?year)$", re.I)
    _agg_re = re.compile(
        r"(excluding|high income|low income|middle income|world|europe & central asia|"
        r"sub-saharan|latin america|east asia|middle east|north america|south asia|"
        r"euro area|oecd|arab world|ibrd|ida|dividend|fragile|heavily indebted|"
        r"least developed|small states|caribbean|pacific island)",
        re.I,
    )
    _wb_country_norm: Dict[str, str] = {
        "egypt_arab_rep": "egypt",
        "iran_islamic_rep": "iran",
        "korea_rep": "south_korea",
        "korea_dem_peoples_rep": "north_korea",
        "russian_federation": "russia",
        "slovak_republic": "slovakia",
        "czech_republic": "czechia",
        "yemen_rep": "yemen",
        "venezuela_rb": "venezuela",
        "syrian_arab_republic": "syria",
        "turkiye": "turkey",
        "united_states_of_america": "united_states",
        "uk": "united_kingdom",
        "great_britain": "united_kingdom",
    }

    def _canon_geo(col_name: str, raw_val: Any) -> Tuple[str, str]:
        g_slug = _normalize_geo_value(col_name, raw_val)
        g_slug = _wb_country_norm.get(g_slug, g_slug)
        g_level = "region_aggregate" if _agg_re.search(str(raw_val or "")) else "country"
        return g_slug, g_level

    def _typed_ttl_literal(val: Any) -> str:
        s = str(val if val is not None else "").strip()
        if re.fullmatch(r"-?\d+", s):
            return f'"{s}"^^xsd:integer'
        if re.fullmatch(r"-?\d+\.\d+", s):
            return f'"{s}"^^xsd:decimal'
        return _ttl_escape(s)

    def _typed_year_literal(val: Any) -> str:
        s = str(val if val is not None else "").strip()
        if s.endswith(".0"):
            s = s[:-2]
        if re.fullmatch(r"\d{4}", s):
            return f'"{s}"^^xsd:gYear'
        if re.fullmatch(r"\d+", s):
            return f'"{s}"^^xsd:integer'
        return _ttl_escape(s)

    ttl_lines = [
        "@prefix cdif: <https://w3id.org/cdif/core#> .",
        "@prefix semantic_croissant: <https://w3id.org/cdif/semantic_croissant/1.0/> .",
        "@prefix schema: <https://schema.org/> .",
        "@prefix prov: <http://www.w3.org/ns/prov#> .",
        "@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .",
        "@prefix skos: <http://www.w3.org/2004/02/skos/core#> .",
        "@prefix qudt: <http://qudt.org/schema/qudt/> .",
        "@prefix geo: <https://w3id.org/cdif/geo/> .",
        "@prefix obs: <https://w3id.org/cdif/obs/> .",
        "@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .",
        "",
    ]

    # Emit RDF Property metadata (name, description, unitText) for EVERY variable across all loaded tables
    norm_meta: Dict[str, Dict[str, str]] = {}
    if col_to_unit:
        for col_name, meta in col_to_unit.items():
            pslug = _norm_col(col_name) or "val"
            if isinstance(meta, dict):
                norm_meta[pslug] = {
                    "name": col_name,
                    "description": str(meta.get("description") or "").strip(),
                    "unit": str(meta.get("unit") or "").strip(),
                }
            else:
                norm_meta[pslug] = {"name": col_name, "description": "", "unit": str(meta or "").strip()}

    seen_preds: set = set()
    catalog_rows: List[Tuple[str, str, str, str]] = []  # (pred, name, unit, desc)
    # 1. All columns present in loaded_tables (ensures every cdif:var_* predicate has an rdf:Property)
    for _ds_url, cols, _rows in loaded_tables:
        for c in cols:
            pslug = _norm_col(c) or "val"
            if pslug in seen_preds:
                continue
            seen_preds.add(pslug)
            m = norm_meta.get(pslug) or {}
            desc_txt = m.get("description") or f"Observed variable '{c}'."
            unit_txt = m.get("unit") or ""
            prop_parts = ["a rdf:Property", f"schema:name {_ttl_escape(c)}", f"schema:description {_ttl_escape(desc_txt)}"]
            if unit_txt:
                prop_parts.append(f"schema:unitText {_ttl_escape(unit_txt)}")
            ttl_lines.append(f"cdif:var_{pslug} " + " ; ".join(prop_parts) + " .")
            catalog_rows.append((f"cdif:var_{pslug}", c, unit_txt or "—", desc_txt))
    # 2. Any additional metadata-only variables from schema.cdif.jsonld / restored cache
    for pslug, m in norm_meta.items():
        if pslug in seen_preds:
            continue
        seen_preds.add(pslug)
        prop_parts = ["a rdf:Property", f"schema:name {_ttl_escape(m['name'])}"]
        if m.get("description"):
            prop_parts.append(f"schema:description {_ttl_escape(m['description'])}")
        if m.get("unit"):
            prop_parts.append(f"schema:unitText {_ttl_escape(m['unit'])}")
        ttl_lines.append(f"cdif:var_{pslug} " + " ; ".join(prop_parts) + " .")
        catalog_rows.append((f"cdif:var_{pslug}", m["name"], m.get("unit") or "—", m.get("description") or "—"))

    # Write human-readable variables_catalog.md alongside graph.ttl
    catalog_path = out_dir / "variables_catalog.md"
    cat_lines = [
        f"# CDIF Variable Catalog ({len(catalog_rows)} Variables from `graph.ttl`)\n",
        "| # | Predicate | Variable Name | Unit | Description |",
        "|---:|---|---|---|---|",
    ]
    for idx_c, (pred_s, name_s, unit_s, desc_s) in enumerate(catalog_rows, 1):
        cat_lines.append(
            f"| {idx_c} | `{pred_s}` | `{name_s.replace('|', '\\|')}` | `{unit_s}` | {desc_s.replace('|', '\\|')} |"
        )
    catalog_path.write_text("\n".join(cat_lines) + "\n", encoding="utf-8")

    # Emit SSSOM mappings with review status
    for idx, sr in enumerate(sssom_rows or []):
        subj = sr.get("subject_label") or f"subj_{idx}"
        obj = sr.get("object_id") or ""
        rev = sr.get("review_status") or "machine_predicted"
        if obj.startswith("cdif:"):
            ttl_lines.append(
                f"obs:map_{idx} a semantic_croissant:SSSOMMapping ; "
                f"schema:name {_ttl_escape(subj)} ; "
                f"skos:relatedMatch <https://w3id.org/cdif/core#{obj.split(':', 1)[1]}> ; "
                f"semantic_croissant:reviewStatus {_ttl_escape(rev)} ."
            )

    ds_uris: List[str] = []
    triple_est = len(ttl_lines)
    for d_i, (ds_url, cols, rows) in enumerate(loaded_tables):
        ds_uris.append(ds_url)
        geo_col = next((c for c in cols if _geo_col_re.match(c.strip())), None)
        yr_col = next((c for c in cols if _yr_col_re.match(c.strip())), None)
        # Serialize ALL columns of the dataset (excluding geo_col/yr_col already emitted as geoEntity/observationYear)
        keep_cols = [c for c in cols if c not in (geo_col, yr_col)]

        # Emit compact per-dataset EntitySummary nodes for fast O(E) SPARQL joins
        summary_rows = rows if sparql_all_rows else rows[:max_rdf_rows]
        geo_counts: Dict[str, Tuple[str, str, int]] = {}
        for r_i, row in enumerate(summary_rows):
            if geo_col and row.get(geo_col) not in (None, "", "NA"):
                g_slug, g_level = _canon_geo(geo_col, row[geo_col])
                if g_slug:
                    prev_lbl, prev_lvl, prev_c = geo_counts.get(g_slug, (str(row[geo_col]), g_level, 0))
                    geo_counts[g_slug] = (prev_lbl, prev_lvl, prev_c + 1)
        for g_slug, (g_lbl, g_lvl, g_cnt) in geo_counts.items():
            sum_id = f"obs:ds{d_i}_{g_slug}"
            ttl_lines.append(
                f"{sum_id} a semantic_croissant:EntitySummary ; "
                f"prov:wasDerivedFrom <{ds_url}> ; "
                f"semantic_croissant:geoEntity geo:{g_slug} ; "
                f"semantic_croissant:geoLevel {_ttl_escape(g_lvl)} ; "
                f"semantic_croissant:geoLabel {_ttl_escape(g_lbl)} ; "
                f"semantic_croissant:observationCount {g_cnt} ."
            )
            triple_est += 6

        # Also emit raw Observation triples (all rows if --sparql-all-rows, else capped for local rdflib speed)
        obs_rows = rows if sparql_all_rows else rows[:(max_rdf_rows if sparql_endpoint else min(max_rdf_rows, 100))]
        for r_i, row in enumerate(obs_rows):
            obs_id = f"obs:ds{d_i}_r{r_i}"
            parts = [f"a semantic_croissant:Observation", f"prov:wasDerivedFrom <{ds_url}>"]
            if geo_col and row.get(geo_col) not in (None, "", "NA"):
                g_slug, g_level = _canon_geo(geo_col, row[geo_col])
                if g_slug:
                    parts.append(f"semantic_croissant:geoEntity geo:{g_slug}")
                    parts.append(f"semantic_croissant:geoLevel {_ttl_escape(g_level)}")
                    parts.append(f"semantic_croissant:geoLabel {_ttl_escape(row[geo_col])}")
            if yr_col and row.get(yr_col) not in (None, "", "NA"):
                parts.append(f"semantic_croissant:observationYear {_typed_year_literal(row[yr_col])}")
            for kc in keep_cols:
                val = row.get(kc)
                if val in (None, "", "NA"):
                    continue
                pred_slug = _norm_col(kc) or "val"
                parts.append(f"cdif:var_{pred_slug} {_typed_ttl_literal(val)}")
            ttl_lines.append(f"{obs_id} " + " ; ".join(parts) + " .")
            triple_est += len(parts)

    ttl_path = out_dir / "graph.ttl"
    ttl_path.write_text("\n".join(ttl_lines) + "\n", encoding="utf-8")

    # Generate auditable SPARQL 1.1 cross-dataset integration query
    ds_filter_comment = "\n".join(f"# Dataset {i+1}: <{u}>" for i, u in enumerate(ds_uris))
    sparql_query = f"""PREFIX cdif: <https://w3id.org/cdif/core#>
PREFIX semantic_croissant: <https://w3id.org/cdif/semantic_croissant/1.0/>
PREFIX prov: <http://www.w3.org/ns/prov#>

# CDIF Bridges Auditable SPARQL 1.1 Cross-Dataset Integration Query
{ds_filter_comment}
# Joins entity summaries from two distinct source datasets sharing a canonical geographic entity (?geoEntity).
SELECT ?geoEntity ?location ?ds1 ?ds2 ?ds1_obs ?ds2_obs
WHERE {{
  ?s1 a semantic_croissant:EntitySummary ;
      prov:wasDerivedFrom ?ds1 ;
      semantic_croissant:geoEntity ?geoEntity ;
      semantic_croissant:geoLabel ?location ;
      semantic_croissant:observationCount ?ds1_obs .
  ?s2 a semantic_croissant:EntitySummary ;
      prov:wasDerivedFrom ?ds2 ;
      semantic_croissant:geoEntity ?geoEntity ;
      semantic_croissant:observationCount ?ds2_obs .
  FILTER (STR(?ds1) < STR(?ds2))
}}
ORDER BY DESC(?ds2_obs)
"""
    rq_path = out_dir / "integrate.rq"
    rq_path.write_text(sparql_query, encoding="utf-8")

    obs_desc_query = """PREFIX cdif: <https://w3id.org/cdif/core#>
PREFIX semantic_croissant: <https://w3id.org/cdif/semantic_croissant/1.0/>
PREFIX schema: <https://schema.org/>
PREFIX prov: <http://www.w3.org/ns/prov#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>

# CDIF Observations + Variable Descriptions & Units Query (SPARQL 1.1)
SELECT ?geoEntity ?geoLabel ?geoLevel ?year ?dataset ?varName ?value ?unit ?varDescription
WHERE {
  ?obs a semantic_croissant:Observation ;
       prov:wasDerivedFrom ?dataset ;
       semantic_croissant:geoEntity ?geoEntity ;
       semantic_croissant:geoLabel ?geoLabel ;
       semantic_croissant:geoLevel ?geoLevel ;
       ?prop ?value .
  ?prop a rdf:Property ;
        schema:name ?varName ;
        schema:description ?varDescription .
  OPTIONAL { ?obs semantic_croissant:observationYear ?year }
  OPTIONAL { ?prop schema:unitText ?unit }
}
ORDER BY ?geoEntity ?year ?varName
LIMIT 200
"""
    obs_desc_rq_path = out_dir / "observations_with_descriptions.rq"
    obs_desc_rq_path.write_text(obs_desc_query, encoding="utf-8")

    res_rows: List[Dict[str, Any]] = []
    exec_status = "generated_only"
    exec_error = ""
    qlever_load_info: Optional[Dict[str, Any]] = None

    effective_endpoint = (qlever_endpoint or sparql_endpoint or "").strip()

    # If --qlever-endpoint is provided, attempt to load graph.ttl via SPARQL Graph Store Protocol
    if qlever_endpoint:
        q_ep = qlever_endpoint.rstrip("/")
        qlever_load_info = {
            "endpoint": q_ep,
            "graph_uri": qlever_graph,
            "status": "pending",
        }
        try:
            params: Dict[str, str] = {"graph": qlever_graph}
            headers: Dict[str, str] = {"Content-Type": "text/turtle; charset=utf-8"}
            if qlever_token:
                params["access-token"] = qlever_token
                headers["Authorization"] = f"Bearer {qlever_token}"
            with ttl_path.open("rb") as tf:
                lr = requests.post(q_ep, params=params, data=tf, headers=headers, timeout=120)
            if lr.status_code in (200, 201, 204):
                qlever_load_info["status"] = "loaded_via_gsp"
                qlever_load_info["http_status"] = lr.status_code
            else:
                qlever_load_info["status"] = f"gsp_http_{lr.status_code}"
                qlever_load_info["detail"] = lr.text[:300]
                qlever_load_info["offline_index_hint"] = (
                    f"qlever setup-config --name cdif && qlever index --input-files {ttl_path} && qlever start"
                )
        except Exception as exc:
            qlever_load_info["status"] = "load_failed"
            qlever_load_info["detail"] = str(exc)

    if effective_endpoint:
        try:
            r = requests.post(
                effective_endpoint,
                data={"query": sparql_query},
                headers={"Accept": "application/sparql-results+json"},
                timeout=60,
            )
            r.raise_for_status()
            bindings = ((r.json() or {}).get("results") or {}).get("bindings") or []
            for b in bindings:
                res_rows.append({k: v.get("value", "") for k, v in b.items()})
            exec_status = "executed_qlever_endpoint" if qlever_endpoint else "executed_remote_endpoint"
        except Exception as exc:
            exec_status = "qlever_endpoint_failed" if qlever_endpoint else "remote_endpoint_failed"
            exec_error = str(exc)
    elif HAS_RDFLIB:
        try:
            g = rdflib.Graph()
            g.parse(str(ttl_path), format="turtle")
            qres = g.query(sparql_query)
            vars_out = [str(v) for v in qres.vars]
            for row in qres:
                res_rows.append({vars_out[i]: str(row[i]) if row[i] is not None else "" for i in range(len(vars_out))})
            exec_status = "executed_local_rdflib"
        except Exception as exc:
            exec_status = "rdflib_failed"
            exec_error = str(exc)
    else:
        exec_status = "rdflib_not_installed"

    res_json_path = out_dir / "sparql_results.json"
    res_json_path.write_text(json.dumps(res_rows, indent=2, ensure_ascii=False), encoding="utf-8")
    if res_rows:
        res_csv_path = out_dir / "sparql_integrated.csv"
        with res_csv_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(res_rows[0].keys()))
            w.writeheader()
            w.writerows(res_rows)

    # SPARQL 1.1 Verification of Multi-Table Star-Schema Merge
    verify_query = """PREFIX cdif: <https://w3id.org/cdif/core#>
PREFIX semantic_croissant: <https://w3id.org/cdif/semantic_croissant/1.0/>
PREFIX prov: <http://www.w3.org/ns/prov#>

# CDIF Star-Schema Multi-Table Verification Query (SPARQL 1.1)
# Counts how many distinct source datasets link to each canonical ?geoEntity.
SELECT ?geoEntity (COUNT(DISTINCT ?ds) AS ?dataset_count) (SUM(?obs) AS ?total_obs)
WHERE {
  ?s a semantic_croissant:EntitySummary ;
     prov:wasDerivedFrom ?ds ;
     semantic_croissant:geoEntity ?geoEntity ;
     semantic_croissant:observationCount ?obs .
}
GROUP BY ?geoEntity
HAVING (COUNT(DISTINCT ?ds) >= 2)
ORDER BY DESC(?dataset_count) DESC(?total_obs)
"""
    verify_rq_path = out_dir / "verify_star_merge.rq"
    verify_rq_path.write_text(verify_query, encoding="utf-8")
    sparql_verification: Dict[str, Any] = {
        "query_rq": str(verify_rq_path),
        "verified_multi_dataset_entities": 0,
        "max_datasets_per_entity": 0,
        "csv_geo_entities": 0,
        "csv_entities_verified_by_sparql": 0,
        "agreement_pct": 0.0,
    }
    if exec_status in ("executed_qlever_endpoint", "executed_remote_endpoint") and effective_endpoint:
        try:
            vr = requests.post(
                effective_endpoint,
                data={"query": verify_query},
                headers={"Accept": "application/sparql-results+json"},
                timeout=60,
            )
            vr.raise_for_status()
            vbindings = ((vr.json() or {}).get("results") or {}).get("bindings") or []
            sparql_geo_slugs: set = set()
            max_ds_cnt = 0
            v_rows: List[Dict[str, Any]] = []
            for vb in vbindings:
                g_uri = (vb.get("geoEntity") or {}).get("value", "")
                slug = g_uri.rsplit("/", 1)[-1]
                d_cnt = int((vb.get("dataset_count") or {}).get("value", "0"))
                t_obs = int((vb.get("total_obs") or {}).get("value", "0"))
                sparql_geo_slugs.add(slug)
                if d_cnt > max_ds_cnt:
                    max_ds_cnt = d_cnt
                v_rows.append({"geoEntity": g_uri, "dataset_count": d_cnt, "total_obs": t_obs})
            sparql_verification["verified_multi_dataset_entities"] = len(sparql_geo_slugs)
            sparql_verification["max_datasets_per_entity"] = max_ds_cnt
            sparql_verification["sample_verified"] = v_rows[:10]
            if star_merge and star_merge.get("geo_entities"):
                csv_slugs = {fk.split(":", 1)[-1] for fk in star_merge["geo_entities"]}
                matched_slugs = csv_slugs & sparql_geo_slugs
                sparql_verification["csv_geo_entities"] = len(csv_slugs)
                sparql_verification["csv_entities_verified_by_sparql"] = len(matched_slugs)
                sparql_verification["agreement_pct"] = round(
                    (len(matched_slugs) / len(csv_slugs) * 100.0) if csv_slugs else 0.0, 1
                )
        except Exception as exc:
            sparql_verification["error"] = str(exc)
    elif exec_status == "executed_local_rdflib" and HAS_RDFLIB:
        try:
            vqres = g.query(verify_query)
            sparql_geo_slugs: set = set()
            max_ds_cnt = 0
            v_rows: List[Dict[str, Any]] = []
            for vrow in vqres:
                g_uri = str(vrow[0])
                slug = g_uri.rsplit("/", 1)[-1]
                d_cnt = int(str(vrow[1]))
                t_obs = int(str(vrow[2]))
                sparql_geo_slugs.add(slug)
                if d_cnt > max_ds_cnt:
                    max_ds_cnt = d_cnt
                v_rows.append({"geoEntity": g_uri, "dataset_count": d_cnt, "total_obs": t_obs})
            sparql_verification["verified_multi_dataset_entities"] = len(sparql_geo_slugs)
            sparql_verification["max_datasets_per_entity"] = max_ds_cnt
            sparql_verification["sample_verified"] = v_rows[:10]
            if star_merge and star_merge.get("geo_entities"):
                csv_slugs = {fk.split(":", 1)[-1] for fk in star_merge["geo_entities"]}
                matched_slugs = csv_slugs & sparql_geo_slugs
                sparql_verification["csv_geo_entities"] = len(csv_slugs)
                sparql_verification["csv_entities_verified_by_sparql"] = len(matched_slugs)
                sparql_verification["agreement_pct"] = round(
                    (len(matched_slugs) / len(csv_slugs) * 100.0) if csv_slugs else 0.0, 1
                )
        except Exception as exc:
            sparql_verification["error"] = str(exc)

    return {
        "status": exec_status,
        "error": exec_error,
        "graph_ttl": str(ttl_path),
        "graph_sha256": sha256_file(ttl_path),
        "variables_catalog_md": str(catalog_path),
        "query_rq": str(rq_path),
        "results_json": str(res_json_path),
        "approx_triples": triple_est,
        "result_row_count": len(res_rows),
        "sample_results": res_rows[:10],
        "star_merge_verification": sparql_verification,
        **({"qlever_load": qlever_load_info} if qlever_load_info else {}),
    }


def main() -> None:
    p = argparse.ArgumentParser(
        description="Harvest data files from a CDIF Bridges research package, verify columns & missing values, and validate/execute joins."
    )
    p.add_argument("--package", "-p", required=True, help="Path to research package folder (containing schema.cdif.jsonld)")
    p.add_argument("--output-dir", "-o", default="", help="Output directory for harvested files, audit JSON, and integrated CSV (default: <package>/integrated)")
    p.add_argument("--join-key", default="", help="Optional explicit join key column name to prioritize")
    p.add_argument("--max-rows", type=int, default=50000, help="Max rows to load per dataset for profiling/joining (default: 50000)")
    p.add_argument("--vocabulary", default="cdif-proposals/cdif-ai-vocabulary.jsonld", help="Path to CDIF AI & Workflow vocabulary JSON-LD (default: cdif-proposals/cdif-ai-vocabulary.jsonld)")
    p.add_argument("--restore-hf", action="store_true", help="Run cdif-hf-restore.py (with persistent cache) for every harvested Hugging Face dataset")
    p.add_argument("--cache-dir", default=str(Path.home() / ".cache" / "sci-cdif" / "hf-restore"), help="Cache directory for cdif-hf-restore.py outputs")
    p.add_argument("--hf-repo", default="codata/cdif-leppard", help="GNN HF repo for --restore-hf (default: codata/cdif-leppard)")
    p.add_argument("--model", default="gemma4:31b-cloud", help="Ollama model for --restore-hf (default: gemma4:31b-cloud)")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.24:11434"), help="Ollama endpoint URL for --restore-hf (default: $OLLAMA_HOST)")
    p.add_argument("--sparql", action="store_true", help="Export harvested datasets + SSSOM mappings as RDF Turtle (graph.ttl), generate SPARQL query (integrate.rq), and execute it")
    p.add_argument("--sparql-endpoint", default="", help="Optional remote SPARQL endpoint URL (e.g. QLever/Fuseki) to execute integrate.rq against")
    p.add_argument("--graph-dir", default="", help="Optional directory to write RDF/SPARQL integration outputs (graph.ttl, integrate.rq, verify_star_merge.rq, observations_with_descriptions.rq, sparql_results.json, sparql_integrated.csv); defaults to --output-dir")
    p.add_argument("--qlever-endpoint", default=os.environ.get("QLEVER_ENDPOINT", ""), help="QLever SPARQL endpoint URL (e.g. http://localhost:7001); uploads graph.ttl via Graph Store Protocol and runs SPARQL verification against QLever")
    p.add_argument("--qlever-graph", default="https://w3id.org/cdif/graph/integrated", help="Named graph URI when loading graph.ttl into QLever (default: https://w3id.org/cdif/graph/integrated)")
    p.add_argument("--qlever-token", default=os.environ.get("QLEVER_ACCESS_TOKEN", ""), help="Optional QLever access token for write/update operations (default: $QLEVER_ACCESS_TOKEN)")
    p.add_argument("--sparql-max-rows", type=int, default=2000, help="Max rows per dataset serialized to RDF Turtle when --sparql is set (default: 2000)")
    p.add_argument("--sparql-all-rows", action="store_true", help="Serialize ALL rows of every harvested dataset into RDF Turtle (lifts both --sparql-max-rows and the 100-row local Observation cap)")
    p.add_argument("--dry-run", action="store_true", help="Resolve download URLs and validate metadata without downloading data files")
    p.add_argument("--did", default=os.environ.get("CDIF_DID", ""), help="Optional W3C Decentralized Identifier (e.g. did:oyd:...) to anchor Semantic Croissant metadata (default: $CDIF_DID)")
    p.add_argument("--verbose", "-v", action="store_true", help="Write per-dataset debug folders (processed/ds1, ds2, ...) with integrated_dataset.csv, integrated_columns.json, integrated_values.json (SQL DISTINCT), and variables_catalog.md")
    args = p.parse_args()

    vocab_info: Dict[str, Any] = {}
    if args.vocabulary:
        vp = Path(args.vocabulary)
        if not vp.exists():
            vp = Path(__file__).resolve().parent.parent / args.vocabulary
        if vp.exists():
            try:
                vdoc = json.loads(vp.read_text(encoding="utf-8"))
                vocab_info = {
                    "@id": vdoc.get("@id", str(vp)),
                    "label": vdoc.get("rdfs:label", "CDIF AI & Semantic Integration Vocabulary"),
                    "version": vdoc.get("schema:version", ""),
                    "path": str(vp),
                    "terms_count": len(vdoc.get("@graph") or []),
                }
            except Exception:
                pass

    t0 = time.perf_counter()
    pkg = load_package(Path(args.package))
    default_out = Path(args.output_dir) if args.output_dir else (pkg["dir"] / "integrated")
    raw_dir = default_out / "raw"
    if args.graph_dir:
        pkg_arg_path = Path(args.package)
        pkg_rel = pkg_arg_path if not pkg_arg_path.is_absolute() else Path(pkg_arg_path.name)
        out_dir = Path(args.graph_dir) / pkg_rel
    else:
        out_dir = default_out
    out_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)

    cdif = pkg["cdif"]
    vms = cdif.get("schema:variableMeasured") or []
    # Group declared columns by source dataset URL
    ds_to_cols: Dict[str, List[str]] = {}
    preferred_keys: List[str] = [args.join_key] if args.join_key else []
    for v in vms:
        if v.get("semantic_croissant:variableRole") == "join_key":
            jk = str(v.get("schema:alternateName") or v.get("schema:name") or "").strip()
            if jk and jk not in preferred_keys:
                preferred_keys.append(jk)
        prov = v.get("prov:wasDerivedFrom")
        if isinstance(prov, dict) and prov.get("@id"):
            u = str(prov["@id"]).strip()
            col = str(prov.get("column") or v.get("schema:alternateName") or v.get("schema:name") or "").strip()
            if u.startswith(("http://", "https://")):
                ds_to_cols.setdefault(u, [])
                if col and col not in ds_to_cols[u]:
                    ds_to_cols[u].append(col)

    print(f"[1/3] Loaded package '{pkg['dir']}' ({len(vms)} variables across {len(ds_to_cols)} source datasets)", flush=True)

    session = requests.Session()
    session.headers.update({"User-Agent": "cdif-workflow/1.0 (+https://github.com/CDIF4EOSC/cdif-repository-integrator)"})

    harvest_results: List[Dict[str, Any]] = []
    loaded_tables: List[Tuple[str, List[str], List[Dict[str, Any]]]] = []
    ds_sha_map: Dict[str, str] = {}

    print(f"[2/3] Harvesting data files ({'dry-run' if args.dry_run else 'live download'})...", flush=True)
    for ds_url, exp_cols in ds_to_cols.items():
        hres = harvest_dataset(session, ds_url, raw_dir, dry_run=args.dry_run)
        hres["expected_columns"] = exp_cols
        if args.restore_hf and hres.get("provider") in ("huggingface", "kaggle"):
            hres["hf_restore"] = restore_hf_dataset_cached(
                ds_url, Path(args.cache_dir), hf_repo=args.hf_repo, model=args.model, ollama_url=args.ollama_url
            )
            rvars = hres["hf_restore"].get("restored_variables") or []
            err_tag = f" | err={hres['hf_restore']['error'].splitlines()[-1]}" if hres["hf_restore"].get("error") else ""
            print(
                f"  [HF-RESTORE:{hres['hf_restore'].get('status', '')}] {ds_url} "
                f"(vars={len(rvars)}){err_tag}",
                flush=True,
            )
            if rvars:
                v_preview = ", ".join(
                    f"{rv['name']} [{rv['unit']}]" if rv.get("unit") else rv["name"]
                    for rv in rvars[:15]
                )
                if len(rvars) > 15:
                    v_preview += f" (+{len(rvars) - 15} more)"
                print(f"    Restored variables & units: {v_preview}", flush=True)
        if hres["status"] == "harvested" and hres["local_path"]:
            try:
                cols, rows = load_tabular(Path(hres["local_path"]), hres["format"], max_rows=args.max_rows)
                hres["profile"] = profile_columns(cols, rows, exp_cols)
                loaded_tables.append((ds_url, cols, rows))
                ds_sha_map[ds_url] = hres.get("sha256", "")
                v_ok = sum(1 for x in hres["profile"]["verified_variables"] if x["exists"])
                print(
                    f"  [OK] {ds_url} -> {len(rows):,} rows, {len(cols)} cols "
                    f"(verified {v_ok}/{len(exp_cols)} CDIF columns)",
                    flush=True,
                )
            except Exception as exc:
                hres["status"] = "parse_failed"
                hres["error"] = str(exc)
                print(f"  [PARSE ERROR] {ds_url}: {exc}", flush=True)
        else:
            print(f"  [{hres['status'].upper()}] {ds_url}: {hres.get('error') or hres.get('download_url')}", flush=True)
        harvest_results.append(hres)

    print(f"[3/3] Validating & executing joins across {len(loaded_tables)} harvested tables...", flush=True)
    if loaded_tables:
        register_dynamic_geo_aliases(loaded_tables)
    sssom_dim = build_sssom_dimension_crosswalk(loaded_tables, out_dir) if loaded_tables else None
    if sssom_dim:
        print(
            f"  [SSSOM-DIM] Built canonical dimension crosswalk {sssom_dim['sssom_path']} "
            f"({sssom_dim['mappings_count']:,} entity mappings -> object_id Foreign Keys)",
            flush=True,
        )

    # Pre-process every dataset individually when --verbose is set:
    # creates processed/ds1, ds2, ... with integrated_dataset.csv, integrated_columns.json,
    # integrated_values.json (SQL DISTINCT), and variables_catalog.md.
    preprocessed_datasets: List[Dict[str, Any]] = []
    if args.verbose and loaded_tables:
        col_to_meta_pp: Dict[str, Dict[str, str]] = {}
        for v in vms:
            u_txt = str(v.get("schema:unitText") or v.get("qudt:unit") or "").strip()
            d_txt = str(v.get("schema:description") or "").strip()
            if u_txt or d_txt:
                for k_name in (v.get("schema:alternateName"), v.get("schema:name")):
                    if k_name:
                        col_to_meta_pp[str(k_name).strip()] = {"description": d_txt, "unit": u_txt}
        for h in harvest_results:
            for rv in ((h.get("hf_restore") or {}).get("restored_variables") or []):
                r_name = str(rv.get("name") or "").strip()
                r_desc = str(rv.get("description") or "").strip()
                r_unit = str(rv.get("unit") or "").strip()
                if r_name and (r_desc or r_unit):
                    prev = col_to_meta_pp.get(r_name) or {}
                    col_to_meta_pp[r_name] = {
                        "description": prev.get("description") or r_desc,
                        "unit": prev.get("unit") or r_unit,
                    }
        for ds_i, (ds_url, ds_cols, ds_rows) in enumerate(loaded_tables, 1):
            pp = preprocess_dataset_for_integration(
                ds_i, ds_url, ds_cols, ds_rows, ds_sha_map.get(ds_url, ""), sssom_dim, out_dir,
                col_to_meta=col_to_meta_pp,
            )
            preprocessed_datasets.append(pp)
            print(
                f"  [PRE-PROCESS] ds{ds_i} ({ds_url.rsplit('/', 1)[-1]}) -> "
                f"added keys={pp['added_key_columns']} | {pp['processed_dir']}",
                flush=True,
            )

    join_results: List[Dict[str, Any]] = []
    integrated_path: Optional[Path] = None
    star_merge = build_star_schema_integration(
        loaded_tables, ds_sha_map, sssom_dim, out_dir, max_rows=args.max_rows, did_anchor=args.did
    )
    if star_merge:
        integrated_path = Path(star_merge["output_csv"])
        print(
            f"  [STAR-MERGE] Merged {star_merge['merged_datasets_count']} distinct datasets "
            f"({', '.join(star_merge['source_aliases'].keys())}) -> "
            f"{star_merge['row_count']:,} rows x {star_merge['column_count']} cols "
            f"({integrated_path})",
            flush=True,
        )
        for alias, meta in star_merge["source_aliases"].items():
            print(
                f"    • {alias}: {meta['dataset'].rsplit('/', 1)[-1]} "
                f"[{meta['join_type']}, matched={meta['matched_rows']:,}]",
                flush=True,
            )

    for i in range(len(loaded_tables)):
        for j in range(i + 1, len(loaded_tables)):
            l_url, l_cols, l_rows = loaded_tables[i]
            r_url, r_cols, r_rows = loaded_tables[j]
            if ds_sha_map.get(l_url) and ds_sha_map.get(l_url) == ds_sha_map.get(r_url):
                jres = {
                    "left": l_url,
                    "right": r_url,
                    "status": "JOIN_REFUSED",
                    "reason": f"Identical SHA-256 ({ds_sha_map[l_url][:12]}...) — duplicate underlying data file; skipping self-join.",
                    "join_key": "",
                    "overlap_count": 0,
                }
                print(f"  [JOIN_REFUSED] {l_url.rsplit('/', 1)[-1]} <-> {r_url.rsplit('/', 1)[-1]}: {jres['reason']}", flush=True)
                join_results.append(jres)
                continue
            jres = validate_and_execute_join(l_url, l_cols, l_rows, r_url, r_cols, r_rows, preferred_keys)
            print(f"  [{jres['status']}] {l_url.rsplit('/', 1)[-1]} <-> {r_url.rsplit('/', 1)[-1]}: {jres['reason']}", flush=True)
            if jres["status"] == "JOIN_SUCCEEDED" and jres.get("joined_rows") and integrated_path is None:
                # Materialize SSSOM object_id as canonical Foreign Key column (`cdif_sssom_geo_fk`)
                if sssom_dim:
                    fk_map = sssom_dim["val_to_fk"]
                    jk_col = jres["join_key"].split(" + ")[0].split(" <-> ")[0].strip()
                    for row in jres["joined_rows"]:
                        raw_k = str(row.get(jk_col) or "").strip().lower()
                        row["cdif_sssom_geo_fk"] = fk_map.get(raw_k) or fk_map.get(_normalize_geo_value(jk_col, raw_k), "")
                integrated_path = out_dir / "integrated_dataset.csv"
                j_cols = list(jres["joined_rows"][0].keys())
                if "cdif_sssom_geo_fk" in j_cols:
                    j_cols = ["cdif_sssom_geo_fk"] + [c for c in j_cols if c != "cdif_sssom_geo_fk"]
                with integrated_path.open("w", encoding="utf-8", newline="") as f:
                    w = csv.DictWriter(f, fieldnames=j_cols)
                    w.writeheader()
                    w.writerows(jres["joined_rows"])
                jres["output_csv"] = str(integrated_path)
                jres["output_sha256"] = sha256_file(integrated_path)
                # Write companion column-provenance sidecar (integrated_columns.json)
                prov_list = jres.get("column_provenance") or []
                if sssom_dim:
                    prov_list = [{
                        "output_column": "cdif_sssom_geo_fk",
                        "role": "canonical_sssom_foreign_key",
                        "source_alias": "dim_geo.sssom.tsv",
                        "source_dataset": sssom_dim["sssom_path"],
                        "original_column": "object_id",
                    }] + prov_list
                for cp in prov_list:
                    cp["source_sha256"] = ds_sha_map.get(cp.get("source_dataset", ""), "")
                prov_path = out_dir / "integrated_columns.json"
                prov_path.write_text(json.dumps({
                    "integrated_csv": str(integrated_path),
                    "source_aliases": {
                        "ds1": {"dataset": l_url, "sha256": ds_sha_map.get(l_url, "")},
                        "ds2": {"dataset": r_url, "sha256": ds_sha_map.get(r_url, "")},
                    },
                    "columns": prov_list,
                    "overlapping_concept_warnings": jres.get("overlapping_concept_warnings") or [],
                }, indent=2, ensure_ascii=False), encoding="utf-8")
                jres["column_provenance_json"] = str(prov_path)
            jres.pop("joined_rows", None)
            join_results.append(jres)

    sparql_audit: Optional[Dict[str, Any]] = None
    if (args.sparql or args.qlever_endpoint) and loaded_tables:
        col_to_meta: Dict[str, Dict[str, str]] = {}
        for v in vms:
            u_txt = str(v.get("schema:unitText") or v.get("qudt:unit") or "").strip()
            d_txt = str(v.get("schema:description") or "").strip()
            if u_txt or d_txt:
                for k_name in (v.get("schema:alternateName"), v.get("schema:name")):
                    if k_name:
                        col_to_meta[str(k_name).strip()] = {"description": d_txt, "unit": u_txt}
        # Also include restored variable descriptions & units from --restore-hf cache
        for h in harvest_results:
            for rv in ((h.get("hf_restore") or {}).get("restored_variables") or []):
                r_name = str(rv.get("name") or "").strip()
                r_desc = str(rv.get("description") or "").strip()
                r_unit = str(rv.get("unit") or "").strip()
                if r_name and (r_desc or r_unit):
                    prev = col_to_meta.get(r_name) or {}
                    col_to_meta[r_name] = {
                        "description": prev.get("description") or r_desc,
                        "unit": prev.get("unit") or r_unit,
                    }
        graph_dir = out_dir
        print(f"  Exporting RDF Turtle + running SPARQL integration across {len(loaded_tables)} datasets -> {graph_dir}...", flush=True)
        sparql_audit = export_rdf_and_sparql(
            loaded_tables, ds_to_cols, pkg.get("sssom") or [], graph_dir,
            sparql_endpoint=args.sparql_endpoint,
            max_rdf_rows=args.sparql_max_rows,
            star_merge=star_merge,
            col_to_unit=col_to_meta,
            sparql_all_rows=args.sparql_all_rows,
            qlever_endpoint=args.qlever_endpoint,
            qlever_graph=args.qlever_graph,
            qlever_token=args.qlever_token,
        )
        if sparql_audit.get("qlever_load"):
            ql = sparql_audit["qlever_load"]
            print(f"  [QLEVER-LOAD:{ql['status']}] {ql['endpoint']} (graph={ql['graph_uri']})", flush=True)
        smv = sparql_audit.get("star_merge_verification") or {}
        print(
            f"  [SPARQL:{sparql_audit['status']}] graph={sparql_audit['graph_ttl']} "
            f"(~{sparql_audit['approx_triples']:,} triples) -> {sparql_audit['result_row_count']} joined entity groups",
            flush=True,
        )
        if smv.get("verified_multi_dataset_entities"):
            print(
                f"  [SPARQL-VERIFY] {smv['verified_multi_dataset_entities']} canonical geo entities linked across "
                f"up to {smv['max_datasets_per_entity']} datasets "
                f"(CSV agreement: {smv['csv_entities_verified_by_sparql']}/{smv['csv_geo_entities']} = {smv['agreement_pct']}%)",
                flush=True,
            )

    # Write machine-readable JSON-LD audit (semantic_croissant:WorkflowAudit) + Markdown workflow report
    audit: Dict[str, Any] = {
        "@context": {
            "schema": "https://schema.org/",
            "prov": "http://www.w3.org/ns/prov#",
            "cdif": "https://w3id.org/cdif/core#",
            "semantic_croissant": "https://w3id.org/cdif/semantic_croissant/1.0/",
        },
        "@type": ["semantic_croissant:WorkflowAudit", "prov:Activity"],
        "semantic_croissant:conformsToVocabulary": vocab_info or args.vocabulary,
        "package": str(pkg["dir"]),
        "executed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "duration_seconds": round(time.perf_counter() - t0, 2),
        "dry_run": args.dry_run,
        "harvested_datasets": [
            {**h, "semantic_croissant:harvestStatus": h.get("status")} for h in harvest_results
        ],
        "join_validations": [
            {
                **j,
                "semantic_croissant:joinExecutionStatus": j.get("status"),
                "semantic_croissant:joinCardinality": j.get("cardinality", ""),
                "semantic_croissant:joinOverlapCount": j.get("overlap_count", 0),
                "semantic_croissant:joinOverlapPercent": j.get("overlap_pct", 0.0),
            }
            for j in join_results
        ],
    }
    if sssom_dim:
        audit["semantic_croissant:sssomDimensionCrosswalk"] = {
            "sssom_path": sssom_dim["sssom_path"],
            "sssom_sha256": sssom_dim["sssom_sha256"],
            "mappings_count": sssom_dim["mappings_count"],
            "foreign_key_column": "cdif_sssom_geo_fk",
        }
    if preprocessed_datasets:
        audit["semantic_croissant:preprocessedDatasets"] = preprocessed_datasets
    if star_merge:
        audit["semantic_croissant:starSchemaMerge"] = {
            k: v for k, v in star_merge.items() if k != "geo_entities"
        }
    if sparql_audit:
        audit["semantic_croissant:sparqlIntegration"] = sparql_audit
    if integrated_path:
        audit["prov:generated"] = {
            "@type": ["semantic_croissant:IntegratedDataset", "schema:Dataset", "prov:Entity"],
            "schema:name": integrated_path.name,
            "schema:contentUrl": str(integrated_path),
            "sha256": sha256_file(integrated_path),
        }
    audit_path = out_dir / "workflow_audit.json"
    audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")

    md = [
        f"# CDIF Data Integration & Join Validation Report\n",
        f"- **Package:** `{pkg['dir']}`",
        f"- **Executed At:** `{audit['executed_at']}` ({audit['duration_seconds']}s)",
        f"- **Mode:** `{'dry-run' if args.dry_run else 'live harvest + join validation'}`\n",
        "## 1. Harvested Data Files & Column Verification\n",
        "| Source Dataset | Provider | Status | Rows | Verified CDIF Columns | SHA-256 (prefix) |",
        "|---|---|---|---:|---|---|",
    ]
    for h in harvest_results:
        prof = h.get("profile") or {}
        v_list = prof.get("verified_variables") or []
        v_str = f"{sum(1 for x in v_list if x['exists'])}/{len(v_list)}" if v_list else "—"
        sha_s = f"`{h['sha256'][:12]}...`" if h.get("sha256") else "—"
        md.append(f"| `{h['source_url']}` | `{h['provider']}` | `{h['status']}` | {prof.get('total_rows_loaded', 0):,} | {v_str} | {sha_s} |")

    md.append("\n## 2. Missing Values Audit (Computed from Harvested Files)\n")
    md.append("| Source | Variable | Exists? | % Missing | Unique Non-Null |")
    md.append("|---|---|---|---:|---:|")
    for h in harvest_results:
        for vs in (h.get("profile") or {}).get("verified_variables") or []:
            pm = f"{vs['percent_missing']:.2f}%" if vs["percent_missing"] is not None else "—"
            md.append(
                f"| `{h['source_url'].rsplit('/', 1)[-1]}` | `{vs['expected_column']}` | "
                f"{'Yes' if vs['exists'] else '**No**'} | {pm} | {vs['unique_non_null']:,} |"
            )

    restored_rows = [
        (h["source_url"], rv)
        for h in harvest_results
        for rv in ((h.get("hf_restore") or {}).get("restored_variables") or [])
    ]
    if restored_rows:
        md.append("\n## 2b. Restored Variables & Units (`cdif-hf-restore.py` Cache)\n")
        md.append("| Source Dataset | Restored Variable | Unit | Description |")
        md.append("|---|---|---|---|")
        for src_u, rv in restored_rows:
            d_s = rv.get("description", "").replace("|", "\\|")
            md.append(
                f"| `{src_u.rsplit('/', 1)[-1]}` | `{rv['name']}` | `{rv.get('unit') or '—'}` | {d_s} |"
            )

    md.append("\n## 3. Cross-File Join Validation Results\n")
    if join_results:
        md.append("| Left Dataset | Right Dataset | Status | Join Key | Cardinality | Overlap | Detail |")
        md.append("|---|---|---|---|---|---:|---|")
        for j in join_results:
            md.append(
                f"| `{j['left'].rsplit('/', 1)[-1]}` | `{j['right'].rsplit('/', 1)[-1]}` | `{j['status']}` | "
                f"`{j.get('join_key') or '—'}` | `{j.get('cardinality') or '—'}` | {j.get('overlap_count', 0):,} | {j['reason']} |"
            )
    else:
        md.append("*(Fewer than 2 tabular datasets were harvested; no cross-file join attempted.)*")

    if sssom_dim:
        audit["semantic_croissant:sssomDimensionCrosswalk"] = {
            "sssom_path": sssom_dim["sssom_path"],
            "sssom_sha256": sssom_dim["sssom_sha256"],
            "mappings_count": sssom_dim["mappings_count"],
            "foreign_key_column": "cdif_sssom_geo_fk",
        }
    if star_merge:
        md.append("\n## 3b. Multi-Table Star-Schema Integration (`integrated_dataset.csv`)\n")
        md.append(f"- **Output CSV:** `{star_merge['output_csv']}` ({star_merge['row_count']:,} rows × {star_merge['column_count']} columns, SHA-256: `{star_merge['output_sha256'][:12]}...`)")
        md.append(f"- **Provenance Sidecar:** `{star_merge['column_provenance_json']}`")
        md.append(f"- **Overlapping Concept Warnings:** {star_merge['overlapping_concept_warnings_count']}\n")
        md.append("| Alias | Source Dataset | Grain | Join Type | Matched Rows |")
        md.append("|---|---|---|---|---:|")
        for alias, meta in star_merge["source_aliases"].items():
            md.append(
                f"| `{alias}` | `{meta['dataset'].rsplit('/', 1)[-1]}` | `{meta['grain']}` | "
                f"`{meta['join_type']}` | {meta['matched_rows']:,} |"
            )

    if sparql_audit:
        md.append("\n## 4. SPARQL 1.1 Semantic Integration & Verification\n")
        md.append(f"- **Execution Status:** `{sparql_audit['status']}`" + (f" *(error: {sparql_audit['error']})*" if sparql_audit.get("error") else ""))
        md.append(f"- **RDF Graph:** `{sparql_audit['graph_ttl']}` (~{sparql_audit['approx_triples']:,} triples, SHA-256: `{sparql_audit['graph_sha256'][:12]}...`)")
        md.append(f"- **SPARQL Query:** `{sparql_audit['query_rq']}`")
        md.append(f"- **Matched Cross-Dataset Entity Groups:** **{sparql_audit['result_row_count']}**")
        smv = sparql_audit.get("star_merge_verification") or {}
        if smv.get("verified_multi_dataset_entities"):
            md.append(f"- **SPARQL Verification Query:** `{smv['query_rq']}`")
            md.append(
                f"- **SPARQL-Verified Multi-Dataset Geo Entities:** **{smv['verified_multi_dataset_entities']}** "
                f"(linked across up to **{smv['max_datasets_per_entity']}** distinct datasets)"
            )
            if smv.get("csv_geo_entities"):
                md.append(
                    f"- **CSV ↔ SPARQL Entity Agreement:** **{smv['csv_entities_verified_by_sparql']}/{smv['csv_geo_entities']}** "
                    f"(**{smv['agreement_pct']}%**)"
                )

    # 5. Automated Package Consistency Audit (SHA-256, row/col parity, CDIF 2.0 @id & PK, SSSOM FK)
    consistency_checks: List[Dict[str, str]] = []
    if integrated_path and integrated_path.exists():
        try:
            csv_sha_chk = sha256_file(integrated_path)
            with integrated_path.open(encoding="utf-8") as cf:
                crdr = csv.DictReader(cf)
                c_cols = crdr.fieldnames or []
                c_rows = list(crdr)
            cdif_p = out_dir / "integrated_dataset.cdif.jsonld"
            sssom_p = out_dir / "dim_geo.sssom.tsv"
            audit_sha_chk = (audit.get("prov:generated") or {}).get("sha256", "")
            if cdif_p.exists():
                cdif_j = json.loads(cdif_p.read_text(encoding="utf-8"))
                dist0 = (cdif_j.get("schema:distribution") or [{}])[0]
                cdif_sha_chk = ((dist0.get("spdx:checksum") or {}).get("spdx:checksumValue") or "")
                sha_ok = (csv_sha_chk == cdif_sha_chk == audit_sha_chk)
                consistency_checks.append({
                    "check": "SHA-256 Integrity",
                    "status": "PASS" if sha_ok else "FAIL",
                    "detail": f"CSV `{csv_sha_chk[:12]}...` matches CDIF `spdx:checksum` & `workflow_audit.json`.",
                })
                st = cdif_j.get("cdif:statistics") or {}
                vm_n = len(cdif_j.get("schema:variableMeasured") or [])
                pm_n = len(dist0.get("cdif:hasPhysicalMapping") or [])
                sc_n = len(((dist0.get("cdif:isStructuredBy") or {}).get("cdif:hasDataStructureComponent")) or [])
                cnt_ok = (st.get("rowCount") == len(c_rows)) and (st.get("columnCount") == len(c_cols) == vm_n == pm_n == sc_n)
                consistency_checks.append({
                    "check": "Row & Column Counts",
                    "status": "PASS" if cnt_ok else "FAIL",
                    "detail": f"{len(c_rows):,} rows × {len(c_cols)} cols across CSV, CDIF statistics, VariableMeasured ({vm_n}), PhysicalMapping ({pm_n}), StructureComponent ({sc_n}).",
                })
                vm_ids = {v.get("@id") for v in (cdif_j.get("schema:variableMeasured") or [])}
                pm_unres = len({(m.get("semantic_croissant:formats") or {}).get("@id") for m in (dist0.get("cdif:hasPhysicalMapping") or [])} - vm_ids)
                sc_unres = len({(c.get("cdif:indexes") or {}).get("@id") for c in (((dist0.get("cdif:isStructuredBy") or {}).get("cdif:hasDataStructureComponent")) or [])} - vm_ids)
                consistency_checks.append({
                    "check": "CDIF 2.0 `@id` Integrity",
                    "status": "PASS" if (pm_unres == 0 and sc_unres == 0) else "FAIL",
                    "detail": f"{pm_unres} unresolved TextMapping refs, {sc_unres} unresolved ComponentPosition refs.",
                })
                pk_cols = (((dist0.get("cdif:isStructuredBy") or {}).get("cdif:hasPrimaryKey") or {}).get("semantic_croissant:keyColumns")) or []
                pk_tuples = [tuple(r.get(c, "") for c in pk_cols) for r in c_rows] if all(c in c_cols for c in pk_cols) else []
                pk_dups = len(pk_tuples) - len(set(pk_tuples))
                consistency_checks.append({
                    "check": "Primary Key Uniqueness",
                    "status": "PASS" if (pk_cols and pk_dups == 0 and len(pk_tuples) == len(c_rows)) else "FAIL",
                    "detail": f"Key `{pk_cols}`: {len(set(pk_tuples)):,}/{len(c_rows):,} unique ({pk_dups} duplicates).",
                })
            if sssom_p.exists() and "cdif_sssom_geo_fk" in c_cols:
                sssom_objs = set()
                for line in sssom_p.read_text(encoding="utf-8").splitlines():
                    if line.startswith("#"):
                        continue
                    parts = line.split("\t")
                    if len(parts) >= 4 and parts[0] != "subject_id":
                        sssom_objs.add(parts[3])
                csv_fks = {r["cdif_sssom_geo_fk"] for r in c_rows if r.get("cdif_sssom_geo_fk")}
                orphans = len(csv_fks - sssom_objs)
                consistency_checks.append({
                    "check": "SSSOM Foreign Key Integrity",
                    "status": "PASS" if orphans == 0 else "FAIL",
                    "detail": f"{len(csv_fks):,} distinct CSV `cdif_sssom_geo_fk` values resolved in `dim_geo.sssom.tsv` ({len(sssom_objs):,} `object_id`s, {orphans} orphan FKs).",
                })
        except Exception as exc:
            consistency_checks.append({"check": "Consistency Audit", "status": "ERROR", "detail": str(exc)})

    if consistency_checks:
        audit["semantic_croissant:consistencyAudit"] = consistency_checks
        audit_path.write_text(json.dumps(audit, indent=2, ensure_ascii=False), encoding="utf-8")
        md.append("\n## 5. Package Consistency Audit\n")
        md.append("| Check | Result | Detail |")
        md.append("|---|---|---|")
        for chk in consistency_checks:
            md.append(f"| **{chk['check']}** | **{chk['status']}** | {chk['detail']} |")

    rep_path = out_dir / "workflow_report.md"
    rep_path.write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"\nSaved workflow report to {rep_path}")
    print(f"Saved audit JSON to {audit_path}")
    if sssom_dim:
        audit["semantic_croissant:sssomDimensionCrosswalk"] = {
            "sssom_path": sssom_dim["sssom_path"],
            "sssom_sha256": sssom_dim["sssom_sha256"],
            "mappings_count": sssom_dim["mappings_count"],
            "foreign_key_column": "cdif_sssom_geo_fk",
        }
    if preprocessed_datasets:
        audit["semantic_croissant:preprocessedDatasets"] = preprocessed_datasets
    if star_merge:
        audit["semantic_croissant:starSchemaMerge"] = {
            k: v for k, v in star_merge.items() if k != "geo_entities"
        }
    if sparql_audit:
        audit["semantic_croissant:sparqlIntegration"] = sparql_audit
    if integrated_path:
        print(f"Saved integrated dataset to {integrated_path}")


if __name__ == "__main__":
    main()
