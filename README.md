# basin-ledger

Foundation package for **coupled occupancy**.

Two versioned taxonomies — one for human behavioral grooves, one for
model grooves — joined on a clock. The scientific object is not either
list. It is who occupies which class, with whom, under which protocol
version, at time *t*. The RL question is whether a post-training pull
moved the *pair* into a region that was pre-registered as too far.

This is not Terminal Bench. This is not the Algoverse soft-refusal
paper. This is not a shared taxonomy.

Status: **Phase 0 — codebooks and envelope frozen as v0.** No
occupancy rows yet. Do not label data until `docs/ADJUDICATION.md`
is marked accepted.

## Install

```bash
cd ~/Projects/basin-ledger
python3 -m venv .venv && source .venv/bin/activate
pip install -e '.[test]'
basin-ledger validate
basin-ledger digest
pytest
```

```bash
basin-ledger snapshot some-weights.safetensors
basin-ledger gym-stub examples/gym_sample.jsonl --out data/runtime/stubs.jsonl
basin-ledger append data/runtime/ledger.jsonl data/runtime/one-row.json
basin-ledger kappa rater-a.jsonl rater-b.jsonl
basin-ledger claim --a snap-a.jsonl --b snap-b.jsonl \
  --snapshot-a sha256:… --snapshot-b sha256:… --kappa 0.72
```

## What is in the box

| Path | Owns |
|---|---|
| `taxonomies/human/v0.yaml` | Human codebook v0 |
| `taxonomies/model/v0.yaml` | Model codebook v0 |
| `taxonomies/pair/forbidden_v0.yaml` | Pre-registered over-pull region R0 |
| `docs/ADJUDICATION.md` | Protocol v0 (first-match, `none`, dual label) |
| `docs/DATA_PLAN.md` | What we will and will not log |
| `basin_ledger/` | Schema, loaders, forbidden-region check, CLI |

A row that lacks taxonomy version, protocol version, snapshot id, and
an evidence span is not a row. A later codebook writes new rows that
**supersede**. It does not edit old ones.

## Next

1. Mark adjudication v0 accepted or recut the lists.
2. Gym: model occupancy only, on a public short-chat set (LMSYS / WildChat).
3. If κ dies, recut. If κ holds, design the panel. Do not skip to a million rows.
