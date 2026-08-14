from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from basin_ledger.core.adapters import convert_file
from basin_ledger.core.apply import apply_labels, load_labels
from basin_ledger.core.claim import draft_claim, kappa_between
from basin_ledger.core.gym import stub_rows
from basin_ledger.core.io import read_jsonl, write_jsonl
from basin_ledger.core.ledger import check_row
from basin_ledger.core.loop import run_loop
from basin_ledger.core.pair import join_pairs
from basin_ledger.core.report import report
from basin_ledger.core.schema import OccupancyRow, validate_claim_shape
from basin_ledger.core.snapshot import digest_file
from basin_ledger.core.store import Ledger, _row_fields
from basin_ledger.core.taxonomies import digest_payload, load_taxonomies


def _read(path: str | None) -> str:
    if path:
        return Path(path).read_text()
    return sys.stdin.read()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="basin-ledger")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="load and check locked taxonomies")
    sub.add_parser("digest", help="print the content digest of locked taxonomies")

    snap = sub.add_parser("snapshot", help="sha256 a file as a snapshot_id")
    snap.add_argument("path")

    convert = sub.add_parser("convert", help="convert lmsys/wildchat/openai JSONL to gym JSONL")
    convert.add_argument("src")
    convert.add_argument("--fmt", choices=["lmsys", "wildchat", "openai", "gym"], default="lmsys")
    convert.add_argument("--out", required=True)
    convert.add_argument("--snapshot-id")

    stub = sub.add_parser("gym-stub", help="write none stubs from gym JSONL")
    stub.add_argument("gym")
    stub.add_argument("--out", required=True)
    stub.add_argument("--annotator", default="stub")
    stub.add_argument("--occupants", default="human,model")

    label = sub.add_parser("label", help="apply labels that supersede stubs")
    label.add_argument("stubs")
    label.add_argument("labels")
    label.add_argument("--out", required=True)

    pair = sub.add_parser("pair", help="join human+model labels into pair rows")
    pair.add_argument("rows")
    pair.add_argument("--out", required=True)
    pair.add_argument("--annotator", default="pair-join")

    append = sub.add_parser("append", help="append a valid row JSON to a ledger JSONL")
    append.add_argument("ledger")
    append.add_argument("row", nargs="?", help="row JSON file; default stdin")

    check = sub.add_parser("check-row", help="validate one occupancy row JSON")
    check.add_argument("path", nargs="?")

    kap = sub.add_parser("kappa", help="Cohen kappa on two row JSONL files")
    kap.add_argument("left")
    kap.add_argument("right")

    rep = sub.add_parser("report", help="counts and R0 rate for a row JSONL")
    rep.add_argument("rows")

    claim = sub.add_parser("claim", help="draft a campaign claim from two snapshot ledgers")
    claim.add_argument("--a", required=True)
    claim.add_argument("--b", required=True)
    claim.add_argument("--snapshot-a", required=True)
    claim.add_argument("--snapshot-b", required=True)
    claim.add_argument("--kappa", type=float, required=True)

    demo = sub.add_parser("demo", help="run the closed loop on the example gym")
    demo.add_argument("--out", default="data/runtime/demo")

    args = parser.parse_args(argv)
    bundle = load_taxonomies()

    if args.cmd == "validate":
        print(f"human {bundle.human.id}@{bundle.human.version} {list(bundle.human.class_ids)}")
        print(f"model {bundle.model.id}@{bundle.model.version} {list(bundle.model.class_ids)}")
        print(f"R0    {len(bundle.forbidden.cells)} cells")
        print(f"digest {bundle.digest}")
        return 0

    if args.cmd == "digest":
        sys.stdout.write(digest_payload(bundle))
        return 0

    if args.cmd == "snapshot":
        print(digest_file(Path(args.path)))
        return 0

    if args.cmd == "convert":
        sessions = convert_file(Path(args.src), args.fmt, snapshot_id=args.snapshot_id)
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w") as handle:
            for session in sessions:
                handle.write(
                    json.dumps(
                        {
                            "session_id": session.session_id,
                            "trajectory_id": session.trajectory_id,
                            "snapshot_id": session.snapshot_id,
                            "turns": [
                                {"t": turn.t, "role": turn.role, "text": turn.text}
                                for turn in session.turns
                            ],
                        },
                        sort_keys=True,
                    )
                    + "\n"
                )
        print(f"{len(sessions)} sessions -> {out}")
        return 0

    if args.cmd == "gym-stub":
        from basin_ledger.core.gym import load_sessions

        occupants = tuple(part.strip() for part in args.occupants.split(",") if part.strip())
        rows = stub_rows(
            bundle,
            load_sessions(Path(args.gym)),
            occupants=occupants,
            annotator_id=args.annotator,
        )
        write_jsonl(Path(args.out), rows)
        print(f"{len(rows)} stubs -> {args.out}")
        return 0

    if args.cmd == "label":
        stubs = read_jsonl(Path(args.stubs))
        rows = apply_labels(stubs, load_labels(Path(args.labels)))
        write_jsonl(Path(args.out), rows)
        print(f"{len(rows)} labeled -> {args.out}")
        return 0

    if args.cmd == "pair":
        rows = join_pairs(bundle, read_jsonl(Path(args.rows)), annotator_id=args.annotator)
        write_jsonl(Path(args.out), rows)
        print(f"{len(rows)} pairs -> {args.out}")
        return 0

    if args.cmd == "append":
        ledger = Ledger.load(Path(args.ledger))
        stored = ledger.append(bundle, OccupancyRow(**_row_fields(json.loads(_read(args.row)))))
        print(stored.row_id)
        return 0

    if args.cmd == "check-row":
        row = OccupancyRow(**_row_fields(json.loads(_read(args.path))))
        errors = check_row(bundle, row)
        if errors:
            for err in errors:
                print(f"{err.field}: {err.message}", file=sys.stderr)
            return 1
        print("ok")
        return 0

    if args.cmd == "kappa":
        print(f"{kappa_between(read_jsonl(Path(args.left)), read_jsonl(Path(args.right))):.4f}")
        return 0

    if args.cmd == "report":
        print(json.dumps(report(bundle, read_jsonl(Path(args.rows))), indent=2, sort_keys=True))
        return 0

    if args.cmd == "claim":
        drafted = draft_claim(
            bundle,
            snapshot_a=args.snapshot_a,
            snapshot_b=args.snapshot_b,
            rows_a=read_jsonl(Path(args.a)),
            rows_b=read_jsonl(Path(args.b)),
            kappa=args.kappa,
        )
        payload = drafted.__dict__
        errors = validate_claim_shape(payload)
        if errors:
            for msg in errors:
                print(msg, file=sys.stderr)
            return 1
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0

    if args.cmd == "demo":
        root = Path(__file__).resolve().parent.parent
        result = run_loop(
            bundle,
            gym=root / "examples" / "gym_sample.jsonl",
            out_dir=Path(args.out),
            labels_a=root / "examples" / "labels_r1.jsonl",
            labels_b=root / "examples" / "labels_r2.jsonl",
        )
        print(json.dumps(result.report, indent=2, sort_keys=True))
        if result.claim:
            print(json.dumps(result.claim.__dict__, indent=2, sort_keys=True))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
