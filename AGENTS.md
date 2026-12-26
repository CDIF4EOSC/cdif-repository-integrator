# AGENTS.md — CDIF Repository Integrator (`cdif-repository-integrator`)

This file guides AI coding agents and autonomous workflows operating in this repository.

## 1. Repository Overview

`cdif-repository-integrator` is a CLI suite for **trustworthy, AI-assisted scientific data integration** built on:
- **CDIF Leppard (`codata/cdif-leppard`):** 1.68M+ precomputed 768-dim APPNP / Residual-GCN graph embeddings (`H_gnn` + `H_raw`) and variable metadata (`embeddings.safetensors` + `metadata.parquet`).
- **CODATA Knowledge Base (Elasticsearch):** Multi-repository metadata index (`huggingface`, `croissant`, `kaggle`, `dataverse`, `openml`) configured via `.gitignore`d `config.json` (template in `config.example.json`).
- **Ollama LLMs:** Local/remote chat & embedding models (`OLLAMA_HOST`, e.g. `gemma4:31b-cloud`, `nomic-embed-text`).
- **Standards:** CDIF 1.1 JSON-LD, Semantic Croissant 1.0+, SSSOM (`mappings.sssom.tsv`), QUDT, CF Standard Names, Darwin Core, and SPARQL 1.1 (`rdflib` / QLever).
- **Vocabulary Proposals:** See `cdif-proposals/README.md`, `cdif-proposals/cdif-ai-vocabulary.jsonld`, and `cdif-proposals/semantic-croissant-ai-proposal.jsonld`.

---

## 2. Non-Negotiable Scientific & Engineering Rules

1. **Epistemic Honesty:**
   - GNN scores (`cdif:bridgeScore`, `cdif:domainScores`) are **uncalibrated cross-domain metadata relevance scores** — NEVER label them as probabilities, confidence, or statistical evidence (`cdif:scoreCalibrationStatus: "uncalibrated_cosine_similarity_not_a_probability"`).
   - Proposed / unmeasured variables MUST be typed as `cdi:ConceptualVariable` (`cdif:variableStatus: "proposed_unmeasured"`), never as real dataset columns.
2. **Conservative SSSOM Mapping Policy:**
   - Use `cdif:AIPredictionMatching` for AI-predicted mappings (reserve `semapv:LexicalMatching` for lexical algorithms).
   - All `machine_predicted` mappings default to `skos:relatedMatch`. Similarity scores determine **ranking, not semantic equivalence**.
   - Share canonical concept URIs (`cdif:concept/<slug>`) between `schema.cdif.jsonld` and `mappings.sssom.tsv`.
3. **Strict Join Compatibility (7 Dimensions):**
   - Separate semantic similarity from technical join compatibility across: (1) entity type, (2) geographic level, (3) geographic identifier system, (4) boundary vintage, (5) temporal reference, (6) observation unit, and (7) compatible measurement definitions.
   - Birthplace/origin/previous-residence fields (`native-country`, `country_of_birth_*`, `state_of_previous_residence`) MUST receive `FAIL_GEOGRAPHIC_ROLE_MISMATCH`.
   - Refuse unsafe `M:N` Cartesian joins by default (`JOIN_REFUSED`).
4. **Curation Status Vocabulary (Semantic Croissant Proposal):**
   - Applies to both descriptions and mappings: `machine_predicted` → `source_verified` → `expert_reviewed` → `accepted` | `rejected`.
5. **Security & Privacy:**
   - Never commit private LAN IPs (`config.json` is `.gitignore`d) or API credentials (`KAGGLE_KEY`, `HF_TOKEN`).
   - Use **CODATA Knowledge Base** (never raw internal ES URLs) in generated reports.

---

## 3. All CLI Use Cases

### Use Case 1 — Variable Discovery, Schema Restoration & Unit Prediction (`cli/cdif-explorer.py`)
Inspects CSV, Parquet, CDIF JSON-LD, or dataset URLs; restores missing descriptions via LLM; predicts and normalizes QUDT units via `pint` + GNN; links `schema:sameAs` across `codata/cdif-leppard`.
```bash
python3 cli/cdif-explorer.py --hf-repo codata/cdif-leppard --file data.csv --predict-units --cdif-output /tmp/out.cdif.jsonld
```

### Use Case 2 — Cross-Dataset Semantic Discovery (`cli/cdif-discovery.py`)
Discovers related datasets across 1.68M+ indexed variables using MaxSim (default) or mean-pooled `H_gnn` embeddings.
```bash
python3 cli/cdif-discovery.py --hf-repo codata/cdif-leppard --query "water temperature, dissolved oxygen, salinity" --top-k 10
```

### Use Case 3 — Co-Measured Variable Gap Analysis (`cli/cdif-gaps.py`)
Identifies frequently co-measured scientific covariates missing from a user's current variable list.
```bash
python3 cli/cdif-gaps.py --hf-repo codata/cdif-leppard --query "water temperature, salinity" --top-k 10 --describe
```

### Use Case 4 — FAIR Metadata & Unit Auditing (`cli/cdif-audit.py`)
Audits CDIF or tabular schemas for missing units, unit/scale anomalies, and FAIR metadata completeness.
```bash
python3 cli/cdif-audit.py --hf-repo codata/cdif-leppard --cdif /tmp/out.cdif.jsonld
```

### Use Case 5 — Ontology & Vocabulary Grounding (`cli/cdif-vocabularies.py`)
Grounds variables (or web pages via `--url`) to 6,944 cached QUDT QuantityKinds, CF Standard Names, and Darwin Core terms using 2-layer APPNP GNN propagation and GNN unit propagation.
```bash
python3 cli/cdif-vocabularies.py --query "water temperature, dissolved oxygen, salinity, species name" --top-k 3 --cdif-output /tmp/grounded.cdif.jsonld
```

### Use Case 6 — Interactive Study & Sampling Protocol Designer (`cli/cdif-hypothesis.py`)
Given a research question, retrieves core variables, co-measured covariates, and real DOIs from `codata/cdif-leppard` and drafts a CDIF 1.1 schema and sampling protocol.
```bash
python3 cli/cdif-hypothesis.py --hf-repo codata/cdif-leppard --question "How does urban heat affect freshwater dissolved oxygen?" --model gemma4:31b-cloud
```

### Use Case 7 — Cross-Lingual Scientific Variable Harmonization (`cli/cdif-multilingual.py`)
Harmonizes non-English column headers (`Wassertemperatur`, `Température de l'eau`, `Температура воды`) into standardized English definitions with multilingual `schema:alternateName` labels and GNN `schema:sameAs` links.
```bash
python3 cli/cdif-multilingual.py --hf-repo codata/cdif-leppard --query "Wassertemperatur, Température de l'eau, Температура воды" --model gemma4:31b-cloud
```

### Use Case 8 — Hugging Face & Kaggle Dataset Restoration (`cli/cdif-hf-restore.py`)
Restores rich column descriptions, QUDT units, and CDIF 1.1 metadata for any **Hugging Face** or **Kaggle** dataset by combining its README Markdown card, official Croissant JSON-LD, Ollama LLM, and `codata/cdif-leppard` GNN.
```bash
python3 cli/cdif-hf-restore.py --dataset "https://www.kaggle.com/datasets/utkarshxy/who-worldhealth-statistics-2020-complete" --hf-repo codata/cdif-leppard --model gemma4:31b-cloud --cdif-output /tmp/who_2020.cdif.jsonld
```

### Use Case 9 — CDIF Bridges: Cross-Domain Discovery & Package Generation (`cli/cdif-bridge.py`)
Core discovery engine answering: *What does this variable mean? What does it relate to? Which datasets contain compatible measurements? Can they actually be joined? What evidence supports that decision?*
- Expands queries via GNN + LLM across the CODATA Knowledge Base (`huggingface`, `croissant`, `kaggle`, `dataverse`, `openml`).
- Scores 100% of candidate variables through `H_ref_gnn` k-NN propagation.
- Produces a self-contained research package in `research/<domains>/`: `README.md`, `schema.cdif.jsonld`, `dataset.croissant.jsonld`, and `mappings.sssom.tsv`.
- Includes structured `cdif:aiPrediction`, Join Compatibility Gates, 6-category Join-Key Taxonomy, Geography-Aware Semantic Validation, 2-part Missing Data (A. Missing variables, B. Missing values), and Gold-Standard Validation (`P@k`, `R@k`, `NDCG@k`, `MRR`, `MAP`).
```bash
python3 cli/cdif-bridge.py --hf-repo codata/cdif-leppard --domains "life expectancy, healthcare expenditure, income inequality" --region "Europe,European,US,United States" --start-date 2000 --end-date 2026 --config config.json --model gemma4:31b-cloud
```

### Use Case 10 — Data Harvesting, Join Validation & SPARQL Integration (`cli/cdif-workflow.py`)
Accepts any CDIF Bridges research package (`--package`), harvests raw tabular files (Hugging Face Parquet, Kaggle ZIP/CSV via `KAGGLE_KEY`/`~/.kaggle/kaggle.json`, Dataverse API, direct URLs), verifies declared columns & exact `% missing`, caches `cdif-hf-restore.py` outputs (`--restore-hf`), validates & executes safe joins (with US State FIPS crosswalk), and runs **SPARQL 1.1** integration (`--sparql`, local `rdflib` or remote `--sparql-endpoint`).
```bash
python3 cli/cdif-workflow.py --package "research/life expectancy, healthcare expenditure, income inequality" --restore-hf --sparql --model gemma4:31b-cloud
```

### Use Case 11 — Evidence-Grounded Empirical Explanation (`cli/cdif-explanation.py`)
Reads `workflow_audit.json`, `integrated_dataset.csv`, `sparql_integrated.csv`, and parent `README.md`, computes real summary statistics, Pearson correlations, and regional comparisons, and uses Ollama to generate a strictly grounded scientific explanation (`explanation.md`).
```bash
python3 cli/cdif-explanation.py --integrated-dir "research/life expectancy, healthcare expenditure, income inequality/integrated" --model gemma4:31b-cloud
```

### Use Case 12 — Custom GNN Index Building (`cli/build_cdif_gnn.py` / `cli/es_to_gnn.py`)
Builds or updates APPNP / Residual-GCN graph embeddings (`embeddings.safetensors` + `metadata.parquet`) from RDF/Croissant/Elasticsearch repositories with RAM-bounded streaming (`--ram`).
```bash
python3 cli/build_cdif_gnn.py --input /path/to/triples.nt --output ./hf_export/cdif-gnn --ram 16
```

---

## 4. Testing & Verification

Run offline unit tests before committing:
```bash
python3 -m unittest discover -s tests -v
```
