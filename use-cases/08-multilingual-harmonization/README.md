[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 8: Cross-Lingual Scientific Variable Harmonization

Harmonizes non-English or mixed-language column headers (`Wassertemperatur`, `Température de l'eau`, `Температура воды`) into standardized English scientific definitions with multilingual `schema:alternateName` labels and `codata/cdif-leppard` GNN `schema:sameAs` links.

```bash
python3 cli/cdif-multilingual.py \
  --hf-repo codata/cdif-leppard \
  --query "Wassertemperatur, Température de l'eau, Температура воды, Sauerstoffgehalt, Leitfähigkeit" \
  --model gemma4:e2b \
  --cdif-output /tmp/multilingual.cdif.jsonld
```
