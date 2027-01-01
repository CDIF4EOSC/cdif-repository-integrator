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
from typing import Any, Dict, List, Optional, Tuple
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


def fetch_from_elasticsearch(
    session: Any, dataset_arg: str
) -> Optional[Tuple[List[Dict[str, Any]], str, str, str, Dict[str, Any], str]]:
    """Look up cached Croissant metadata & variables across all Elasticsearch indices when ELASTIC_HOST is set."""
    es_host = os.environ.get("ELASTIC_HOST", "").strip().rstrip("/")
    if not es_host:
        return None
    raw = (dataset_arg or "").strip()
    if not raw:
        return None

    from urllib.parse import unquote as _unquote
    decoded = _unquote(raw)
    doi_m = re.search(r"(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)", decoded)
    doi = doi_m.group(1).rstrip(".,;)") if doi_m else ""

    should: List[Dict[str, Any]] = []
    candidates = [raw]
    if decoded != raw:
        candidates.append(decoded)
    if doi:
        candidates.extend([doi, f"doi:{doi}", f"https://doi.org/{doi}", f"http://dx.doi.org/{doi}"])
    seen_c: set = set()
    for c in candidates:
        if not c or c in seen_c:
            continue
        seen_c.add(c)
        should.append({"match_phrase": {"url": c}})
        should.append({"match_phrase": {"@id": c}})
        should.append({"match_phrase": {"citeAs": c}})
        should.append({"match_phrase": {"identifier": c}})

    if not should:
        return None

    query = {
        "size": 10,
        "query": {"bool": {"should": should, "minimum_should_match": 1}},
    }
    try:
        r = session.post(f"{es_host}/_all/_search", json=query, timeout=15)
        if not r.ok:
            return None
        hits = ((r.json() or {}).get("hits") or {}).get("hits") or []
    except Exception:
        return None

    if not hits:
        return None

    # Prefer a hit that has Croissant recordSet fields
    best_hit = None
    best_fields: List[Dict[str, Any]] = []
    for h in hits:
        src = h.get("_source") or {}
        if not isinstance(src, dict):
            continue
        rsets = src.get("recordSet") or []
        if isinstance(rsets, dict):
            rsets = [rsets]
        extracted: List[Dict[str, Any]] = []
        canon = str(src.get("url") or src.get("@id") or raw)
        for rs in rsets:
            if not isinstance(rs, dict):
                continue
            rs_name = str(rs.get("name") or rs.get("@id") or "default")
            flds = rs.get("field") or []
            if isinstance(flds, dict):
                flds = [flds]
            for fld in flds:
                if not isinstance(fld, dict):
                    continue
                fname = str(fld.get("name") or fld.get("@id") or "").strip()
                if not fname:
                    continue
                dt = fld.get("dataType") or "xsd:string"
                if isinstance(dt, list):
                    dt = dt[0] if dt else "xsd:string"
                dt_s = str(dt)
                if dt_s.startswith("sc:"):
                    dt_s = {"sc:Integer": "xsd:integer", "sc:Float": "xsd:double", "sc:Boolean": "xsd:boolean"}.get(dt_s, "xsd:string")
                extracted.append({
                    "record_set": rs_name,
                    "original_field": fname,
                    "data_type": dt_s,
                    "existing_description": str(fld.get("description") or "").strip(),
                    "source_dataset": canon,
                })
        if len(extracted) > len(best_fields):
            best_fields = extracted
            best_hit = h
        elif best_hit is None and (src.get("name") or src.get("recordSet")):
            best_hit = h

    if best_hit is None or not best_fields:
        return None

    cr = best_hit.get("_source") or {}
    idx_name = str(best_hit.get("_index") or "elasticsearch")
    ds_name = str(cr.get("name") or doi or raw.rstrip("/").rsplit("/", 1)[-1])
    canon_url = str(cr.get("url") or (f"https://doi.org/{doi}" if doi else raw))
    desc = str(cr.get("description") or "")
    md_text = f"# {ds_name}\n\n{desc}\n"
    _KEEP = (
        "description", "creator", "author", "license", "keywords", "datePublished",
        "dateModified", "publisher", "version", "citeAs", "citation",
        "includedInDataCatalog", "distribution",
    )
    src_meta = {k: cr[k] for k in _KEEP if cr.get(k) not in (None, "", [])}
    return best_fields, ds_name, canon_url, md_text, src_meta, idx_name


def _parse_xlsx_sheets(local_path: Path, max_rows: int = 50) -> List[Tuple[str, List[str], List[Dict[str, str]]]]:
    """Stdlib-only .xlsx reader returning [(sheet_name, headers, sample_rows), ...]."""
    import zipfile
    import xml.etree.ElementTree as ET

    out: List[Tuple[str, List[str], List[Dict[str, str]]]] = []
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(local_path, "r") as zf:
        shared: List[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root_ss = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root_ss.findall("m:si", ns):
                txt = "".join(t.text or "" for t in si.findall(".//m:t", ns))
                shared.append(txt)

        sheet_entries: List[Tuple[str, str]] = []
        if "xl/workbook.xml" in zf.namelist() and "xl/_rels/workbook.xml.rels" in zf.namelist():
            wb = ET.fromstring(zf.read("xl/workbook.xml"))
            rels = ET.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
            rid_to_target = {}
            for rel in rels:
                rid = rel.attrib.get("Id")
                tgt = rel.attrib.get("Target", "")
                if rid and tgt:
                    rid_to_target[rid] = tgt.lstrip("/")
            for sh in wb.findall(".//m:sheet", ns):
                sname = sh.attrib.get("name") or "Sheet"
                rid = sh.attrib.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id") or ""
                tgt = rid_to_target.get(rid, "")
                if tgt and not tgt.startswith("xl/"):
                    tgt = f"xl/{tgt}"
                if tgt in zf.namelist():
                    sheet_entries.append((sname, tgt))
        if not sheet_entries:
            for nm in sorted(zf.namelist()):
                if nm.startswith("xl/worksheets/sheet") and nm.endswith(".xml"):
                    sheet_entries.append((Path(nm).stem, nm))

        def _col_idx(ref: str) -> int:
            col = "".join(ch for ch in ref if ch.isalpha()).upper()
            idx = 0
            for ch in col:
                idx = idx * 26 + (ord(ch) - ord("A") + 1)
            return max(0, idx - 1)

        for sname, spath in sheet_entries:
            root = ET.fromstring(zf.read(spath))
            rows_raw: List[List[str]] = []
            for row in root.findall(".//m:sheetData/m:row", ns):
                vals: Dict[int, str] = {}
                max_c = -1
                for c in row.findall("m:c", ns):
                    ci = _col_idx(c.attrib.get("r", "A1"))
                    ctype = c.attrib.get("t", "")
                    val = ""
                    if ctype == "s":
                        v_el = c.find("m:v", ns)
                        if v_el is not None and v_el.text and v_el.text.isdigit():
                            si = int(v_el.text)
                            val = shared[si] if 0 <= si < len(shared) else ""
                    elif ctype == "inlineStr":
                        val = "".join(t.text or "" for t in c.findall(".//m:t", ns))
                    else:
                        v_el = c.find("m:v", ns)
                        val = (v_el.text or "") if v_el is not None else ""
                    val = val.strip()
                    if val:
                        vals[ci] = val
                        if ci > max_c:
                            max_c = ci
                if max_c >= 0:
                    rows_raw.append([vals.get(i, "") for i in range(max_c + 1)])
                if len(rows_raw) >= max_rows + 5:
                    break
            if not rows_raw:
                continue
            # Pick the first row with >= 2 non-empty cells as header (skips single-cell title banners)
            hdr_idx = 0
            for i, rr in enumerate(rows_raw[:5]):
                if sum(1 for x in rr if x) >= 2:
                    hdr_idx = i
                    break
            headers = [h.strip() for h in rows_raw[hdr_idx] if h.strip()]
            raw_hdr = rows_raw[hdr_idx]
            sample_rows: List[Dict[str, str]] = []
            for rr in rows_raw[hdr_idx + 1 : hdr_idx + 1 + max_rows]:
                row_d = {}
                for ci, h in enumerate(raw_hdr):
                    h_clean = h.strip()
                    if h_clean:
                        row_d[h_clean] = rr[ci] if ci < len(rr) else ""
                if any(row_d.values()):
                    sample_rows.append(row_d)
            if headers:
                out.append((sname, headers, sample_rows))
    return out


def is_scidb_dataset(dataset_arg: str) -> bool:
    s = (dataset_arg or "").lower()
    return "scidb.cn/" in s and "datasetid=" in s


def fetch_scidb_dataset(session: Any, raw_url: str) -> Tuple[List[Dict[str, Any]], str, str, str, Dict[str, Any]]:
    """Fetch ScienceDB (scidb.cn) dataset metadata and file download URLs."""
    from urllib.parse import parse_qs, unquote as _unquote
    u = urlparse(raw_url.strip())
    qs = parse_qs(u.query)
    ds_id = (qs.get("dataSetId") or qs.get("datasetId") or [""])[0].strip()
    ver = (qs.get("version") or ["V1"])[0].strip() or "V1"

    content: Dict[str, Any] = {}
    if ds_id:
        try:
            r = session.get(
                f"https://www.scidb.cn/api/sdb-dataset-service/dataset/details/{ds_id}?version={ver}&mode=front",
                timeout=20,
            )
            if r.ok:
                content = ((r.json() or {}).get("data") or {}).get("Content") or {}
        except Exception:
            pass

    ds_name = str(content.get("titleEn") or content.get("titleZh") or ds_id or "scidb_dataset").strip()
    doi = str(content.get("doi") or "").strip()
    canon_url = f"https://doi.org/{doi}" if doi else raw_url.strip()
    intro = str(content.get("introductionEn") or content.get("introductionZh") or "").strip()
    intro_clean = re.sub(r"\s+", " ", re.sub(r"(?is)<[^>]+>", " ", intro)).strip()
    md_text = f"# {ds_name}\n\nSource: {raw_url.strip()}\n"
    if doi:
        md_text += f"DOI: https://doi.org/{doi}\n"
    if intro_clean:
        md_text += f"\n{intro_clean}\n"

    dist_v: List[Dict[str, Any]] = []
    if ds_id:
        try:
            rf = session.get(
                f"https://www.scidb.cn/api/gin-sdb-filetree/getAllUrl?dataSetId={ds_id}&version={ver}",
                timeout=20,
            )
            if rf.ok and rf.text.strip():
                for line in rf.text.splitlines():
                    furl = line.strip()
                    if not furl.startswith(("http://", "https://")):
                        continue
                    fqs = parse_qs(urlparse(furl).query)
                    fname = _unquote((fqs.get("fileName") or fqs.get("path") or [furl.rsplit("/", 1)[-1]])[0]).lstrip("/")
                    ext = Path(fname).suffix.lower()
                    enc = {
                        ".csv": "text/csv",
                        ".tsv": "text/tab-separated-values",
                        ".tab": "text/tab-separated-values",
                        ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        ".xls": "application/vnd.ms-excel",
                        ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        ".pdf": "application/pdf",
                    }.get(ext, "application/octet-stream")
                    dist_v.append({
                        "@type": "cr:FileObject",
                        "name": fname,
                        "contentUrl": furl,
                        "encodingFormat": enc,
                    })
        except Exception:
            pass

    kw = content.get("keywordEn") or content.get("keywordZh") or []
    src_meta: Dict[str, Any] = {
        "name": ds_name,
        "description": intro_clean,
        "url": canon_url,
        "keywords": kw if isinstance(kw, list) else [],
        "publisher": {"@type": "Organization", "name": "Science Data Bank (ScienceDB)"},
        "distribution": dist_v,
    }
    return [], ds_name, canon_url, md_text, src_meta


def is_dataverse_dataset(dataset_arg: str) -> bool:
    s = (dataset_arg or "").lower()
    return "persistentid=" in s or ("dataverse" in s and "dataset" in s)


def parse_dataverse_url(dataset_arg: str) -> Tuple[str, str]:
    """Extract (base_host, persistent_id) from a Dataverse dataset or export URL."""
    from urllib.parse import unquote as _unquote
    u = urlparse((dataset_arg or "").strip())
    base_host = f"{u.scheme}://{u.netloc}" if u.scheme and u.netloc else os.environ.get("DATAVERSE_HOST", "https://dataverse.nl").rstrip("/")
    m = re.search(r"persistentId=([^&]+)", u.query, re.I)
    pid = _unquote(m.group(1)) if m else ""
    return base_host, pid


def _fetch_text_via_cdp(url: str, timeout: int = 25, wait_js: float = 0.0) -> Tuple[str, str]:
    """Fetch rendered (title, body.innerText) through a remote Chrome DevTools endpoint (CHROME_DEVTOOLS_URL)."""
    devtools_url = os.environ.get("CHROME_DEVTOOLS_URL", "").strip().rstrip("/")
    if not devtools_url:
        return "", ""
    try:
        import asyncio
        import socket
        import websockets
        import requests as _req
        from urllib.parse import urlparse as _urlparse

        parsed_dt = _urlparse(devtools_url)
        dt_port = parsed_dt.port or 9222
        dt_ip = socket.gethostbyname(parsed_dt.hostname or "127.0.0.1")
        dt_base = f"http://{dt_ip}:{dt_port}"
        r = _req.put(f"{dt_base}/json/new?about:blank", timeout=5)
        if not r.ok:
            r = _req.get(f"{dt_base}/json/new?about:blank", timeout=5)
        tab = r.json()
        ws_url = tab.get("webSocketDebuggerUrl", "")
        tab_id = tab.get("id", "")
        if not ws_url:
            return "", ""
        ws_parsed = _urlparse(ws_url)
        ws_url = f"ws://{dt_ip}:{dt_port}{ws_parsed.path}"

        async def _run() -> Tuple[str, str]:
            async with websockets.connect(
                ws_url,
                max_size=50 * 1024 * 1024,
                open_timeout=10,
            ) as ws:
                await ws.send(json.dumps({"id": 1, "method": "Page.enable"}))
                await ws.send(json.dumps({"id": 2, "method": "Page.navigate", "params": {"url": url}}))
                deadline = time.time() + timeout
                loaded = False
                while time.time() < deadline:
                    try:
                        raw = await asyncio.wait_for(ws.recv(), timeout=1.0)
                    except asyncio.TimeoutError:
                        continue
                    msg = json.loads(raw)
                    if msg.get("method") == "Page.loadEventFired":
                        loaded = True
                        break
                if not loaded:
                    return "", ""
                if wait_js > 0:
                    await asyncio.sleep(wait_js)
                await ws.send(json.dumps({
                    "id": 3,
                    "method": "Runtime.evaluate",
                    "params": {
                        "expression": "JSON.stringify({title: document.title || '', text: document.body ? document.body.innerText : ''})",
                        "returnByValue": True,
                    },
                }))
                while time.time() < deadline + wait_js + 5:
                    raw = await asyncio.wait_for(ws.recv(), timeout=5.0)
                    msg = json.loads(raw)
                    if msg.get("id") == 3:
                        val = (((msg.get("result") or {}).get("result") or {}).get("value")) or ""
                        if val:
                            obj = json.loads(val)
                            return str(obj.get("title") or ""), str(obj.get("text") or "")
                        return "", ""
                return "", ""

        title, text = asyncio.run(_run())
        if tab_id:
            try:
                _req.get(f"{dt_base}/json/close/{tab_id}", timeout=3)
            except Exception:
                pass
        return title, text
    except Exception:
        return "", ""


def _fetch_json_via_cdp(url: str, timeout: int = 25) -> Dict[str, Any]:
    """Fetch a JSON URL through a remote Chrome DevTools endpoint (CHROME_DEVTOOLS_URL)."""
    _, text = _fetch_text_via_cdp(url, timeout=timeout, wait_js=0.0)
    try:
        if text.strip().startswith("{"):
            data = json.loads(text)
            return data if isinstance(data, dict) else {}
    except Exception:
        pass
    return {}


def fetch_datacite_metadata(session: Any, text_or_url: str) -> Dict[str, Any]:
    """Fetch dataset metadata from DataCite REST API if text_or_url contains a DOI."""
    from urllib.parse import unquote as _unquote
    doi_m = re.search(r"(10\.\d{4,9}/[-._;()/:A-Za-z0-9]+)", _unquote(text_or_url or ""))
    if not doi_m:
        return {}
    doi_clean = doi_m.group(1).rstrip(".,;)")
    try:
        rdc = session.get(f"https://api.datacite.org/dois/{doi_clean}", timeout=15)
        if not rdc.ok:
            return {}
        print(f"  [DataCite] Fetched metadata from https://api.datacite.org/dois/{doi_clean}", flush=True)
        import html as _html
        attrs = ((rdc.json() or {}).get("data") or {}).get("attributes") or {}
        titles = [str(t.get("title") or "").strip() for t in (attrs.get("titles") or []) if isinstance(t, dict) and t.get("title")]
        descs = [
            re.sub(r"\s+", " ", re.sub(r"(?is)<[^>]+>", " ", _html.unescape(str(d.get("description") or "")))).strip()
            for d in (attrs.get("descriptions") or [])
            if isinstance(d, dict) and d.get("description")
        ]
        creators = [
            {"@type": "Person", "name": str(c.get("name") or "").strip()}
            for c in (attrs.get("creators") or [])
            if isinstance(c, dict) and c.get("name")
        ]
        subjects = [
            str(s.get("subject") or "").strip()
            for s in (attrs.get("subjects") or [])
            if isinstance(s, dict) and s.get("subject")
        ]
        return {
            "name": titles[0] if titles else doi_clean,
            "description": "\n\n".join(d for d in descs if d),
            "url": f"https://doi.org/{doi_clean}",
            "creator": creators,
            "keywords": subjects,
            "publisher": str(attrs.get("publisher") or ""),
            "datePublished": str(attrs.get("publicationYear") or ""),
        }
    except Exception:
        return {}


def fetch_dataverse_croissant(session: Any, base_host: str, pid: str, raw_url: str) -> Tuple[List[Dict[str, Any]], str, str, str, Dict[str, Any]]:
    """Fetch Dataverse Croissant JSON-LD from <host>/api/datasets/export?exporter=croissant&persistentId=<pid>."""
    from urllib.parse import quote as _quote
    cr_url = f"{base_host.rstrip('/')}/api/datasets/export?exporter=croissant&persistentId={_quote(pid, safe='')}" if pid else raw_url
    headers = {}
    dv_tok = os.environ.get("DATAVERSE_TOKEN", "").strip()
    if dv_tok:
        headers["X-Dataverse-key"] = dv_tok
    try:
        r = session.get(cr_url, headers=headers, timeout=25)
        cr = r.json() if (r.ok and r.text.strip()) else {}
    except Exception:
        cr = {}
    if not isinstance(cr, dict):
        cr = {}
    if not cr:
        cr = _fetch_json_via_cdp(cr_url, timeout=25)
    if not cr and pid:
        # Fallback for older Dataverse instances without the Croissant exporter:
        # query standard Dataverse native JSON API (/api/datasets/:persistentId/?persistentId=...)
        nat_url = f"{base_host.rstrip('/')}/api/datasets/:persistentId/?persistentId={_quote(pid, safe='')}"
        try:
            rn = session.get(nat_url, headers=headers, timeout=25)
            nd = rn.json() if (rn.ok and rn.text.strip()) else {}
        except Exception:
            nd = {}
        ddata = (nd.get("data") or {}) if isinstance(nd, dict) else {}
        lv = (ddata.get("latestVersion") or {}) if isinstance(ddata, dict) else {}
        cit_fields = (((lv.get("metadataBlocks") or {}).get("citation") or {}).get("fields") or [])
        title_v, desc_v, authors_v, kw_v = "", "", [], []
        for cf in cit_fields:
            if not isinstance(cf, dict):
                continue
            tn = cf.get("typeName")
            val = cf.get("value")
            if tn == "title" and isinstance(val, str):
                title_v = val
            elif tn == "dsDescription" and isinstance(val, list):
                parts = [
                    str((item.get("dsDescriptionValue") or {}).get("value") or "")
                    for item in val if isinstance(item, dict)
                ]
                desc_v = "\n\n".join(p for p in parts if p)
            elif tn == "author" and isinstance(val, list):
                for item in val:
                    if isinstance(item, dict):
                        an = (item.get("authorName") or {}).get("value")
                        if an:
                            authors_v.append({"@type": "Person", "name": str(an)})
            elif tn == "keyword" and isinstance(val, list):
                for item in val:
                    if isinstance(item, dict):
                        kv = (item.get("keywordValue") or {}).get("value")
                        if kv:
                            kw_v.append(str(kv))
        dist_v = []
        for df_wrap in (lv.get("files") or []):
            if not isinstance(df_wrap, dict):
                continue
            df = df_wrap.get("dataFile") or {}
            fid = df.get("id")
            fname = df.get("filename") or df_wrap.get("label") or f"file_{fid}"
            dist_v.append({
                "@type": "cr:FileObject",
                "name": str(fname),
                "description": str(df.get("description") or df_wrap.get("description") or ""),
                "contentUrl": f"{base_host.rstrip('/')}/api/access/datafile/{fid}" if fid else "",
                "encodingFormat": str(df.get("contentType") or "application/octet-stream"),
                "contentSize": f"{df.get('filesize')} B" if df.get("filesize") is not None else "",
            })
        lic_obj = lv.get("license")
        lic_uri = lic_obj.get("uri") if isinstance(lic_obj, dict) else (str(lic_obj) if lic_obj else "")
        if title_v or desc_v or dist_v:
            cr = {
                "name": title_v or pid,
                "description": desc_v,
                "url": raw_url,
                "datePublished": str(lv.get("releaseTime") or ddata.get("publicationDate") or ""),
                "license": lic_uri,
                "creator": authors_v,
                "keywords": kw_v,
                "distribution": dist_v,
            }
    if not cr and pid:
        # Fallback to DataCite REST API when Dataverse is rate-limiting (HTTP 429) or unreachable
        cr = fetch_datacite_metadata(session, pid)
    ds_name = str(cr.get("name") or pid or "dataverse_dataset").strip()
    canon_url = str(cr.get("url") or raw_url).strip()
    desc = str(cr.get("description") or "").strip()
    md_text = f"# {ds_name}\n\nSource: {canon_url}\nCroissant: {cr_url}\n\n{desc}\n"

    fields: List[Dict[str, Any]] = []
    seen = set()
    rsets = cr.get("recordSet") or []
    if isinstance(rsets, dict):
        rsets = [rsets]
    for rs in rsets:
        if not isinstance(rs, dict):
            continue
        rs_name = str(rs.get("name") or rs.get("@id") or "default")
        flds = rs.get("field") or []
        if isinstance(flds, dict):
            flds = [flds]
        for fl in flds:
            if not isinstance(fl, dict):
                continue
            fname = str(fl.get("name") or fl.get("@id") or "").strip()
            if "/" in fname:
                fname = fname.rsplit("/", 1)[-1]
            if not fname or fname in seen:
                continue
            seen.add(fname)
            dt = fl.get("dataType") or "sc:Text"
            if isinstance(dt, list):
                dt = dt[0] if dt else "sc:Text"
            fields.append({
                "original_field": fname,
                "data_type": str(dt),
                "existing_description": str(fl.get("description") or ""),
                "record_set": rs_name,
                "source_dataset": canon_url,
            })
    if not fields:
        for dist in (cr.get("distribution") or []):
            if not isinstance(dist, dict):
                continue
            dname = str(dist.get("name") or dist.get("contentUrl") or "").strip()
            if not dname:
                continue
            enc = str(dist.get("encodingFormat") or "")
            fields.append({
                "original_field": dname,
                "data_type": "xsd:string",
                "existing_description": str(dist.get("description") or f"Distribution file `{dname}` ({enc})"),
                "record_set": "distribution_files",
                "source_dataset": canon_url,
            })
    _PRESERVE_DV_KEYS = (
        "creator", "author", "publisher", "citeAs", "citation", "keywords",
        "sameAs", "dateCreated", "datePublished", "dateModified", "inLanguage",
        "isAccessibleForFree", "license", "version", "alternateName",
        "includedInDataCatalog", "thumbnailUrl", "temporalCoverage", "spatialCoverage",
        "distribution",
    )
    src_meta = {k: cr[k] for k in _PRESERVE_DV_KEYS if cr.get(k) not in (None, "", [])}
    return fields, ds_name, canon_url, md_text, src_meta


def is_openml_dataset(dataset_arg: str) -> bool:
    return "openml.org/" in (dataset_arg or "").lower()


def parse_openml_dataset_id(dataset_arg: str) -> str:
    """Extract numeric OpenML dataset ID from /d/<id>, /croissant/dataset/<id>, or ?id=<id>."""
    s = (dataset_arg or "").strip()
    m = re.search(r"/(?:d|croissant/dataset)/(\d+)", s)
    if m:
        return m.group(1)
    m2 = re.search(r"[?&]id=(\d+)", s)
    if m2:
        return m2.group(1)
    return s.rstrip("/").rsplit("/", 1)[-1]


def fetch_openml_croissant(session: Any, dataset_id: str, raw_url: str) -> Tuple[List[Dict[str, Any]], str, str, str]:
    """Fetch OpenML Croissant JSON-LD from https://www.openml.org/croissant/dataset/<id>."""
    cr_url = f"https://www.openml.org/croissant/dataset/{dataset_id}"
    canon_url = f"https://www.openml.org/d/{dataset_id}"
    r = session.get(cr_url, timeout=25)
    cr = r.json() if r.ok else {}
    ds_name = str(cr.get("name") or f"openml_{dataset_id}").strip()
    desc = str(cr.get("description") or "").strip()
    md_text = f"# {ds_name}\n\nSource: {canon_url}\nCroissant: {cr_url}\n\n{desc}\n"
    fields: List[Dict[str, Any]] = []
    seen = set()
    rsets = cr.get("recordSet") or []
    if isinstance(rsets, dict):
        rsets = [rsets]
    for rs in rsets:
        if not isinstance(rs, dict):
            continue
        rs_name = str(rs.get("name") or rs.get("@id") or "default")
        flds = rs.get("field") or []
        if isinstance(flds, dict):
            flds = [flds]
        for fl in flds:
            if not isinstance(fl, dict):
                continue
            fname = str(fl.get("name") or fl.get("@id") or "").strip()
            if "/" in fname:
                fname = fname.rsplit("/", 1)[-1]
            if not fname or fname in seen:
                continue
            seen.add(fname)
            dt = fl.get("dataType") or "sc:Text"
            if isinstance(dt, list):
                dt = dt[0] if dt else "sc:Text"
            fields.append({
                "original_field": fname,
                "data_type": str(dt),
                "existing_description": str(fl.get("description") or ""),
                "record_set": rs_name,
                "source_dataset": canon_url,
            })
    _PRESERVE_CR_KEYS = (
        "creator", "author", "publisher", "citeAs", "citation", "keywords",
        "sameAs", "dateCreated", "datePublished", "dateModified", "inLanguage",
        "isAccessibleForFree", "license", "version", "alternateName",
        "includedInDataCatalog", "thumbnailUrl", "distribution",
    )
    src_meta = {k: cr[k] for k in _PRESERVE_CR_KEYS if cr.get(k) not in (None, "", [])}
    return fields, ds_name, canon_url, md_text, src_meta


def is_kaggle_dataset(dataset_arg: str) -> bool:
    return "kaggle.com/datasets/" in (dataset_arg or "").lower()


def parse_kaggle_dataset_id(dataset_arg: str) -> str:
    """Extract 'owner/slug' from a Kaggle dataset URL."""
    path = urlparse((dataset_arg or "").strip()).path.strip("/")
    if path.startswith("datasets/"):
        path = path[len("datasets/"):]
    parts = [p for p in path.split("/") if p]
    return "/".join(parts[:2]) if len(parts) >= 2 else path


def fetch_kaggle_croissant(session: Any, slug: str, ds_url: str) -> Tuple[List[Dict[str, Any]], str, str, str]:
    """Fetch Kaggle Croissant JSON-LD (official endpoint with local ES kaggle index fallback).
    Returns (fields, ds_name, ds_url, md_text)."""
    cr: Dict[str, Any] = {}
    # 1. Try Kaggle official Croissant download endpoint (supports KGAT_ Bearer token or Basic Auth)
    kg_user = os.environ.get("KAGGLE_USERNAME", "").strip()
    kg_key = (os.environ.get("KAGGLE_API_TOKEN") or os.environ.get("KAGGLE_KEY") or "").strip()
    if not kg_key:
        kj = Path.home() / ".kaggle" / "kaggle.json"
        if kj.exists():
            try:
                kobj = json.loads(kj.read_text(encoding="utf-8"))
                kg_user = str(kobj.get("username") or "").strip()
                kg_key = str(kobj.get("key") or "").strip()
            except Exception:
                pass
    kg_headers = {"Authorization": f"Bearer {kg_key}"} if kg_key.startswith("KGAT_") else {}
    kg_auth = (kg_user, kg_key) if (kg_user and kg_key and not kg_key.startswith("KGAT_")) else None
    try:
        r = session.get(
            f"https://www.kaggle.com/datasets/{slug}/croissant/download",
            headers=kg_headers,
            auth=kg_auth,
            timeout=25,
        )
        if r.ok:
            cr = r.json()
    except Exception:
        pass

    # 2. Fallback to configured Elasticsearch kaggle index (config.json)
    if not cr:
        cfg_path = Path("config.json")
        if not cfg_path.exists():
            cfg_path = _CLI_DIR.parent / "config.json"
        if cfg_path.exists():
            try:
                es_url = (json.loads(cfg_path.read_text(encoding="utf-8")).get("elasticsearch") or {}).get("url", "")
                if es_url:
                    base = es_url.rstrip("/")
                    if not base.startswith(("http://", "https://")):
                        base = f"http://{base}"
                    er = session.post(
                        f"{base}/kaggle/_search",
                        json={"size": 1, "query": {"match_phrase": {"url": slug}}},
                        timeout=15,
                    )
                    hits = (er.json().get("hits") or {}).get("hits") or []
                    if hits:
                        cr = hits[0].get("_source") or {}
            except Exception:
                pass

    if not cr:
        return [], slug, ds_url, ""

    ds_name = str(cr.get("name") or slug)
    canon_url = str(cr.get("url") or ds_url)
    desc = str(cr.get("description") or "")
    kws = cr.get("keywords") or []
    lic = cr.get("license")
    lic_name = lic.get("name", "") if isinstance(lic, dict) else str(lic or "")
    creator = cr.get("creator")
    creator_name = creator.get("name", "") if isinstance(creator, dict) else str(creator or "")
    md_lines = [
        f"# {ds_name} — Kaggle Dataset Metadata",
        "",
        f"- **URL:** {canon_url}",
    ]
    if creator_name:
        md_lines.append(f"- **Creator:** {creator_name}")
    if lic_name:
        md_lines.append(f"- **License:** {lic_name}")
    if cr.get("dateModified"):
        md_lines.append(f"- **Last Modified:** {cr['dateModified']}")
    if kws:
        md_lines.append(f"- **Keywords:** {', '.join(str(k) for k in kws[:15])}")
    md_lines.extend(["", desc])
    md_text = "\n".join(md_lines)

    fields: List[Dict[str, Any]] = []
    seen = set()
    rsets = cr.get("recordSet") or []
    if isinstance(rsets, dict):
        rsets = [rsets]
    for rs in rsets:
        if not isinstance(rs, dict):
            continue
        rs_name = str(rs.get("name") or rs.get("@id") or "default")
        flds = rs.get("field") or []
        if isinstance(flds, dict):
            flds = [flds]
        for fl in flds:
            if not isinstance(fl, dict):
                continue
            fname = str(fl.get("name") or fl.get("@id") or "").strip()
            if "/" in fname:
                fname = fname.rsplit("/", 1)[-1]
            if not fname or fname in seen:
                continue
            seen.add(fname)
            dt = fl.get("dataType") or "sc:Text"
            if isinstance(dt, list):
                dt = dt[0] if dt else "sc:Text"
            fields.append({
                "original_field": fname,
                "data_type": str(dt),
                "existing_description": str(fl.get("description") or ""),
                "record_set": rs_name,
                "source_dataset": canon_url,
            })
    # Fallback for non-CSV Kaggle datasets (e.g. SQLite like hugomathien/soccer):
    # 1. If a .sqlite/.db distribution exists and KAGGLE_KEY is set, download & inspect all tables/columns via sqlite3.
    if not fields and isinstance(cr, dict):
        dists = [d for d in (cr.get("distribution") or []) if isinstance(d, dict)]
        has_sqlite = any(
            str(d.get("name") or d.get("contentUrl") or "").lower().endswith((".sqlite", ".sqlite3", ".db"))
            for d in dists
        )
        k_key = (os.environ.get("KAGGLE_API_TOKEN") or os.environ.get("KAGGLE_KEY") or "").strip()
        k_user = os.environ.get("KAGGLE_USERNAME", "").strip()
        if has_sqlite and k_key:
            try:
                import sqlite3
                import zipfile
                cache_dir = Path.home() / ".cache" / "sci-cdif" / "kaggle_sqlite" / repo_id.replace("/", "__")
                cache_dir.mkdir(parents=True, exist_ok=True)
                sqlite_files = list(cache_dir.rglob("*.sqlite")) + list(cache_dir.rglob("*.sqlite3")) + list(cache_dir.rglob("*.db"))
                if not sqlite_files:
                    dl_url = f"https://www.kaggle.com/api/v1/datasets/download/{repo_id}"
                    headers = {"Authorization": f"Bearer {k_key}"} if k_key.startswith("KGAT_") else {}
                    auth = None if k_key.startswith("KGAT_") else (k_user, k_key)
                    zpath = cache_dir / "dataset.zip"
                    with session.get(dl_url, headers=headers, auth=auth, stream=True, timeout=180) as dr:
                        if dr.ok:
                            with zpath.open("wb") as zf:
                                for chunk in dr.iter_content(chunk_size=1024 * 1024):
                                    if chunk:
                                        zf.write(chunk)
                            with zipfile.ZipFile(zpath, "r") as z:
                                z.extractall(cache_dir)
                            zpath.unlink(missing_ok=True)
                    sqlite_files = list(cache_dir.rglob("*.sqlite")) + list(cache_dir.rglob("*.sqlite3")) + list(cache_dir.rglob("*.db"))
                if sqlite_files:
                    conn = sqlite3.connect(str(sqlite_files[0]))
                    cur = conn.cursor()
                    tables = [
                        r[0] for r in cur.execute(
                            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name"
                        ).fetchall()
                    ]
                    for tbl in tables:
                        for _cid, cname, ctype, _nn, _dflt, _pk in cur.execute(f'PRAGMA table_info("{tbl}")').fetchall():
                            ct = (ctype or "").upper()
                            xsd = "xsd:integer" if "INT" in ct else ("xsd:double" if any(x in ct for x in ("REAL", "FLOA", "DOUB", "NUM", "DEC")) else "xsd:string")
                            fields.append({
                                "original_field": f"{tbl}.{cname}",
                                "data_type": xsd,
                                "existing_description": f"Column `{cname}` ({ctype or 'TEXT'}) in SQLite table `{tbl}`.",
                                "record_set": tbl,
                                "source_dataset": canon_url,
                            })
                    conn.close()
            except Exception:
                pass
        # 2. Otherwise fall back to listing distribution files
        if not fields:
            for dist in dists:
                dname = str(dist.get("name") or dist.get("contentUrl") or "").strip()
                if not dname:
                    continue
                enc = str(dist.get("encodingFormat") or "")
                fields.append({
                    "original_field": dname,
                    "data_type": "xsd:string",
                    "existing_description": str(dist.get("description") or f"Distribution file `{dname}` ({enc})"),
                    "record_set": "distribution_files",
                    "source_dataset": canon_url,
                })
    _PRESERVE_CR_KEYS = (
        "creator", "author", "publisher", "citeAs", "citation", "keywords",
        "sameAs", "dateCreated", "datePublished", "dateModified", "inLanguage",
        "isAccessibleForFree", "license", "version", "alternateName",
        "includedInDataCatalog", "thumbnailUrl", "distribution",
    )
    src_meta = {k: cr[k] for k in _PRESERVE_CR_KEYS if cr.get(k) not in (None, "", [])}
    return fields, ds_name, canon_url, md_text, src_meta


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
    _PRESERVE_HF_KEYS = (
        "creator", "author", "publisher", "citeAs", "citation", "keywords",
        "sameAs", "dateCreated", "datePublished", "dateModified", "inLanguage",
        "isAccessibleForFree", "license", "version", "alternateName",
        "includedInDataCatalog", "thumbnailUrl", "distribution",
    )
    src_meta = {k: doc[k] for k in _PRESERVE_HF_KEYS if doc.get(k) not in (None, "", [])}
    return fields_out, ds_name, ds_url, src_meta


def structure_readme_with_llm(
    session: Any,
    ollama_url: str,
    model: str,
    ds_name: str,
    ds_url: str,
    md_text: str,
) -> str:
    """Ask Ollama to reorganize raw README / webpage text into clean logical Markdown sections."""
    if not md_text.strip():
        return md_text
    prompt = (
        f"You are formatting raw webpage/README text for '{ds_name}' ({ds_url}) into clean logical Markdown blocks.\n\n"
        f"=== RAW CONTENT ===\n{md_text[:10000]}\n\n"
        "STRICT RULES:\n"
        "1. Do NOT summarize, paraphrase, or translate the text. Keep the ORIGINAL language and wording verbatim.\n"
        "2. Preserve all original titles, timestamps/dates, questions, indicators, variable names, and links exactly as written.\n"
        "3. Split the original content into logical Markdown blocks using appropriate headings (#, ##, ###), bullet lists, and blank lines.\n"
        "4. Only remove pure UI/navigation boilerplate (e.g. 'Ga naar hoofdinhoud', 'Jump to main content', 'Deel deze pagina', 'Print', 'Uw mening').\n"
        "5. Do NOT invent or add any text that is not in the raw content.\n\n"
        "Return ONLY the formatted original Markdown:"
    )
    r = session.post(
        f"{ollama_url.rstrip('/')}/api/chat",
        json={
            "model": model,
            "think": False,
            "stream": False,
            "messages": [{"role": "user", "content": prompt}],
            "options": {"temperature": 0.1, "num_predict": 2048},
        },
        timeout=90,
    )
    r.raise_for_status()
    structured = ((r.json().get("message") or {}).get("content") or "").strip()
    return (structured + "\n") if len(structured) >= 80 else md_text


def extract_geospatial_entities(
    session: Any,
    ds_name: str,
    ds_url: str,
    markdown_ctx: str,
    ollama_url: str = "",
    model: str = "",
    use_llm: bool = False,
) -> List[Dict[str, Any]]:
    """Detect geospatial entities (countries, regions, cities) from URL, title, and Markdown context."""
    places: List[Dict[str, Any]] = []
    seen: set = set()

    def _add_place(name: str, code: str = "", ptype: str = "Place") -> None:
        n = (name or "").strip()
        if not n or n.lower() in seen:
            return
        seen.add(n.lower())
        obj: Dict[str, Any] = {"@type": "Place", "name": n}
        if code:
            obj["identifier"] = code.strip().upper()
        if ptype:
            obj["additionalType"] = ptype.strip()
        places.append(obj)

    if use_llm and ollama_url and markdown_ctx.strip():
        try:
            prompt = (
                f"Extract geospatial entities (countries, regions, states, cities) covered by the dataset '{ds_name}' ({ds_url}).\n\n"
                f"=== CONTEXT ===\n{markdown_ctx[:6000]}\n\n"
                "Return ONLY a JSON array of objects (up to 10 places, or [] if none), each with:\n"
                '  - "name": canonical English place name (e.g. "Netherlands", "Estonia", "Europe")\n'
                '  - "iso_code": ISO 3166-1 alpha-2 or region code if applicable (e.g. "NL", "EE", "EU"), or ""\n'
                '  - "type": "Country", "Region", "State", or "City"\n\n'
                "JSON array:"
            )
            r = session.post(
                f"{ollama_url.rstrip('/')}/api/chat",
                json={
                    "model": model,
                    "think": False,
                    "stream": False,
                    "messages": [{"role": "user", "content": prompt}],
                    "options": {"temperature": 0.0, "num_predict": 1024},
                },
                timeout=60,
            )
            if r.ok:
                content = (r.json().get("message") or {}).get("content") or ""
                m = re.search(r"\[.*\]", content, re.S)
                if m:
                    arr = json.loads(m.group(0))
                    if isinstance(arr, list):
                        for item in arr:
                            if isinstance(item, dict) and item.get("name"):
                                _add_place(
                                    str(item.get("name")),
                                    str(item.get("iso_code") or ""),
                                    str(item.get("type") or "Place"),
                                )
        except Exception:
            pass

    if not places:
        # Lightweight deterministic fallback from text + ccTLD
        blob = f"{ds_name} {ds_url} {markdown_ctx[:4000]}".lower()
        _PATTERNS = [
            (r"\b(nederland|netherlands|dutch|cbs\.nl|dataverse\.nl)\b", "Netherlands", "NL", "Country"),
            (r"\b(estonia|eesti|stat\.ee)\b", "Estonia", "EE", "Country"),
            (r"\b(france|cirad\.fr)\b", "France", "FR", "Country"),
            (r"\b(honduras)\b", "Honduras", "HN", "Country"),
            (r"\b(united states|u\.s\.a\.|usa)\b", "United States", "US", "Country"),
            (r"\b(european union|europese|europe)\b", "Europe", "EU", "Region"),
        ]
        for pat, cname, ccode, ctype in _PATTERNS:
            if re.search(pat, blob):
                _add_place(cname, ccode, ctype)

    return places


def extract_variables_from_markdown_with_llm(
    session: Any,
    ollama_url: str,
    model: str,
    ds_name: str,
    ds_url: str,
    markdown_ctx: str,
) -> List[Dict[str, Any]]:
    """Use Ollama LLM to discover dataset variables/dimensions/indicators from README/webpage Markdown."""
    prompt = (
        f"You are a scientific data curator extracting dataset variables/dimensions/indicators for '{ds_name}'.\n\n"
        f"=== README / PAGE CONTEXT ===\n{markdown_ctx[:10000]}\n\n"
        "TASK:\n"
        "Identify the actual data variables, statistical dimensions, indicators, or table columns described in the context above.\n"
        "Do NOT invent generic software/model fields like model_name, parameter_count, or release_notes.\n"
        "Return ONLY a JSON array of objects (up to 40 variables), each with:\n"
        '  - "original_field": concise variable/dimension/column name\n'
        '  - "description": clear 1-sentence scientific description\n'
        '  - "unit": unit of measure if stated or clearly implied (e.g. "thousands", "%", "EUR"), or "" if none\n'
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
            "options": {"temperature": 0.1, "num_predict": 4096},
        },
        timeout=180,
    )
    r.raise_for_status()
    content = (r.json().get("message") or {}).get("content") or ""
    m = re.search(r"\[.*\]", content, re.S)
    if not m:
        return []
    parsed = json.loads(m.group(0))
    if not isinstance(parsed, list):
        return []
    out: List[Dict[str, Any]] = []
    seen: set = set()
    for item in parsed:
        if not isinstance(item, dict):
            continue
        fname = str(item.get("original_field") or item.get("name") or "").strip()
        if not fname or fname.lower() in seen:
            continue
        seen.add(fname.lower())
        out.append({
            "record_set": "readme_extracted",
            "original_field": fname,
            "data_type": str(item.get("data_type") or "xsd:string").strip() or "xsd:string",
            "existing_description": str(item.get("description") or "").strip(),
            "existing_unit": str(item.get("unit") or "").strip(),
            "source_dataset": ds_url,
        })
    return out


def restore_descriptions_with_llm(
    session: Any,
    ollama_url: str,
    model: str,
    ds_name: str,
    markdown_ctx: str,
    fields: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    """Use the dataset's Markdown card as context for Ollama to predict column descriptions.
    For ultra-wide tables/matrices (>60 columns), describes the first 60 columns via LLM
    and preserves existing descriptions for the rest so Ollama never times out."""
    llm_fields = fields[:60]
    col_lines = "\n".join(
        f"- `{f['original_field']}` (recordSet={f['record_set']}, dataType={f['data_type']}"
        + (f", existing_desc={f['existing_description'][:120]}" if f["existing_description"] else "")
        + ")"
        for f in llm_fields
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
    p.add_argument("--croissant-output", default="", help="Optional path to save ML-ready Semantic Croissant 1.1 JSON-LD (conformsTo croissant/1.1 + semantic_croissant/1.0)")
    p.add_argument("--no-llm", action="store_true", help="Skip Ollama LLM calls (extract schema/metadata + QUDT units without requiring an Ollama server)")
    p.add_argument("--download", action="store_true", help="Download tabular distribution files (CSV/TSV) to extract all real column variables for Semantic Croissant 1.1")
    p.add_argument("--did", default=os.environ.get("CDIF_DID", ""), help="Optional W3C Decentralized Identifier (e.g. did:oyd:...) to anchor Semantic Croissant metadata")
    args = p.parse_args()

    session = make_session()
    t0 = time.perf_counter()

    local_input = Path(args.dataset) if args.dataset and not args.dataset.startswith(("http://", "https://")) else None
    es_cached = None if (local_input and local_input.is_file()) else fetch_from_elasticsearch(session, args.dataset)
    if local_input and local_input.is_file():
        suf = local_input.suffix.lower()
        if suf in (".jsonld", ".json"):
            print(f"[1/4] Loading local Croissant JSON-LD from '{local_input.name}'...", flush=True)
            cr_raw = json.loads(local_input.read_text(encoding="utf-8", errors="replace"))
            if isinstance(cr_raw, list):
                cr = {"name": local_input.stem, "recordSet": [{"name": "default", "field": cr_raw}]}
            elif isinstance(cr_raw, dict) and str(cr_raw.get("@type") or "").endswith("Field"):
                cr = {"name": str(cr_raw.get("name") or local_input.stem), "recordSet": [{"name": "default", "field": [cr_raw]}]}
            elif isinstance(cr_raw, dict):
                cr = cr_raw
            else:
                cr = {}
            ds_name = str(cr.get("name") or local_input.stem).strip()
            ds_url = str(cr.get("url") or cr.get("@id") or local_input.name).strip()
            desc = str(cr.get("description") or "").strip()
            md_text = f"# {ds_name}\n\nSource: {ds_url}\n\n{desc}\n"
            fields = []
            rsets = cr.get("recordSet") or cr.get("cr:recordSet") or []
            if isinstance(rsets, dict):
                rsets = [rsets]
            def _collect_local_fields(flds_in: Any, rs_name_in: str) -> None:
                if isinstance(flds_in, dict):
                    flds_in = [flds_in]
                if not isinstance(flds_in, list):
                    return
                for fld in flds_in:
                    if not isinstance(fld, dict):
                        continue
                    fname = str(fld.get("name") or fld.get("@id") or "").strip()
                    if fname:
                        dt = fld.get("dataType") or fld.get("cr:dataType") or "xsd:string"
                        if isinstance(dt, list):
                            dt = dt[0] if dt else "xsd:string"
                        dt_s = str(dt)
                        if dt_s.startswith("sc:"):
                            dt_s = {
                                "sc:Integer": "xsd:integer",
                                "sc:Float": "xsd:double",
                                "sc:Boolean": "xsd:boolean",
                                "sc:Text": "xsd:string",
                                "sc:Date": "xsd:date",
                            }.get(dt_s, "xsd:string")
                        src_obj = fld.get("source") or fld.get("cr:source") or {}
                        fo_id = ""
                        if isinstance(src_obj, dict):
                            fo = src_obj.get("fileObject") or src_obj.get("cr:fileObject") or src_obj.get("fileSet") or {}
                            if isinstance(fo, dict):
                                fo_id = str(fo.get("@id") or fo.get("name") or "").strip()
                            elif isinstance(fo, str):
                                fo_id = fo.strip()
                        eff_rs = fo_id if (fo_id and (not rs_name_in or rs_name_in == "default")) else (rs_name_in or fo_id or "default")
                        fields.append({
                            "record_set": eff_rs,
                            "original_field": fname,
                            "data_type": dt_s,
                            "existing_description": str(fld.get("description") or "").strip(),
                            "source_dataset": ds_url,
                        })
                    sub = fld.get("subField") or fld.get("cr:subField")
                    if sub:
                        _collect_local_fields(sub, rs_name_in)
            for rs in rsets:
                if not isinstance(rs, dict):
                    continue
                rs_name = str(rs.get("name") or rs.get("@id") or "default")
                _collect_local_fields(rs.get("field") or rs.get("cr:field") or [], rs_name)
            _KEEP_LOCAL = (
                "description", "creator", "author", "license", "keywords", "datePublished",
                "dateModified", "publisher", "version", "citeAs", "citation",
                "includedInDataCatalog", "distribution", "spatialCoverage", "temporalCoverage",
            )
            src_meta = {k: cr[k] for k in _KEEP_LOCAL if cr.get(k) not in (None, "", [])}
            hub_meta = {"repo_id": ds_name, "provider": "local_jsonld", "source_croissant_meta": src_meta}
        else:
            import csv as _csv
            print(f"[1/4] Parsing local tabular file '{local_input.name}'...", flush=True)
            is_tsv = suf in (".tsv", ".tab")
            delim = "\t" if is_tsv else ","
            enc_fmt = "text/tab-separated-values" if is_tsv else "text/csv"
            ds_name = local_input.stem
            ds_url = local_input.name
            with local_input.open(encoding="utf-8-sig", errors="replace", newline="") as tf:
                rdr = _csv.DictReader(tf, delimiter=delim)
                cols = [c.strip() for c in (rdr.fieldnames or []) if c and c.strip()]
                sample_rows = []
                for _ in range(50):
                    try:
                        sample_rows.append(next(rdr))
                    except StopIteration:
                        break
            fields = []
            for c in cols:
                vals = [
                    str(sr.get(c) or "").strip()
                    for sr in sample_rows
                    if str(sr.get(c) or "").strip() not in ("", "NA", "NaN", "NULL", "None")
                ]
                if vals and all(re.fullmatch(r"-?\d+", v) for v in vals):
                    xsd = "xsd:integer"
                elif vals and all(re.fullmatch(r"-?\d+(?:\.\d+)?", v) for v in vals):
                    xsd = "xsd:double"
                elif vals and all(v.lower() in ("true", "false") for v in vals):
                    xsd = "xsd:boolean"
                else:
                    xsd = "xsd:string"
                fields.append({
                    "record_set": local_input.name,
                    "original_field": c,
                    "data_type": xsd,
                    "existing_description": f"Column `{c}` from `{local_input.name}`.",
                    "source_dataset": ds_url,
                })
            md_text = "\n".join([f"# {ds_name}", "", f"- **Format:** `{enc_fmt}`", f"- **Columns:** {len(fields)}", ""])
            hub_meta = {"repo_id": ds_name, "provider": "local_tabular", "source_croissant_meta": {"name": ds_name}}
    elif es_cached is not None:
        fields, ds_name, ds_url, md_text, src_meta, es_idx = es_cached
        print(f"[1/4] Loaded {len(fields)} cached variable(s) from cache.", flush=True)
        hub_meta = {"repo_id": ds_name, "provider": "cache", "source_croissant_meta": src_meta}
    elif is_scidb_dataset(args.dataset):
        print(f"[1/4] Fetching ScienceDB metadata & file list ({args.dataset})...", flush=True)
        fields, ds_name, ds_url, md_text, src_meta = fetch_scidb_dataset(session, args.dataset)
        hub_meta = {"repo_id": ds_name, "provider": "scidb", "source_croissant_meta": src_meta}
    elif is_dataverse_dataset(args.dataset):
        dv_host, dv_pid = parse_dataverse_url(args.dataset)
        print(f"[1/4] Fetching Dataverse Croissant JSON-LD ({dv_host} | {dv_pid})...", flush=True)
        fields, ds_name, ds_url, md_text, src_meta = fetch_dataverse_croissant(session, dv_host, dv_pid, args.dataset)
        hub_meta = {"repo_id": dv_pid or ds_name, "provider": "dataverse", "source_croissant_meta": src_meta}
    elif is_openml_dataset(args.dataset):
        repo_id = parse_openml_dataset_id(args.dataset)
        print(f"[1/4] Fetching OpenML Croissant JSON-LD (https://www.openml.org/croissant/dataset/{repo_id})...", flush=True)
        fields, ds_name, ds_url, md_text, src_meta = fetch_openml_croissant(session, repo_id, args.dataset)
        hub_meta = {"repo_id": f"openml/{repo_id}", "provider": "openml", "source_croissant_meta": src_meta}
    elif is_kaggle_dataset(args.dataset):
        repo_id = parse_kaggle_dataset_id(args.dataset)
        print(f"[1/4] Fetching Kaggle Croissant JSON-LD & metadata for '{repo_id}'...", flush=True)
        fields, ds_name, ds_url, md_text, src_meta = fetch_kaggle_croissant(session, repo_id, args.dataset)
        hub_meta = {"repo_id": repo_id, "provider": "kaggle", "source_croissant_meta": src_meta}
    elif "huggingface.co/" in args.dataset and "/datasets/" not in args.dataset:
        # Hugging Face Model repo (e.g. https://huggingface.co/codata/cdif-leppard)
        repo_id = args.dataset.split("huggingface.co/", 1)[1].strip("/").split("/tree/")[0].split("/blob/")[0]
        print(f"[1/4] Fetching HF Model metadata, README & Parquet/file schema for '{repo_id}'...", flush=True)
        m_api = session.get(f"https://huggingface.co/api/models/{repo_id}", timeout=20)
        m_api.raise_for_status()
        m_info = m_api.json() or {}
        ds_name = repo_id.split("/")[-1]
        ds_url = f"https://huggingface.co/{repo_id}"
        hub_meta = {
            "repo_id": repo_id,
            "provider": "huggingface_model",
            "downloads": m_info.get("downloads"),
            "likes": m_info.get("likes"),
        }
        rm = session.get(f"https://huggingface.co/{repo_id}/raw/main/README.md", timeout=20)
        md_text = rm.text if rm.ok else f"# {repo_id}\n"
        siblings = [s.get("rfilename", "") for s in (m_info.get("siblings") or []) if isinstance(s, dict)]
        fields = []
        pq_file = next((s for s in siblings if s.endswith(".parquet")), None)
        if pq_file:
            try:
                from huggingface_hub import hf_hub_download  # type: ignore
                import pyarrow.parquet as pq  # type: ignore
                local_pq = hf_hub_download(repo_id=repo_id, filename=pq_file, repo_type="model")
                schema = pq.read_schema(local_pq)
                for fld in schema:
                    dt = str(fld.type)
                    xsd = "xsd:integer" if "int" in dt else ("xsd:double" if ("float" in dt or "double" in dt) else ("xsd:boolean" if "bool" in dt else "xsd:string"))
                    fields.append({
                        "record_set": pq_file,
                        "original_field": fld.name,
                        "data_type": xsd,
                        "existing_description": "",
                        "source_dataset": ds_url,
                    })
            except Exception:
                pass
        if not fields:
            for s in siblings[:30]:
                fields.append({
                    "record_set": "model_files",
                    "original_field": s,
                    "data_type": "xsd:string",
                    "existing_description": f"Repository artifact `{s}` in {repo_id}",
                    "source_dataset": ds_url,
                })
    elif args.dataset.startswith(("http://", "https://")) and urlparse(args.dataset).path.lower().endswith((".csv", ".tsv", ".tab")):
        # Direct tabular file URL (e.g. raw.githubusercontent.com/.../Life%20Expectancy%20Data.csv)
        import csv as _csv
        import io as _io
        from urllib.parse import unquote as _unquote

        ds_url = args.dataset.strip()
        raw_path = urlparse(ds_url).path
        file_name = _unquote(raw_path.rstrip("/").rsplit("/", 1)[-1]) or "dataset.csv"
        ds_name = re.sub(r"\.(csv|tsv|tab)$", "", file_name, flags=re.I) or file_name
        is_tsv = raw_path.lower().endswith((".tsv", ".tab"))
        delim = "\t" if is_tsv else ","
        enc_fmt = "text/tab-separated-values" if is_tsv else "text/csv"
        print(f"[1/4] Fetching tabular file '{file_name}' from {ds_url}...", flush=True)
        r_tab = session.get(ds_url, timeout=45)
        r_tab.raise_for_status()
        text_body = r_tab.content.decode("utf-8-sig", errors="replace")
        rdr = _csv.DictReader(_io.StringIO(text_body), delimiter=delim)
        cols = [c.strip() for c in (rdr.fieldnames or []) if c and c.strip()]
        sample_rows = []
        for _ in range(50):
            try:
                sample_rows.append(next(rdr))
            except StopIteration:
                break
        fields = []
        for c in cols:
            vals = [
                str(sr.get(c) or "").strip()
                for sr in sample_rows
                if str(sr.get(c) or "").strip() not in ("", "NA", "NaN", "NULL", "None")
            ]
            if vals and all(re.fullmatch(r"-?\d+", v) for v in vals):
                xsd = "xsd:integer"
            elif vals and all(re.fullmatch(r"-?\d+(?:\.\d+)?", v) for v in vals):
                xsd = "xsd:double"
            elif vals and all(v.lower() in ("true", "false") for v in vals):
                xsd = "xsd:boolean"
            else:
                xsd = "xsd:string"
            fields.append({
                "record_set": file_name,
                "original_field": c,
                "data_type": xsd,
                "existing_description": f"Column `{c}` from `{file_name}`.",
                "source_dataset": ds_url,
            })
        md_lines = [
            f"# {ds_name}",
            "",
            f"- **Source URL:** {ds_url}",
            f"- **Format:** `{enc_fmt}`",
            f"- **Columns:** {len(fields)}",
            "",
            "| Column | Inferred Type |",
            "|---|---|",
        ] + [f"| `{f['original_field']}` | `{f['data_type']}` |" for f in fields]
        md_text = "\n".join(md_lines)
        hub_meta = {
            "repo_id": ds_name,
            "provider": "direct_tabular",
            "source_croissant_meta": {
                "name": ds_name,
                "url": ds_url,
                "distribution": [{
                    "@type": "cr:FileObject",
                    "name": file_name,
                    "contentUrl": ds_url,
                    "encodingFormat": enc_fmt,
                    "contentSize": f"{len(r_tab.content)} B",
                }],
            },
        }
    elif args.dataset.startswith(("http://", "https://")) and "huggingface.co/" not in args.dataset:
        # Generic web resource / Ollama library page (e.g. https://ollama.com/library/deepseek-v4.1-flash)
        ds_url = args.dataset.strip()
        ds_name = ds_url.rstrip("/").rsplit("/", 1)[-1] or "web_resource"
        print(f"[1/4] Fetching webpage & extracting Markdown for '{ds_url}'...", flush=True)
        page_title = ds_name
        cleaned = ""
        try:
            resp = session.get(ds_url, timeout=20)
            resp.raise_for_status()
            raw_html = resp.text
            m_t = re.search(r"<title[^>]*>(.*?)</title>", raw_html, re.I | re.S)
            page_title = re.sub(r"\s+", " ", m_t.group(1)).strip() if m_t else ds_name
            cleaned = re.sub(r"(?is)<(script|style|noscript|svg|nav|header|footer)[^>]*>.*?</\1>", " ", raw_html)
            cleaned = re.sub(r"(?is)<br\s*/?>|</(p|div|li|h[1-6]|tr)>", "\n", cleaned)
            cleaned = re.sub(r"(?is)<[^>]+>", " ", cleaned)
            cleaned = cleaned.replace("\r", "")
            cleaned = "\n".join(ln.strip() for ln in cleaned.splitlines() if ln.strip())
        except Exception:
            cleaned = ""
        if len(cleaned) < 500 and os.environ.get("CHROME_DEVTOOLS_URL", "").strip():
            cdp_title, cdp_text = _fetch_text_via_cdp(ds_url, timeout=25, wait_js=4.0)
            cdp_cleaned = "\n".join(ln.strip() for ln in cdp_text.replace("\r", "").splitlines() if ln.strip())
            if len(cdp_cleaned) > len(cleaned):
                cleaned = cdp_cleaned
                if cdp_title:
                    page_title = cdp_title
        md_text = f"# {page_title}\n\nSource: {ds_url}\n\n{cleaned[:12000]}\n"
        hub_meta = {"repo_id": ds_name, "provider": "web", "url": ds_url}
        dc_meta = fetch_datacite_metadata(session, ds_url)
        if dc_meta:
            if dc_meta.get("name"):
                ds_name = dc_meta["name"]
            if dc_meta.get("description"):
                md_text = f"# {ds_name}\n\nSource: {ds_url}\n\n{dc_meta['description']}\n\n---\n\n{cleaned[:10000]}\n"
            hub_meta["source_croissant_meta"] = dc_meta
        if "ollama.com/library/" in ds_url.lower():
            fields = [
                {"record_set": "model_card", "original_field": fname, "data_type": fdt, "existing_description": "", "source_dataset": ds_url}
                for fname, fdt in [
                    ("model_name", "xsd:string"),
                    ("parameter_count", "xsd:string"),
                    ("context_length", "xsd:integer"),
                    ("architecture", "xsd:string"),
                    ("capabilities", "xsd:string"),
                    ("license", "xsd:string"),
                    ("release_notes", "xsd:string"),
                ]
            ]
        else:
            fields = []
    else:
        repo_id = parse_hf_dataset_id(args.dataset)
        print(f"[1/4] Fetching Hub metadata, Markdown card & Croissant JSON-LD for '{repo_id}'...", flush=True)
        hub_meta = fetch_hf_hub_metadata(session, repo_id)
        md_body = fetch_hf_markdown(session, repo_id)
        md_text = format_hub_metadata_markdown(hub_meta) + md_body
        fields, ds_name, ds_url, src_meta = fetch_hf_croissant_fields(session, repo_id)
        hub_meta["source_croissant_meta"] = src_meta
    if args.download:
        # Download tabular distribution files (CSV/TSV) and extract all real column variables
        import csv as _csv
        import hashlib as _hl_dl

        dl_cache = Path.home() / ".cache" / "sci-cdif" / "downloads"
        dl_cache.mkdir(parents=True, exist_ok=True)
        src_dists = (hub_meta.get("source_croissant_meta") or {}).get("distribution") or []
        if isinstance(src_dists, dict):
            src_dists = [src_dists]
        dl_fields: List[Dict[str, Any]] = []
        dv_tok = os.environ.get("DATAVERSE_TOKEN", "").strip()
        dl_headers = {"X-Dataverse-key": dv_tok} if dv_tok else {}
        for dist in src_dists:
            if not isinstance(dist, dict):
                continue
            dname = str(dist.get("name") or "").strip()
            durl = str(dist.get("contentUrl") or "").strip()
            enc = str(dist.get("encodingFormat") or "").lower()
            if not durl.startswith(("http://", "https://")):
                continue
            is_csv = ("csv" in enc) or dname.lower().endswith(".csv")
            is_tsv = ("tab-separated" in enc) or dname.lower().endswith((".tsv", ".tab"))
            is_xlsx = ("spreadsheetml" in enc) or dname.lower().endswith(".xlsx")
            if not (is_csv or is_tsv or is_xlsx):
                continue
            try:
                key_h = _hl_dl.sha256(durl.encode("utf-8")).hexdigest()[:12]
                safe_fn = re.sub(r"[^a-zA-Z0-9._-]+", "_", dname or f"{key_h}.csv")
                local_f = dl_cache / f"{key_h}_{safe_fn}"
                if not local_f.exists() or local_f.stat().st_size == 0:
                    r_dl = session.get(durl, headers=dl_headers, timeout=60)
                    if not r_dl.ok:
                        continue
                    local_f.write_bytes(r_dl.content)
                if is_xlsx:
                    sheets = _parse_xlsx_sheets(local_f, max_rows=50)
                    for sname, cols, sample_rows in sheets:
                        rs_label = f"{dname}::{sname}"
                        for c in cols:
                            vals = [str(sr.get(c) or "").strip() for sr in sample_rows if str(sr.get(c) or "").strip() not in ("", "NA", "NaN", "NULL", "None")]
                            if vals and all(re.fullmatch(r"-?\d+", v) for v in vals):
                                xsd = "xsd:integer"
                            elif vals and all(re.fullmatch(r"-?\d+(?:\.\d+)?", v) for v in vals):
                                xsd = "xsd:double"
                            elif vals and all(v.lower() in ("true", "false") for v in vals):
                                xsd = "xsd:boolean"
                            else:
                                xsd = "xsd:string"
                            dl_fields.append({
                                "record_set": rs_label,
                                "original_field": c,
                                "data_type": xsd,
                                "existing_description": f"Column `{c}` from `{rs_label}`.",
                                "source_dataset": ds_url,
                            })
                        print(f"  [DOWNLOAD] {rs_label} -> {len(cols)} columns extracted", flush=True)
                    continue
                delim = "\t" if is_tsv else ","
                with local_f.open(encoding="utf-8-sig", errors="replace", newline="") as tf:
                    rdr = _csv.DictReader(tf, delimiter=delim)
                    cols = [c.strip() for c in (rdr.fieldnames or []) if c and c.strip()]
                    sample_rows = []
                    for _ in range(50):
                        try:
                            sample_rows.append(next(rdr))
                        except StopIteration:
                            break
                for c in cols:
                    vals = [str(sr.get(c) or "").strip() for sr in sample_rows if str(sr.get(c) or "").strip() not in ("", "NA", "NaN", "NULL", "None")]
                    if vals and all(re.fullmatch(r"-?\d+", v) for v in vals):
                        xsd = "xsd:integer"
                    elif vals and all(re.fullmatch(r"-?\d+(?:\.\d+)?", v) for v in vals):
                        xsd = "xsd:double"
                    elif vals and all(v.lower() in ("true", "false") for v in vals):
                        xsd = "xsd:boolean"
                    else:
                        xsd = "xsd:string"
                    dl_fields.append({
                        "record_set": dname,
                        "original_field": c,
                        "data_type": xsd,
                        "existing_description": f"Column `{c}` from `{dname}`.",
                        "source_dataset": ds_url,
                    })
                print(f"  [DOWNLOAD] {dname} -> {len(cols)} columns extracted", flush=True)
            except Exception as exc:
                print(f"  [DOWNLOAD-SKIP] {dname}: {exc}", flush=True)
        if dl_fields:
            fields = dl_fields

    if not fields:
        # Never fail when Croissant recordSet is absent — fetch public page HTML if needed
        # and generate dataset-level Semantic Croissant 1.1 + CDIF metadata from context.
        if not md_text or len(md_text.strip()) < 40:
            try:
                pg = session.get(ds_url or args.dataset, timeout=20)
                if pg.ok:
                    cleaned = re.sub(r"(?is)<(script|style|noscript|svg|nav|header|footer)[^>]*>.*?</\1>", " ", pg.text)
                    cleaned = re.sub(r"(?is)<[^>]+>", " ", cleaned)
                    cleaned = re.sub(r"\s+", " ", cleaned).strip()
                    md_text = f"# {ds_name}\n\nSource: {ds_url or args.dataset}\n\n{cleaned[:8000]}\n"
            except Exception:
                pass
        if (not args.no_llm) and bool((args.ollama_url or "").strip()) and md_text.strip():
            print(f"  No structured schema found; extracting variables from README/page Markdown via {args.model}...", flush=True)
            try:
                fields = extract_variables_from_markdown_with_llm(
                    session, args.ollama_url, args.model, ds_name, ds_url or args.dataset, md_text
                )
            except Exception as exc:
                print(f"  [WARN] README variable extraction failed ({exc}); falling back to dataset metadata.", flush=True)
                fields = []
        if not fields:
            fields = [
                {"record_set": "dataset_metadata", "original_field": fn, "data_type": fdt, "existing_description": "", "source_dataset": ds_url or args.dataset}
                for fn, fdt in [
                    ("dataset_name", "xsd:string"),
                    ("description", "xsd:string"),
                    ("file_format", "xsd:string"),
                    ("domain", "xsd:string"),
                    ("spatial_coverage", "xsd:string"),
                    ("temporal_coverage", "xsd:string"),
                    ("license", "xsd:string"),
                ]
            ]
    print(f"  Fetched README ({len(md_text):,} chars) + {len(fields)} Croissant columns in {time.perf_counter()-t0:.2f}s", flush=True)

    # Always keep Markdown card alongside CDIF / Semantic Croissant output (auto-derive path if omitted)
    md_out_str = args.markdown_output
    if not md_out_str and (args.cdif_output or args.croissant_output):
        ref_p = Path(args.cdif_output or args.croissant_output)
        base_s = ref_p.name
        for suf in (".cdif.jsonld", ".croissant.jsonld", ".jsonld"):
            if base_s.endswith(suf):
                base_s = base_s[:-len(suf)]
                break
        md_out_str = str(ref_p.with_name(f"{base_s}.md"))
    if md_out_str:
        if (not args.no_llm) and bool((args.ollama_url or "").strip()) and md_text.strip():
            try:
                t_md = time.perf_counter()
                md_text = structure_readme_with_llm(
                    session, args.ollama_url, args.model, ds_name, ds_url or args.dataset, md_text
                )
                print(f"  Structured README into logical blocks via {args.model} in {time.perf_counter()-t_md:.2f}s", flush=True)
            except Exception as exc:
                print(f"  [WARN] README structuring skipped ({exc})", flush=True)
        m_path = Path(md_out_str)
        m_path.parent.mkdir(parents=True, exist_ok=True)
        m_path.write_text(md_text, encoding="utf-8")
        print(f"  Saved Markdown card to {m_path}", flush=True)

    t1 = time.perf_counter()
    use_llm = (not args.no_llm) and bool((args.ollama_url or "").strip())
    if use_llm:
        print(f"[2/4] Predicting column descriptions from Markdown context via {args.model}...", flush=True)
        try:
            design_vars = restore_descriptions_with_llm(session, args.ollama_url, args.model, ds_name, md_text, fields)
            print(f"  Restored {len(design_vars)} column descriptions in {time.perf_counter()-t1:.2f}s", flush=True)
        except Exception as exc:
            print(f"  [WARN] LLM restoration unavailable ({exc}); falling back to source metadata.", flush=True)
            use_llm = False
    if not use_llm:
        print("[2/4] Skipping LLM step (--no-llm or no Ollama endpoint); preserving source Croissant/file metadata...", flush=True)
        design_vars = []
        for f in fields:
            raw_name = f.get("name") or f.get("original_field") or "unknown"
            desc_val = f.get("description") or f"Field '{raw_name}' from {ds_name}."
            design_vars.append({
                "original_field": raw_name,
                "canonical_variable": raw_name.replace("_", " ").strip(),
                "definition": desc_val,
                "description": desc_val,
                "data_type": f.get("data_type") or "xsd:string",
                "unit": f.get("unit") or "",
                "record_set": f.get("record_set") or "default",
                "description_source": "source_metadata",
            })
        print(f"  Prepared {len(design_vars)} column(s) in {time.perf_counter()-t1:.2f}s", flush=True)

    t2 = time.perf_counter()
    print(f"[3/4] Predicting/normalizing units via GNN ({args.hf_repo or args.weights_dir})...", flush=True)
    _, H_ref_raw, ref_meta, _ = load_hf_weights(
        weights_dir=None if args.hf_repo else args.weights_dir,
        hf_repo=args.hf_repo or None,
        repo_type=args.repo_type,
        need_gnn=False,
        need_raw=True,
    )
    n_units = predict_units_from_hf_weights(session, H_ref_raw, ref_meta, design_vars, ollama_url=args.ollama_url if use_llm else "")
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

    src_cr_meta_check = hub_meta.get("source_croissant_meta") or {}
    geo_places = extract_geospatial_entities(
        session,
        ds_name,
        ds_url or args.dataset,
        md_text,
        ollama_url=args.ollama_url,
        model=args.model,
        use_llm=use_llm,
    )
    if geo_places:
        if not src_cr_meta_check.get("spatialCoverage"):
            src_cr_meta_check["spatialCoverage"] = geo_places if len(geo_places) > 1 else geo_places[0]
            hub_meta["source_croissant_meta"] = src_cr_meta_check
        print(f"  Detected {len(geo_places)} geospatial entity(ies): {', '.join(p['name'] for p in geo_places)}", flush=True)

    if args.cdif_output:
        from datetime import datetime as _dt_c, timezone as _tz_c
        now_iso_c = _dt_c.now(_tz_c.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        gnn_id_c = args.hf_repo or args.weights_dir or "codata/cdif-leppard"
        cdif_doc = build_cdif_jsonld({"query": ds_name, "study_design_variables": design_vars})
        if geo_places:
            cdif_doc["schema:spatialCoverage"] = [
                {
                    "@type": "schema:Place",
                    "schema:name": p["name"],
                    **({"schema:identifier": p["identifier"]} if p.get("identifier") else {}),
                    **({"schema:additionalType": p["additionalType"]} if p.get("additionalType") else {}),
                }
                for p in geo_places
            ]
        for vm in (cdif_doc.get("schema:variableMeasured") or []):
            if isinstance(vm, dict):
                vm["semcr:descriptionStatus"] = "machine_predicted"
                vm["semcr:aiPrediction"] = {
                    "semcr:modelIdentifier": [args.model, gnn_id_c],
                    "semcr:evaluationTimestamp": now_iso_c,
                }
                if isinstance(vm.get("prov:wasDerivedFrom"), dict):
                    vm["prov:wasDerivedFrom"]["transformation"] = (
                        f"Restored from HF README + Croissant via {args.model} and GNN ({gnn_id_c})"
                    )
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
            cdif_doc["semcr:numberOfRows"] = hub_meta["num_rows"]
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
        src_cr_meta = hub_meta.get("source_croissant_meta") or {}
        if src_cr_meta.get("creator") or src_cr_meta.get("author"):
            cdif_doc["schema:creator"] = src_cr_meta.get("creator") or src_cr_meta.get("author")
        if src_cr_meta.get("keywords"):
            cdif_doc["schema:keywords"] = src_cr_meta["keywords"]
        if src_cr_meta.get("sameAs"):
            cdif_doc["schema:sameAs"] = src_cr_meta["sameAs"]
        if src_cr_meta.get("citeAs"):
            cdif_doc["schema:citation"] = src_cr_meta["citeAs"]
        if md_out_str:
            mp = Path(md_out_str)
            cdif_doc["schema:isBasedOn"] = [
                {
                    "@type": "schema:CreativeWork",
                    "schema:name": mp.name,
                    "schema:contentUrl": str(mp),
                    "schema:encodingFormat": ["text/markdown"],
                }
            ]
        c_path = Path(args.cdif_output)
        c_path.parent.mkdir(parents=True, exist_ok=True)
        c_path.write_text(json.dumps(cdif_doc, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"\nSaved restored CDIF 1.1 JSON-LD ({len(design_vars)} variables) to {c_path}")

    # Emit ML-ready Semantic Croissant 1.1 (http://mlcommons.org/croissant/1.1 + semantic_croissant/1.0)
    cr_out_str = args.croissant_output
    if not cr_out_str and args.cdif_output:
        cp0 = Path(args.cdif_output)
        base_stem = cp0.name[:-len(".cdif.jsonld")] if cp0.name.endswith(".cdif.jsonld") else cp0.stem
        cr_out_str = str(cp0.with_name(f"{base_stem}.croissant.jsonld"))
    if cr_out_str:
        import base64 as _b64
        import hashlib as _hl
        from datetime import datetime as _dt, timezone as _tz

        now_iso = _dt.now(_tz.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        schema_digest = _hl.sha256(
            json.dumps([dv["original_field"] for dv in design_vars], ensure_ascii=False).encode("utf-8")
        ).hexdigest()
        unf6_str = "UNF:6:" + _b64.b64encode(bytes.fromhex(schema_digest)[:16]).decode("ascii")
        gnn_model_id = args.hf_repo or args.weights_dir or "codata/cdif-leppard"

        # Load bundled offline QUDT units cache (2,951 units: {"exact": {...}, "lower": {...}})
        qudt_exact: Dict[str, str] = {}
        qudt_lower: Dict[str, str] = {}
        qudt_cache_p = Path(__file__).resolve().parent / "qudt_units_cache.json"
        if qudt_cache_p.exists():
            try:
                qdata = json.loads(qudt_cache_p.read_text(encoding="utf-8"))
                if isinstance(qdata, dict):
                    qudt_exact = qdata.get("exact") or {}
                    qudt_lower = qdata.get("lower") or {}
            except Exception:
                pass

        cr_fields = []
        for dv in design_vars:
            dt = str(dv.get("data_type") or "xsd:string")
            cr_dt = (
                "sc:Integer" if "int" in dt.lower() or "year" in dt.lower()
                else ("sc:Float" if any(x in dt.lower() for x in ("float", "double", "decimal"))
                      else ("sc:Boolean" if "bool" in dt.lower() else "sc:Text"))
            )
            u_txt = str(dv.get("unit") or "").strip()
            u_uri = qudt_exact.get(u_txt) or qudt_lower.get(u_txt.lower()) or ""
            f_node = {
                "@type": "cr:Field",
                "@id": f"restored_records/{dv['original_field']}",
                "name": dv["original_field"],
                "description": dv.get("definition") or "",
                "dataType": cr_dt,
                "schema:alternateName": [dv["canonical_variable"]] if dv.get("canonical_variable") else [],
                **({"schema:unitText": u_txt} if u_txt else {}),
                **({"schema:unitCode": u_uri} if u_uri else {}),
                "semcr:descriptionStatus": "machine_predicted",
                "semcr:aiPrediction": {
                    "semcr:modelIdentifier": [args.model, gnn_model_id],
                    "semcr:evaluationTimestamp": now_iso,
                },
            }
            cr_fields.append(f_node)

        cr_dist: List[Dict[str, Any]] = []
        src_cr_meta = hub_meta.get("source_croissant_meta") or {}
        if src_cr_meta.get("creator") or src_cr_meta.get("author"):
            cdif_doc["schema:creator"] = src_cr_meta.get("creator") or src_cr_meta.get("author")
        if src_cr_meta.get("keywords"):
            cdif_doc["schema:keywords"] = src_cr_meta["keywords"]
        if src_cr_meta.get("sameAs"):
            cdif_doc["schema:sameAs"] = src_cr_meta["sameAs"]
        if src_cr_meta.get("citeAs"):
            cdif_doc["schema:citation"] = src_cr_meta["citeAs"]
        if md_out_str:
            mp = Path(md_out_str)
            cr_dist.append({
                "@type": "cr:FileObject",
                "@id": "readme_markdown_card",
                "name": mp.name,
                "contentUrl": mp.name,
                "encodingFormat": "text/markdown",
            })
        if args.cdif_output:
            cp_link = Path(args.cdif_output)
            cr_dist.append({
                "@type": "cr:FileObject",
                "@id": "cdif_metadata_jsonld",
                "name": cp_link.name,
                "contentUrl": cp_link.name,
                "encodingFormat": "application/ld+json",
            })

        # Extract real title (# Heading), description & license from the fetched Markdown README
        md_body_clean = re.sub(r"^---\s*\n.*?\n---\s*\n", "", md_text, flags=re.S)
        m_title = re.search(r"(?m)^#\s+(.+)$", md_body_clean)
        real_name = m_title.group(1).strip() if m_title else ds_name
        md_license = ""
        m_fm = re.match(r"^---\s*\n(.*?)\n---", md_text, flags=re.S)
        if m_fm:
            m_lic = re.search(r"(?m)^license:\s*['\"]?([^\s'\"]+)", m_fm.group(1))
            if m_lic:
                md_license = m_lic.group(1).strip()
        md_desc_paras = []
        for block in re.split(r"\n\s*\n", md_body_clean):
            b = block.strip()
            if not b or b.startswith("#") or b.startswith("```") or b.startswith("|") or b.startswith("![") or b.startswith("[![") or b.startswith("---"):
                continue
            md_desc_paras.append(re.sub(r"\s+", " ", b))
            if len(" ".join(md_desc_paras)) >= 200:
                break
        real_desc = (" ".join(md_desc_paras))[:600] if md_desc_paras else f"Semantic Croissant 1.1 restored from {ds_url} via {args.model} and GNN ({gnn_model_id})."
        # For web/ollama.com pages, synthesize a clean name & description via Ollama so nav chrome is never used
        if hub_meta.get("provider") == "web" or "ollama.com" in ds_url:
            try:
                sum_r = session.post(
                    f"{args.ollama_url.rstrip('/')}/api/chat",
                    json={
                        "model": args.model,
                        "think": False,
                        "stream": False,
                        "messages": [{
                            "role": "user",
                            "content": (
                                f"From the webpage text below ({ds_url}), return ONLY a JSON object with keys "
                                '"name" (concise model/resource title) and "description" (clean 1-2 sentence technical summary, no nav/menu text).\n\n'
                                f"{md_text[:4000]}"
                            ),
                        }],
                    },
                    timeout=(10, 60),
                )
                if sum_r.ok:
                    raw_s = sum_r.json().get("message", {}).get("content", "")
                    m_obj = re.search(r"\{.*\}", raw_s, re.S)
                    if m_obj:
                        obj = json.loads(m_obj.group(0))
                        if obj.get("name"):
                            real_name = str(obj["name"]).strip()
                        if obj.get("description"):
                            real_desc = str(obj["description"]).strip()
            except Exception:
                pass

        src_cr_meta = hub_meta.get("source_croissant_meta") or {}
        # Preserve original distribution FileObjects / FileSets (e.g. archive.zip, FileSet globs)
        orig_dists = src_cr_meta.get("distribution") or []
        if isinstance(orig_dists, dict):
            orig_dists = [orig_dists]
        if orig_dists:
            cr_dist = list(orig_dists) + cr_dist
        # Resolve valid distribution FileObject/FileSet @ids so field.source never dangles
        dist_id_type: Dict[str, str] = {}
        dist_name_to_id: Dict[str, str] = {}
        default_data_dist_id = ""
        for d_item in cr_dist:
            if not isinstance(d_item, dict):
                continue
            d_id = str(d_item.get("@id") or "").strip()
            d_name = str(d_item.get("name") or "").strip()
            d_type = str(d_item.get("@type") or "cr:FileObject")
            if d_id:
                dist_id_type[d_id] = "fileSet" if "FileSet" in d_type else "fileObject"
                if d_name:
                    dist_name_to_id[d_name] = d_id
                if not default_data_dist_id and d_id not in ("readme_markdown_card", "cdif_metadata_jsonld"):
                    default_data_dist_id = d_id

        # Group fields by record_set so multi-file datasets (e.g. Dataverse --download) emit one cr:RecordSet per file
        rs_groups: Dict[str, List[Dict[str, Any]]] = {}
        for dv, fn in zip(design_vars, cr_fields):
            rs_key = str(dv.get("group") or "restored_records").strip() or "restored_records"
            fn["@id"] = f"{rs_key}/{dv['original_field']}"
            target_dist_id = (
                rs_key if rs_key in dist_id_type
                else dist_name_to_id.get(rs_key) or default_data_dist_id
            )
            if target_dist_id:
                ref_key = dist_id_type.get(target_dist_id, "fileObject")
                fn["source"] = {ref_key: {"@id": target_dist_id}, "extract": {"column": dv["original_field"]}}
            else:
                fn["source"] = {"extract": {"column": dv["original_field"]}}
            rs_groups.setdefault(rs_key, []).append(fn)

        record_sets_out = [
            {
                "@type": "cr:RecordSet",
                "@id": rs_name,
                "name": rs_name,
                "description": f"Restored columns ({len(rs_flds)} fields) for `{rs_name}` with LLM descriptions and {gnn_model_id} GNN unit predictions.",
                "field": rs_flds,
            }
            for rs_name, rs_flds in rs_groups.items()
        ]

        croissant_doc = {
            "@context": {
                "@language": "en",
                "@vocab": "https://schema.org/",
                "sc": "https://schema.org/",
                "schema": "https://schema.org/",
                "cr": "http://mlcommons.org/croissant/",
                "cdif": "https://w3id.org/cdif/core#",
                "semcr": "https://w3id.org/cdif/semantic_croissant/1.0/",
                "dct": "http://purl.org/dc/terms/",
                "prov": "http://www.w3.org/ns/prov#",
                "odrl": "http://www.w3.org/ns/odrl/2/",
                "conformsTo": "dct:conformsTo",
                "citeAs": "cr:citeAs",
                "column": "cr:column",
                "containedIn": "cr:containedIn",
                "data": {"@id": "cr:data", "@type": "@json"},
                "dataType": {"@id": "cr:dataType", "@type": "@vocab"},
                "examples": {"@id": "cr:examples", "@type": "@json"},
                "extract": "cr:extract",
                "field": "cr:field",
                "fileObject": "cr:fileObject",
                "fileProperty": "cr:fileProperty",
                "fileSet": "cr:fileSet",
                "format": "cr:format",
                "includes": "cr:includes",
                "isLiveDataset": "cr:isLiveDataset",
                "jsonPath": "cr:jsonPath",
                "key": "cr:key",
                "md5": "cr:md5",
                "parentField": "cr:parentField",
                "recordSet": "cr:recordSet",
                "references": "cr:references",
                "regex": "cr:regex",
                "repeated": "cr:repeated",
                "replace": "cr:replace",
                "separator": "cr:separator",
                "source": "cr:source",
                "subField": "cr:subField",
                "transform": "cr:transform",
            },
            "@type": "sc:Dataset",
            "conformsTo": [
                "http://mlcommons.org/croissant/1.1",
                "https://w3id.org/cdif/semantic_croissant/1.0",
            ],
            "version": str(src_cr_meta.get("version") or "1.0.0"),
            "name": real_name,
            **({"alternateName": src_cr_meta["alternateName"]} if src_cr_meta.get("alternateName") else {}),
            "url": ds_url,
            "description": real_desc,
            "license": src_cr_meta.get("license") or md_license or "https://creativecommons.org/licenses/by/4.0/",
            "datePublished": src_cr_meta.get("datePublished") or now_iso,
            **({"dateCreated": src_cr_meta["dateCreated"]} if src_cr_meta.get("dateCreated") else {}),
            **({"dateModified": src_cr_meta["dateModified"]} if src_cr_meta.get("dateModified") else {}),
            **({"creator": src_cr_meta["creator"]} if src_cr_meta.get("creator") else {}),
            **({"author": src_cr_meta["author"]} if src_cr_meta.get("author") else {}),
            **({"publisher": src_cr_meta["publisher"]} if src_cr_meta.get("publisher") else {}),
            **({"includedInDataCatalog": src_cr_meta["includedInDataCatalog"]} if src_cr_meta.get("includedInDataCatalog") else {}),
            **({"thumbnailUrl": src_cr_meta["thumbnailUrl"]} if src_cr_meta.get("thumbnailUrl") else {}),
            **({"citeAs": src_cr_meta["citeAs"]} if src_cr_meta.get("citeAs") else {}),
            **({"citation": src_cr_meta["citation"]} if src_cr_meta.get("citation") else {}),
            **({"temporalCoverage": src_cr_meta["temporalCoverage"]} if src_cr_meta.get("temporalCoverage") else {}),
            **({"spatialCoverage": src_cr_meta["spatialCoverage"]} if src_cr_meta.get("spatialCoverage") else {}),
            **({"keywords": src_cr_meta["keywords"]} if src_cr_meta.get("keywords") else {}),
            **({"sameAs": src_cr_meta["sameAs"]} if src_cr_meta.get("sameAs") else {}),
            **({"inLanguage": src_cr_meta["inLanguage"]} if src_cr_meta.get("inLanguage") else {}),
            **({"isAccessibleForFree": src_cr_meta["isAccessibleForFree"]} if "isAccessibleForFree" in src_cr_meta else {}),
            "semcr:unf": unf6_str,
            **({"semcr:did": args.did} if args.did else {}),
            **({"distribution": cr_dist} if cr_dist else {}),
            **({"isBasedOn": [{"@type": "CreativeWork", "name": Path(md_out_str).name, "contentUrl": Path(md_out_str).name, "encodingFormat": "text/markdown"}]} if md_out_str else {}),
            "odrl:hasPolicy": {
                "@type": "odrl:Set",
                "odrl:uid": f"urn:odrl:policy:{schema_digest[:16]}",
                "odrl:permission": [
                    {
                        "odrl:target": ds_url,
                        "odrl:action": ["odrl:use", "odrl:derive", "odrl:reproduce"],
                        "odrl:duty": [
                            {
                                "odrl:action": "odrl:attribute",
                                "odrl:attributedParty": args.did or ds_url,
                            }
                        ],
                    }
                ],
            },
            "recordSet": record_sets_out,
        }
        cr_path = Path(cr_out_str)
        cr_path.parent.mkdir(parents=True, exist_ok=True)
        cr_path.write_text(json.dumps(croissant_doc, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Saved Semantic Croissant 1.1 ({len(cr_fields)} fields) to {cr_path}")

    # Append cross-links to the saved Markdown card
    if md_out_str and (args.cdif_output or cr_out_str):
        mp = Path(md_out_str)
        if mp.exists():
            footer = ["\n\n---\n\n## Generated Metadata Artifacts\n"]
            if args.cdif_output:
                footer.append(f"- **CDIF JSON-LD:** `{args.cdif_output}`")
            if cr_out_str:
                footer.append(f"- **Semantic Croissant 1.1:** `{cr_out_str}`")
            mp.write_text(mp.read_text(encoding="utf-8") + "\n".join(footer) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
