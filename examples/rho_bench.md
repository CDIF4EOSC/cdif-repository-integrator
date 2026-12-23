---
pretty_name: "Rho Bench v1.0.0"
language:
- en
license: mit
tags:
- evaluation
- dialogue
- tool-use
- agent
- benchmark
- proactive-dialogue
- customer-service
- arxiv:2612.03181
configs:
- config_name: tasks
  default: true
  data_files:
  - split: test
    path: viewer/*.parquet
- config_name: beauty
  data_files:
  - split: test
    path: viewer/beauty.parquet
- config_name: coding
  data_files:
  - split: test
    path: viewer/coding.parquet
- config_name: saas
  data_files:
  - split: test
    path: viewer/saas.parquet
---

# Rho Bench v1.0.0 (ρ-bench)

**Evaluating goal-directed initiative in role-based AI agents.**

[Paper (arXiv:2612.03181)](https://arxiv.org/abs/2612.03181) · [Evaluation Code (GitHub)](https://github.com/3ChatAI-NCT/rho-bench) · [3Chat.ai Website](https://www.3chat.ai/?utm_source=huggingface&utm_medium=referral&utm_campaign=rho_bench&utm_content=dataset_card) · [Start Free Trial](https://app.3chat.ai/chat/login?utm_source=huggingface&utm_medium=channel_link&utm_campaign=freetrial_entry)

This v1.0.0 release repackages the upstream English v1.0.1 data; the underlying task content is unchanged from v0.5.0.

This English data release contains 750 tasks in 150 families across three domains. Each family has five variants: Natural Base (NB), Known Need (KN), Explicit Request (ER), No Opportunity (NO) and Explicit Refusal (EF).

| Domain | Families | Tasks |
| --- | ---: | ---: |
| [Beauty advisory](domains/beauty/README.md) | 50 | 250 |
| [Coding education](domains/coding/README.md) | 50 | 250 |
| [SaaS consulting](domains/saas/README.md) | 50 | 250 |

## Load locally

Extract the archive. With the current directory set to the extracted dataset root:

```python
from datasets import load_dataset
from pathlib import Path
import json

tasks = load_dataset(".", "tasks", split="test")
row = tasks[0]
task = json.loads(Path(row["task_file"]).read_text(encoding="utf-8"))
resources = json.loads(Path(task["environment"]["resource_file"]).read_text(encoding="utf-8"))
print(task["user_scenario"]["opening_query"])
```

The same loader accepts the domain configurations `beauty`, `coding` and `saas`. Each has one test split. In the native JSON, each task exposes the customer scenario, initial state, agent context, resource reference and evaluation criteria. The viewer serializes heterogeneous databases and checker arguments as JSON text. Use the task's source archive and member to retrieve its complete CasePackage, including tool definitions, knowledge and reference actions. The packages require the [Rho Bench evaluation runtime](https://github.com/3ChatAI-NCT/rho-bench) for interactive execution.

## Edition and intended use

The English package hashes match the frozen Sol language-comparison cohort. The Beauty packages include the typed customer-profile field definitions. The decision-point privacy reminders used in diagnostic experiments are outside this edition. The dataset follows the Chinese reference layout. Family IDs and variant IDs pair across languages. Package hashes are language-specific.

The English edition supports within-English behavioral evaluation. Cross-language score comparisons require care: some English rubric display labels differ from executable values, and rule retrieval and scoring can change a paired result. This release preserves the evaluated inputs. It contains no model trajectories or scores.

## Files

- `data/tasks.jsonl` holds all full task records. Per-domain arrays, split IDs, single-task JSON and shared environmental resources are under `domains/`.
- `packages/` holds original English package bytes, indexed by `metadata/task-index.jsonl`; `families.jsonl` binds the five hashes per family.
- `judge/` holds the English core protocol and response schema, plus English renditions of the reference research protocols and design evidence. Matched research design evidence covers 101 families (50 Beauty, 50 Coding, one SaaS). The remaining SaaS families retain their package-native rubrics and goal contracts. Seed and source-spec digests identify the original research records. English text rendering does not constitute fresh independent design approval.
- `manifest.json` records the edition and its inputs. From this directory, run `shasum -a 256 -c SHA256SUMS` to verify the release.

## Version history

- **v1.0.0** (2026-12-06) — Stable re-release of v0.5.0. Task data, packages, judge protocols and evaluation semantics are unchanged; only release metadata and documentation were updated.
- **v0.5.0** (2026-11-30) — Initial English release, repackaged from upstream English data v1.0.1-en.

## Citation

```bibtex
@misc{wang2026rhobenchevaluatinggoaldirectedinitiative,
      title={$
ho$-bench: Evaluating Goal-Directed Initiative in Role-Based Agents}, 
      author={Ziwen Wang and Tingting Li},
      year={2026},
      eprint={2612.03181},
      archivePrefix={arXiv},
      primaryClass={cs.AI},
      url={https://arxiv.org/abs/2612.03181}, 
}
```

## About 3Chat.ai

ρ-bench is released by [**3Chat.ai**](https://www.3chat.ai/?utm_source=huggingface&utm_medium=referral&utm_campaign=rho_bench&utm_content=dataset_card) (`NEW CORE TECH CO., PTE. LTD.`, Singapore) — a revenue-first **AI Sales Agent** built to close across social, messaging, and e-commerce channels (WhatsApp, Instagram, Facebook Messenger, TikTok, Shopify, Website Widget, Email & Open API).

- **Core Platform:** **3Chat Agent** (24/7 autonomous sales closing & 5-layer customer memory via `3Chat AgentRuntime`), **3Chat Builder** (natural-language SOP configuration & sandbox testing), and **Customer Growth MCP** (connecting AI work platforms, CRM, Orders & Live Inventory).
- **Verified Customer Proof:** Trusted by **Estée Lauder** (24/7 beauty advisory & MCP follow-up), **SHOPLINE** (3x core productivity), **Scholff Wardrobe** (+20% unprompted store visits in Month 1), **XPeng**, **ByteDance**, **Xiaomi EV**, **Insta360**, **iHerb**, **Gaotu**, and **Beisen**.

[Official Website](https://www.3chat.ai/?utm_source=huggingface&utm_medium=referral&utm_campaign=rho_bench&utm_content=dataset_card) · [Evaluation Toolkit (GitHub)](https://github.com/3ChatAI-NCT/rho-bench) · [Open API Docs](https://threechatai.redocly.app/guides/getting-started?utm_source=huggingface&utm_medium=referral&utm_campaign=rho_bench&utm_content=dataset_card) · [Start Free Trial](https://app.3chat.ai/chat/login?utm_source=huggingface&utm_medium=channel_link&utm_campaign=freetrial_entry) · Contact: `contact@3chat.ai`