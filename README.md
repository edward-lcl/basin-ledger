# basin-ledger

Foundation package for **coupled occupancy**.

Two versioned taxonomies — one for human behavioral grooves, one for
model grooves — joined on a clock. The scientific object is not either
list. It is who occupies which class, with whom, under which protocol
version, at time *t*. The RL question is whether a post-training pull
moved the *pair* into a region that was pre-registered as too far.

This is not Terminal Bench. This is not the Algoverse soft-refusal
paper. This is not a shared taxonomy.

Status: **Phase 0 loop is closed in software.** Codebooks, envelope,
gym → label → pair → κ → claim all run. The example claim is a
fixture, not a finding. Do not publish a Δ until adjudication v0
is accepted and κ holds on a real gym slice.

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
basin-ledger demo
pip install -e '.[gym]'
basin-ledger prepare-gym --n 200
```

See `docs/LOOP.md` and `docs/GYM.md`. The gym worksheet is what you
rate. `heuristic-v0` is a draft, not gold.

See `docs/LOOP.md`.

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

## Next (science, not software)

1. Accept or recut adjudication v0.
2. Label a real public gym slice. If κ dies, recut.
3. Design the consent panel. Do not skip to a million rows.
