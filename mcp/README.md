# CDIF Repository Integrator — MCP Server

Model Context Protocol (MCP) server packaging all 11 interactive CLI use cases of `cdif-repository-integrator` as standardized MCP tools.

## Exposed MCP Tools

| Tool | Backing CLI | Purpose |
|---|---|---|
| `cdif_explore` | `cli/cdif-explorer.py` | Variable discovery, description restoration & QUDT unit prediction |
| `cdif_discover` | `cli/cdif-discovery.py` | Cross-dataset semantic discovery (`codata/cdif-leppard` `H_gnn`) |
| `cdif_gaps` | `cli/cdif-gaps.py` | Co-measured variable gap analysis |
| `cdif_audit` | `cli/cdif-audit.py` | FAIR metadata & unit anomaly auditing |
| `cdif_vocabularies` | `cli/cdif-vocabularies.py` | QUDT / CF / Darwin Core APPNP GNN grounding |
| `cdif_hypothesis` | `cli/cdif-hypothesis.py` | Interactive study & sampling protocol designer |
| `cdif_multilingual` | `cli/cdif-multilingual.py` | Cross-lingual scientific variable harmonization |
| `cdif_restore_dataset` | `cli/cdif-hf-restore.py` | Hugging Face & Kaggle dataset restoration |
| `cdif_bridge` | `cli/cdif-bridge.py` | Cross-domain discovery & research package generation (`README.md`, CDIF, Croissant, SSSOM) |
| `cdif_workflow` | `cli/cdif-workflow.py` | Raw data harvesting, missing-values audit, join validation & SPARQL 1.1 integration |
| `cdif_explain` | `cli/cdif-explanation.py` | Evidence-grounded empirical explanation (`explanation.md`) |

## Quickstart with Docker Compose

```bash
cd mcp
OLLAMA_HOST=http://10.147.18.19:11435 \
KAGGLE_USERNAME=your_user \
KAGGLE_KEY=your_key \
docker compose up -d --build
```

The MCP server listens on `http://localhost:8080/mcp` (`streamable-http` transport), mounts `../research` for persistent research packages, and caches `codata/cdif-leppard` weights and `cdif-hf-restore.py` outputs in named Docker volumes.

## Local `stdio` Mode (IDE / Agent Clients)

```bash
pip install -r mcp/requirements.txt
python3 mcp/server.py --transport stdio
```

Example MCP client config:
```json
{
  "mcpServers": {
    "cdif-repository-integrator": {
      "command": "python3",
      "args": ["/path/to/cdif-repository-integrator/mcp/server.py"],
      "env": {
        "OLLAMA_HOST": "http://10.147.18.19:11435"
      }
    }
  }
}
```
