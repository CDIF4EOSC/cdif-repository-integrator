[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 1: Automated Schema Harmonization & Join Discovery

Given two or more CSV/CDIF datasets with different column names (`T_air`, `temp_2m`, `AirTemp_C`), match equivalent variables via `H_gnn` + `H_raw` and auto-generate a merged CDIF schema + `pint` unit-conversion script.

```bash
python3 cli/cdif-explorer.py \
  --hf-repo codata/cdif-leppard \
  --cdif "https://ai.codata.org/export?ds=https%3A%2F%2Fdoi.org%2F10.17026%2FDANS-X5W-M3Q3&format=cdif" \
  --cluster \
  --design-study \
  --link-weights \
  --predict-units \
  --cdif-output /tmp/harmonized.cdif.jsonld \
  --model gemma4:31b
```
