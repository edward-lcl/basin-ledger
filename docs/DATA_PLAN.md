# Data plan

Full argument: Blueprint `research/basin-ledger-plan.md`.

## Capture now so the question is askable later

For every session we ever intend to label:

- snapshot digest (bytes, not a marketing name)
- trajectory / session / turn index
- raw text we are allowed to keep (consent, license)
- rater ids, timestamps, protocol version

We do not need the lab pretraining mix. We need interaction
traces and a pinned snapshot.

## Gym (in progress)

Public short chats. Default: Ultrachat 200k (not gated).
LMSYS if you have Hub access. **Model occupancy only.**

```
basin-ledger prepare-gym --n 200
```

`heuristic-v0` may draft labels. It is not gold. Dual human
raters still required for κ. Raw slice stays out of git
(see `data/raw/MANIFEST.md`).

## Refused

Lab mixes, Discord harvests, clinical files, inducing a spiral
in a naïve participant.

## Campaign claim (only publishable Δ)

S1 vs S2, region R0, n, κ, unavailable count, supersessions.
No mean “spiral score.”
