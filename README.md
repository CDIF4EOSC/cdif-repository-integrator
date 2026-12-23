# sci-cdif

Graph Neural Network (GNN) tools for **CDIF 1.1 (Cross-Domain Interoperability Framework)** variable discovery, schema harmonization, unit normalization (QUDT + `pint`), and cross-dataset linking powered by [`codata/cdif-leppard`](https://huggingface.co/codata/cdif-leppard).

## Tools

| Script | Description |
| :--- | :--- |
| **`cli/cdif-explorer.py`** | Standalone CLI powered by Hugging Face weights (`codata/cdif-leppard`, zero-copy `safetensors` + `parquet`). Supports `--dataset-url` (CSV/TSV), `--cdif` (CDIF JSON-LD), and `--query` (text/search), with `--describe-only`, `--predict-units`, `--cluster`, `--design-study`, and `--link-weights`. |
| **`cli/es_to_gnn.py`** | Elasticsearch (`dataverse`) + QLever → 2-layer APPNP GNN → Qdrant → study-design & CDIF 1.1 / Croissant 1.0 export pipeline. |
| **`cli/build_cdif_gnn.py`** | Resumable streaming/sharded GNN index builder for large RDF N-Triples dumps (e.g. `cdif.nt`), supporting `--ram`, `--only-variables`, and Qdrant upserts. |
| **`cli/qudt_units_cache.json`** | Bundled offline cache of the official QUDT units vocabulary (2,951 units, case-sensitive symbol/UCUM + label lookup). |

## Quick Start

```bash
pip install numpy requests safetensors pyarrow huggingface_hub pint fastembed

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

### 2. Dataset Discovery by Variable Profile ("Find Similar Datasets")
Pool the `H_gnn` vectors of all columns in a dataset into a single dataset fingerprint to find other datasets in `codata/cdif-leppard` that measure the same phenomena—even when their titles and abstracts use completely different wording.

### 3. Co-Measured Variable Recommendation ("Gap Analysis")
Because `H_gnn` encodes dataset co-occurrence edges, querying a partial dataset's columns surfaces commonly co-measured variables you may be missing (e.g., `pH` + `dissolved oxygen` → suggests `turbidity`, `conductivity`, `water temperature`, `nitrate`).

### 4. FAIR Metadata & Unit Auditing (Anomaly Detection)
Compare each column's declared unit or `cdif:physicalDataType` against its top-k `H_gnn` neighbors to flag likely metadata errors (e.g., a temperature column tagged as `xsd:string` or an incompatible unit).

### 5. Controlled Vocabulary & Ontology Grounding
Add standard vocabularies (CF Standard Names, NERC P01, QUDT QuantityKinds, Darwin Core) as nodes in the same graph so any raw CSV column is automatically grounded to standard `schema:propertyID` / `schema:sameAs` URIs.

### 6. Literature / Methods-to-Dataset Linking
Feed a paper's Methods section into `POST /graph/deeplearning` (`text` mode) to extract the measured variables and retrieve real datasets from `codata/cdif-leppard` that contain matching observations.
