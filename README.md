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

| # | Use Case | Tool | Summary |
|---:|---|---|---|
| 1 | [Schema Harmonization & Join Discovery](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/01-schema-harmonization) | `cdif-explorer.py` | Match heterogeneous column names across CSV/CDIF datasets via `H_gnn` + `H_raw` and generate a merged CDIF schema with `pint` unit conversions. |
| 2 | [Dataset Discovery by Variable Profile](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/02-dataset-discovery) | `cdif-discovery.py` | Find similar datasets in `codata/cdif-leppard` by variable profile (MaxSim or pooled `H_gnn` fingerprints), even when titles and abstracts differ. |
| 3 | [Co-Measured Variable Recommendation (Gap Analysis)](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/03-gap-analysis) | `cdif-gaps.py` | Mine dataset co-occurrence edges in `H_gnn` to recommend commonly co-measured scientific covariates missing from your study. |
| 4 | [FAIR Metadata & Unit Auditing](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/04-fair-metadata-auditing) | `cdif-audit.py` | Compare declared datatypes, units, and descriptions against GNN neighbors + `pint` + QUDT to flag `TYPE_MISMATCH` and `UNIT_INCOMPATIBLE` anomalies. |
| 5 | [Controlled Vocabulary & Ontology Grounding](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/05-vocabulary-grounding) | `cdif-vocabularies.py` | Ground raw CSV/CDIF/webpage variables to QUDT QuantityKinds, CF Standard Names, and Darwin Core (`schema:propertyID` / `schema:sameAs`). |
| 6 | [Literature / Methods-to-Dataset Linking](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/06-literature-to-dataset-linking) | `cdif-explorer.py` | Extract measured variables from a paper's Methods text and retrieve matching real datasets from `codata/cdif-leppard`. |
| 7 | [Interactive Study & Data-Collection Designer](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/07-study-designer) | `cdif-hypothesis.py` | Decompose a research question via LLM + GNN to retrieve real DOIs and co-measured covariates and draft a CDIF schema + sampling protocol. |
| 8 | [Cross-Lingual Variable Harmonization](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/08-multilingual-harmonization) | `cdif-multilingual.py` | Harmonize non-English headers (`Wassertemperatur`, `Température de l'eau`, `Температура воды`) into English CDIF definitions with multilingual `schema:alternateName`. |
| 9 | [Cross-Domain Hypothesis & Confounder Discovery](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/09-cross-domain-bridges) | `cdif-bridge.py` | Discover intermediate bridging variables across 2+ scientific domains with 7-dimension join compatibility gates, gold-standard GNN validation, and SSSOM mappings. |
| 10 | [Hugging Face & Kaggle Dataset Restoration](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/10-dataset-restoration) | `cdif-hf-restore.py` | Fetch Hub/Kaggle metadata, Markdown cards, and Croissant JSON-LD to restore missing column descriptions via LLM and predict QUDT units via GNN. |
| 11 | [Automated Data Harvesting, Star-Schema Integration & SPARQL](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/11-workflow-integration-sparql) | `cdif-workflow.py` | Harvest raw datasets, canonicalize geo keys (`dim_geo.sssom.tsv`), run validated multi-table `LEFT JOIN`s, emit CDIF 2.0 + Semantic Croissant 1.1 + RDF `graph.ttl` (QLever/`rdflib`), and audit consistency. |
| 12 | [Semantic Croissant 1.1 Profile & Evidence Explanation](https://github.com/CDIF4EOSC/cdif-repository-integrator/tree/main/use-cases/12-semantic-croissant-and-explanation) | `cdif-explanation.py` | Package ML-ready Semantic Croissant 1.1 with W3C DID, UNF-6, ODRL 2.2, and `annotationText`, and generate Ollama explanations + DataLegend/grlc `.rq` queries. |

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
