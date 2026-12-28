[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 3: Co-Measured Variable Recommendation ("Gap Analysis")

Because `H_gnn` encodes dataset co-occurrence edges, querying a partial dataset's columns surfaces commonly co-measured variables you may be missing (e.g., `pH` + `dissolved oxygen` → suggests `turbidity`, `conductivity`, `water temperature`, `nitrate`).

```bash
python3 cli/cdif-gaps.py \
  --hf-repo codata/cdif-leppard \
  --query "pH, dissolved oxygen" \
  --top-k 15 \
  --describe \
  --model gemma4:e2b
```
