---
title: Training Task-Specific Small Models from Production Traces with grad
diataxis: How-to Guide
domain: ai-machine-learning
topic: ml-ops
source: HackerNews
source_url: https://github.com/gradiated/grad
date: 2026-12-15
keywords:
- knowledge-base
- ml-ops
- ai-machine-learning
- how-to
---
# Training Task-Specific Small Models from Production Traces with grad

`grad` (Gradiated, MIT, beta) is an open-source post-training stack whose premise: a **100M–27B model trained on the right context outperforms a frontier model for one narrow job at 100–1000× lower cost/latency** — the economics behind production model routers, safety classifiers, decision models, and custom embeddings. It manages the loop from production traces → trained LoRA → deployable weights via a CLI, SDKs (Python/TypeScript/Go/Rust), and recipes.

## End-to-end workflow (SFT a Qwen 3.5 0.8B on Yoda data)

```bash
brew install gradiated/tap/grad
grad login                      # --device over SSH/containers

# 1. Import a dataset (HF, or traces from Langfuse/Braintrust/PostHog)
grad datasets import hf gradiated/yoda --split train

# 2. Dry-run: prints full config (learning rate, dataset size, cost estimate)
grad train --plan \
  --dataset yoda --name yoda --recipe sft \
  --model qwen/qwen3.5-0.8b --batch-size 8 --epochs 2 --thinking off

# 3. Train with a hard cost cap and blocking wait
grad train \
  --dataset yoda --name yoda --recipe sft \
  --model qwen/qwen3.5-0.8b --batch-size 8 --epochs 2 --thinking off \
  --max-cost-usd 1 --wait

# 4a. Hosted deploy
grad deploy yoda@latest

# 4b. Or download LoRA weights and self-serve
grad artifacts download yoda@latest --output ./yoda
vllm serve Qwen/Qwen3.5-0.8B --enable-lora --lora-modules yoda=./yoda
```

The `--plan` / `--max-cost-usd` pair is the notable pattern: cost is a first-class, pre-committed training parameter, which makes training safe to put in CI.

## Python SDK (same flow, automatable)

```python
from grad import Grad
from grad.recipes import SFTRecipe

client = Grad(api_key=os.environ["GRADIATED_API_KEY"])
dataset = client.datasets.from_hf("gradiated/yoda", split="train")
recipe = SFTRecipe(model="qwen/qwen3.5-0.8b", batch_size=8, epochs=2, thinking="off")

print(client.runs.plan(dataset=dataset, name="yoda", recipe=recipe))
run = client.runs.create(dataset=dataset, name="yoda", recipe=recipe,
                         max_cost_usd=0.05).wait()
run.download("./yoda", format="files")
```

## Recipes and deployment targets

| Recipe | Use |
| --- | --- |
| `sft` | fine-tune on curated input/output pairs |
| router | train a model that picks the cheapest model per prompt |
| decision-model | fast classifier for categories / yes-no / scores |

Beyond recipes there is a Trainer API for custom loops (sampling, RL losses, distillation, checkpoints) and a paper library of runnable implementations (GRPO, DAPO, Dr. GRPO, GKD, SDFT). Deploy to their cloud, or download adapters and serve with **vLLM or SGLang** on your own GPUs. Self-hosting runs locally via `grad local up` (Docker Compose) or on Kubernetes with Helm; the control plane needs only **Postgres + S3 + Redis**.

## Agent/CI ergonomics worth copying

- Every CLI command supports `--json` for scripting.
- `--help` on any command is machine-readable; docs are embedded (`grad docs list`).
- Trace integrations (Langfuse, LangSmith, Braintrust, PostHog) turn observability data into training data — the "your logs are your dataset" loop.

## Caveats

- Beta: APIs, CLI flags, and recipes may change between releases.
- Hosted path ships data to Gradiated unless self-hosted; use `grad local`/K8s for sensitive traces.
- Small-model-vs-frontier claims are task-specific — benchmark the router/classifier against your actual traffic distribution.

## References

- Repository & quickstart: [Gradiated/grad on GitHub](https://github.com/gradiated/grad)
- Docs: [gradiated.com/docs/training](https://gradiated.com/docs/training/)
- Related KB: `ai-machine-learning/ml-ops/explanation-twinkle-composable-taas-multi-tenant-post-training.md`, `howto-self-hosted-fine-tuning-vs-frontier-icl-crossover.md`
