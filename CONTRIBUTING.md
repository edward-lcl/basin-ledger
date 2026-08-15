# Contributing

This repo is offered to people who will build the science, not
browse it. Read `HANDOFF.md` first. If that offer is not you,
do not open a PR that adds atmosphere.

## Working agreement

1. **One fact, one owner.** `docs/SOURCES.md` is the registry.
   Link, do not restate. A new doc claims a row or it does not
   get merged.
2. **Do not edit a locked codebook.** Recut = `vN+1.yaml`.
   v0 is frozen (digest pinned in tests). v1 is the working
   schema until a gym κ forces v2.
3. **Numbers from artifacts.** No hand-edited conclusions. A
   campaign claim binds snapshots, n, κ, region, unavailable
   counts. The demo claim is a fixture.
4. **`none` stays `none`.** Extraction failure is not a class.
5. **Dual-use.** `SECURITY.md`. No seeds, stamps, payloads,
   Discord harvests, or “how to induce.”
6. **Open-weight only** if you steer. Assert tensor shape
   `(n_layers, d_model)` before any intervention ships.

## Day-one commands

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e '.[test]'
basin-ledger validate
pytest
```

Gym (network, optional extra):

```bash
pip install -e '.[gym]'
basin-ledger prepare-gym --n 200
```

Rate two copies of `data/runtime/gym/worksheet.jsonl`. Then
`basin-ledger label` and `basin-ledger kappa`. Heuristic drafts
are not gold.

## PR bar

- Tests pass. If you change v0 bytes, the frozen-digest test
  fails on purpose.
- New class, new protocol, or new region = new version file
  plus a `docs/` note, not a silent YAML edit.
- No related-work or abstract text that contradicts
  `docs/RELATED_WORK.md` or `HANDOFF.md`. PR those files
  first if you disagree.
