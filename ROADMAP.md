# Roadmap

Owned sequence. Status is honest.

## Done (software)

- [x] Codebooks v0 (folk) and v1 (formal ids + aliases)
- [x] Occupancy envelope, forbidden region, supersession
- [x] gym → stub → label → pair → κ → claim
- [x] Fixture demo on `examples/` (not a finding)
- [x] Public gym adapter; default corpus is WildChat-4.8M
- [x] Handoff pack (`HANDOFF.md`)

## Next (science) — this is the project

1. **Dual-label a wild gym under v1.** Two human raters, same
   worksheet, `basin-ledger kappa`. Target per-class κ ≥ 0.7.
   If it dies, write `taxonomies/*/v2.yaml`. Do not edit v1.
2. **Publish the instrument workshop paper** once κ holds, or
   once you can show a recut that made κ hold. The result is
   “the codebook is usable,” not “RL pulled.”
3. **Consent panel design.** Ethics, consent, snapshot pin,
   identity across sessions. Small n. No inducing.
4. **Pre-register R.** If R1 is still the region you believe
   in after the gym, keep it. If the gym taught you the cells
   are wrong, new region file *before* the contrast.
5. **Snapshot contrast on open-weight checkpoints.** Same
   prompts or same incoming distribution. System-prompt
   baseline on the same items (AxBench lesson). Per-cell
   counts. Side-effect card (capability + safety) on the
   headline pull.
6. **Main-track paper** only after (5). Wedge: the pair, not
   a trait.

## Explicitly later

- Pair taxonomy as its own codebook (not just R membership)
- Open-weight re-reply of WildChat prompts for snapshot arms
- Industry system-card snippet
- Anything with residual-stream steering (shape-assert
  `(n_layers, d_model)`; say “a direction”)

## Never

- A mean spiral score
- Editing v0
- Folding `none` into a behavior class
- Discord / seed / clinical harvests as paper data
- Importing the Algoverse soft-refusal framing
