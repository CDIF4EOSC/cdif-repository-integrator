# Examples

Generated outputs for the GNN use cases in `cdif-repository-integrator` (powered by [`codata/cdif-leppard`](https://huggingface.co/codata/cdif-leppard)):

| Use Case | Tool | Output File | Size |
| :--- | :--- | :--- | :---: |
| **1. Schema Harmonization** | `cli/cdif-explorer.py` | [`use_case_1_harmonized.cdif.jsonld`](use_case_1_harmonized.cdif.jsonld) (57 `InstanceVariable`s) | 51 KB |
| **2. Dataset Discovery** | `cli/cdif-discovery.py` | [`use_case_2_discovery.json`](use_case_2_discovery.json) (top-10 similar datasets) | 11 KB |
| **3. Gap Analysis** | `cli/cdif-gaps.py` | [`use_case_3_gaps.json`](use_case_3_gaps.json) (15 missing vars + descriptions + QUDT) | 6.7 KB |
| **4. FAIR Metadata Audit** | `cli/cdif-audit.py` | [`use_case_4_audit.json`](use_case_4_audit.json) (22 columns audited) | 9.5 KB |
| **5a. Vocabularies (Query)** | `cli/cdif-vocabularies.py` | [`use_case_5_vocabularies.cdif.jsonld`](use_case_5_vocabularies.cdif.jsonld) | 9.0 KB |
| **5b. Vocabularies (Wikipedia)** | `cli/cdif-vocabularies.py` | [`use_case_5_wiki_water_pollution.cdif.jsonld`](use_case_5_wiki_water_pollution.cdif.jsonld) | 28 KB |
| **6. Literature Linking** | `cli/cdif-explorer.py` | [`use_case_6_literature_linked.cdif.jsonld`](use_case_6_literature_linked.cdif.jsonld) | 11 KB |
| **7. Study & Protocol Designer** | `cli/cdif-hypothesis.py` | Run with `--cdif-output` & `--protocol-output` | — |
| **8. Cross-Lingual Harmonization** | `cli/cdif-multilingual.py` | Run with `--cdif-output` | — |
