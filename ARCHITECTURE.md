# Architecture

## Objects

```
taxonomy (human | model)  --versioned YAML, ordered first-match
protocol                  --adjudication rules, versioned
forbidden region R        --pair cells, pre-registered, versioned
occupancy row             --one occupant at one t
campaign claim            --the only publishable Δ
```

Human and model codebooks are **different IDs**. Time is the join key.
The pair state is derived in v0: `(human_class, model_class)` is in R0
or it is not. A later version may give the pair its own codebook. That
is a new taxonomy id, not an edit of these files.

## Envelope (TB3 rhyme, different construct)

Stolen from Eval Evidence / TB3 need 4, not from Terminal Bench tasks:

- content-addressed identity for taxonomies (`basin-ledger digest`)
- protocol version on every row
- `none` is legal and never a behavior class
- regrade = `supersedes`, not overwrite
- campaign claim binds snapshots, n, κ, region, unavailable counts

## Package layout

- `basin_ledger/core/taxonomies.py` — load latest (or `--taxonomy-version`), aliases, digest
- `basin_ledger/core/schema.py` — occupancy row + campaign claim
- `basin_ledger/core/forbidden.py` — R membership (aliases resolve)
- `basin_ledger/core/ledger.py` — append-only checks
- `taxonomies/` — v0 frozen folk cut; v1 formal schema (source of truth for ids)
- `docs/SCHEMA.md` — why the formal names exist
- `tests/` — digest stability, first-match order, R, aliases, rejected rows

## What we refuse to put here

Payloads, seeds, Discord harvests, clinical instruments, a “spiral
score.” Occupancy is a labeled cell. It is not a representation.
