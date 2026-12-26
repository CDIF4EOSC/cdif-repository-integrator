# CDIF AI & Semantic Integration Vocabulary Proposals

This folder contains proposed **CDIF (Cross-Domain Interoperability Framework)** vocabulary extensions for trustworthy, AI-assisted scientific data integration, provenance, curation status, join-compatibility gating, and SSSOM mapping justification.

- **Namespace:** `cdif:` → `https://w3id.org/cdif/core#`
- **Machine-Readable CDIF Vocabulary (RDFS/SKOS JSON-LD):** [cdif-ai-vocabulary.jsonld](cdif-ai-vocabulary.jsonld)
- **Semantic Croissant 1.0+ AI Integration Profile (JSON-LD):** [semantic-croissant-ai-proposal.jsonld](semantic-croissant-ai-proposal.jsonld) — demonstrates how all proposed `cdif:*` properties attach cleanly at **Dataset** (`sc:Dataset`), **RecordSet** (`cr:RecordSet` — including `cdif:unitOfAnalysis`, `cdif:joinKeyTaxonomy`, `cdif:joinCompatibilityChecks`, `cdif:harmonizationValidation`), and **Field** (`cr:Field` — including `cdif:aiPrediction`, `cdif:canonicalConcept`, `cdif:descriptionStatus`, `cdif:mappingStatus`, `cdif:variableRole`, and QUDT units) levels alongside `mappings.sssom.tsv` and SHA-256 checksums.

---

## 1. AI Prediction & Provenance Metadata

| Term | Type | Description |
|---|---|---|
| `cdif:aiPrediction` | Object Property | Attaches structured AI model prediction metadata to a `cdi:InstanceVariable` or `cdi:ConceptualVariable` instead of embedding scores in prose descriptions. |
| `cdif:bridgeScore` | Datatype Property (`xsd:double`) | Overall cross-domain metadata relevance / discovery score. **Not** a statistical correlation or calibrated probability. |
| `cdif:domainScores` | Object Property | Map of per-domain relevance scores (e.g. `income`, `life expectancy`, `crime`). |
| `cdif:modelIdentifier` | Datatype Property (`xsd:string`) | Identifier or repository URI of the AI model that generated the prediction (e.g. `codata/cdif-leppard`). |
| `cdif:modelVersion` | Datatype Property (`xsd:string`) | Exact model architecture/weight version (e.g. `appnp-2layer-768d-v1`). |
| `cdif:evaluationTimestamp` | Datatype Property (`xsd:dateTime`) | UTC ISO-8601 timestamp when the AI prediction was computed. |
| `cdif:scoreCalibrationStatus` | Datatype Property (`xsd:string`) | Explicit calibration status (e.g. `uncalibrated_cosine_similarity_not_a_probability`). Scores MUST NOT be labeled as probabilities or confidence until independently calibrated. |
| `cdif:aiValidationMetrics` | Object Property | Structured benchmark evaluation metrics (`Precision@k`, `Recall@k`, `NDCG@k`, `MRR`, `MAP`, cross-domain coverage, negative-control rejection, benchmark denominator & independence note). |
| `cdif:aiExpandedQueryKeywords` | Object Property | Structured record of AI-expanded repository search keywords (e.g. `{"gnn": {...}, "llm": {...}}`) for reproducible discovery. |

---

## 2. SSSOM Ontological Mapping Justification & Concept Linking

| Term | Type | Description |
|---|---|---|
| `cdif:AIPredictionMatching` | Mapping Justification (`semapv:Matching`) | Dedicated project-defined SSSOM `mapping_justification` for AI-predicted variable/concept mappings (GNN, LLM, embedding models), reserving `semapv:LexicalMatching` strictly for lexical algorithms. |
| `cdif:canonicalConcept` | Object Property (`cdif:concept/<slug>`) | Shared deterministic canonical concept URI linking a variable in `schema.cdif.jsonld` to its corresponding row(s) in `mappings.sssom.tsv`. |
| `cdif:sssomMappings` | Object Property | Structured array of SSSOM mapping records embedded in CDIF JSON-LD. |

> **Conservative Predicate Policy:** Raw AI similarity scores determine **candidate ranking, not semantic equivalence**. All `machine_predicted` mappings default to `skos:relatedMatch` and may only be promoted to `skos:closeMatch` or `skos:exactMatch` after human review of source definitions.

---

## 3. Curation & Verification Status Vocabulary (Semantic Croissant Proposal)

Applies uniformly to both **variable descriptions** (`cdif:descriptionStatus`) and **mappings** (`cdif:mappingStatus` / SSSOM `review_status`):

| Status | Meaning |
|---|---|
| `machine_predicted` | Suggested by GNN or LLM |
| `source_verified` | Confirmed against the original dataset documentation |
| `expert_reviewed` | Reviewed by a domain expert |
| `accepted` | Approved for use in the curated mapping |
| `rejected` | Found to be incorrect |

Supporting properties: `cdif:curationStatus`, `cdif:curationStatusVocabulary`, `cdif:descriptionStatus`, `cdif:mappingStatus`, `cdif:manualReviewRequired`, `cdif:reviewStatus`.

---

## 4. Semantic Integration, Join Compatibility & Geographic Harmonization

| Term | Type | Description |
|---|---|---|
| `cdif:sourceColumn` (`column`) | Datatype Property | Exact column header name in the source file (`prov:wasDerivedFrom.column`). |
| `cdif:transformation` (`transformation`) | Datatype Property | Transformation applied from source column to target variable (`prov:wasDerivedFrom.transformation`). |
| `cdif:variableRole` | Datatype Property | Explicit structural/analytical role (e.g. `join_key`, `exposure`, `outcome`, `confounder`). |
| `cdif:variableStatus` | Datatype Property | Lifecycle status of a variable (`proposed_unmeasured`, `required_exposure`, `required_external_outcome`). |
| `cdif:joinCompatibilityChecks` | Object Property | Separates semantic similarity from technical join compatibility across strict Identifier Validation, Temporal Alignment, and Unit Compatibility gates. |
| `cdif:joinKeyTaxonomy` | Object Property | Classifies candidate structural fields into: *Entity / Geographic identifiers*, *Temporal dimensions*, *Geographic attributes (observation location)*, *Geographic classifications*, *Survey questions & analytical attributes*, and *Spatial coordinates*. |
| `cdif:harmonizationValidation` | Object Property | Geography-aware semantic validation using ISO 3166-1/3166-3, US State FIPS / ISO 3166-2, Census Tract GEOIDs & boundary vintages, explicit geographic hierarchy, geographic role (`FAIL_GEOGRAPHIC_ROLE_MISMATCH`), and temporal validity. |
| `cdif:queryTemporalFilter` | Datatype Property | Temporal scope filter applied during discovery (distinct from verified dataset `schema:temporalCoverage`). |

---

## 5. Workflow Execution, Audit & Integrated Dataset Provenance (`cdif-workflow.py`)

| Term | Type | Description |
|---|---|---|
| `cdif:WorkflowAudit` | Class (`prov:Activity`) | Machine-readable execution audit (`workflow_audit.json`) recording data harvesting outcomes, SHA-256 checksums, column verification, missing-value rates, and join execution verdicts. |
| `cdif:IntegratedDataset` | Class (`schema:Dataset`, `prov:Entity`) | Output dataset (`integrated_dataset.csv`) produced by executing validated cross-file joins, linked via `prov:wasGeneratedBy` to a `cdif:WorkflowAudit` and carrying an output `sha256` checksum. |
| `cdif:harvestStatus` | Datatype Property (`xsd:string`) | Outcome of automated file harvesting (`harvested` \| `dry_run_resolved` \| `harvest_failed` \| `no_tabular_files` \| `unsupported_source`). |
| `cdif:columnVerified` | Datatype Property (`xsd:boolean`) | Whether a declared `cdif:sourceColumn` was confirmed to exist in the harvested tabular data file. |
| `cdif:percentMissing` | Datatype Property (`xsd:double`) | Exact percentage of missing/null values computed from the harvested data file (distinct from metadata-only scaffolds). |
| `cdif:missingDataPredictions` | Object Property | LLM-predicted missing variables (Part A: `Variable`, `Role`, `Status`, `Source and column`, `Action`). |
| `cdif:missingValuesAudit` | Object Property | Per-variable missing-value audit table (Part B: `% missing`, `Years and areas covered`, `Likely reason`, `Handling`). |
| `cdif:joinExecutionStatus` | Datatype Property (`xsd:string`) | Empirical outcome of a join attempt (`JOIN_SUCCEEDED` \| `JOIN_REFUSED`). |
| `cdif:joinCardinality` | Datatype Property (`xsd:string`) | Observed key cardinality across the joined tables (`1:1` \| `1:N` \| `N:1` \| `M:N`). |
| `cdif:joinOverlapCount` | Datatype Property (`xsd:integer`) | Number of distinct join-key values present in both tables. |
| `cdif:joinOverlapPercent` | Datatype Property (`xsd:double`) | Percentage of keys in the smaller table that matched in the larger table. |
