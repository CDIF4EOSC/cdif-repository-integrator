[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 6: Literature / Methods-to-Dataset Linking

Feed a paper's Methods section into `cli/cdif-explorer.py --file` (or `POST /graph/deeplearning` in `text` mode) to extract the measured variables and retrieve real datasets from `codata/cdif-leppard` that contain matching observations.

```bash
python3 cli/cdif-explorer.py \
  --file tests/water.txt \
  --link-weights \
  --predict-units \
  --hf-repo codata/cdif-leppard \
  --link-top-k 10 \
  --cdif-output /tmp/water_linked.cdif.jsonld \
  --model gemma4:e2b
```
