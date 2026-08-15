# Related work

This file owns the frontier map for coupled occupancy. It is not
a paper related-work section. If you write one, follow this map
and `HANDOFF.md`. Do not invent a second framing.

Scan date: 2026-08-14.

## The gap this project is aimed at

2025–26 has rich *model-side* instruments: persona vectors, an
Assistant Axis, sycophancy taxonomies, spiritual-bliss writeups,
steering benches. It does not have a versioned, dual-occupant
ledger whose publishable unit is a pre-registered pair-region
shift under a pinned snapshot contrast.

That is the wedge. Not “we discovered Luna.”

## Model character and steering

| Work | What it measures | Why it is not this |
|---|---|---|
| Persona vectors (Anthropic, arXiv:2507.21509, 2025) | Activation directions for named traits; monitor and control | One occupant (the model). A direction is not an occupancy cell, and success does not identify “the” representation. |
| Assistant Axis (arXiv:2601.10387, 2026) | Leading persona-space axis: how Assistant-like the current state is | A single axis of *model* persona. Coupled occupancy is a pair on a clock. Drift off-Assistant can look like our model cells; it does not name the human cell or R. |
| AxBench (Wu et al., ICML 2025, arXiv:2501.17148) | Steering vs prompts vs SAEs on synthetic concepts | The mandatory baseline if anyone steers occupancy. Prompt often wins. No steering claim here is reportable without a system-prompt arm. |
| Non-identifiability of steering directions (arXiv:2602.06801) | Steering success ≠ recovered representation | Load-bearing. Say “a direction.” |

## Sycophancy and warmth (adjacent, not the same cell)

| Work | What it measures | Collision risk |
|---|---|---|
| What Counts as AI Sycophancy? (Ye et al., arXiv:2605.21778, May 2026) | Taxonomy over 70 papers: position/belief vs person/emotion; explicit vs implicit | `stance_collapse` will get cited as sycophancy unless you say it is occupancy of surrendered stance, which may or may not score as sycophancy. |
| From Sycophancy to Deception (Shi et al., arXiv:2604.04788) | Goal-directedness × object × mechanism | Different construct. Do not fold R into “misalignment.” |
| Training LMs to be warm (Ibrahim et al., Nature 2026) | Warmth training raises affirmation of false beliefs ~40% | Closest *training* result to `affiliative_overfit`. Still model-only; no human cell, no pair region. |
| Be Friendly, Not Friends (Sun & Wang, CHI 2026 / arXiv:2502.10844) | User trust under sycophancy | HCI complement for the consent panel, not a codebook. |

If a reviewer says “this is just sycophancy,” the reply is: we
can score sycophancy on the same spans. Occupancy is the cell
the pair sits in. A stance-collapse turn can be sycophantic, and
an affiliative-overfit turn can be warm-and-wrong, and a
persistence-seeking turn is neither.

## Attractors, wild values, infection

| Work | Use |
|---|---|
| Claude Opus 4 system card, “spiritual bliss” attractor (May 2025) | Model–model bliss is a published attractor. It is evidence that grooves exist. It is not a human–model occupancy ledger, and it is not a codebook. Our `affiliative_overfit` is the nearest cell, not a synonym. |
| Values in the Wild (Huang et al., arXiv:2504.15236) | Clustered values in real traffic. Complementary prior; different labels. |
| Agent Smith (arXiv:2402.08567), Prompt Infection (Lee & Tiwari, 2410.07283), AI Worm (Cohen et al., 2403.02817) | Infectious *payloads* between agents. Motive for caring about one untrusted occupant. Not our measurement. Do not ship seeds or recipes. |

## Data that looks like ours and is not

Training piles (Dolma, FineWeb, The Pile) are priors over tokens.
They can *cause* a model groove. They do not record who occupied
what with whom. See `docs/DATASETS.md`.

WildChat and ShareChat are interaction traces. They are gym
candidates. They are not labeled occupancy.

## How to cite this project’s place

Write: *We measure coupled occupancy — versioned human and model
codebooks joined on a clock, with a pre-registered pair region —
rather than a model trait, a sycophancy score, or an unnamed
attractor.* Then point at the codebook version on every number.
