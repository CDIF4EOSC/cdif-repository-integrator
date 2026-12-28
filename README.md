# CDIF Repository Integrator

Graph Neural Network (GNN), SPARQL 1.1, and **CDIF 2.0 / Semantic Croissant** tools for cross-domain scientific variable discovery, schema harmonization, unit normalization (QUDT + `pint`), star-schema multi-table integration, and ML-ready dataset packaging powered by [`codata/cdif-leppard`](https://huggingface.co/codata/cdif-leppard).

This tool allows building and ingesting detailed CDIF graphs with linked vocabularies, SSSOM crosswalks, W3C DID/UNF-6 provenance, and ODRL 2.2 policies from and into target data stores (**Dataverse**, **Hugging Face**, **Kaggle**, **OpenML**, or dedicated **RDF triple stores** such as **QLever**).

---

## Architecture Overview

1. **Discovery & Bridging (`cdif-bridge.py`, `cdif-discovery.py`, `cdif-gaps.py`):** Uses 2-layer APPNP GNN embeddings (`codata/cdif-leppard`) + Elasticsearch to discover cross-domain datasets, bridging variables, and SSSOM candidate mappings.
2. **Restoration & Harmonization (`cdif-hf-restore.py`, `cdif-explorer.py`, `cdif-vocabularies.py`, `cdif-multilingual.py`, `cdif-audit.py`):** Restores missing column descriptions, predicts QUDT units, grounds variables to CF/QUDT/Darwin Core, and audits FAIR metadata.
3. **Harvesting, Star-Schema Integration & SPARQL Verification (`cdif-workflow.py`):** Downloads raw data (Hugging Face, Kaggle, Dataverse), canonicalizes geographic keys via `pycountry` + SSSOM (`dim_geo.sssom.tsv`), executes validated multi-table `LEFT JOIN`s (`integrated_dataset.csv`), emits **CDIF 2.0** (`integrated_dataset.cdif.jsonld`) and **ML-ready Semantic Croissant 1.1** (`integrated_dataset.croissant.jsonld`) with DID, UNF-6, and ODRL 2.2 policies, exports typed RDF Turtle (`graph.ttl`) for `rdflib` / **QLever**, and runs an automated Package Consistency Audit.
4. **Evidence-Grounded Explanation (`cdif-explanation.py`):** Summarizes workflow audits and empirical results via Ollama and generates **CLARIAH/datalegend-sparql-queries (grlc)** `.rq` files.
5. **MCP Server (`mcp/`):** Exposes all tools over Model Context Protocol for Claude, Codex, LM Studio, Zed, Google AI Studio, Grok, and Manus Studio.

---

## Use Cases

Each use case has its own dedicated documentation and CLI examples in [`use-cases/`](use-cases/):

| # | Use Case | Primary CLI Tool | Documentation |
|---:|---|---|---|
| 1 | Automated Schema Harmonization & Join Discovery | `cli/cdif-explorer.py` | [use-cases/01-schema-harmonization](use-cases/01-schema-harmonization/README.md) |
| 2 | Dataset Discovery by Variable Profile | `cli/cdif-discovery.py` | [use-cases/02-dataset-discovery](use-cases/02-dataset-discovery/README.md) |
| 3 | Co-Measured Variable Recommendation (Gap Analysis) | `cli/cdif-gaps.py` | [use-cases/03-gap-analysis](use-cases/03-gap-analysis/README.md) |
| 4 | FAIR Metadata & Unit Auditing | `cli/cdif-audit.py` | [use-cases/04-fair-metadata-auditing](use-cases/04-fair-metadata-auditing/README.md) |
| 5 | Controlled Vocabulary & Ontology Grounding | `cli/cdif-vocabularies.py` | [use-cases/05-vocabulary-grounding](use-cases/05-vocabulary-grounding/README.md) |
| 6 | Literature / Methods-to-Dataset Linking | `cli/cdif-explorer.py` | [use-cases/06-literature-to-dataset-linking](use-cases/06-literature-to-dataset-linking/README.md) |
| 7 | Interactive Study & Data-Collection Designer | `cli/cdif-hypothesis.py` | [use-cases/07-study-designer](use-cases/07-study-designer/README.md) |
| 8 | Cross-Lingual Scientific Variable Harmonization | `cli/cdif-multilingual.py` | [use-cases/08-multilingual-harmonization](use-cases/08-multilingual-harmonization/README.md) |
| 9 | Cross-Domain Hypothesis & Confounder Discovery | `cli/cdif-bridge.py` | [use-cases/09-cross-domain-bridges](use-cases/09-cross-domain-bridges/README.md) |
| 10 | Hugging Face & Kaggle Dataset Restoration | `cli/cdif-hf-restore.py` | [use-cases/10-dataset-restoration](use-cases/10-dataset-restoration/README.md) |
| 11 | Automated Data Harvesting, Star-Schema Integration & SPARQL Verification | `cli/cdif-workflow.py` | [use-cases/11-workflow-integration-sparql](use-cases/11-workflow-integration-sparql/README.md) |
| 12 | Semantic Croissant 1.1 Profile & Evidence Explanation | `cli/cdif-explanation.py` | [use-cases/12-semantic-croissant-and-explanation](use-cases/12-semantic-croissant-and-explanation/README.md) |

---

## Installation & Quick Start

```bash
git clone --recurse-submodules https://github.com/CDIF4EOSC/cdif-repository-integrator.git
cd cdif-repository-integrator
pip install -r requirements.txt

# Run offline unit tests
python3 -m unittest discover -s tests -v
```

### End-to-End Integration Example
```bash
OLLAMA_HOST=http://localhost:11434 \
KAGGLE_USERNAME="$KAGGLE_USERNAME" KAGGLE_KEY="$KAGGLE_KEY" \
python3 cli/cdif-workflow.py \
  --package "research/life expectancy, healthcare expenditure, income inequality" \
  --restore-hf --sparql --sparql-all-rows --graph-dir /tmp/cdif --verbose \
  --model gemma4:31b-cloud
```

---

## Standards, MCP & Documentation

- **MCP Server (Docker + Claude / Codex / LM Studio / Zed / AI Studio):** [mcp/README.md](mcp/README.md)
- **Semantic Croissant CDIF Building Block Profile (`semantic_croissant/1.0`):** [cdif-proposals/_sources/profiles/semanticCroissant/description.md](cdif-proposals/_sources/profiles/semanticCroissant/description.md)
- **CDIF Metadata Building Blocks Submodule:** [metadataBuildingBlocks/](metadataBuildingBlocks/)
- **How the GNN Works:** [docs/README.md](docs/README.md) | **Cookbook PDF:** [docs/cookbook.pdf](docs/cookbook.pdf)
- **Agent Guide:** [AGENTS.md](AGENTS.md)
