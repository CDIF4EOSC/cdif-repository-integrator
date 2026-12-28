[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 9: Cross-Domain Hypothesis & Confounder Discovery (`cdif-bridge.py`)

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
