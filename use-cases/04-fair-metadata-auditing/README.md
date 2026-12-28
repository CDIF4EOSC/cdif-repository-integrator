[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 4: FAIR Metadata & Unit Auditing (Anomaly Detection)

Compare each column's declared unit or `cdif:physicalDataType` against its top-k `H_gnn` neighbors to flag likely metadata errors (e.g., a temperature column tagged as `xsd:string` or an incompatible unit).

```bash
python3 cli/cdif-audit.py \
  --hf-repo codata/cdif-leppard \
  --dataset-url "https://raw.githubusercontent.com/EvidenceN/DataSets/refs/heads/master/Life%20Expectancy%20Data.csv" \
  --output /tmp/audit_report.json
```
