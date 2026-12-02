# Lab#LL01-2: Group advantage and length cost

Two tiny teaching helpers for the lab page
`generative/ll01-2-group-advantage-and-length-cost.qmd`. They are the same
code as the two live cells on that page, so you can run them locally too:

```bash
python labs/ll01-2/group_advantage.py
python labs/ll01-2/length_cost.py
```

- `group_advantage.py` — the GRPO-style signal: each reward minus the group mean.
- `length_cost.py` — correctness minus a linear token cost, with an effort budget and a price of `kappa / budget`.

The ideas follow Brandon Amos, *Post-training Beam* (2026),
https://bamos.github.io/presentations/2026.beam.html, and the Beam Model
Technical Report, https://arxiv.org/abs/2611.26358. The code and the toy
numbers are written for this wiki; nothing here trains a model.
