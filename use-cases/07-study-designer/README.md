[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 7: Interactive Study & Data-Collection Designer

Given a research question (*"How does urban heat affect freshwater dissolved oxygen?"*), GNN retrieves core variables, co-measured covariates, and real DOIs from `codata/cdif-leppard`; LLM drafts a ready-to-use CDIF 1.1 schema and sampling protocol.

```bash
python3 cli/cdif-hypothesis.py \
  --hf-repo codata/cdif-leppard \
  --question "How does urban heat affect freshwater dissolved oxygen?" \
  --model gemma4:e2b \
  --cdif-output /tmp/urban_heat_study.cdif.jsonld \
  --protocol-output /tmp/urban_heat_protocol.md
```
