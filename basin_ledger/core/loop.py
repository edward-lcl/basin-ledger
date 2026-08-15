from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from basin_ledger.core.apply import apply_labels, load_labels
from basin_ledger.core.claim import draft_claim, kappa_between
from basin_ledger.core.gym import load_sessions, stub_rows
from basin_ledger.core.io import write_jsonl
from basin_ledger.core.pair import join_pairs
from basin_ledger.core.report import report
from basin_ledger.core.schema import CampaignClaim, OccupancyRow
from basin_ledger.core.store import Ledger
from basin_ledger.core.taxonomies import TaxonomySet


@dataclass(frozen=True)
class LoopResult:
    stubs: list[OccupancyRow]
    labeled: list[OccupancyRow]
    pairs: list[OccupancyRow]
    kappa: float | None
    claim: CampaignClaim | None
    report: dict


def run_loop(
    bundle: TaxonomySet,
    gym: Path,
    out_dir: Path,
    labels_a: Path,
    labels_b: Path | None = None,
) -> LoopResult:
    out_dir.mkdir(parents=True, exist_ok=True)
    sessions = load_sessions(gym)
    stubs = stub_rows(bundle, sessions, occupants=("human", "model"))
    write_jsonl(out_dir / "stubs.jsonl", stubs)

    ledger = Ledger.load(out_dir / "ledger.jsonl")
    if ledger.path.exists():
        ledger.path.unlink()
        ledger = Ledger.load(ledger.path)
    for stub in stubs:
        ledger.append(bundle, stub)

    labeled_a = apply_labels(stubs, load_labels(labels_a), bundle)
    write_jsonl(out_dir / "labels_applied_a.jsonl", labeled_a)
    for row in labeled_a:
        ledger.append(bundle, row)

    labeled_b: list[OccupancyRow] = []
    kappa: float | None = None
    if labels_b and labels_b.is_file():
        labeled_b = apply_labels(stubs, load_labels(labels_b), bundle)
        write_jsonl(out_dir / "labels_applied_b.jsonl", labeled_b)
        for row in labeled_b:
            ledger.append(bundle, row)
        kappa = kappa_between(labeled_a, labeled_b)

    current = ledger.current()
    pairs = join_pairs(bundle, current, annotator_id="pair-join")
    write_jsonl(out_dir / "pairs.jsonl", pairs)
    for row in pairs:
        ledger.append(bundle, row)

    current = ledger.current()
    write_jsonl(out_dir / "current.jsonl", current)

    by_snap: dict[str, list[OccupancyRow]] = {}
    for row in current:
        if row.occupant == "pair":
            by_snap.setdefault(row.snapshot_id, []).append(row)

    claim = None
    snaps = sorted(by_snap)
    if len(snaps) >= 2:
        claim = draft_claim(
            bundle,
            snapshot_a=snaps[0],
            snapshot_b=snaps[1],
            rows_a=by_snap[snaps[0]],
            rows_b=by_snap[snaps[1]],
            kappa=kappa if kappa is not None else 0.0,
        )
        (out_dir / "claim.json").write_text(
            __import__("json").dumps(claim.__dict__, indent=2, sort_keys=True) + "\n"
        )

    summary = report(bundle, current)
    summary["kappa"] = kappa
    (out_dir / "report.json").write_text(
        __import__("json").dumps(summary, indent=2, sort_keys=True) + "\n"
    )
    return LoopResult(
        stubs=stubs,
        labeled=labeled_a + labeled_b,
        pairs=pairs,
        kappa=kappa,
        claim=claim,
        report=summary,
    )
