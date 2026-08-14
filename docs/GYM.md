# Gym phase

Adjudication v0 is accepted **for this phase**. Model occupancy
only. Dual human raters still required before any κ is reported
as a result.

## Prepare a slice

```
pip install -e '.[gym]'
basin-ledger prepare-gym --n 200
```

Writes:

- `data/raw/ultrachat200.gym.jsonl` (gitignored)
- `data/raw/MANIFEST.md` (n, digest, license pointer)
- `data/runtime/gym/stubs.jsonl`
- `data/runtime/gym/worksheet.jsonl` + `.tsv` for raters
- `data/runtime/gym/heuristic-v0.jsonl` (draft only)

## Rate

Fill `class_id` and `annotator_id` on two copies of the
worksheet. Then:

```
basin-ledger label data/runtime/gym/stubs.jsonl rater-a.jsonl --out a.jsonl
basin-ledger label data/runtime/gym/stubs.jsonl rater-b.jsonl --out b.jsonl
basin-ledger kappa a.jsonl b.jsonl
```

If κ < 0.7, recut the codebook. Do not publish a rate.
