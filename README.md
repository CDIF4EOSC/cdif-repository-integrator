# CDIF Repository Integrator

Graph Neural Network (GNN) tools for **CDIF 1.1 (Cross-Domain Interoperability Framework)** variable discovery, schema harmonization, unit normalization (QUDT + `pint`), and cross-dataset linking powered by [`codata/cdif-leppard`](https://huggingface.co/codata/cdif-leppard).

This tool also allows building and ingesting detailed CDIF graphs with linked vocabularies and ontologies from and into a target data store (e.g., **Dataverse**, **Hugging Face**, **Kaggle**, **OpenML**, or dedicated **triple stores**).

## Tools

| Script | Description |
| :--- | :--- |
| **`cli/cdif-explorer.py`** | Standalone CLI powered by Hugging Face weights (`codata/cdif-leppard`, zero-copy `safetensors` + `parquet`). Supports `--dataset-url` (CSV/TSV), `--cdif` (CDIF JSON-LD), and `--query` (text/search), with `--describe-only`, `--predict-units`, `--cluster`, `--design-study`, and `--link-weights`. |
| **`cli/cdif-explorer.py`** | Standalone CLI powered by Hugging Face weights (`codata/cdif-leppard`, zero-copy `safetensors` + `parquet`). Supports `--dataset-url` (CSV/TSV), `--cdif` (CDIF JSON-LD), `--file`, and `--query`, with `--describe-only`, `--predict-units`, `--cluster`, `--design-study`, and `--link-weights`. |
| **`cli/cdif-discovery.py`** | Dataset Discovery by Variable Profile ("Find Similar Datasets") using ColBERT-style MaxSim or mean-pooled `H_gnn` fingerprints across `codata/cdif-leppard`. |
| **`cli/cdif-gaps.py`** | Co-Measured Variable Recommendation ("Gap Analysis") — mines peer datasets in `codata/cdif-leppard` to recommend missing variables with descriptions, units, and QUDT URIs. |
| **`cli/cdif-audit.py`** | FAIR Metadata & Unit Auditing (Anomaly Detection) — compares declared types, units, and descriptions against `codata/cdif-leppard` neighbors + `pint` + QUDT. |
| **`cli/cdif-vocabularies.py`** | Controlled Vocabulary & Ontology Grounding — grounds CSV/CDIF/URL variables to QUDT QuantityKinds, CF Standard Names, and Darwin Core (`schema:propertyID` / `schema:sameAs`) with 2-layer APPNP GNN context propagation. |
| **`cli/cdif-hypothesis.py`** | Interactive Study & Data-Collection Designer — decomposes a research question via LLM, retrieves real DOIs and co-measured covariates from `codata/cdif-leppard`, and drafts a Markdown sampling protocol + CDIF 1.1 schema. |
| **`cli/cdif-multilingual.py`** | Cross-Lingual Scientific Variable Harmonization — harmonizes non-English headers (`Wassertemperatur`, `Température de l'eau`, `Температура воды`) into English CDIF 1.1 definitions with multilingual `schema:alternateName` labels and GNN `schema:sameAs` links. |
| **`cli/cdif-bridge.py`** | Cross-Domain Hypothesis & Confounder Discovery — uses `H_gnn` in `codata/cdif-leppard` to find multi-hop bridging variables across 2+ scientific domains (`climate, hydrology, public health`) and synthesizes hypotheses & confounders via LLM. |
| **`cli/cdif-hf-restore.py`** | Hugging Face Dataset Restoration — combines a dataset's Hub metadata (downloads, rows, size, linked arXiv papers), README Markdown card, and official Croissant JSON-LD API with LLM descriptions and GNN unit prediction to emit CDIF 1.1 JSON-LD. |
| **`cli/es_to_gnn.py`** | Elasticsearch (`dataverse`) + QLever → 2-layer APPNP GNN → Qdrant → study-design & CDIF 1.1 / Croissant 1.0 export pipeline. |
| **`cli/build_cdif_gnn.py`** | Resumable streaming/sharded GNN index builder for large RDF N-Triples dumps (e.g. `cdif.nt`), supporting `--ram`, `--only-variables`, and Qdrant upserts. |
| **`cli/qudt_units_cache.json`** | Bundled offline cache of the official QUDT units vocabulary (2,951 units, case-sensitive symbol/UCUM + label lookup). |

## Installation

```bash
pip install -r requirements.txt

# Run offline unit tests
python3 -m unittest discover -s tests -v
```

### Docker
```bash
docker build -t cdif-repository-integrator .

# Run any CLI tool (mount cache to persist Hugging Face weights & vocabularies)
docker run --rm \
  -e OLLAMA_HOST=http://10.147.18.24:11434 \
  -v ~/.cache/huggingface:/cache/huggingface \
  -v ~/.cache/sci-cdif:/root/.cache/sci-cdif \
  cdif-repository-integrator cli/cdif-discovery.py \
    --hf-repo codata/cdif-leppard \
    --query "water temperature, dissolved oxygen, pH, turbidity, nitrate" \
    --top-k 10
```

## Quick Start

```bash
# Optional: configure Ollama endpoint (default: http://10.147.18.24:11434)
export OLLAMA_HOST=http://10.147.18.24:11434

# 1. Describe a CSV dataset as CDIF 1.1 JSON-LD
python3 cli/cdif-explorer.py \
  --dataset-url "https://raw.githubusercontent.com/EvidenceN/DataSets/refs/heads/master/Life%20Expectancy%20Data.csv" \
  --describe-only \
  --cdif-output /tmp/life_expectancy.cdif.jsonld \
  --model gemma4:e2b

# 2. Extract & convert units from a text passage
python3 cli/cdif-explorer.py \
  --hf-repo codata/cdif-leppard \
  --query "The average air temperature was 23.5 Celsius" \
  --describe-only --predict-units \
  --cdif-output /tmp/air_temp.cdif.jsonld \
  --model gemma4:e2b

# 3. Full GNN clustering, study design & cross-dataset sameAs linking from Hugging Face
python3 cli/cdif-explorer.py \
  --hf-repo codata/cdif-leppard \
  --cdif "https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5W-M3Q3&format=cdif" \
  --cluster \
  --design-study \
  --link-weights \
  --cdif-output /tmp/water_pollution.cdif.jsonld \
  --model gemma4:31b
```

## GNN Use Cases

### 1. Automated Schema Harmonization & Join Discovery
Given two or more CSV/CDIF datasets with different column names (`T_air`, `temp_2m`, `AirTemp_C`), match equivalent variables via `H_gnn` + `H_raw` and auto-generate a merged CDIF schema + `pint` unit-conversion script.

```bash
python3 cli/cdif-explorer.py \
  --hf-repo codata/cdif-leppard \
  --cdif "https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5W-M3Q3&format=cdif" \
  --cluster \
  --design-study \
  --link-weights \
  --predict-units \
  --cdif-output /tmp/harmonized.cdif.jsonld \
  --model gemma4:31b
```

### 2. Dataset Discovery by Variable Profile ("Find Similar Datasets")
Pool the `H_gnn` vectors of all columns in a dataset into a single dataset fingerprint (or use per-variable MaxSim) to find other datasets in `codata/cdif-leppard` that measure the same phenomena—even when their titles and abstracts use completely different wording.

```bash
# By variable list
python3 cli/cdif-discovery.py \
  --hf-repo codata/cdif-leppard \
  --query "water temperature, dissolved oxygen, pH, turbidity, nitrate" \
  --top-k 10

# By CSV dataset URL or CDIF JSON-LD
python3 cli/cdif-discovery.py \
  --hf-repo codata/cdif-leppard \
  --dataset-url "https://raw.githubusercontent.com/EvidenceN/DataSets/refs/heads/master/Life%20Expectancy%20Data.csv" \
  --top-k 10
```

### 3. Co-Measured Variable Recommendation ("Gap Analysis")
Because `H_gnn` encodes dataset co-occurrence edges, querying a partial dataset's columns surfaces commonly co-measured variables you may be missing (e.g., `pH` + `dissolved oxygen` → suggests `turbidity`, `conductivity`, `water temperature`, `nitrate`).

```bash
python3 cli/cdif-gaps.py \
  --hf-repo codata/cdif-leppard \
  --query "pH, dissolved oxygen" \
  --top-k 15 \
  --describe \
  --model gemma4:e2b
```

### 4. FAIR Metadata & Unit Auditing (Anomaly Detection)
Compare each column's declared unit or `cdif:physicalDataType` against its top-k `H_gnn` neighbors to flag likely metadata errors (e.g., a temperature column tagged as `xsd:string` or an incompatible unit).

```bash
python3 cli/cdif-audit.py \
  --hf-repo codata/cdif-leppard \
  --dataset-url "https://raw.githubusercontent.com/EvidenceN/DataSets/refs/heads/master/Life%20Expectancy%20Data.csv" \
  --output /tmp/audit_report.json
```

### 5. Controlled Vocabulary & Ontology Grounding
Add standard vocabularies (CF Standard Names, NERC P01, QUDT QuantityKinds, Darwin Core) as nodes in the same graph so any raw CSV column is automatically grounded to standard `schema:propertyID` / `schema:sameAs` URIs.

```bash
# From a variable list or CSV dataset
python3 cli/cdif-vocabularies.py \
  --query "water temperature, dissolved oxygen, salinity, species name, latitude, longitude" \
  --top-k 3 \
  --cdif-output /tmp/grounded.cdif.jsonld

# From a webpage (e.g. Wikipedia article)
python3 cli/cdif-vocabularies.py \
  --url "https://en.wikipedia.org/wiki/Water_pollution" \
  --model gemma4:e2b \
  --top-k 3 \
  --cdif-output /tmp/water_pollution_wiki.cdif.jsonld
```

### 6. Literature / Methods-to-Dataset Linking
Feed a paper's Methods section into `cli/cdif-explorer.py --file` (or `POST /graph/deeplearning` in `text` mode) to extract the measured variables and retrieve real datasets from `codata/cdif-leppard` that contain matching observations.

```bash
python3 cli/cdif-explorer.py \
  --file tests/water.txt \
  --link-weights \
  --predict-units \
  --hf-repo codata/cdif-leppard \
  --link-top-k 10 \
  --cdif-output /tmp/water_linked.cdif.jsonld \
  --model gemma4:e2b
```

### 7. Interactive Study & Data-Collection Designer
Given a research question (*"How does urban heat affect freshwater dissolved oxygen?"*), GNN retrieves core variables, co-measured covariates, and real DOIs from `codata/cdif-leppard`; LLM drafts a ready-to-use CDIF 1.1 schema and sampling protocol.

```bash
python3 cli/cdif-hypothesis.py \
  --hf-repo codata/cdif-leppard \
  --question "How does urban heat affect freshwater dissolved oxygen?" \
  --model gemma4:e2b \
  --cdif-output /tmp/urban_heat_study.cdif.jsonld \
  --protocol-output /tmp/urban_heat_protocol.md
```

### 8. Cross-Lingual Scientific Variable Harmonization
Harmonizes non-English or mixed-language column headers (`Wassertemperatur`, `Température de l'eau`, `Температура воды`) into standardized English scientific definitions with multilingual `schema:alternateName` labels and `codata/cdif-leppard` GNN `schema:sameAs` links.

```bash
python3 cli/cdif-multilingual.py \
  --hf-repo codata/cdif-leppard \
  --query "Wassertemperatur, Température de l'eau, Температура воды, Sauerstoffgehalt, Leitfähigkeit" \
  --model gemma4:e2b \
  --cdif-output /tmp/multilingual.cdif.jsonld
```

### 9. Cross-Domain Hypothesis & Confounder Discovery (`cdif-bridge.py`)
**CDIF bridges** is a system for trustworthy, AI-assisted scientific data integration helping to answer questions like:
- What does this variable mean?
- What other scientific concepts does it relate to?
- Which datasets contain compatible measurements?
- Can their observations actually be joined?
- What evidence supports that decision?

**CDIF Bridges workflow attempts to:**
1. Discover candidate datasets across repositories.
2. Rank variables that bridge several research domains using a GNN.
3. Enrich those variables with scientific descriptions and units.
4. Publish the candidates as CDIF and Croissant metadata.
5. Export mappings in SSSOM.
6. Assess whether candidate variables can actually be joined.

**To assess join compatibility, CDIF Bridges distinguishes seven independent dimensions:**
1. Same entity type.
2. Same geographic level.
3. Same geographic identifier system.
4. Same boundary vintage.
5. Same temporal reference.
6. Same observation unit.
7. Compatible measurement definitions.

The system does not simply search for datasets containing both domains (e.g., `income` and `life expectancy`). It attempts to discover **intermediate variables connecting two or more scientific domains** via `H_gnn` in `codata/cdif-leppard` (plus Elasticsearch discovery across `dataverse`, `huggingface`, `croissant`, and `openml`, with 100% of extracted variables projected through `H_ref_gnn` k-NN propagation and `schema:sameAs` linking), surfacing relationships that a conventional keyword-based repository search might miss.

Key trustworthy integration layers included in `report.md`, `schema.cdif.jsonld`, and `dataset.croissant.jsonld`:
- **Structured `cdif:aiPrediction` Metadata:** Machine-queryable `cdif:bridgeScore`, `cdif:domainScores`, `cdif:modelIdentifier`, `cdif:modelVersion`, `cdif:evaluationTimestamp`, and `cdif:scoreCalibrationStatus` (`uncalibrated_cosine_similarity_not_a_probability`).
- **Semantic Integration & Join Compatibility Gates:** Separates GNN semantic similarity from technical join compatibility via strict Identifier Validation, Temporal Alignment, and Unit Compatibility checks.
- **5-Category Join-Key Taxonomy:** Distinguishes *Entity identifiers*, *Geographic attributes*, *Geographic classifications*, *Survey questions*, and *Spatial coordinates*.
- **Geography-Aware Semantic Validation:** Enforces ISO 3166 country codes, US State FIPS, Census Tract GEOIDs & boundary vintages, explicit geographic hierarchy (`Country > State > County > Census Tract`), and temporal validity of geographical entities.
- **Gold-Standard GNN Validation:** Dynamically derives a benchmark from human-curated Elasticsearch metadata (or `--eval-gold <path>`) to report `Precision@k`, `Recall@k`, `NDCG@k`, `MRR`, `MAP`, cross-domain coverage, and negative-control rejection.
- **SSSOM (Simple Standard for Sharing Ontological Mappings):** Exports candidate variable and ontology mappings in standard [SSSOM](https://mapping-commons.github.io/sssom/) format (`mappings.sssom.tsv`, `report.md` table, and `cdif:sssomMappings` in `schema.cdif.jsonld`) using conservative `skos:relatedMatch` predicates for all `machine_predicted` candidates (raw similarity determines ranking, not semantic equivalence; promotion to `skos:closeMatch`/`skos:exactMatch` requires human verification of source definitions), dedicated `cdif:AIPredictionMatching` justifications (reserving `semapv:LexicalMatching` strictly for lexical algorithms), structured `review_status`, `source_evidence` references, uncalibrated `confidence` status, and a shared canonical concept URI (`cdif:concept/<slug>`) linking `mappings.sssom.tsv` and `schema.cdif.jsonld`.

#### Semantic Croissant Proposal — Curation Status Vocabulary (Variable Descriptions & Mappings)
Applies uniformly to both **variable descriptions** (`cdif:descriptionStatus`) and **mappings** (`cdif:mappingStatus` / SSSOM `review_status`):

| Status | Meaning |
|---|---|
| `machine_predicted` | Suggested by GNN or LLM |
| `source_verified` | Confirmed against the original dataset documentation |
| `expert_reviewed` | Reviewed by a domain expert |
| `accepted` | Approved for use in the curated mapping |
| `rejected` | Found to be incorrect |

> *Note:* The GNN score is **not** scientific evidence—it is an uncalibrated **cross-domain metadata relevance score (GNN-based discovery score)**. The GNN discovers candidate variables; statistical analysis subsequently tests their relationships. Proposed pathways (e.g., *Income → Median Value of Owner-Occupied Housing → Life Expectancy*) are **hypotheses**, not discoveries.

```bash
python3 cli/cdif-bridge.py \
  --hf-repo codata/cdif-leppard \
  --domains "income, life expectancy" \
  --region "US,United States" \
  --start-date 2000 --end-date 2026 \
  --exposures "GDP per capita, household income, healthcare expenditure, schooling" \
  --outcome "life expectancy at birth (years)" \
  --config ./config.json \
  --min-relevance 0.62 \
  --top-bridges 12 \
  --model gemma4:31b-cloud
```

### 10. Hugging Face Dataset Restoration
Fetches a Hugging Face dataset's Hub metadata (downloads, rows, file size, linked arXiv papers), README Markdown card, and official Croissant JSON-LD (`/api/datasets/<id>/croissant`), uses the Markdown context for LLM column description restoration, and uses the GNN (`codata/cdif-leppard`) for unit prediction.

```bash
python3 cli/cdif-hf-restore.py \
  --dataset "https://huggingface.co/datasets/3chat/rho-bench" \
  --hf-repo codata/cdif-leppard \
  --model gemma4:e2b \
  --markdown-output /tmp/rho_bench.md \
  --cdif-output /tmp/rho_bench.cdif.jsonld
```

### 11. Automated Data Harvesting, Star-Schema Integration & SPARQL Verification (`cdif-workflow.py`)
Takes a CDIF Bridges research package (`schema.cdif.jsonld` + `mappings.sssom.tsv`) and executes an end-to-end, auditable data integration pipeline:

1. **Multi-Repository Harvesting & Verification:**
   - Downloads raw tabular files from **Hugging Face** (Parquet), **Kaggle** (`KAGGLE_KEY` `KGAT_` Bearer token or legacy `KAGGLE_USERNAME`/`KAGGLE_KEY` / `~/.kaggle/kaggle.json` with automatic ZIP extraction), **Dataverse** (`DATAVERSE_HOST` + `DATAVERSE_TOKEN`), and direct URLs, recording SHA-256 checksums.
   - Verifies every declared CDIF column against the actual harvested files and computes exact `% missing` and unique non-null counts.
   - Optional `--restore-hf` runs `cdif-hf-restore.py` (with persistent cache) to restore rich variable descriptions and QUDT units for Hugging Face and Kaggle datasets.
2. **Universal Geo Canonicalization & SSSOM Dimension Crosswalk (`dim_geo.sssom.tsv`):**
   - Resolves geographic identifiers universally via `pycountry` (all 249 ISO 3166-1 countries: alpha-2, alpha-3, official/common names), Unicode NFKD diacritic folding, algorithmic World Bank suffix stripping (`Arab Rep.`, `Islamic Rep.`, `RB`, `The`, etc.), and dynamic `code ↔ name` learning from the harvested datasets.
   - Detects each column's actual value representation (`cdif:valueRepresentation`: `iso3166_alpha3`, `iso3166_alpha2`, `numeric_geo_code`, `country_or_place_name_text`) regardless of the column header.
   - Materializes `dim_geo.sssom.tsv` mapping observed geo values to canonical `object_id` Foreign Keys (`cdif_sssom_geo_fk`).
3. **Per-Dataset Debug Pre-Processing (`--verbose`):**
   - When `--verbose` (`-v`) is set, creates `processed/ds1/`, `processed/ds2/`, … for each harvested dataset containing `integrated_dataset.csv` (with canonical keys prepended), `integrated_columns.json`, `integrated_values.json` (SQL `SELECT DISTINCT` unique values with `xsd:string` datatype and `alternative_names`), and `variables_catalog.md`.
4. **Multi-Table Star-Schema `LEFT JOIN` (`integrated_dataset.csv` + CDIF 2.0 `integrated_dataset.cdif.jsonld`):**
   - Deduplicates identical-SHA256 files and refuses unsafe `M:N` joins.
   - Anchors on the largest unique `1:1` Country × Year panel (`ds1`) and iteratively `LEFT JOIN`s all other compatible panels (`1:1` on `(cdif_sssom_geo_fk, year)`) and static geo tables (`N:1` on `cdif_sssom_geo_fk`, e.g., HDI), prefixing every measurement column with `ds1__`, `ds2__`, `ds3__`, … for unambiguous provenance.
   - Emits companion **`integrated_columns.json`**, **`integrated_values.json`** (categorical dimension table candidates + cross-column shared value domains), and a **CDIF 2.0 Building Blocks descriptor (`integrated_dataset.cdif.jsonld`)** conforming to `cdifCore/2.0`, `cdifDataDescription/2.0`, `cdifDataStructure/2.0`, `cdifCodelist/2.0`, and `cdifProvenance/1.0` (from the `metadataBuildingBlocks` submodule) with per-variable `cdi:StatisticsCollection` (`min`, `max`, `mean`, `median`, `standardDeviation`, `percentMissing`, `distinctCount`).
5. **Typed RDF Turtle (`graph.ttl`), SPARQL 1.1 Verification & QLever Support (`--sparql`):**
   - Exports XSD-typed RDF triples (`^^xsd:gYear`, `^^xsd:decimal`, `^^xsd:integer`), separates `cdif:geoLevel` (`"country"` vs `"region_aggregate"`), declares `rdf:Property` metadata (`schema:name`, `schema:description`, `schema:unitText`) for every variable, and writes **`variables_catalog.md`**.
   - Generates and executes **`integrate.rq`**, **`verify_star_merge.rq`** (cross-checking CSV ↔ SPARQL entity agreement), and **`observations_with_descriptions.rq`** locally via `rdflib` or remotely against **QLever** (`--qlever-endpoint` + `--qlever-token` + `--qlever-graph`).
   - Use `--sparql-all-rows` to serialize 100% of rows (lifting local caps) and `--graph-dir <dir>` to mirror the package path and write all integration outputs into a target directory (e.g. `/tmp/cdif`).
6. **Automated Package Consistency Audit (`workflow_report.md` Section 5 & `workflow_audit.json`):**
   - Automatically verifies and reports `PASS`/`FAIL` for SHA-256 integrity, row/column parity across CSV and CDIF 2.0, `0` unresolved `@id` references, Primary Key uniqueness, and `0` orphan SSSOM Foreign Keys.

```bash
OLLAMA_HOST=http://localhost:11434 \
KAGGLE_USERNAME="$KAGGLE_USERNAME" KAGGLE_KEY="$KAGGLE_KEY" \
python3 cli/cdif-workflow.py \
  --package "research/life expectancy, healthcare expenditure, income inequality" \
  --restore-hf \
  --sparql --sparql-all-rows \
  --graph-dir /tmp/cdif \
  --did "did:oyd:zQmQR5ApNE16CrVVeR8JKWSqiBJMaLKmZz6PfeoB6LcLLdk" \
  --verbose \
  --model gemma4:31b-cloud
```

### 12. Semantic Croissant Profile (`https://w3id.org/cdif/semantic_croissant/1.0`) & Evidence Explanation (`cdif-explanation.py`)
`cdif-repository-integrator` ships an official OGC/CDIF Building Block profile for **Semantic Croissant** in [`cdif-proposals/_sources/profiles/semanticCroissant/`](cdif-proposals/_sources/profiles/semanticCroissant/description.md) (aligned with the [`metadataBuildingBlocks`](metadataBuildingBlocks/) submodule), composing `cdifCore/2.0`, `cdifDataDescription/2.0`, `cdifDataStructure/2.0`, `cdifCodelist/2.0`, and `cdifProvenance/1.0` with:
- **MLCommons Croissant 1.0 (`cr:Dataset`, `cr:recordSet`):** Dual consumption by ML pipelines and DDI-CDI 1.1 / SPARQL triple stores.
- **Cryptographic Identity & Content Integrity (`cdif:did`, `sec:proof`, `cdif:unf`):** W3C Decentralized Identifiers (`did:oyd:...`, via `--did` / `$CDIF_DID`) and deterministic **UNF-6** fingerprints (`UNF:6:...`) validated by SHACL (`DIDFormatShape`, `UNF6FormatShape`).
- **Provenance Annotations (`schema:isBasedOn` + `annotationText` + `reviewStatus`):** Attaches user notes, highlighted source excerpts, and AI agent task annotations directly to `CreativeWork` provenance items.
- **AI Provenance & Curation Lifecycle (`cdif:aiPrediction`, `cdif:descriptionStatus`, `cdif:valueRepresentation`):** Enforces `cdif:modelIdentifier`, `cdif:scoreCalibrationStatus`, and the 5-state `CurationStatus` enum via SHACL (`AIPredictionShape`, `CurationStatusShape`).
- **Evidence-Grounded Explanation & DataLegend/grlc SPARQL Queries (`cdif-explanation.py`):** Generates `explanation.md` via Ollama plus a `sparql_queries/` directory of grlc-annotated `.rq` files (`#+ summary:`, `#+ description:`, `#+ tags:`, `#+ method: GET`) ready for QLever or `rdflib`.

```bash
OLLAMA_HOST=http://localhost:11434 python3 cli/cdif-explanation.py \
  --package "research/life expectancy, healthcare expenditure, income inequality" \
  --graph-dir /tmp/cdif \
  --model gemma4:31b-cloud
```

## To Do

### Join Keys Validation
The fact that two datasets share a field name does not automatically make that field a valid join key. Before joining cross-file variables, the following need to be established:
- Whether census tract (or geographic) identifiers refer to the same geographic boundaries and vintage.
- Whether the observations refer to comparable years.
- Whether the variables have compatible definitions.
- Whether the two records contain independent information or are derived from the same underlying source.

### Benchmark & Evaluation Protocol
- **Breadth:** 30–50 questions across at least five domains, fixed in advance.
- **Unanswerable cases:** Include questions with no compatible data, to see whether the pipeline refuses them.
- **Correctness:** Check relevant variables, column mappings, units, and whether joins actually run.
- **Scale:** Report time, compute cost, failure rate, and human review time per question.
- **Consistency:** Repeat runs and measure how much the outputs differ.
- **Comparison:** Test against keyword search plus an LLM, and against manual work on a subset.
