[← Back to CDIF Repository Integrator README](https://github.com/CDIF4EOSC/cdif-repository-integrator/blob/main/README.md)

# Use Case 10: Hugging Face Dataset Restoration

Fetches a Hugging Face dataset's Hub metadata (downloads, rows, file size, linked arXiv papers), README Markdown card, and official Croissant JSON-LD (`/api/datasets/<id>/croissant`), uses the Markdown context for LLM column description restoration, and uses the GNN (`codata/cdif-leppard`) for unit prediction.

```bash
python3 cli/cdif-hf-restore.py \
  --dataset "https://huggingface.co/datasets/3chat/rho-bench" \
  --hf-repo codata/cdif-leppard \
  --model gemma4:e2b \
  --markdown-output /tmp/rho_bench.md \
  --cdif-output /tmp/rho_bench.cdif.jsonld
```
