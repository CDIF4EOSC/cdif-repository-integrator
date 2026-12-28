# Semantic Croissant Profile (`semanticCroissant`)

**Conformance URI:** `https://w3id.org/cdif/semantic_croissant/1.0`

## Purpose
Bridges **CDIF 2.0** (`cdifCore/2.0`, `cdifDataDescription/2.0`, `cdifDataStructure/2.0`, `cdifCodelist/2.0`, `cdifProvenance/1.0`) with **MLCommons Croissant 1.0**, **SSSOM** canonical dimension crosswalks, and **AI/GNN prediction provenance** for trustworthy, reproducible cross-domain scientific data integration.

## Key Additions on top of CDIF 2.0
1. **AI/GNN Prediction Provenance (`cdif:aiPrediction`):** Requires `cdif:modelIdentifier` and `cdif:scoreCalibrationStatus` (`uncalibrated_cosine_similarity_not_a_probability` or `calibrated_probability`), separating discovery scores from scientific evidence.
2. **5-State Curation Status (`cdif:descriptionStatus`, `cdif:mappingStatus`):** Closed enum (`machine_predicted`, `source_verified`, `expert_reviewed`, `accepted`, `rejected`).
3. **Value-Representation Detection (`cdif:valueRepresentation`):** Records observed value domain (`iso3166_alpha3`, `iso3166_alpha2`, `numeric_geo_code`, `country_or_place_name_text`) independently of column headers.
4. **SSSOM Canonical Dimension Crosswalk (`cdif:sssomDimensionCrosswalk`):** Links `cdif:hasForeignKey` (`cdif_sssom_geo_fk`) to an auditable SSSOM TSV crosswalk (`dim_geo.sssom.tsv`).
5. **MLCommons Croissant Alignment (`cr:recordSet`):** Enables dual consumption by ML pipelines (Croissant) and semantic/SPARQL/DDI-CDI pipelines (CDIF 2.0).
6. **Decentralized Identity (`cdif:did` + `sec:proof`):** Anchors dataset and creator identity using W3C Decentralized Identifiers (e.g. `did:oyd:...`) with optional cryptographic signatures (`sec:proof`).
7. **Universal Numeric Fingerprint v6 (`cdif:unf`):** Deterministic, format-independent UNF-6 hash (`UNF:6:...` / `UNF-6_...`) for verifying tabular dataset and column integrity across versions and formats.
8. **Provenance Annotations (`schema:isBasedOn` + `annotationText` + `reviewStatus`):** Attaches user notes, highlighted source excerpts, and AI agent task annotations (`annotationText`) with `reviewStatus` directly to `CreativeWork` provenance items.
