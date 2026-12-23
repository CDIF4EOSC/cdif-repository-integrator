# How the GNN Works in `cdif-repository-integrator`

`cdif-repository-integrator` combines **deep Transformer embeddings**, **Graph Neural Network (GNN) message passing**, **dimensional unit analysis (`pint` + QUDT)**, and **LLMs** to make scientific datasets interoperable under **CDIF 1.1 (Cross-Domain Interoperability Framework)**.

---

## 1. Why Plain Text Embeddings Aren't Enough for Scientific Data

Raw tabular datasets and repository metadata are full of cryptic, ambiguous column names:

- `T`, `Status`, `Sal`, `DO`, `ER`, `B11`, `thinness 1-19 years`

If you embed `Status` or `T` in isolation with a text embedding model, the model has no idea whether `T` means **water temperature**, **air temperature**, **time**, or **Tesla (magnetic flux)**.

A **Graph Neural Network** solves this by propagating context across the **structure of the dataset and repository**:
- `T` next to `Sal`, `DO`, and `pH` absorbs oceanographic/water-quality context.
- `Status` next to `Life expectancy`, `Adult Mortality`, and `GDP` absorbs public-health/demographic context.

---

## 2. How the Variable Knowledge Graph Is Built

Every dataset or CDIF export is represented as a **Variable Knowledge Graph**:

1. **Nodes ($H^{(0)}$ / `H_raw`)**
   - Each column or `cdi:InstanceVariable` is encoded into a 768-dimensional L2-normalized vector using **`nomic-embed-text-v1.5`** (~137M-parameter Transformer encoder).
   - Node text includes the variable name, unit, description, and data type.

2. **Structural Edges (Dataset Co-Occurrence)**
   - Variables that belong to the **same dataset** are connected by weighted structural edges (`seq_weight = 1.0`).
   - This encodes which scientific phenomena are measured together in real studies.

3. **Semantic Edges (k-NN Similarity)**
   - Each variable is connected to its top-$k$ (`knn = 5`) most similar variables across the graph whose cosine similarity exceeds `sem_threshold = 0.5` (`sem_weight = 0.6`).
   - This bridges equivalent variables across different datasets even when they use different column names.

---

## 3. APPNP / Residual-GCN Message Passing

On top of the normalized adjacency matrix $\hat{A} = \tilde{D}^{-1/2}\tilde{A}\tilde{D}^{-1/2}$ (with self-loops $\tilde{A} = A + I$), the pipeline runs $L$-layer **APPNP (Approximate Personalized Propagation of Neural Predictions)** message passing:

$$H^{(l+1)} = (1 - \alpha)\,\hat{A}\,H^{(l)} + \alpha\,H^{(0)}$$

- **$L = 2$ layers**: Each variable aggregates information from its 1-hop and 2-hop graph neighborhood.
- **Residual teleport weight ($\alpha = 0.5$)**: Preserves 50% of the variable's own semantic identity ($H^{(0)}$) while blending in 50% from its graph neighborhood, preventing over-smoothing.
- **Parameter-free propagation**: Because APPNP decouples neural feature extraction (`nomic-embed-text-v1.5`) from graph propagation, it scales cleanly to **1.68M+ variables** across thousands of datasets (as in [`codata/cdif-leppard`](https://huggingface.co/codata/cdif-leppard)) without requiring GPU training of large weight matrices.

---

## 4. Dual Embedding Spaces: `H_raw` vs. `H_gnn`

Both tensors are stored in Qdrant and exported to `embeddings.safetensors` in `codata/cdif-leppard`:

| Tensor | What It Captures | Best Used For |
| :--- | :--- | :--- |
| **`H_raw`** ($H^{(0)}$) | Pure variable concept meaning (name, unit, description) | Cross-dataset synonym linking (`schema:sameAs`), unit prediction (`--predict-units`), FAIR metadata auditing (`cdif-audit.py`), per-variable MaxSim dataset discovery (`cdif-discovery.py`) |
| **`H_gnn`** ($H^{(L)}$) | Graph-smoothed, context-aware variable representation | Ambiguous column disambiguation, thematic variable clustering (`--cluster`), dataset-level fingerprinting, co-measured gap analysis (`cdif-gaps.py`), controlled vocabulary grounding (`cdif-vocabularies.py`) |

---

## 5. Why This Is Useful in Practice

1. **Schema Harmonization (`cdif-explorer.py`)** — Links equivalent columns across heterogeneous repositories (`T_air`, `temp_2m`, `AirTemp_C`) into `schema:alternateName` and `schema:sameAs`, and converts units via `pint` + offline QUDT URIs.
2. **Dataset Discovery (`cdif-discovery.py`)** — Finds datasets that measure the same scientific phenomena by comparing their variable profiles (MaxSim or pooled `H_gnn` fingerprints), even when titles and abstracts use different terminology.
3. **Gap Analysis (`cdif-gaps.py`)** — Mines peer datasets in the graph to recommend commonly co-measured variables missing from your study.
4. **FAIR Metadata Auditing (`cdif-audit.py`)** — Compares each column's declared `cdif:physicalDataType` and `unit` against its nearest graph neighbors to flag `TYPE_MISMATCH`, `UNIT_INCOMPATIBLE`, and `DESCRIPTION_MISSING` issues.
5. **Ontology Grounding (`cdif-vocabularies.py`)** — Uses GNN-propagated column context to ground raw CSV columns to **CF Standard Names**, **QUDT QuantityKinds**, and **Darwin Core** (`schema:propertyID`), and propagates missing units across the vocabulary graph.
6. **Repository Integration** — Outputs standard **CDIF 1.1 JSON-LD** ready to be ingested into **CKAN**, **Dataverse**, or dedicated **RDF triple stores** (e.g., QLever).

---

## 6. Storage & Performance

- **Zero-copy loading**: `embeddings.safetensors` is memory-mapped (`safe_open`), and `metadata.parquet` is read column-wise via PyArrow—allowing 1.68M+ vectors to be queried in a few seconds on a standard workstation without running Qdrant.
- **Offline QUDT & Vocabularies**: `cli/qudt_units_cache.json` bundles 2,951 official QUDT units (case-sensitive symbol/UCUM + label lookup), and `cdif-vocabularies.py` caches 6,944 embedded CF/QUDT/Darwin Core terms locally in `~/.cache/sci-cdif/vocabularies/`.
