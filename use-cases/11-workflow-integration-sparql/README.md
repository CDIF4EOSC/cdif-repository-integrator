[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 11: Automated Data Harvesting, Star-Schema Integration & SPARQL Verification (`cdif-workflow.py`)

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
