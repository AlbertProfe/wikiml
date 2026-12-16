---
title: "ML wiki backlog"
subtitle: "Progress, pending work and reminders for ml.albertprofe.dev"
toc: true
toc-depth: 2
---

This is the backlog of the ML wiki. It records how the site grows over time, what is still pending, what Albert asked to keep in mind, and which files could be archived. All times are Europe/Madrid.

# Stats log

Each row is one stats pages count: the pages of the site grouped by sidebar section, counted as done or pending by the Draft marker. The change column compares each count with the row above. Labs are counted inside the totals too.

| Date and time | Total | Done | Pending | Change | Labs (total / done / pending) | Note |
|---|---|---|---|---|---|---|
| 14 Dec 2026, 22:27 | 266 | 200 | 66 | baseline | 44 / 33 / 11 | Baseline set by Albert on 15 Dec, after the System Design skeleton |
| 15 Dec 2026, 12:55 | 266 | 216 | 50 | done +16, pending −16; labs done +5 | 44 / 38 / 6 | Recorded in DECISIONS.md as the previous count of the next row, after System Design wave 2 and 5 labs |
| 15 Dec 2026, 15:34 | 266 | 229 | 37 | done +13, pending −13; labs done +1 | 44 / 39 / 5 | Recorded in DECISIONS.md after System Design wave 3 |
| 15 Dec 2026, 17:18 | 266 | 240 | 26 | done +11, pending −11; labs done +3 | 44 / 42 / 2 | After System Design wave 4 |
| 15 Dec 2026, 17:55 | 268 | 242 | 26 | total +2, done +2 | 44 / 42 / 2 | After Graph databases and Databases on AWS |
| 15 Dec 2026, 22:57 | 269 | 250 | 19 | total +1, done +8, pending −7 | 44 / 42 / 2 | After System Design wave 5 and AWS Cognito |
| 16 Dec 2026, 08:01 | 269 | 257 | 12 | done +7, pending −7 | 44 / 42 / 2 | After the 7 moved ML system design pages. Reminder: these 7 pages have no images yet |

## Latest count by section

Count of 16 Dec 2026, 08:01, on master 3cb936d.

| Section | Total | Done | Pending | Labs | Labs done | Labs pending |
|---|---|---|---|---|---|---|
| Foundations | 39 | 39 | 0 | 8 | 8 | 0 |
| Data | 28 | 28 | 0 | 9 | 9 | 0 |
| Classic ML | 15 | 15 | 0 | 1 | 1 | 0 |
| Model evaluation | 4 | 4 | 0 | 0 | 0 | 0 |
| Deep Learning | 28 | 26 | 2 | 4 | 4 | 0 |
| LLMs and Transformers | 38 | 32 | 6 | 2 | 2 | 0 |
| RAG and agents | 15 | 15 | 0 | 0 | 0 | 0 |
| AI for developers | 34 | 34 | 0 | 9 | 9 | 0 |
| MLOps | 5 | 5 | 0 | 0 | 0 | 0 |
| System Design | 56 | 52 | 4 | 11 | 9 | 2 |
| Books | 3 | 3 | 0 | 0 | 0 | 0 |
| Not in the sidebar (Home, 404, two LLM pointer pages) | 4 | 4 | 0 | 0 | 0 | 0 |
| **All** | **269** | **257** | **12** | **44** | **42** | **2** |

# Ship log

One row per ship to master, from the System Design skeleton to today. The time is the publish time. Done and pending are the totals after the ship.

| Date and time | Master commit | What shipped | Done | Pending |
|---|---|---|---|---|
| 14 Dec 2026, 22:25 | [850d589](https://github.com/AlbertProfe/wikiml/commit/850d589){.external target="_blank"} | System Design skeleton: Draft placeholder pages for the section, labs SD01 to SD06 as placeholders, and the 7 pages of the ML system design group moved to Foundations, Data, MLOps, Model evaluation, and RAG and agents | 200 | 66 |
| 15 Dec 2026, 11:39 | [ced2d4a](https://github.com/AlbertProfe/wikiml/commit/ced2d4a){.external target="_blank"} | System Design wave 1, Foundations: How a request travels, Latency and throughput, Napkin math | 203 | 63 |
| 15 Dec 2026, 12:53 | [7ef3e18](https://github.com/AlbertProfe/wikiml/commit/7ef3e18){.external target="_blank"} | System Design wave 2, Scaling and Load Balancing: 8 articles and 5 labs (Lab#SD01-1, SD01-2, SD02-1, SD02-2, SD03-2) | 216 | 50 |
| 15 Dec 2026, 15:31 | [399cdc3](https://github.com/AlbertProfe/wikiml/commit/399cdc3){.external target="_blank"} | System Design wave 3, Data & Storage: 12 articles and Lab#SD03-1 | 229 | 37 |
| 15 Dec 2026, 17:23 | [27494a3](https://github.com/AlbertProfe/wikiml/commit/27494a3){.external target="_blank"} | System Design wave 4, Communication and Reliability: 8 articles and 3 labs (Lab#SD04-1, SD05-1, SD05-2) | 240 | 26 |
| 15 Dec 2026, 17:53 | [10d4b69](https://github.com/AlbertProfe/wikiml/commit/10d4b69){.external target="_blank"} | System Design: Graph databases and Databases on AWS | 242 | 26 |
| 15 Dec 2026, 22:53 | [c0bc985](https://github.com/AlbertProfe/wikiml/commit/c0bc985){.external target="_blank"} | System Design wave 5, Architecture and Security: 7 articles, plus the article AWS Cognito | 250 | 19 |
| 16 Dec 2026, 08:01 | [3cb936d](https://github.com/AlbertProfe/wikiml/commit/3cb936d){.external target="_blank"} | The 7 moved ML system design pages: Problem framing, Data pipelines for ML, Feature stores, Training versus serving, Monitoring and drift, Online and offline evaluation, LLM and RAG serving | 257 | 12 |
| 16 Dec 2026, 08:19 | [9e2871d](https://github.com/AlbertProfe/wikiml/commit/9e2871d){.external target="_blank"} | The backlog page `BACKLOG.md` at the root, with a small Backlog link in the Home footer; not in the sidebar | 257 | 12 |

# Pending

## Drafts still pending (12)

| Section | Page | Status |
|---|---|---|
| Deep Learning | [Diffusion models](deep/diffusion-models.qmd) | Draft |
| Deep Learning | [Variational autoencoders](deep/variational-autoencoders.qmd) | Draft |
| LLMs and Transformers | [What is a reasoning model?](generative/what-is-a-reasoning-model.qmd) | Draft |
| LLMs and Transformers | [Evolution of reasoning models](generative/evolution-of-reasoning-models.qmd) | Draft |
| LLMs and Transformers | [Inference-time scaling](generative/inference-time-scaling.qmd) | Draft |
| LLMs and Transformers | [Reinforcement learning for reasoning](generative/reinforcement-learning-for-reasoning.qmd) | Draft |
| LLMs and Transformers | [Fine-tuning and alignment](generative/fine-tuning-and-alignment.qmd) | Draft |
| LLMs and Transformers | [Evaluating reasoning](generative/evaluating-reasoning.qmd) | Draft |
| System Design | [The evolution of web and system architecture](sysdesign/evolution-of-system-architecture.qmd) | Draft, flagship placeholder |
| System Design | [System Design: Labs](sysdesign/labs.qmd) | Draft |
| System Design | [Lab#SD06-1: Design an ML prediction service end to end](sysdesign/sd06-1.qmd) | Draft, whole-system lab |
| System Design | [Lab#SD06-2: Design an LLM serving stack](sysdesign/sd06-2.qmd) | Draft, whole-system lab |

## Pages with no images (7)

These pages were shipped on 16 Dec 2026 without images. Albert asked to be reminded.

| Section | Page | Status |
|---|---|---|
| Foundations | [Problem framing](foundations/problem-framing.qmd) | Written, no images yet |
| Data | [Data pipelines for ML](bigdata/ml-data-pipelines.qmd) | Written, no images yet |
| Data | [Feature stores](bigdata/feature-stores.qmd) | Written, no images yet |
| MLOps | [Training versus serving](mlops/training-versus-serving.qmd) | Written, no images yet |
| MLOps | [Monitoring and drift](mlops/monitoring-and-drift.qmd) | Written, no images yet |
| Model evaluation | [Online and offline evaluation](evaluation/online-and-offline-evaluation.qmd) | Written, no images yet |
| RAG and agents | [LLM and RAG serving](rag/llm-and-rag-serving.qmd) | Written, no images yet |

## Articles with no labs (7)

| Chapter | Article | Status |
|---|---|---|
| Architecture | [Monolith versus microservices](sysdesign/monolith-versus-microservices.qmd) (SD07-1) | No lab yet |
| Architecture | [Service discovery and gateways](sysdesign/service-discovery-and-gateways.qmd) (SD07-2) | No lab yet |
| Architecture | [Sagas and distributed transactions](sysdesign/sagas-and-distributed-transactions.qmd) (SD07-3) | No lab yet |
| Architecture | [Batch and stream processing](sysdesign/batch-and-stream-processing.qmd) (SD07-4) | No lab yet |
| Security | [Authentication](sysdesign/authentication.qmd) (SD08-1) | No lab yet |
| Security | [Authorization](sysdesign/authorization.qmd) (SD08-2) | No lab yet |
| Security | [Encryption and secrets](sysdesign/encryption-and-secrets.qmd) (SD08-3) | No lab yet |

## Open ideas, not decided

| Idea | Status | Where |
|---|---|---|
| A cross-link pass over the wiki | Open, not decided | All sections |
| Replace `.fig-on-white` in sections other than System Design | Open, not decided | Still used on 37 pages (108 uses): AI for developers: [The agentic loop](aidev/agentic-loop.qmd) (1), [Agentic Programming](aidev/agentic-programming.qmd) (1), [The evolution of agentic programming](aidev/evolution-of-agentic-programming.qmd) (1), [Spring AI](aidev/spring-ai.qmd) (2); Deep Learning: [Lab#DL01-4: From neuron to MLP and training](deep/dl01-4-from-neuron-to-mlp.qmd) (1), [Generative adversarial networks](deep/gans.qmd) (1), [Training vs Inference](deep/training-vs-inference.qmd) (5); Foundations: [Calculus essentials](foundations/maths/maths-calculus.qmd) (1), [Linear algebra essentials](foundations/maths/maths-linear-algebra.qmd) (1), [Optimization essentials](foundations/maths/maths-optimization.qmd) (1), [Self-attention: the maths, step by step](foundations/maths/maths-self-attention.qmd) (1), [ML math symbols, explained easy](foundations/maths/maths-symbols.qmd) (2); LLMs and Transformers: [Attention Is All You Need](generative/attention-is-all-you-need.qmd) (2), [Embeddings](generative/embeddings.qmd) (7), [The Transformer](generative/generative-transformer.qmd) (2), [Language model architecture](generative/language-model-architecture.qmd) (3), [Language model inference](generative/language-model-inference.qmd) (4), [Language model training](generative/language-model-training.qmd) (5), [LLMs: Inference](generative/llm-inference.qmd) (2), [Amazon Ergo (1.1T-A55B)](generative/model-amazon-ergo.qmd) (1), [DeepSeek-V3 (671B-A37B)](generative/model-deepseek-v3.qmd) (1), [Inkling 2 Mini (26.4B)](generative/model-inkling-2-mini.qmd) (1), [Qwen4 (35B-A3B)](generative/model-qwen4-35b-a3b.qmd) (4), [Tokenization](generative/tokenization-and-embeddings.qmd) (3), [Transformer by hand II](generative/transformer-by-hand-2.qmd) (2), [Transformer by hand](generative/transformer-by-hand.qmd) (2), [What is a language model?](generative/what-is-a-language-model.qmd) (4); RAG and agents: [Agent architectures](rag/agent-architectures.qmd) (7), [Key challenges in building agents](rag/agent-challenges.qmd) (6), [Agentic RAG](rag/agentic-rag.qmd) (3), [Compound AI systems](rag/compound-ai-systems.qmd) (4), [History of agents](rag/history-of-agents.qmd) (6), [LLMs for agents](rag/llms-for-agents.qmd) (5), [Failure modes of RAG](rag/rag-failure-modes.qmd) (1), [Indexing for RAG](rag/rag-indexing.qmd) (6), [Retrievers for RAG](rag/rag-retrieval.qmd) (5), [Why RAG](rag/why-rag.qmd) (4) |

# Reminders

| Reminder | Since | Shown |
|---|---|---|
| The 7 moved ML system design pages have no images yet: Problem framing, Data pipelines for ML, Feature stores, Training versus serving, Monitoring and drift, Online and offline evaluation, LLM and RAG serving | 16 Dec 2026, 07:57 | On every stats pages count |

# To archive

Candidates only. Nothing has been moved. Files would go to `_archive/` with `git mv`, never deleted, and only after Albert decides.

| File | Why it is a candidate |
|---|---|
| `foundations/.jupyter_cache/` (5 files) | A Jupyter execution cache committed on 11 Nov 2026. The root cache folder `/.jupyter_cache` is in `.gitignore`, but this one sits inside `foundations/`. Render cache, not content |
| `images/agents-l2/arch-transformer-2017.png` | Not referenced by any page since the LLM guides moved on 12 Nov 2026 |
| `images/sysdesign/caching-price-dark.webp`, `images/sysdesign/caching-price-light.webp` | Added with the System Design labs on 15 Dec 2026, not referenced by any page |
| `images/sysdesign/lb-recap-dark.webp`, `images/sysdesign/lb-recap-light.webp` | Added with the System Design labs on 15 Dec 2026, not referenced by any page |
| `images/sysdesign/sister-containers.png`, `images/sysdesign/sister-spring-rest-flow.png` | Copied sister images from System Design wave 1, not referenced by any page |

The `make_*.py` diagram scripts in `algorithms/`, `ann/`, `deep/`, `foundations/maths/` and `generative/` are not linked from pages, but they generate the figures, so they are not candidates. The two pointer pages [Large Language Models](generative/generative-llm.qmd) and [GPT](generative/generative-gpt.qmd) are not in the sidebar, but other pages link to them, so they stay.

# How this page is kept

wiki-ml-content updates this page on every stats pages count and every ship. Every ship adds a row to the ship log and a row to the stats log, and moves finished items out of Pending. Reminders stay until Albert says they are done.
