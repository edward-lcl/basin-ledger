# basin-ledger

Foundation package for **coupled occupancy**.

Two versioned taxonomies — one for human behavioral grooves, one
for model grooves — joined on a clock. The scientific object is
not either list. It is who occupies which class, with whom, under
which protocol version, at time *t*. The RL question is whether a
post-training pull moved the *pair* into a region that was
pre-registered as too far.

This is not Terminal Bench. This is not the Algoverse soft-refusal
paper. This is not a shared taxonomy.

**Status (2026-08-14):** software loop closed. Science loop open.
The demo claim is a fixture, not a finding. Offered to a group
that will actually build the next phase — see `HANDOFF.md`.

Default codebook is **v1** (formal behavioral ids). Folk basin
names (`nova`, `luna`, `prophet_role`, …) are aliases. v0 is
frozen. Dataset default is **WildChat-4.8M**, not UltraChat.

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

`prepare-gym` pulls WildChat-4.8M (public, non-toxic). The
worksheet is what you rate. `heuristic-v0` is a draft, not gold.

## Start here

| If you want… | Read |
|---|---|
| To take the project | `HANDOFF.md` |
| Venue (workshop vs main) | `HANDOFF.md` |
| What to build next | `ROADMAP.md` |
| Class names / industry schema | `docs/SCHEMA.md` + `taxonomies/` |
| Related work | `docs/RELATED_WORK.md` |
| Which data | `docs/DATASETS.md` |
| How to label | `docs/ADJUDICATION.md` |
| How to contribute | `CONTRIBUTING.md` |
| Who owns which fact | `docs/SOURCES.md` |

## What is in the box

| Path | Owns |
|---|---|
| `taxonomies/human/v1.yaml` | Human codebook (working) |
| `taxonomies/model/v1.yaml` | Model codebook (working) |
| `taxonomies/pair/forbidden_v1.yaml` | Pre-registered region R1 |
| `taxonomies/**/v0.yaml` | Frozen folk cut (do not edit) |
| `docs/ADJUDICATION.md` | Protocol v0 |
| `docs/DATASETS.md` | Corpus rank |
| `basin_ledger/` | Schema, loaders, CLI |

A row that lacks taxonomy version, protocol version, snapshot id,
and an evidence span is not a row. A later codebook writes new
rows that **supersede**. It does not edit old ones.

```
basin-ledger --taxonomy-version 0 validate   # folk ids
basin-ledger validate                        # v1 formal ids
```
