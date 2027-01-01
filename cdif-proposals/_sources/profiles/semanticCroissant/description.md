# Semantic Croissant Profile (`semanticCroissant`)

| Field | Value |
|---|---|
| **Profile Name** | Semantic Croissant Profile (`CDIF 2.0 + MLCommons Croissant + AI Provenance`) |
| **Conformance URI** | `https://w3id.org/cdif/semantic_croissant/1.0` |
| **Version / Maturity** | `1.0` (`draft`, `under-development`) |
| **Building Block Register** | `cdif-building-block-register` |
| **Composed CDIF 2.0 Modules** | `cdifCore/2.0`, `cdifDataDescription/2.0`, `cdifDataStructure/2.0`, `cdifCodelist/2.0`, `cdifProvenance/1.0` |
| **External Standards** | MLCommons Croissant 1.1 (`cr:`), DDI-CDI 1.1 (`cdi:`), SSSOM (`sssom:`), W3C DID (`did:`), UNF-6 (`semantic_croissant:unf`), W3C Security (`sec:`) |

---

## 1. Purpose

The **Semantic Croissant** profile bridges **CDIF 2.0** (interoperable, SHACL-validated scientific metadata and DDI-CDI data structures) with **MLCommons Croissant 1.0** (ML-ready dataset packaging), adding four capabilities required for trustworthy AI-assisted scientific data integration:

1. **AI & GNN Prediction Provenance (`semantic_croissant:aiPrediction`)** — Explicitly separates uncalibrated AI/GNN discovery scores from scientific evidence.
2. **5-State Curation Lifecycle (`semantic_croissant:descriptionStatus`, `semantic_croissant:mappingStatus`)** — Tracks human review of machine-predicted descriptions and mappings.
3. **Cryptographic Identity & Content Integrity (`semantic_croissant:did`, `sec:proof`, `semantic_croissant:unf`)** — Anchors creator/dataset identity via W3C Decentralized Identifiers (e.g. `did:oyd:...`) and deterministic **UNF-6** fingerprints.
4. **Canonical Crosswalk & Provenance Annotations (`semantic_croissant:sssomDimensionCrosswalk`, `semantic_croissant:valueRepresentation`, `schema:isBasedOn` + `annotationText`)** — Connects star-schema foreign keys (`cdif_sssom_geo_fk`) to auditable SSSOM crosswalks and preserves user/agent notes on source `CreativeWork`s.

---

## 2. Namespaces

| Prefix | Namespace URI | Usage |
|---|---|---|
| `schema:` | `https://schema.org/` | Core Dataset, DataDownload, PropertyValue, Action, CreativeWork |
| `cdif:` | `https://w3id.org/cdif/core#` | Official CDIF 2.0 core properties (`PrimaryKey`, `hasPrimaryKey`, `hasForeignKey`, `isStructuredBy`, `physicalDataType`, `role`, `statistics`, `hasStatistics`, `isDescribedByStatisticsCollection`, `TextMapping`, etc.) |
| `semantic_croissant:` | `https://w3id.org/cdif/semantic_croissant/1.0/` | Semantic Croissant extension classes & properties (AI prediction provenance, curation status, UNF-6/DID, SSSOM crosswalks, star-schema joins, workflow audit, RDF observations) |
| `odrl:` | `http://www.w3.org/ns/odrl/2/` | W3C ODRL 2.2 policies (`odrl:hasPolicy`, `odrl:Set`, `odrl:permission`) |
| `cdi:` | `http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/` | DDI-CDI 1.1 **classes only** (`TabularTextDataSet`, `WideDataStructure`, `InstanceVariable`, `StatisticsCollection`, `Statistics`, `ComponentPosition`) |
| `cr:` | `http://mlcommons.org/croissant/` | `cr:Dataset`, `cr:recordSet`, `cr:field` |
| `dcterms:` | `http://purl.org/dc/terms/` | `dcterms:conformsTo` on `schema:subjectOf` CatalogRecord |
| `dcat:` | `http://www.w3.org/ns/dcat#` | `dcat:CatalogRecord` |
| `spdx:` | `http://spdx.org/rdf/terms#` | `spdx:Checksum` (`SHA-256`) |
| `prov:` | `http://www.w3.org/ns/prov#` | `prov:Activity`, `prov:wasGeneratedBy`, `prov:wasDerivedFrom`, `prov:used` |
| `skos:` | `http://www.w3.org/2004/02/skos/core#` | `skos:ConceptScheme`, `skos:Concept`, `skos:prefLabel`, `skos:altLabel` |
| `sssom:` | `https://w3id.org/sssom/` | SSSOM canonical dimension crosswalks |
| `did:` | `https://www.w3.org/ns/did/v1#` | W3C Decentralized Identifiers (`did:oyd:...`) |
| `sec:` | `https://w3id.org/security#` | Digital signature proofs (`sec:proof`) |

---

## 3. Profile Properties & Validation Rules

| Property | Attached To | Type / Pattern | SHACL Rule | Purpose |
|---|---|---|---|---|
| `dcterms:conformsTo` | `schema:subjectOf` (`dcat:CatalogRecord`) | Array containing `https://w3id.org/cdif/semantic_croissant/1.0` | `SemanticCroissantConformsToShape` (`Violation`) | Declares Semantic Croissant conformance alongside CDIF 2.0 profiles. |
| `semantic_croissant:did` | `schema:Dataset` | `^did:[a-z0-9]+:[A-Za-z0-9._:%-]+$` | `DIDFormatShape` (`Violation`) | W3C Decentralized Identifier anchoring dataset/creator identity. |
| `semantic_croissant:unf` | `schema:Dataset` / `cdi:InstanceVariable` | `^(UNF:6:\|UNF-6_)[A-Za-z0-9+/=_-]+$` | `UNF6FormatShape` (`Violation`) | Deterministic Universal Numeric Fingerprint v6 for content integrity. |
| `sec:proof` | `schema:Dataset` | Object (`type`, `verificationMethod`, `proofValue`, `created`) | Schema-validated | Cryptographic signature tying the authenticated DID to the UNF-6 fingerprint. |
| `schema:isBasedOn` | `schema:Dataset` | Array of `CreativeWork` (`name`, `url`/`contentUrl`, `encodingFormat: "text/markdown"`, `reviewStatus`, `annotationText`) | Schema-validated | Links source Markdown documentation cards (`README.md`), user notes, highlighted source excerpts, and AI agent task annotations. |
| `semantic_croissant:sssomDimensionCrosswalk` | `schema:Dataset` | Object (`sssom_path`, `sssom_sha256`, `foreign_key_column`) | Schema-validated | Links `cdif:hasForeignKey` (`cdif_sssom_geo_fk`) to `dim_geo.sssom.tsv`. |
| `semantic_croissant:valueRepresentation` | `cdi:InstanceVariable` | Enum (`iso3166_alpha3`, `iso3166_alpha2`, `numeric_geo_code`, `country_or_place_name_text`, `unknown`) | Schema-validated | Observed value domain independent of column header name. |
| `semantic_croissant:descriptionStatus` / `semantic_croissant:mappingStatus` | `cdi:InstanceVariable` | 5-state `CurationStatus` enum | `CurationStatusShape` (`Violation`) | Tracks curation lifecycle of variable descriptions and ontology mappings. |
| `semantic_croissant:aiPrediction` | `cdi:InstanceVariable` | Object requiring `semantic_croissant:modelIdentifier` + `semantic_croissant:scoreCalibrationStatus` | `AIPredictionShape` (`Violation`) | Machine-queryable GNN/LLM provenance and calibration status (`AIPredictionMatching`, `modelVersion`, `bridgeScore`, `evaluationTimestamp`). |
| `semantic_croissant:starSchemaMerge` / `sparqlIntegration` / `consistencyAudit` | `semantic_croissant:IntegratedDataset` / `WorkflowAudit` | Object | Schema-validated | Multi-table star-schema join audit (`joinCardinality`, `joinExecutionStatus`, `joinOverlapCount`, `joinOverlapPercent`, `numberOfRows`), SPARQL integration, and package consistency audit. |
| `semantic_croissant:geoEntity` / `geoLabel` / `geoLevel` / `observationCount` / `observationYear` | `semantic_croissant:EntitySummary` / `Observation` | IRI / String / Integer / `xsd:gYear` | RDF/SPARQL | Canonicalized geographic entity summaries and typed observations in `graph.ttl` alongside `SSSOMMapping` and `variableRole` / `sourceAlias` / `sourceColumn` / `originalColumn`. |

---

## 4. Curation Status Vocabulary (`CurationStatus`)

| Status | Meaning |
|---|---|
| `machine_predicted` | Suggested by GNN or LLM; not yet verified against source docs |
| `source_verified` | Confirmed against original dataset documentation or harvested data |
| `expert_reviewed` | Reviewed by a domain expert |
| `accepted` | Approved for curated production use |
| `rejected` | Found to be incorrect |

---

## 5. Minimal Valid JSON-LD Example

```json
{
  "@context": {
    "schema": "https://schema.org/",
    "cdif": "https://w3id.org/cdif/core#",
    "semantic_croissant": "https://w3id.org/cdif/semantic_croissant/1.0/",
    "cdi": "http://ddialliance.org/Specification/DDI-CDI/1.1/RDF/",
    "cr": "http://mlcommons.org/croissant/",
    "dcterms": "http://purl.org/dc/terms/",
    "dcat": "http://www.w3.org/ns/dcat#",
    "xsd": "http://www.w3.org/2001/XMLSchema#"
  },
  "@id": "urn:sha256:346087688dbb243c",
  "@type": ["schema:Dataset", "cr:Dataset"],
  "schema:identifier": "urn:sha256:346087688dbb243c",
  "semantic_croissant:did": "did:oyd:zQmQR5ApNE16CrVVeR8JKWSqiBJMaLKmZz6PfeoB6LcLLdk",
  "semantic_croissant:unf": "UNF:6:Kq4bhbZB2z4Vz5lgSYzALA==",
  "schema:name": "integrated_dataset.csv",
  "schema:dateModified": "2026-12-28T12:00:00Z",
  "schema:license": ["https://creativecommons.org/licenses/by/4.0/"],
  "schema:subjectOf": {
    "@id": "urn:sha256:346087688dbb243c#catalogRecord",
    "@type": "schema:Dataset",
    "schema:additionalType": ["dcat:CatalogRecord"],
    "schema:about": {"@id": "urn:sha256:346087688dbb243c"},
    "dcterms:conformsTo": [
      "https://w3id.org/cdif/core/2.0",
      "https://w3id.org/cdif/data_description/2.0",
      "https://w3id.org/cdif/data_structure/2.0",
      "https://w3id.org/cdif/provenance/1.0",
      "https://w3id.org/cdif/semantic_croissant/1.0"
    ]
  },
  "schema:isBasedOn": [
    {
      "@type": "CreativeWork",
      "name": "ds1: world-health-indicators-dataset",
      "url": "https://www.kaggle.com/datasets/bushraqurban/world-health-indicators-dataset/versions/1",
      "reviewStatus": "source_verified",
      "annotationText": "Joined as `ds1` (BASE, 6,600 rows, grain=1:1_panel)."
    }
  ]
}
```

---

## 6. Generating Semantic Croissant Packages via CLI

```bash
python3 cli/cdif-workflow.py \
  --package "research/life expectancy, healthcare expenditure, income inequality" \
  --restore-hf \
  --sparql --sparql-all-rows \
  --graph-dir /tmp/cdif \
  --did "did:oyd:zQmQR5ApNE16CrVVeR8JKWSqiBJMaLKmZz6PfeoB6LcLLdk" \
  --verbose
```

Outputs `integrated_dataset.cdif.jsonld`, `integrated_dataset.csv`, `dim_geo.sssom.tsv`, `graph.ttl`, `variables_catalog.md`, `workflow_report.md` (with Section 5 Package Consistency Audit), and `workflow_audit.json`.
