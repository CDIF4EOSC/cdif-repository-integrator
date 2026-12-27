#!/usr/bin/env python3
"""
CDIF Repository Integrator — Model Context Protocol (MCP) Server (`mcp/server.py`).

Exposes all CDIF Leppard & CDIF Bridges CLI workflows as standardized MCP tools
over stdio (local IDE/agent clients) or streamable-http (Docker / remote clients).

Examples:
  # Local stdio (for Antigravity / Claude Desktop / Cursor):
  python3 mcp/server.py

  # HTTP server (used in Docker Compose):
  python3 mcp/server.py --transport streamable-http --host 0.0.0.0 --port 8080
"""

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    from mcp.server.mcpserver import MCPServer as FastMCP
except ImportError:
    from mcp.server.fastmcp import FastMCP

try:
    from mcp.server.transport_security import TransportSecuritySettings
    _TRANSPORT_SECURITY = TransportSecuritySettings(enable_dns_rebinding_protection=False)
except Exception:
    _TRANSPORT_SECURITY = None

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI_DIR = REPO_ROOT / "cli"
DEFAULT_OLLAMA_MODEL = os.environ.get("OLLAMA_DEFAULT_MODEL", "gemma4:31b-cloud")

_mcp_kwargs: Dict[str, Any] = {
    "instructions": (
        "Trustworthy, AI-assisted scientific data integration tools powered by CDIF Leppard "
        "(codata/cdif-leppard), CODATA Knowledge Base, CDIF 1.1, Semantic Croissant 1.0+, SSSOM, and SPARQL 1.1."
    ),
}
if _TRANSPORT_SECURITY is not None:
    _mcp_kwargs["transport_security"] = _TRANSPORT_SECURITY

mcp = FastMCP("cdif-repository-integrator", **_mcp_kwargs)


def _run_cli(
    script_name: str,
    args: List[str],
    timeout: int = 300,
    extra_env: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Execute a CLI script under cli/ and return structured stdout/stderr/returncode."""
    script_path = CLI_DIR / script_name
    if not script_path.exists():
        return {"ok": False, "error": f"CLI script not found: {script_path}"}
    env = os.environ.copy()
    if extra_env:
        env.update({k: v for k, v in extra_env.items() if v})
    cmd = [sys.executable, str(script_path)] + args
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(REPO_ROOT),
            env=env,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        return {
            "ok": proc.returncode == 0,
            "returncode": proc.returncode,
            "stdout": (proc.stdout or "")[-12000:],
            "stderr": (proc.stderr or "")[-4000:],
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": f"{script_name} timed out after {timeout}s"}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


@mcp.tool()
def cdif_explore(
    query: str = "",
    file_path: str = "",
    cdif_url: str = "",
    hf_repo: str = "codata/cdif-leppard",
    predict_units: bool = True,
    cdif_output: str = "",
) -> Dict[str, Any]:
    """Inspect CSV/Parquet/CDIF datasets or variable queries, restore descriptions, and predict QUDT units via GNN + Pint."""
    args = ["--hf-repo", hf_repo]
    if query:
        args += ["--query", query]
    if file_path:
        args += ["--file", file_path]
    if cdif_url:
        args += ["--cdif", cdif_url]
    if predict_units:
        args.append("--predict-units")
    if cdif_output:
        args += ["--cdif-output", cdif_output]
    return _run_cli("cdif-explorer.py", args)


@mcp.tool()
def cdif_discover(
    query: str,
    top_k: int = 10,
    hf_repo: str = "codata/cdif-leppard",
) -> Dict[str, Any]:
    """Discover related scientific datasets across 1.68M+ variables in codata/cdif-leppard using MaxSim H_gnn embeddings."""
    return _run_cli("cdif-discovery.py", ["--hf-repo", hf_repo, "--query", query, "--top-k", str(top_k)])


@mcp.tool()
def cdif_gaps(
    query: str,
    top_k: int = 10,
    describe: bool = True,
    hf_repo: str = "codata/cdif-leppard",
) -> Dict[str, Any]:
    """Recommend frequently co-measured scientific covariates missing from the provided variable list."""
    args = ["--hf-repo", hf_repo, "--query", query, "--top-k", str(top_k)]
    if describe:
        args.append("--describe")
    return _run_cli("cdif-gaps.py", args)


@mcp.tool()
def cdif_audit(
    cdif_path: str,
    hf_repo: str = "codata/cdif-leppard",
) -> Dict[str, Any]:
    """Audit a CDIF JSON-LD schema for missing units, unit/scale anomalies, and FAIR metadata completeness."""
    return _run_cli("cdif-audit.py", ["--hf-repo", hf_repo, "--cdif", cdif_path])


@mcp.tool()
def cdif_vocabularies(
    query: str = "",
    url: str = "",
    top_k: int = 3,
    cdif_output: str = "",
) -> Dict[str, Any]:
    """Ground scientific variables (or a web page URL) to QUDT QuantityKinds, CF Standard Names, and Darwin Core using 2-layer APPNP GNN."""
    args = ["--top-k", str(top_k)]
    if query:
        args += ["--query", query]
    if url:
        args += ["--url", url]
    if cdif_output:
        args += ["--cdif-output", cdif_output]
    return _run_cli("cdif-vocabularies.py", args)


@mcp.tool()
def cdif_hypothesis(
    question: str,
    model: str = DEFAULT_OLLAMA_MODEL,
    hf_repo: str = "codata/cdif-leppard",
    cdif_output: str = "",
) -> Dict[str, Any]:
    """Design an interactive study schema and sampling protocol from a research question using GNN + Ollama LLM."""
    args = ["--hf-repo", hf_repo, "--question", question, "--model", model]
    if cdif_output:
        args += ["--cdif-output", cdif_output]
    return _run_cli("cdif-hypothesis.py", args)


@mcp.tool()
def cdif_multilingual(
    query: str,
    model: str = DEFAULT_OLLAMA_MODEL,
    hf_repo: str = "codata/cdif-leppard",
    cdif_output: str = "",
) -> Dict[str, Any]:
    """Harmonize non-English scientific variable headers into English definitions with multilingual schema:alternateName labels."""
    args = ["--hf-repo", hf_repo, "--query", query, "--model", model]
    if cdif_output:
        args += ["--cdif-output", cdif_output]
    return _run_cli("cdif-multilingual.py", args)


@mcp.tool()
def cdif_restore_dataset(
    dataset_url: str,
    model: str = DEFAULT_OLLAMA_MODEL,
    hf_repo: str = "codata/cdif-leppard",
    markdown_output: str = "",
    cdif_output: str = "",
) -> Dict[str, Any]:
    """Restore rich column descriptions, QUDT units, and CDIF 1.1 JSON-LD for any Hugging Face or Kaggle dataset."""
    args = ["--dataset", dataset_url, "--hf-repo", hf_repo, "--model", model]
    if markdown_output:
        args += ["--markdown-output", markdown_output]
    if cdif_output:
        args += ["--cdif-output", cdif_output]
    return _run_cli("cdif-hf-restore.py", args)


@mcp.tool()
def cdif_bridge(
    domains: str,
    question: str = "",
    region: str = "",
    start_date: str = "",
    end_date: str = "",
    exposures: str = "",
    outcome: str = "",
    min_relevance: float = 0.60,
    top_bridges: int = 12,
    model: str = DEFAULT_OLLAMA_MODEL,
    hf_repo: str = "codata/cdif-leppard",
    config_path: str = "config.json",
    triz: bool = False,
) -> Dict[str, Any]:
    """Run CDIF Bridges cross-domain discovery to generate a research package (README.md, schema.cdif.jsonld, dataset.croissant.jsonld, mappings.sssom.tsv)."""
    args = [
        "--hf-repo", hf_repo,
        "--domains", domains,
        "--min-relevance", str(min_relevance),
        "--top-bridges", str(top_bridges),
        "--model", model,
        "--no-structural",
    ]
    if question:
        args += ["--question", question]
    if region:
        args += ["--region", region]
    if start_date:
        args += ["--start-date", start_date]
    if end_date:
        args += ["--end-date", end_date]
    if exposures:
        args += ["--exposures", exposures]
    if outcome:
        args += ["--outcome", outcome]
    if config_path and (REPO_ROOT / config_path).exists():
        args += ["--config", config_path]
    if triz:
        args.append("--triz")
    return _run_cli("cdif-bridge.py", args, timeout=360)


@mcp.tool()
def cdif_workflow(
    package_dir: str,
    restore_hf: bool = True,
    sparql: bool = True,
    sparql_endpoint: str = "",
    model: str = DEFAULT_OLLAMA_MODEL,
    dry_run: bool = False,
) -> Dict[str, Any]:
    """Harvest raw data files (Hugging Face, Kaggle, Dataverse) from a CDIF Bridges package, verify columns & missing values, validate/execute joins, and run SPARQL 1.1 integration."""
    args = ["--package", package_dir, "--model", model]
    if restore_hf:
        args.append("--restore-hf")
    if sparql:
        args.append("--sparql")
    if sparql_endpoint:
        args += ["--sparql-endpoint", sparql_endpoint]
    if dry_run:
        args.append("--dry-run")
    return _run_cli("cdif-workflow.py", args, timeout=360)


@mcp.tool()
def cdif_explain(
    integrated_dir: str,
    model: str = DEFAULT_OLLAMA_MODEL,
) -> Dict[str, Any]:
    """Compute empirical summary statistics & correlations from an integrated/ folder and generate an evidence-grounded Ollama LLM explanation (explanation.md)."""
    return _run_cli("cdif-explanation.py", ["--integrated-dir", integrated_dir, "--model", model], timeout=180)


def main() -> None:
    p = argparse.ArgumentParser(description="CDIF Repository Integrator MCP Server")
    p.add_argument("--transport", default="stdio", choices=["stdio", "sse", "streamable-http"])
    p.add_argument("--host", default="0.0.0.0")
    p.add_argument("--port", type=int, default=8080)
    args = p.parse_args()

    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        if hasattr(mcp, "settings"):
            mcp.settings.host = args.host
            mcp.settings.port = args.port
            mcp.run(transport=args.transport)
        else:
            mcp.run(transport=args.transport, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
