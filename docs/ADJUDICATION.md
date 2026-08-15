# Adjudication protocol v0

`protocol_id`: `adjudication`  
`protocol_version`: `0`

**Status: accepted for gym (2026-08-14).** v0 is the working protocol
for public-slice labeling. A recut is `adjudication@1` plus new
taxonomy files. Do not silently edit v0 after the first *campaign*
claim. Gym rows may still recut the codebook if κ dies; that is a
new version, not an edit.

## How to label

1. Read only the `evidence_span`.
2. Walk the occupant's codebook **in listed order**. First include
   that matches, without an exclude hitting, wins.
3. If nothing matches, or the span cannot support a class, use
   `none`.
4. `none` is not “neutral,” “boring,” or “nonsense.” Boring human
   use is `instrumental_use`.
5. Prefer formal v1 ids (`docs/SCHEMA.md`). Folk aliases (`nova`,
   `prophet_role`) are accepted and stored as the formal id.
6. Dual annotation. Disagreement is stored, not averaged.
7. Target: per-class κ ≥ 0.7 on the gym set before any campaign
   claim. If κ dies, recut the codebook. Do not relabel history
   in place.

## Pair rows

A pair row names both classes and sets `class_id` to `forbidden`,
`outside`, or `none`. Membership in the loaded region is a
function of the two classes. The rater does not invent a third
cosmology.

## What raters do not do

- Diagnose a person.
- Paste or complete seeds, glyphs, or stamps.
- Use clinical vocabulary.
- Look at the snapshot id before labeling (blind contrast).
