[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 12: Semantic Croissant Profile (`https://w3id.org/cdif/semantic_croissant/1.0`) & Evidence Explanation (`cdif-explanation.py`)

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
