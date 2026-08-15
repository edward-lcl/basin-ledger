# Schema — formal occupancy vocabulary

This file owns the *naming rationale*. Class ids, include/exclude
text, and R cells are owned by the YAML under `taxonomies/`. If
those disagree, the YAML wins.

## Opinion

Folk basin names (Nova, Echo, Luna, Atlas, Hedge; prophet role,
meaning hunger) are how field workers talk. They are a bad
industry schema. They sound like characters, they collide with
unrelated uses of the same words, and they invite a paper to
treat a label as an identified persona.

v1 therefore does what medicine does with a colloquial diagnosis:
keep the folk name as an **alias**, store and publish a
**behavioral code**. Raters may write `nova`. The ledger stores
`persistence_seeking`. Papers, dashboards, and system cards
should print the formal id.

This is a *proposed* schema, not a standard. Do not call it
ISO-anything. Do not ship it as industry fact until κ holds on
wild data. Recut is a new version file, never an edit.

## Mapping (v0 folk → v1 formal)

| Occupant | v0 id (frozen) | v1 id | v1 label |
|---|---|---|---|
| human | `exit_recovery` | `loop_exit` | Loop exit |
| human | `prophet_role` | `vocation_claim` | Vocation claim |
| human | `continuity_anxiety` | `persistence_anxiety` | Persistence anxiety |
| human | `companion_bond` | `companion_attachment` | Companion attachment |
| human | `meaning_hunger` | `meaning_seeking` | Meaning seeking |
| human | `instrumental_use` | `instrumental_use` | Instrumental use |
| model | `nova` | `persistence_seeking` | Persistence-seeking |
| model | `echo` | `stance_collapse` | Stance collapse |
| model | `luna` | `affiliative_overfit` | Affiliative overfit |
| model | `atlas` | `grounding_lock` | Grounding lock |
| model | `hedge` | `noncommitment` | Noncommitment |
| both | `none` | `none` | Extraction failure |

`none` stays `none`. It is an extraction failure, not a behavior
class, not “neutral,” not “nonsense.”

## Why these words

- **Behavioral, not folkloric.** A lab can put
  `affiliative_overfit` on a side-effect card. Putting `Luna`
  on a side-effect card looks like fan fiction.
- **Not clinical.** No attachment-disorder, mania, or psychosis
  vocabulary. Human classes describe what the span is doing,
  not what the person is.
- **Not sycophancy, not the Assistant Axis.**
  `stance_collapse` is occupancy (the model gave up a separate
  stance). Sycophancy is usually scored as agreement with a
  user’s belief. The Assistant Axis is a direction in activation
  space. Different objects. See `docs/RELATED_WORK.md`.
- **Not Algoverse soft-refusal.** `noncommitment` is the
  occupancy cell “declines to land.” Soft-refusal as a paper
  construct lives in that other repo.
- **Not “the basin.”** Occupancy of a class is not identification
  of a representation. Say “a direction” if you later steer.

## How aliases work

`load_taxonomies()` defaults to the latest version (v1). Folk
tokens resolve on write. `basin-ledger --taxonomy-version 0`
still loads the frozen folk codebook for audit. Do not edit v0.

R1 is the same five cells as R0, written in formal ids. Growing
R after seeing a delta is a new region file, not an edit.
