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

---

## Prerequisites — Obtaining Repository Tokens

All tokens are optional (public metadata works without them), but recommended for full dataset harvesting, higher rate limits, and downloading restricted/authenticated files:

### 1. Dataverse API Token (`DATAVERSE_HOST`, `DATAVERSE_TOKEN`)
1. Sign in to your Dataverse instance (e.g., [Harvard Dataverse](https://dataverse.harvard.edu)).
2. Click your **username** in the top-right corner → **API Token**.
3. Click **Create Token** (or **Recreate Token**) and copy the UUID token.
4. Set `DATAVERSE_HOST=https://dataverse.harvard.edu` (or your institution's Dataverse URL) and `DATAVERSE_TOKEN=<your_token>` in `mcp/.env`.

### 2. Hugging Face Token (`HF_TOKEN`)
1. Sign in to [Hugging Face](https://huggingface.co).
2. Go to **Settings → Access Tokens** ([huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)).
3. Click **+ Create new token**, choose **Read** (sufficient for downloading `codata/cdif-leppard` weights and gated datasets), and copy the `hf_...` token.
4. Set `HF_TOKEN=hf_...` in `mcp/.env` (or pass it in your MCP client's `env` block).

### 3. Kaggle Username & API Token (`KAGGLE_USERNAME`, `KAGGLE_KEY`)
1. Sign in to [Kaggle](https://www.kaggle.com).
2. Click your profile avatar → **Settings** ([kaggle.com/settings](https://www.kaggle.com/settings)) → scroll to the **API** section.
3. Click **Create New Token** (generates either a `KGAT_...` Bearer token or downloads `kaggle.json` containing `{"username": "...", "key": "..."}`).
4. Set `KAGGLE_USERNAME=<your_kaggle_username>` and `KAGGLE_KEY=<your_token>` in `mcp/.env` (or place `kaggle.json` at `~/.kaggle/kaggle.json` with `chmod 600 ~/.kaggle/kaggle.json`).

---

## Quickstart with Docker Compose (HTTP / `streamable-http`)

```bash
cd mcp
cp .env.example .env   # edit OLLAMA_HOST, KAGGLE_USERNAME, KAGGLE_KEY
docker compose up -d --build
```

The MCP server listens on **`http://localhost:8080/mcp`** (`streamable-http` transport), mounts `../research` for persistent research packages, and caches `codata/cdif-leppard` weights and `cdif-hf-restore.py` outputs in named Docker volumes.

For local `stdio` mode without Docker:
```bash
pip install -r mcp/requirements.txt
python3 mcp/server.py --transport stdio
```

### Exposing Over HTTPS with `cloudflared` (for Web Clients: Google AI Studio, Grok, Manus)

Install `cloudflared`:
- **macOS (Homebrew):**
  ```bash
  brew install cloudflared
  ```
- **Linux (Debian / Ubuntu):**
  ```bash
  curl -fsSL https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64.deb -o /tmp/cloudflared.deb
  sudo dpkg -i /tmp/cloudflared.deb
  ```
- **Windows (winget):**
  ```powershell
  winget install --id Cloudflare.cloudflared
  ```

Start a quick HTTPS tunnel to your local MCP server:
```bash
cloudflared tunnel --url http://localhost:8080
```
Copy the printed `https://<random-subdomain>.trycloudflare.com` URL and append `/mcp` (e.g., `https://<random-subdomain>.trycloudflare.com/mcp`) in your web MCP client.

---

## Client Configuration Guides

### 1. Claude (Claude Desktop & Claude Code)

**Claude Desktop** (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS, `%APPDATA%\Claude\claude_desktop_config.json` on Windows, or `~/.config/Claude/claude_desktop_config.json` on Linux):
```json
{
  "mcpServers": {
    "cdif-repository-integrator": {
      "command": "python3",
      "args": ["/path/to/cdif-repository-integrator/mcp/server.py"],
      "env": {
        "OLLAMA_HOST": "http://localhost:11434",
        "OLLAMA_DEFAULT_MODEL": "gemma4:31b-cloud",
        "HF_TOKEN": "your_hf_token",
        "KAGGLE_USERNAME": "your_username",
        "KAGGLE_KEY": "your_key",
        "DATAVERSE_HOST": "https://dataverse.harvard.edu",
        "DATAVERSE_TOKEN": "your_dataverse_api_token"
      }
    }
  }
}
```

**Claude Code CLI (using Docker HTTP server):**
```bash
claude mcp add --transport http cdif-repository-integrator http://localhost:8080/mcp
```

---

### 2. OpenAI Codex CLI

Add via CLI:
```bash
codex mcp add cdif-repository-integrator -- python3 /path/to/cdif-repository-integrator/mcp/server.py
```

Or edit **`~/.codex/config.toml`**:
```toml
[mcp_servers.cdif-repository-integrator]
url = "http://localhost:8080/mcp"
```
*(For local `stdio`, replace `url` with `command = "python3"` and `args = ["/path/to/cdif-repository-integrator/mcp/server.py"]`.)*

---

### 3. LM Studio

Open **Program → Install → Edit `mcp.json`** (or edit **`~/.lmstudio/mcp.json`**):
```json
{
  "mcpServers": {
    "cdif-repository-integrator": {
      "url": "http://localhost:8080/mcp"
    }
  }
}
```
*(Or use `"command": "python3"` and `"args": ["/path/to/cdif-repository-integrator/mcp/server.py"]` for local `stdio`.)*

---

### 4. AionUI (AioUI)

1. Open **Settings → MCP Servers → Add Server**.
2. Choose **Streamable HTTP** and set URL to `http://localhost:8080/mcp` (or choose **STDIO** with command `python3` and args `/path/to/cdif-repository-integrator/mcp/server.py`).
3. Alternatively, paste the JSON config:
```json
{
  "mcpServers": {
    "cdif-repository-integrator": {
      "type": "streamable-http",
      "url": "http://localhost:8080/mcp"
    }
  }
}
```

---

### 5. Zed

Edit **`~/.config/zed/settings.json`** (`zed: open settings`) and add under `context_servers`:
```json
{
  "context_servers": {
    "cdif-repository-integrator": {
      "command": {
        "path": "python3",
        "args": ["/path/to/cdif-repository-integrator/mcp/server.py"],
        "env": {
          "OLLAMA_HOST": "http://localhost:11434",
          "OLLAMA_DEFAULT_MODEL": "gemma4:31b-cloud",
          "HF_TOKEN": "your_hf_token",
          "DATAVERSE_HOST": "https://dataverse.harvard.edu",
          "DATAVERSE_TOKEN": "your_dataverse_api_token"
        }
      }
    }
  }
}
```

---

### 6. Google AI Studio / Gemini CLI / Antigravity

- **Google AI Studio (Web):** Expose `http://localhost:8080/mcp` via a public HTTPS tunnel (e.g., `cloudflared tunnel --url http://localhost:8080` or `ngrok http 8080`), then in AI Studio open **Tools → MCP Servers → Add MCP Server** and enter `https://<your-tunnel-host>/mcp`.
- **Gemini CLI / Antigravity** (`~/.gemini/settings.json`):
```json
{
  "mcpServers": {
    "cdif-repository-integrator": {
      "httpUrl": "http://localhost:8080/mcp"
    }
  }
}
```

---

### 7. Grok (xAI API / Remote MCP)

Expose `http://localhost:8080/mcp` over HTTPS (e.g., `cloudflared tunnel --url http://localhost:8080`), then attach it as a remote MCP tool in xAI Responses API requests:
```json
{
  "model": "grok-4",
  "tools": [
    {
      "type": "mcp",
      "server_label": "cdif-repository-integrator",
      "server_url": "https://<your-tunnel-host>/mcp"
    }
  ]
}
```

---

### 8. Manus Studio

1. Open **Settings → Integrations / MCP Servers → Add Custom MCP Server**.
2. Choose **Streamable HTTP** and set Server URL to `https://<your-tunnel-host>/mcp` (or `http://localhost:8080/mcp` for local Manus desktop/CLI):
```json
{
  "mcpServers": {
    "cdif-repository-integrator": {
      "transport": "streamable-http",
      "url": "https://<your-tunnel-host>/mcp"
    }
  }
}
```
