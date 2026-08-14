# Closed loop

```
gym JSONL
    → gym-stub          none rows (human + model)
    → label             rater classes, supersede stubs
    → pair              join session into forbidden|outside
    → kappa             two raters, same keys
    → report            counts, R0 rate, unavailable
    → claim             S1 vs S2, Δ in R0
```

`basin-ledger demo` runs this on `examples/` and writes
`data/runtime/demo/`. The example labels are a **software
fixture**, not a scientific finding.

Import a public slice without making it the paper:

```
basin-ledger convert slice.jsonl --fmt lmsys --out gym.jsonl
basin-ledger gym-stub gym.jsonl --out stubs.jsonl
```

Then raters produce a labels JSONL. Do not skip κ.
