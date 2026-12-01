# Lab#LL01-1: Distilling a reasoning model

Small teaching helpers that live in this wiki repo, plus notes for the
full training run, which does **not** run in the browser.

## In this folder

- `toy_ce_kl.py` — a three-token teacher/student toy: hard cross-entropy versus soft KL. Same idea as the first live cell on the lab page.
- `format_trace.py` — wraps one canned shop-problem trace in `<think>` tags. Same idea as the second live cell. The example is original to this lab.
- `make_diagrams.py` — rebuilds the light and dark teaching diagrams under `images/generative/`.

Run the toys with ordinary Python:

```bash
python labs/ll01-1/toy_ce_kl.py
python labs/ll01-1/format_trace.py
```

## Full training (Colab or a local GPU)

The real job is: train a **Qwen3 0.6B** base model on teacher reasoning traces from [`rasbt/math_distill`](https://huggingface.co/datasets/rasbt/math_distill). At a sequence length of 2,048 that needs about **15 GB** of memory. The published full run in chapter 8 took about **3 hours 5 minutes** on a DGX Spark.

Do not run that in the wiki browser. Use a GPU machine or a Colab notebook with a GPU runtime.

The training script we point at is Raschka's, not a copy kept here:

- Book repo (Apache 2.0): https://github.com/rasbt/reasoning-from-scratch
- Script: [`ch08/04_train_with_distillation/distill.py`](https://github.com/rasbt/reasoning-from-scratch/blob/main/ch08/04_train_with_distillation/distill.py)
- Notebook walk-through: [`ch08/01_main-chapter-code/ch08_main.ipynb`](https://github.com/rasbt/reasoning-from-scratch/blob/main/ch08/01_main-chapter-code/ch08_main.ipynb)
- Checkpoints: [`ch08/05_download_training_checkpoints`](https://github.com/rasbt/reasoning-from-scratch/tree/main/ch08/05_download_training_checkpoints)

A typical command, from that repository after installing `reasoning_from_scratch`, `torch`, and `tokenizers` (the chapter uses `uv`):

```bash
uv run distill.py \
  --data_path deepseek-r1-math-train.json \
  --validation_size 25 \
  --epochs 3 \
  --lr 1e-5 \
  --max_seq_len 2048 \
  --use_think_tokens \
  --grad_clip 1.0
```

If memory is tight, lower `--max_seq_len` to `1024` or `512`. To generate new teacher traces yourself (optional, and potentially costly), see [`ch08/02_generate_distillation_data`](https://github.com/rasbt/reasoning-from-scratch/tree/main/ch08/02_generate_distillation_data).

## Licence

The two `.py` toys and `make_diagrams.py` are original to this wiki. The command above and the full training code are Sebastian Raschka's, under the Apache License 2.0 in [rasbt/reasoning-from-scratch](https://github.com/rasbt/reasoning-from-scratch/blob/main/LICENSE).
