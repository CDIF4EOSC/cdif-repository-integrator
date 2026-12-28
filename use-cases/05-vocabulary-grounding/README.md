[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 5: Controlled Vocabulary & Ontology Grounding

Add standard vocabularies (CF Standard Names, NERC P01, QUDT QuantityKinds, Darwin Core) as nodes in the same graph so any raw CSV column is automatically grounded to standard `schema:propertyID` / `schema:sameAs` URIs.

```bash
# From a variable list or CSV dataset
python3 cli/cdif-vocabularies.py \
  --query "water temperature, dissolved oxygen, salinity, species name, latitude, longitude" \
  --top-k 3 \
  --cdif-output /tmp/grounded.cdif.jsonld

# From a webpage (e.g. Wikipedia article)
python3 cli/cdif-vocabularies.py \
  --url "https://en.wikipedia.org/wiki/Water_pollution" \
  --model gemma4:e2b \
  --top-k 3 \
  --cdif-output /tmp/water_pollution_wiki.cdif.jsonld
```
