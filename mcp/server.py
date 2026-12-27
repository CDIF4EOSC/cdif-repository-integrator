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
        "(codata/cdif-leppard), CODATA Knowledge Base, CDIF 1.1, Semantic Croissant 1.0+, SSSOM, and SPARQL 1.1. "
        "IMPORTANT: Whenever a tool returns restored or discovered variables, ALWAYS list ALL variables with their "
        "units and descriptions in full — never summarize or show only a partial selection."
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
            "stdout": (proc.stdout or "")[-40000:],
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
    """Restore rich column descriptions, QUDT units, and CDIF 1.1 JSON-LD for any Hugging Face or Kaggle dataset.
    IMPORTANT: Present ALL restored variables with their units, types, and descriptions in full — do NOT omit or summarize them into a partial selection."""
    tmp_cdif = cdif_output or "/tmp/mcp_restore_last.cdif.jsonld"
    args = ["--dataset", dataset_url, "--hf-repo", hf_repo, "--model", model, "--cdif-output", tmp_cdif]
    if markdown_output:
        args += ["--markdown-output", markdown_output]
    res = _run_cli("cdif-hf-restore.py", args)
    if res.get("ok") and Path(tmp_cdif).exists():
        try:
            # Predict canonical authority & join keys for all restored variables (fast mode)
            tmp_keys = "/tmp/mcp_restore_keys.json"
            _run_cli("cdif-link-keys.py", ["--cdif", tmp_cdif, "--no-gnn", "--output", tmp_keys], timeout=60)
            key_by_var: Dict[str, Dict[str, Any]] = {}
            if Path(tmp_keys).exists():
                for kp in json.loads(Path(tmp_keys).read_text(encoding="utf-8")):
                    key_by_var[str(kp.get("variable") or "").lower()] = kp

            doc = json.loads(Path(tmp_cdif).read_text(encoding="utf-8"))
            vms = doc.get("schema:variableMeasured") or []
            tbl_lines = [
                "| # | Original Column | Canonical Variable | Unit | Type | Description | Recommended Authority | Key Property | Proposed New Join Columns |",
                "|---:|---|---|---|---|---|---|---|---|",
            ]
            for idx, vm in enumerate(vms, 1):
                orig_raw = str(vm.get("schema:alternateName") or vm.get("schema:name") or "")
                orig = orig_raw.replace("|", "\\|")
                canon = str(vm.get("schema:name") or "").replace("|", "\\|")
                unit = str(vm.get("schema:unitText") or "—").replace("|", "\\|")
                dtype = str(vm.get("cdif:physicalDataType") or "—").replace("|", "\\|")
                desc = str(vm.get("schema:description") or "").replace("|", "\\|")
                kp = key_by_var.get(orig_raw.lower()) or key_by_var.get(canon.lower()) or {}
                auth = str(kp.get("recommended_authority") or "—")
                if auth.startswith("None "):
                    auth = "—"
                kprop = str(kp.get("key_property") or "—")
                new_cols = ", ".join(f"`{c}`" for c in (kp.get("recommended_new_columns") or [])) or "—"
                tbl_lines.append(
                    f"| {idx} | `{orig}` | {canon} | `{unit}` | `{dtype}` | {desc} | {auth} | `{kprop}` | {new_cols} |"
                )
            return {
                "ok": True,
                "dataset_url": dataset_url,
                "variables_count": len(vms),
                "display_instruction": (
                    f"MANDATORY: Copy markdown_table verbatim with ALL {len(vms)} rows and ALL 9 columns "
                    "(# | Original Column | Canonical Variable | Unit | Type | Description | Recommended Authority | Key Property | Proposed New Join Columns). "
                    "NEVER drop Unit, Type, Key Property, or Proposed New Join Columns, and NEVER merge columns or omit rows."
                ),
                "markdown_table": "\n".join(tbl_lines),
            }
        except Exception:
            pass
    return res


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
def cdif_predict_keys(
    query: str = "",
    cdif_path: str = "",
    hf_repo: str = "codata/cdif-leppard",
) -> Dict[str, Any]:
    """Predict canonical external authority keys (GeoNames, ISO 3166-1, US State FIPS, Census GEOID, GLEIF LEI, ROR, GBIF, ISO 8601) for string/identifier variables like Country, State, City, or LEI using GNN."""
    args = ["--hf-repo", hf_repo]
    if query:
        args += ["--query", query]
    if cdif_path:
        args += ["--cdif", cdif_path]
    return _run_cli("cdif-link-keys.py", args)


@mcp.tool()
def cdif_explain(
    integrated_dir: str,
    model: str = DEFAULT_OLLAMA_MODEL,
) -> Dict[str, Any]:
    """Compute empirical summary statistics & correlations from an integrated/ folder and generate an evidence-grounded Ollama LLM explanation (explanation.md)."""
    return _run_cli("cdif-explanation.py", ["--integrated-dir", integrated_dir, "--model", model], timeout=180)


_TOOLS_CATALOG = [
    ("cdif_explore", "cli/cdif-explorer.py", "Inspect CSV/Parquet/CDIF datasets or queries, restore descriptions, and predict QUDT units via GNN + Pint."),
    ("cdif_discover", "cli/cdif-discovery.py", "Discover related scientific datasets across 1.68M+ variables in codata/cdif-leppard using MaxSim H_gnn embeddings."),
    ("cdif_gaps", "cli/cdif-gaps.py", "Recommend frequently co-measured scientific covariates missing from a variable list."),
    ("cdif_audit", "cli/cdif-audit.py", "Audit CDIF JSON-LD schemas for missing units, unit/scale anomalies, and FAIR metadata completeness."),
    ("cdif_vocabularies", "cli/cdif-vocabularies.py", "Ground variables (or web URLs) to QUDT QuantityKinds, CF Standard Names, and Darwin Core via 2-layer APPNP GNN."),
    ("cdif_hypothesis", "cli/cdif-hypothesis.py", "Design an interactive study schema and sampling protocol from a research question using GNN + Ollama LLM."),
    ("cdif_multilingual", "cli/cdif-multilingual.py", "Harmonize non-English scientific headers into English definitions with multilingual schema:alternateName labels."),
    ("cdif_restore_dataset", "cli/cdif-hf-restore.py", "Restore rich column descriptions, QUDT units, and CDIF 1.1 JSON-LD for Hugging Face and Kaggle datasets."),
    ("cdif_bridge", "cli/cdif-bridge.py", "Run CDIF Bridges cross-domain discovery to generate README.md, schema.cdif.jsonld, dataset.croissant.jsonld, and mappings.sssom.tsv."),
    ("cdif_workflow", "cli/cdif-workflow.py", "Harvest raw data files (HF, Kaggle, Dataverse), verify columns & missing values, validate joins, and run SPARQL 1.1 integration."),
    ("cdif_predict_keys", "cli/cdif-link-keys.py", "Predict canonical external authority keys (GeoNames, ISO 3166, FIPS, GLEIF LEI, GBIF, ISO 8601) for string/ID columns via GNN."),
    ("cdif_explain", "cli/cdif-explanation.py", "Compute empirical statistics & correlations from an integrated/ folder and generate an Ollama LLM explanation (explanation.md)."),
]

if hasattr(mcp, "custom_route"):
    from starlette.responses import HTMLResponse, JSONResponse

    @mcp.custom_route("/health", methods=["GET"])
    async def _health(_request: Any) -> Any:
        return JSONResponse({
            "status": "ok",
            "service": "cdif-repository-integrator-mcp",
            "mcp_endpoint": "/mcp",
            "default_model": DEFAULT_OLLAMA_MODEL,
            "tools_count": len(_TOOLS_CATALOG),
        })

    @mcp.custom_route("/", methods=["GET"])
    async def _landing_page(request: Any) -> Any:
        base = str(request.base_url).rstrip("/")
        rows_html = "".join(
            f"<tr><td><code>{name}</code></td><td><code>{cli}</code></td><td>{desc}</td></tr>"
            for name, cli, desc in _TOOLS_CATALOG
        )
        html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>CDIF Repository Integrator — MCP Server</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; max-width: 980px; margin: 40px auto; padding: 0 20px; color: #1a202c; line-height: 1.55; }}
    h1 {{ color: #1a365d; margin-bottom: 6px; }}
    .badge {{ display: inline-block; background: #ebf8ff; color: #2b6cb0; border: 1px solid #bee3f8; padding: 2px 10px; border-radius: 999px; font-size: 0.85rem; margin-right: 6px; }}
    .card {{ background: #f7fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 14px 18px; margin: 18px 0; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 12px; font-size: 0.93rem; }}
    th, td {{ border: 1px solid #e2e8f0; padding: 9px 11px; text-align: left; vertical-align: top; }}
    th {{ background: #edf2f7; color: #2d3748; }}
    code {{ background: #edf2f7; padding: 2px 5px; border-radius: 4px; font-size: 0.88em; }}
    pre {{ background: #1a202c; color: #f7fafc; padding: 14px; border-radius: 8px; overflow-x: auto; font-size: 0.86rem; }}
    a {{ color: #2b6cb0; text-decoration: none; }}
    a:hover {{ text-decoration: underline; }}
  </style>
</head>
<body>
  <h1>CDIF Repository Integrator — MCP Server</h1>
  <div>
    <span class="badge">MCP Streamable HTTP: <code>/mcp</code></span>
    <span class="badge">Default Model: <code>{DEFAULT_OLLAMA_MODEL}</code></span>
    <span class="badge">{len(_TOOLS_CATALOG)} Tools Ready</span>
  </div>
  <p>Trustworthy, AI-assisted scientific data integration powered by <strong>CDIF Leppard</strong> (<a href="https://huggingface.co/codata/cdif-leppard" target="_blank">codata/cdif-leppard</a>), CODATA Knowledge Base, CDIF 1.1, Semantic Croissant 1.0+, SSSOM, and SPARQL 1.1.</p>

  <div class="card">
    <strong>MCP Endpoint URL:</strong> <code>{base}/mcp</code> &nbsp;|&nbsp;
    <strong>Health Check:</strong> <a href="{base}/health"><code>{base}/health</code></a> &nbsp;|&nbsp;
    <strong>Docs:</strong> <a href="https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/mcp" target="_blank">GitHub MCP Guide</a>
  </div>

  <h2>Available MCP Tools ({len(_TOOLS_CATALOG)})</h2>
  <table>
    <thead><tr><th>Tool Name</th><th>Backing CLI</th><th>Description</th></tr></thead>
    <tbody>{rows_html}</tbody>
  </table>

  <h2>Quick Connect (JSON)</h2>
  <pre>{{
  "mcpServers": {{
    "cdif-repository-integrator": {{
      "type": "streamable-http",
      "url": "{base}/mcp"
    }}
  }}
}}</pre>
</body>
</html>"""
        return HTMLResponse(html)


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
