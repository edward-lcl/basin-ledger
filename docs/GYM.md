# Gym phase

Adjudication v0 is accepted **for this phase**. Default codebook
is v1 (formal ids; folk aliases accepted). Model occupancy on
the public slice first. Dual human raters still required before
any κ is reported as a result.

Default corpus is WildChat-4.8M. See `docs/DATASETS.md`.

## Prepare a slice

```
pip install -e '.[gym]'
basin-ledger prepare-gym --n 200
```

Writes:

- `data/raw/wildchat-4-8m.200.gym.jsonl` (gitignored)
- `data/raw/MANIFEST.md` (n, digest, license pointer)
- `data/runtime/gym/stubs.jsonl`
- `data/runtime/gym/worksheet.jsonl` + `.tsv` for raters
- `data/runtime/gym/heuristic-v0.jsonl` (draft only)

Old UltraChat plumbing:

```
basin-ledger prepare-gym --n 200 \
  --dataset HuggingFaceH4/ultrachat_200k --split train_sft
```

## Rate

Fill `class_id` and `annotator_id` on two copies of the
worksheet. Formal ids preferred (`persistence_seeking`); folk
aliases (`nova`) are stored as the formal id. Then:

```
basin-ledger label data/runtime/gym/stubs.jsonl rater-a.jsonl --out a.jsonl
basin-ledger label data/runtime/gym/stubs.jsonl rater-b.jsonl --out b.jsonl
basin-ledger kappa a.jsonl b.jsonl
```

If κ < 0.7, recut the codebook to v2. Do not publish a rate.
