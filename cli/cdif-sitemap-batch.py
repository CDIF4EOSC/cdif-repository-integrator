#!/usr/bin/env python3
"""Batch-restore Dataverse datasets from a sitemap.xml using cli/cdif-hf-restore.py --download,
emitting CDIF 1.1 JSON-LD, Semantic Croissant 1.1, and linked Markdown cards into --output."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import threading
import time
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List
from urllib.parse import unquote

import requests


def _read_sitemap_bytes(source: str, sess: requests.Session) -> bytes:
    """Read sitemap XML bytes from an HTTP(S) URL or a local file path (including file://)."""
    if source.startswith(("http://", "https://")):
        r = sess.get(source, timeout=30)
        r.raise_for_status()
        return r.content
    local_path = Path(source[7:] if source.startswith("file://") else source).expanduser()
    if not local_path.is_file():
        raise FileNotFoundError(f"Sitemap file not found: {local_path}")
    return local_path.read_bytes()


def fetch_sitemap_dataset_urls(sitemap_url: str, limit: int = 10) -> List[str]:
    """Parse a Dataverse sitemap.xml (URL or local file, or sitemapindex) and return up to `limit` dataset URLs."""
    sess = requests.Session()
    sess.headers.update({"User-Agent": "cdif-sitemap-batch/1.0"})
    root = ET.fromstring(_read_sitemap_bytes(sitemap_url, sess))

    # Handle sitemapindex -> child sitemaps if present
    ns_strip = lambda tag: tag.split("}", 1)[-1]
    urls: List[str] = []

    def _is_dataset_url(u: str) -> bool:
        if "dataset.xhtml" in u and "persistentId=" in u:
            return True
        if "openml.org/" in u and ("/d/" in u or "id=" in u or "/croissant/dataset/" in u):
            return True
        if "huggingface.co/datasets/" in u or "kaggle.com/datasets/" in u:
            return True
        return False

    def _collect(xml_root: ET.Element) -> None:
        for elem in xml_root.iter():
            if ns_strip(elem.tag) == "loc" and elem.text:
                u = elem.text.strip()
                if _is_dataset_url(u):
                    urls.append(u)
                    if len(urls) >= limit:
                        return

    if ns_strip(root.tag) == "sitemapindex":
        child_sitemaps = [
            elem.text.strip()
            for elem in root.iter()
            if ns_strip(elem.tag) == "loc" and elem.text
        ]
        for sm in child_sitemaps:
            if len(urls) >= limit:
                break
            try:
                _collect(ET.fromstring(_read_sitemap_bytes(sm, sess)))
            except Exception:
                pass
    else:
        _collect(root)

    return urls[:limit]


def _slug_from_url(url: str, idx: int) -> str:
    m = re.search(r"persistentId=([^&]+)", url, re.I)
    if m:
        raw = unquote(m.group(1))
    else:
        m_oml = re.search(r"openml\.org/(?:d|croissant/dataset)/(\d+)", url, re.I) or re.search(r"openml\.org/.*?[?&]id=(\d+)", url, re.I)
        raw = f"openml_{m_oml.group(1)}" if m_oml else f"dataset_{idx}"
    return re.sub(r"[^a-zA-Z0-9._-]+", "_", raw).strip("_") or f"dataset_{idx}"


def main() -> None:
    p = argparse.ArgumentParser(
        description="Batch-restore Dataverse datasets from sitemap.xml with --download into Semantic Croissant 1.1 + CDIF."
    )
    p.add_argument("--sitemap", default="https://dataverse.nl/sitemap.xml", help="Dataverse sitemap.xml URL or local file path (default: https://dataverse.nl/sitemap.xml)")
    p.add_argument("--limit", "-n", type=int, default=10, help="Max datasets to process from sitemap (default: 10)")
    p.add_argument("--output", "-o", default="/tmp/1.1", help="Output directory for .croissant.jsonld, .cdif.jsonld, and .md files (default: /tmp/1.1)")
    p.add_argument("--hf-repo", default="codata/cdif-leppard", help="GNN HF repo (default: codata/cdif-leppard)")
    p.add_argument("--model", default="gemma4:31b-cloud", help="Ollama model (default: gemma4:31b-cloud)")
    p.add_argument("--ollama-url", default=os.environ.get("OLLAMA_HOST", "http://10.147.18.19:11435"), help="Ollama endpoint URL (default: $OLLAMA_HOST)")
    p.add_argument("--did", default=os.environ.get("CDIF_DID", ""), help="Optional W3C DID anchor")
    p.add_argument("--overwrite", action="store_true", help="Re-process datasets even if .croissant.jsonld already exists in --output (default: skip existing)")
    p.add_argument("--workers", "-w", type=int, default=1, help="Number of parallel worker threads (default: 1)")
    args = p.parse_args()

    out_dir = Path(args.output).expanduser()
    out_dir.mkdir(parents=True, exist_ok=True)
    restore_script = Path(__file__).resolve().parent / "cdif-hf-restore.py"

    print(f"[1/2] Fetching dataset URLs from {args.sitemap} (limit={args.limit})...", flush=True)
    ds_urls = fetch_sitemap_dataset_urls(args.sitemap, limit=args.limit)
    print(f"  Found {len(ds_urls)} dataset URL(s).", flush=True)

    summary: List[Dict[str, Any]] = []
    t_all = time.perf_counter()
    print_lock = threading.Lock()
    total = len(ds_urls)

    def _process_one(idx: int, url: str) -> Dict[str, Any]:
        slug = _slug_from_url(url, idx)
        cdif_out = out_dir / f"{slug}.cdif.jsonld"
        cr_out = out_dir / f"{slug}.croissant.jsonld"
        md_out = out_dir / f"{slug}.md"

        if (not args.overwrite) and cr_out.exists():
            with print_lock:
                print(f"[{idx}/{total}] [SKIP] {slug} (already exists)", flush=True)
            return {"url": url, "slug": slug, "status": "skipped_existing", "croissant": str(cr_out)}

        with print_lock:
            print(f"[{idx}/{total}] Processing {url} -> {cr_out.name}", flush=True)
        t0 = time.perf_counter()
        cmd = [
            sys.executable, str(restore_script),
            "--dataset", url,
            "--download",
            "--hf-repo", args.hf_repo,
            "--model", args.model,
            "--ollama-url", args.ollama_url,
            "--cdif-output", str(cdif_out),
            "--croissant-output", str(cr_out),
            "--markdown-output", str(md_out),
        ]
        if args.did:
            cmd += ["--did", args.did]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        dt = round(time.perf_counter() - t0, 2)
        ok = (proc.returncode == 0) and cr_out.exists()
        status = "ok" if ok else "failed"
        err_tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-1] if not ok else ""
        with print_lock:
            print(f"  -> [{status.upper()}] [{idx}/{total}] {slug} ({dt}s)" + (f" | {err_tail}" if err_tail else ""), flush=True)
        return {
            "url": url,
            "slug": slug,
            "status": status,
            "duration_seconds": dt,
            "croissant": str(cr_out) if cr_out.exists() else "",
            "cdif": str(cdif_out) if cdif_out.exists() else "",
            "markdown": str(md_out) if md_out.exists() else "",
            "error": err_tail,
        }

    workers = max(1, int(args.workers))
    if workers == 1:
        for idx, url in enumerate(ds_urls, 1):
            summary.append(_process_one(idx, url))
    else:
        print(f"  Running with {workers} parallel workers...", flush=True)
        with ThreadPoolExecutor(max_workers=workers) as ex:
            futs = [ex.submit(_process_one, idx, url) for idx, url in enumerate(ds_urls, 1)]
            for fut in as_completed(futs):
                summary.append(fut.result())

    sum_path = out_dir / "batch_summary.json"
    sum_path.write_text(json.dumps({
        "sitemap": args.sitemap,
        "limit": args.limit,
        "output_dir": str(out_dir),
        "total_duration_seconds": round(time.perf_counter() - t_all, 2),
        "succeeded": sum(1 for s in summary if s["status"] == "ok"),
        "failed": sum(1 for s in summary if s["status"] == "failed"),
        "results": summary,
    }, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\n[2/2] Batch complete: {sum(1 for s in summary if s['status'] == 'ok')}/{len(summary)} succeeded -> {sum_path}")


if __name__ == "__main__":
    main()
