# Datasets

This file owns corpus choice. `docs/DATA_PLAN.md` owns what a
row must log. If they disagree on *which pile to pull*, this
file wins.

## The scientific population

Occupancy is an interaction process. The measurement set is
**traces with a human, a model snapshot, and time**. It is not
the pretraining mix, and it is not synthetic SFT written to look
like chat.

Two clocks, two corpora:

- **Pretraining mix** — why a groove can exist in a small model
  with an old cutoff. Labs’ mixes are secret. Public
  reconstructions do not give pair occupancy.
- **Interaction traces** — who occupied which cell with whom.
  This is the ledger’s data.

## Ranking for a gym (2026-08-14)

| Rank | Corpus | Why | Status |
|---|---|---|---|
| 0 | Consent panel you run | Gold. Identity across sessions, snapshot pinned, consent real. | Not started. Do not skip to a million rows. |
| 1 | LMSYS-Chat-1M | In-the-wild, multi-model, research standard. | Gated. Use if you have Hub access: `--dataset lmsys/lmsys-chat-1m`. |
| 2 | **WildChat-4.8M** (allenai, non-toxic) | Real ChatGPT users, consent via a free bot, public, through 2025-07-31. 3.2M non-toxic conversations. | **Default gym.** `allenai/WildChat-4.8M`, split `train`. Adapter smoke 2026-08-14: n=3, 0 skipped. Full toxic sibling is gated — we do not need it for occupancy. |
| 3 | ShareChat (Yan et al., arXiv:2512.17843; `tucnguyen/ShareChat`) | Multi-platform (ChatGPT, Claude, Gemini, Grok, Perplexity), Apr 2023–Oct 2025, native affordances. | Good contrast set. Selection-biased: people share URLs they want seen. |
| — | UltraChat 200k (`HuggingFaceH4/ultrachat_200k`) | Synthetic SFT. Fine for plumbing. | **Wrong population.** The 2026-08-14 n=200 slice is an adapter test, not a finding. Do not put its heuristic rates in a paper. |

WildChat is not innocent. Hicke et al. (arXiv:2605.29018, May
2026) argue it is skewed toward power users and API-like
templates. Report that. Do not pretend it is “average chatbot
use.” It is still a real human–model trace, which UltraChat is
not.

WildChat-50M-style piles that *re-reply* real prompts with many
open-weight models are useful later for snapshot contrast. They
are not a substitute for human occupancy: the human turns are
frozen, the models are not the original occupant.

## What the code does now

```
pip install -e '.[gym]'
basin-ledger prepare-gym --n 200
```

defaults to WildChat-4.8M. To reproduce the old plumbing slice:

```
basin-ledger prepare-gym --n 200 \
  --dataset HuggingFaceH4/ultrachat_200k --split train_sft
```

Raw JSONL stays gitignored. `data/raw/MANIFEST.md` records the
slice that was actually pulled. The committed UltraChat manifest
is historical plumbing.

## Refused as paper data

Lab pretraining mixes, Discord harvests, clinical files, anything
you induced by seeding a naïve participant, and any corpus whose
license or consent you cannot state.

## Campaign data (later)

A publishable Δ needs two *pinned snapshots* of an open-weight
model (or two training checkpoints), the same prompt set or the
same incoming traffic distribution, dual human labels, and R
written before the contrast. Public chat logs can supply the
gym and the codebook stress test. They cannot, by themselves,
support “RL pulled too hard” — that claim needs the snapshots.
