---
title: "ML wiki backlog"
subtitle: "Progress, pending work and reminders for ml.albertprofe.dev"
toc: true
toc-depth: 2
---

This is the backlog of the ML wiki. It records how the site grows over time, what is still pending, what Albert asked to keep in mind, and which files could be archived. All times are Europe/Madrid.

# Stats log

Each row is one stats pages count: the pages of the site grouped by sidebar section, counted as done or pending by the Draft marker. From 16 Dec 2026, 10:07, pages are every `.qmd` plus published `.md` pages such as this backlog, counted with `ml-stats.py`; earlier rows counted `.qmd` only. The change column compares each count with the row above. Labs are counted inside the totals too.

| Date and time | Total | Done | Pending | Change | Labs (total / done / pending) | Note |
|---|---|---|---|---|---|---|
| 14 Dec 2026, 22:27 | 266 | 200 | 66 | baseline | 44 / 33 / 11 | Baseline set by Albert on 15 Dec, after the System Design skeleton |
| 15 Dec 2026, 12:55 | 266 | 216 | 50 | done +16, pending −16; labs done +5 | 44 / 38 / 6 | Recorded in DECISIONS.md as the previous count of the next row, after System Design wave 2 and 5 labs |
| 15 Dec 2026, 15:34 | 266 | 229 | 37 | done +13, pending −13; labs done +1 | 44 / 39 / 5 | Recorded in DECISIONS.md after System Design wave 3 |
| 15 Dec 2026, 17:18 | 266 | 240 | 26 | done +11, pending −11; labs done +3 | 44 / 42 / 2 | After System Design wave 4 |
| 15 Dec 2026, 17:55 | 268 | 242 | 26 | total +2, done +2 | 44 / 42 / 2 | After Graph databases and Databases on AWS |
| 15 Dec 2026, 22:57 | 269 | 250 | 19 | total +1, done +8, pending −7 | 44 / 42 / 2 | After System Design wave 5 and AWS Cognito |
| 16 Dec 2026, 08:01 | 269 | 257 | 12 | done +7, pending −7 | 44 / 42 / 2 | After the 7 moved ML system design pages. Reminder: these 7 pages have no images yet |
| 16 Dec 2026, 08:19 | 270 | 258 | 12 | total +1, done +1: this backlog page, now counted | 44 / 42 / 2 | After the backlog page. Counted with `ml-stats.py`, which counts published `.md` pages. Reminder: the 7 pages have no images yet |
| 16 Dec 2026, 10:07 | 287 | 257 | 30 | total +17, pending +18, done −1: MLOps skeleton, 17 new Draft pages, and MLOps: Labs becomes a Draft index | 47 / 42 / 5 | MLOps skeleton, shipped 16 Dec 2026. Reminder: the 7 pages have no images yet |
| 16 Dec 2026, 10:30 | 287 | 260 | 27 | done +3, pending −3: MLOps wave 1, the Foundations chapter | 47 / 42 / 5 | MLOps wave 1, shipped 16 Dec 2026 with the images for 5 moved pages. Reminder: 2 pages still have no images |
| 16 Dec 2026, 10:46 | 287 | 260 | 27 | no change: ship of MLOps wave 1 and images for 5 moved pages | 47 / 42 / 5 | Ship of 16 Dec 2026, 10:44. Images 845. Reminder: 2 pages still have no images, Online and offline evaluation and LLM and RAG serving |
| 16 Dec 2026, 10:58 | 287 | 264 | 23 | done +4, pending −4: MLOps wave 2, the Experiments and versioning chapter and Lab#OP02-1; labs done +1 | 47 / 43 / 4 | MLOps wave 2, shipped 16 Dec 2026. Reminder: 2 pages still have no images, Online and offline evaluation and LLM and RAG serving |
| 16 Dec 2026, 11:21 | 287 | 264 | 23 | no change: ship of MLOps wave 2 | 47 / 43 / 4 | Ship of 16 Dec 2026, 11:20. Images 847 (unchanged by the recompression). Reminder: 2 pages still have no images, Online and offline evaluation and LLM and RAG serving |
| 16 Dec 2026, 11:32 | 287 | 268 | 19 | done +4, pending −4: MLOps wave 3, the Pipelines and automation chapter and Lab#OP03-1; labs done +1 | 47 / 44 / 3 | MLOps wave 3, shipped 16 Dec 2026. Reminder: 3 pages still have no images, Online and offline evaluation, LLM and RAG serving, and Testing ML systems |
| 16 Dec 2026, 11:48 | 287 | 268 | 19 | no change: ship of MLOps wave 3 | 47 / 44 / 3 | Ship of 16 Dec 2026, 11:47. Images 851. Reminder: 3 pages still have no images, Online and offline evaluation, LLM and RAG serving, and Testing ML systems |
| 16 Dec 2026, 12:03 | 287 | 271 | 16 | done +3, pending −3: MLOps wave 4, the Serving and deployment chapter; labs unchanged | 47 / 44 / 3 | MLOps wave 4 on branch `mlops/wave4-serving`, preview for review, not shipped. Images 852 (webp 428). Reminder: 3 shipped pages still have no images, Online and offline evaluation, LLM and RAG serving, and Testing ML systems; the wave 4 pages Deployment strategies and Model serving on AWS have no images yet either |
| 16 Dec 2026, 12:19 | 287 | 271 | 16 | no change in pages: images from Albert on the MLOps wave 4 branch | 47 / 44 / 3 | MLOps wave 4 on branch `mlops/wave4-serving`, preview for review, not shipped. 4 images added: two from AWS on Model serving on AWS, ByteByteGo on Deployment strategies, and Albert Profe on Testing ML systems. Images 856 (webp 432). Reminder: 2 pages still have no images, Online and offline evaluation and LLM and RAG serving |
| 16 Dec 2026, 12:33 | 287 | 271 | 16 | no change in pages: images from Albert on the MLOps wave 4 branch | 47 / 44 / 3 | MLOps wave 4 on branch `mlops/wave4-serving`, preview for review, not shipped. 2 images from Albert Profe added: heroes on Online and offline evaluation and LLM and RAG serving. Images 858 (webp 434). Reminder: every moved page now has an image |
| 16 Dec 2026, 12:37 | 287 | 271 | 16 | no change: ship of MLOps wave 4 | 47 / 44 / 3 | Ship of 16 Dec 2026, 12:36. Images 858 (webp 434). Reminder: every moved page now has an image |
| 16 Dec 2026, 14:08 | 287 | 273 | 14 | done +2, pending −2: MLOps wave 5, the 2 articles of Monitoring and operations; labs unchanged | 47 / 44 / 3 | Ship of 16 Dec 2026, 14:06: MLOps image fixes and wave 5. Images 865 (webp 441). Reminder: every moved page now has an image |
| 16 Dec 2026, 14:22 | 287 | 273 | 14 | no change in pages: ship of the new Model serving on AWS hero | 47 / 44 / 3 | Ship of 16 Dec 2026, 14:21. Images 866 (webp 442). Reminder: every moved page now has an image |
| 16 Dec 2026, 18:52 | 287 | 273 | 14 | no change in pages: ship of four new MLOps heroes by Albert | 47 / 44 / 3 | Ship of 16 Dec 2026, 18:51. Images 870 (webp 446). Reminder: every moved page now has an image |
| 16 Dec 2026, 21:07 | 287 | 273 | 14 | no change in pages: ship of the new Structuring ML code hero by Albert | 47 / 44 / 3 | Ship of 16 Dec 2026, 21:06. Images 871 (webp 447). Reminder: every moved page now has an image |
| 20 Dec 2026, 10:21 | 287 | 273 | 14 | no change in pages: ship of five new MLOps heroes by Albert | 47 / 44 / 3 | Ship of 20 Dec 2026, 10:21. Images 876 (webp 452). Reminder: every moved page now has an image |
| 20 Dec 2026, 10:50 | 288 | 274 | 14 | +1 page, done +1: new Transformer playground article | 47 / 44 / 3 | Ship of 20 Dec 2026, 10:50. Images 883 (webp 459). Reminder: every moved page now has an image |
| 20 Dec 2026, 11:03 | 299 | 272 | 27 | +11 pages, pending +13, done −2: Model evaluation skeleton (labs and resources now Draft); labs +2 pending | 49 / 44 / 5 | Ship of 20 Dec 2026, 11:03. Images 883 (webp 459). Reminder: every moved page now has an image |
| 20 Dec 2026, 11:15 | 299 | 277 | 22 | done +5, pending −5: Model evaluation wave 1; labs done +1 | 49 / 45 / 4 | Ship of 20 Dec 2026, 11:15. Images 883 (webp 459). Reminder: every moved page now has an image |
| 20 Dec 2026, 11:27 | 299 | 283 | 16 | done +6, pending −6: Model evaluation wave 2 (labs page no longer Draft); labs done +1 | 49 / 46 / 3 | Ship of 20 Dec 2026, 11:27. Images 883 (webp 459). Reminder: every moved page now has an image |
| 20 Dec 2026, 11:54 | 299 | 285 | 14 | done +2, pending −2: Model evaluation wave 3 (section complete, 15/15) | 49 / 46 / 3 | Ship of 20 Dec 2026, 11:54. Images 883 (webp 459). Reminder: every moved page now has an image |
| 20 Dec 2026, 12:33 | 299 | 285 | 14 | no page change: Mermaid fixes on 39 pages | 49 / 46 / 3 | Ship of 20 Dec 2026, 12:33. Images 883 (webp 459). Reminder: every moved page now has an image |
| 20 Dec 2026, 12:54 | 299 | 285 | 14 | no page change: Mermaid fixes on 13 more pages | 49 / 46 / 3 | Ship of 20 Dec 2026, 12:54. Images 883 (webp 459). Reminder: every moved page now has an image |

## Latest count by section

Count of 16 Dec 2026, 12:03, on branch `mlops/wave4-serving` (185622a), with `ml-stats.py`.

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
| MLOps | 22 | 18 | 4 | 3 | 2 | 1 |
| System Design | 56 | 52 | 4 | 11 | 9 | 2 |
| Books | 3 | 3 | 0 | 0 | 0 | 0 |
| Not in the sidebar (Home, 404, this backlog, two LLM pointer pages) | 5 | 5 | 0 | 0 | 0 | 0 |
| **All** | **287** | **271** | **16** | **47** | **44** | **3** |

Other files, not pages: images 836, downloads 25 (html 11, pdf 5, mp4 5, ipynb 3, db 1), code 385 (py 204, txt 179, json 1, lua 1), site config 9, other 4. With MLOps wave 1 and the images for 5 moved pages, images are 845 (webp 421). With MLOps wave 2, images are 847 (webp 423). With the MLOps wave 3 images from albertprofe.dev, images are 851 (webp 427). With the MLOps wave 4 image from albertprofe.dev, images are 852 (webp 428). With the 4 images Albert sent for the wave 4 branch, images are 856 (webp 432). With the heroes on Online and offline evaluation and LLM and RAG serving, images are 858 (webp 434). With the image fixes of 16 Dec 2026, 13:29, on branch `mlops/image-fixes`, images are 861 (webp 437): the Reproducibility hero, plus the kept originals of the two cropped images. With the 2 hero cards from Albert for the wave 5 articles, images are 863 (webp 439). With Albert's Monitoring and drift card, images are 864 (webp 440). With Albert's What is MLOps card, images are 865 (webp 441). With the new AWS SageMaker deploy workflow image on Model serving on AWS, on branch `mlops/aws-hero` (preview, not shipped; the old SageMaker inference workflow image stays in the repo, no longer shown on the page), images are 866 (webp 442).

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
| 16 Dec 2026, 10:15 | [4ef5d12](https://github.com/AlbertProfe/wikiml/commit/4ef5d12){.external target="_blank"} | MLOps skeleton: 14 Draft articles and 3 Draft labs in five chapters; landing, Labs, Resources and sidebar regrouped; example ids renumbered to chapter units (Ex#OP04-1, Ex#OP05-1); Home MLOps card "20 pages · skeleton" | 257 | 30 |
| 16 Dec 2026, 10:44 | [32f32eb](https://github.com/AlbertProfe/wikiml/commit/32f32eb){.external target="_blank"} | MLOps wave 1, Foundations: What is MLOps and the ML life cycle (with Albert's life cycle image; on 16 Dec 2026, 14:02, on branch `mlops/image-fixes`, preview, not shipped, Albert's What is MLOps card became the hero, and the life cycle image moved into the body, in The ML life cycle section), Structuring ML code (with Brij Kishore Pandey's project structure image), Reproducibility; and images for 5 of the 7 moved pages: Problem framing, Data pipelines for ML, Feature stores, Training versus serving, Monitoring and drift | 260 | 27 |
| 16 Dec 2026, 11:20 | [a6aedbc](https://github.com/AlbertProfe/wikiml/commit/a6aedbc){.external target="_blank"} | MLOps wave 2, Experiments and versioning: Experiment tracking, Versioning data, code and models (with Albert's versioning image), Model registry (with Padicho's promotion flow image), and Lab#OP02-1; MLOps 101 feature engineering patterns image recompressed under 300 KB | 264 | 23 |
| 16 Dec 2026, 11:47 | [fbbd65e](https://github.com/AlbertProfe/wikiml/commit/fbbd65e){.external target="_blank"} | MLOps wave 3, Pipelines and automation: ML pipelines and orchestration, CI/CD/CT for machine learning, Testing ML systems, and Lab#OP03-1; images from albertprofe.dev on 3 of these pages | 268 | 19 |
| 16 Dec 2026, 12:36 | [87d351a](https://github.com/AlbertProfe/wikiml/commit/87d351a){.external target="_blank"} | MLOps wave 4, Serving and deployment: Packaging and containers for models, Deployment strategies, Model serving on AWS; images on all three pages; also heroes from Albert on Testing ML systems, Online and offline evaluation and LLM and RAG serving, so every moved page now has an image | 271 | 16 |
| 16 Dec 2026, 14:06 | [3f38ba6](https://github.com/AlbertProfe/wikiml/commit/3f38ba6){.external target="_blank"} | MLOps image fixes and wave 5: Albert's heroes on Reproducibility, What is MLOps and the ML life cycle, Monitoring and drift, Retraining and feedback loops, and Model governance, model cards and responsible operations; the life cycle and Model registry images cropped, with the originals kept; the Model serving on AWS hero with a title and the 5 steps; the 2 wave 5 articles, Retraining and feedback loops and Model governance, model cards and responsible operations | 273 | 14 |
| 16 Dec 2026, 14:21 | [81dc8f6](https://github.com/AlbertProfe/wikiml/commit/81dc8f6){.external target="_blank"} | Model serving on AWS: new SageMaker deploy workflow hero; old image kept, unreferenced | 273 | 14 |
| 16 Dec 2026, 18:51 | [e41b4d4](https://github.com/AlbertProfe/wikiml/commit/e41b4d4){.external target="_blank"} | Four new MLOps heroes by Albert: Training versus serving, Packaging and containers for models, Deployment strategies, and Experiment tracking; the old heroes moved into the body at 70% (Experiment tracking had no image before) | 273 | 14 |
| 16 Dec 2026, 21:06 | [1079741](https://github.com/AlbertProfe/wikiml/commit/1079741){.external target="_blank"} | New hero on Structuring ML code by Albert; the page had no hero, and its body image stays where it is | 273 | 14 |
| 20 Dec 2026, 10:21 | [2b2bd56](https://github.com/AlbertProfe/wikiml/commit/2b2bd56){.external target="_blank"} | Five new MLOps heroes by Albert: Training versus serving, Versioning data, code and models, Model registry, CI/CD/CT for machine learning, and ML pipelines and orchestration; the previous heroes moved into the body at 70% | 273 | 14 |
| 20 Dec 2026, 10:50 | [db558a6](https://github.com/AlbertProfe/wikiml/commit/db558a6){.external target="_blank"} | New article [Transformer playground](generative/transformer-playground.qmd), after Transformer by hand II: Polo Club Transformer Explainer (GPT-2 small live in the browser) with 7 screenshots, 2 runnable cells Ex#LL09-1 and Ex#LL09-2, the YouTube demo video, the CHI 2026 ACM paper, and links to the original repo and our fork AlbertProfe/transformer-explainer; Transformer by hand II links forward to it | 274 | 14 |
| 20 Dec 2026, 11:03 | [df203e4](https://github.com/AlbertProfe/wikiml/commit/df203e4){.external target="_blank"} | Model evaluation skeleton: chapters Classic metrics and validation (4 Draft placeholders plus Online and offline evaluation) and Evaluating LLMs and generative models (5 Draft placeholders, including The evolution of ML evaluation), Lab#EV01-1 and Lab#EV02-1 placeholders, new index, labs and resources pages | 272 | 27 |
| 20 Dec 2026, 11:15 | [26bf43b](https://github.com/AlbertProfe/wikiml/commit/26bf43b){.external target="_blank"} | Model evaluation wave 1: Classification metrics and the confusion matrix (Ex#EV02-1), ROC, PR curves and choosing a threshold (Ex#EV03-1), Regression metrics (Ex#EV04-1), Cross-validation and hyperparameter tuning (Ex#EV05-1), and Lab#EV01-1 Evaluate an imbalanced classifier (Lab#EV01-1, Ex#EV01-2, Ex#EV01-3); labs and index updated | 277 | 22 |
| 20 Dec 2026, 11:27 | [29096db](https://github.com/AlbertProfe/wikiml/commit/29096db){.external target="_blank"} | Model evaluation wave 2: Benchmarks and leaderboards (Ex#EV06-1), Text metrics (Ex#EV07-1), LLM-as-a-judge and human evaluation (Ex#EV08-1), RAG evaluation (Ex#EV09-1), and Lab#EV02-1 A tiny eval set for two prompts (Lab#EV02-1, Ex#EV02-2, Ex#EV02-3); labs page complete and index updated | 283 | 16 |
| 20 Dec 2026, 11:54 | [14d40be](https://github.com/AlbertProfe/wikiml/commit/14d40be){.external target="_blank"} | Model evaluation wave 3: [The evolution of ML evaluation](evaluation/evolution-of-ml-evaluation.qmd) (Ex#EV10-1), curated Resources, index polish, and clearer vertical Mermaid diagrams on four evaluation pages; Model evaluation complete | 285 | 14 |
| 20 Dec 2026, 12:33 | [28dd918](https://github.com/AlbertProfe/wikiml/commit/28dd918){.external target="_blank"} | Clearer Mermaid diagrams on 39 pages in RAG and agents (5), AI for developers (1), MLOps (3) and System Design (30): vertical layouts, arrow labels moved into boxes, no numbered labels, no htmlLabels false | 285 | 14 |
| 20 Dec 2026, 12:54 | [46695b2](https://github.com/AlbertProfe/wikiml/commit/46695b2){.external target="_blank"} | Clearer Mermaid diagrams on 13 more pages in Foundations (1), Data (9), Classic ML (1) and LLMs (2): vertical layouts, arrow labels moved into boxes, no numbered labels, no htmlLabels false | 285 | 14 |

# Pending

## MLOps plan and waves

Plan: `MLOPS-PLAN.md` in the team notes, answered by Albert on 16 Dec 2026, 10:05. The skeleton was shipped on 16 Dec 2026, 10:23. Wave 1 was shipped on 16 Dec 2026. Wave 2 was shipped on 16 Dec 2026. Wave 3 was shipped on 16 Dec 2026. Wave 4 was shipped on 16 Dec 2026. The wave 5 articles were shipped on 16 Dec 2026.

| Step | Contents | Status |
|---|---|---|
| Skeleton | 14 Draft articles and 3 Draft labs in five chapters; landing, Labs, Resources and sidebar regrouped; example ids renumbered to chapter units | Shipped 16 Dec 2026, 10:23, master 4ef5d12 |
| Wave 1 | Foundations: [What is MLOps and the ML life cycle](mlops/what-is-mlops.qmd), [Structuring ML code](mlops/structuring-ml-code.qmd), [Reproducibility](mlops/reproducibility.qmd); landing note updated | Shipped 16 Dec 2026 |
| Wave 2 | Experiments and versioning: [Experiment tracking](mlops/experiment-tracking.qmd), [Versioning data, code and models](mlops/versioning-data-code-models.qmd), [Model registry](mlops/model-registry.qmd), and [Lab#OP02-1](mlops/op02-1.qmd) | Shipped 16 Dec 2026 |
| Wave 3 | Pipelines and automation: [ML pipelines and orchestration](mlops/ml-pipelines-and-orchestration.qmd), [CI/CD/CT for machine learning](mlops/ci-cd-ct.qmd), [Testing ML systems](mlops/testing-ml-systems.qmd), and [Lab#OP03-1](mlops/op03-1.qmd); images from albertprofe.dev on 3 pages: heroes on ML pipelines and orchestration, CI/CD/CT and Lab#OP03-1, and the Jenkinsfile in the margin of CI/CD/CT; Testing ML systems had no image yet, and got a hero image from Albert on the wave 4 branch | Shipped 16 Dec 2026 |
| Wave 4 | Serving and deployment: [Packaging and containers for models](mlops/packaging-and-containers.qmd), [Deployment strategies](mlops/deployment-strategies.qmd), [Model serving on AWS](mlops/model-serving-on-aws.qmd); images on all three pages: a hero from albertprofe.dev on Packaging and containers, a ByteByteGo hero on Deployment strategies, and on Model serving on AWS a hero from AWS (the SageMaker inference workflow) with the Amazon Bedrock and Amazon SageMaker AI banner from AWS in the body; also a hero from Albert on Testing ML systems (wave 3), and heroes from Albert on Online and offline evaluation and LLM and RAG serving, so every moved page now has an image | Shipped 16 Dec 2026 |
| Wave 5 | Monitoring and operations: [Retraining and feedback loops](mlops/retraining-and-feedback-loops.qmd) (Ex#OP05-2), [Model governance, model cards and responsible operations](mlops/model-governance-and-model-cards.qmd) (Ex#OP05-3), each with a hero card from Albert Profe; and [Lab#OP05-1](mlops/op05-1.qmd); Resources completed; cross-link pass | The 2 articles were shipped on 16 Dec 2026. Lab#OP05-1, Resources and the cross-link pass are still planned |
| Later | The evolution of MLOps, story article | Later, Albert 16 Dec 2026, 10:05 |

**Image fixes, 16 Dec 2026, 13:29 (Albert):** on branch `mlops/image-fixes`, preview for review, not shipped. A hero from Albert Profe on [Reproducibility](mlops/reproducibility.qmd). The life cycle image on [What is MLOps and the ML life cycle](mlops/what-is-mlops.qmd) trimmed to the diagram. The promotion flow image on [Model registry](mlops/model-registry.qmd) with the baked-in credit cropped out and the white space trimmed; the originals are kept as `*_orig.webp`. On [Model serving on AWS](mlops/model-serving-on-aws.qmd), the hero gets the title "From model artifacts to a live endpoint" and a numbered list of the 5 steps in two columns.

## Drafts still pending (14)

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
| MLOps | [MLOps: Labs](mlops/labs.qmd) | Draft index, skeleton |
| MLOps | [Lab#OP05-1: A model life cycle end to end](mlops/op05-1.qmd) | Draft, skeleton |

## Pages with no images (0)

These pages were shipped on 16 Dec 2026 without images. Albert asked to be reminded. On 16 Dec 2026, 10:25, Albert sent images for five of them (shipped on 16 Dec 2026); two still have none. On 16 Dec 2026, 12:25 and 12:28, Albert sent images for Online and offline evaluation and LLM and RAG serving, added on the MLOps wave 4 branch. Every moved page now has an image.

| Section | Page | Status |
|---|---|---|

## Done: images added to moved pages (5)

| Section | Page | Images |
|---|---|---|
| Foundations | [Problem framing](foundations/problem-framing.qmd) | Hero: the ML workflow, from cubevic's Problem Framing notes |
| Data | [Data pipelines for ML](bigdata/ml-data-pipelines.qmd) | Hero: production ML pipeline, from JFrog |
| Data | [Feature stores](bigdata/feature-stores.qmd) | Hero: offline and online architecture; body: Feast streaming feature views, both from The Data Lakehouse Hub |
| MLOps | [Training versus serving](mlops/training-versus-serving.qmd) | Hero: MLOps 101 key components; body: feature engineering patterns, both from AI in Practice |
| MLOps | [Monitoring and drift](mlops/monitoring-and-drift.qmd) | Hero: Albert Profe's Monitoring and drift card (branch `mlops/image-fixes`, preview, not shipped); the MLOps 101 training-serving skew infographic from AI in Practice moved into the body, after What can go wrong |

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
| Publish script: the sister wiki (albertprofe.dev) has `wiki.sh`, one deterministic render/publish workflow; the ML wiki has none and publishes with `quarto publish` directly | Open, not decided | Publishing |
| Replace `.fig-on-white` in sections other than System Design | Open, not decided | Still used on 37 pages (108 uses): AI for developers: [The agentic loop](aidev/agentic-loop.qmd) (1), [Agentic Programming](aidev/agentic-programming.qmd) (1), [The evolution of agentic programming](aidev/evolution-of-agentic-programming.qmd) (1), [Spring AI](aidev/spring-ai.qmd) (2); Deep Learning: [Lab#DL01-4: From neuron to MLP and training](deep/dl01-4-from-neuron-to-mlp.qmd) (1), [Generative adversarial networks](deep/gans.qmd) (1), [Training vs Inference](deep/training-vs-inference.qmd) (5); Foundations: [Calculus essentials](foundations/maths/maths-calculus.qmd) (1), [Linear algebra essentials](foundations/maths/maths-linear-algebra.qmd) (1), [Optimization essentials](foundations/maths/maths-optimization.qmd) (1), [Self-attention: the maths, step by step](foundations/maths/maths-self-attention.qmd) (1), [ML math symbols, explained easy](foundations/maths/maths-symbols.qmd) (2); LLMs and Transformers: [Attention Is All You Need](generative/attention-is-all-you-need.qmd) (2), [Embeddings](generative/embeddings.qmd) (7), [The Transformer](generative/generative-transformer.qmd) (2), [Language model architecture](generative/language-model-architecture.qmd) (3), [Language model inference](generative/language-model-inference.qmd) (4), [Language model training](generative/language-model-training.qmd) (5), [LLMs: Inference](generative/llm-inference.qmd) (2), [Amazon Ergo (1.1T-A55B)](generative/model-amazon-ergo.qmd) (1), [DeepSeek-V3 (671B-A37B)](generative/model-deepseek-v3.qmd) (1), [Inkling 2 Mini (26.4B)](generative/model-inkling-2-mini.qmd) (1), [Qwen4 (35B-A3B)](generative/model-qwen4-35b-a3b.qmd) (4), [Tokenization](generative/tokenization-and-embeddings.qmd) (3), [Transformer by hand II](generative/transformer-by-hand-2.qmd) (2), [Transformer by hand](generative/transformer-by-hand.qmd) (2), [What is a language model?](generative/what-is-a-language-model.qmd) (4); RAG and agents: [Agent architectures](rag/agent-architectures.qmd) (7), [Key challenges in building agents](rag/agent-challenges.qmd) (6), [Agentic RAG](rag/agentic-rag.qmd) (3), [Compound AI systems](rag/compound-ai-systems.qmd) (4), [History of agents](rag/history-of-agents.qmd) (6), [LLMs for agents](rag/llms-for-agents.qmd) (5), [Failure modes of RAG](rag/rag-failure-modes.qmd) (1), [Indexing for RAG](rag/rag-indexing.qmd) (6), [Retrievers for RAG](rag/rag-retrieval.qmd) (5), [Why RAG](rag/why-rag.qmd) (4) |

# Reminders

| Reminder | Since | Shown |
|---|---|---|
| Every moved page now has an image: Albert sent images for Online and offline evaluation and LLM and RAG serving on 16 Dec 2026, added on the MLOps wave 4 branch (the other 5 got images, shipped 16 Dec 2026). | 16 Dec 2026, 07:57 | On every stats pages count |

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
