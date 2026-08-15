# basin-ledger — agent instructions

Coupled occupancy ledger. Not Terminal Bench. Not the Algoverse
soft-refusal paper. Not a shared taxonomy.

## Before you write a fact

Read `docs/SOURCES.md`. If a file owns the fact, link it. Do not
restate class lists, venue, or dataset rank. Those owners are
`taxonomies/`, `HANDOFF.md`, `docs/DATASETS.md`.

## Non-negotiables

1. Do not edit `taxonomies/**/v0.yaml`. Recut = new version.
2. Default codebook is latest (v1 formal ids). Folk names are
   aliases. Store formal ids.
3. `none` is extraction failure. Never fold it into a class.
4. The demo claim is a fixture. Do not publish it as a finding.
5. UltraChat is plumbing. WildChat-4.8M is the default gym.
   Training piles are not occupancy data.
6. No seeds, stamps, payloads, Discord harvests, clinical
   instruments, or inducing a spiral.
7. If you steer: open-weight only; assert shape `(n_layers,
   d_model)`; say “a direction.”
8. Venue: workshop instrument until `ROADMAP.md` main-track bar.

New docs claim a row in `docs/SOURCES.md` or they do not get made.
