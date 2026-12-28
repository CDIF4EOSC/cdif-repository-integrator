[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 2: Dataset Discovery by Variable Profile ("Find Similar Datasets")

Pool the `H_gnn` vectors of all columns in a dataset into a single dataset fingerprint (or use per-variable MaxSim) to find other datasets in `codata/cdif-leppard` that measure the same phenomena—even when their titles and abstracts use completely different wording.

```bash
# By variable list
python3 cli/cdif-discovery.py \
  --hf-repo codata/cdif-leppard \
  --query "water temperature, dissolved oxygen, pH, turbidity, nitrate" \
  --top-k 10

# By CSV dataset URL or CDIF JSON-LD
python3 cli/cdif-discovery.py \
  --hf-repo codata/cdif-leppard \
  --dataset-url "https://raw.githubusercontent.com/EvidenceN/DataSets/refs/heads/master/Life%20Expectancy%20Data.csv" \
  --top-k 10
```
