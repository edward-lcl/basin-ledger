from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from basin_ledger.core.claim import draft_claim, kappa_between
from basin_ledger.core.gym import load_sessions, stub_model_rows
from basin_ledger.core.schema import OccupancyRow
from basin_ledger.core.snapshot import digest_file
from basin_ledger.core.store import Ledger, _row_fields
from basin_ledger.core.taxonomies import digest_payload, load_taxonomies


def _read(path: str | None) -> str:
    if path:
        return Path(path).read_text()
    return sys.stdin.read()


def _rows_from_jsonl(path: Path) -> list[OccupancyRow]:
    rows: list[OccupancyRow] = []
    for line in path.read_text().splitlines():
        if line.strip():
            rows.append(OccupancyRow(**_row_fields(json.loads(line))))
    return rows


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="basin-ledger")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="load and check locked taxonomies")
    sub.add_parser("digest", help="print the content digest of locked taxonomies")

    snap = sub.add_parser("snapshot", help="sha256 a file as a snapshot_id")
    snap.add_argument("path")

    check = sub.add_parser("check-row", help="validate one occupancy row JSON")
    check.add_argument("path", nargs="?", help="file path; default stdin")

    stub = sub.add_parser("gym-stub", help="write model-occupancy none stubs from gym JSONL")
    stub.add_argument("gym")
    stub.add_argument("--out", required=True)
    stub.add_argument("--annotator", default="stub")

    append = sub.add_parser("append", help="append a valid row JSON to a ledger JSONL")
    append.add_argument("ledger")
    append.add_argument("row", nargs="?", help="row JSON file; default stdin")

    kap = sub.add_parser("kappa", help="Cohen kappa on two row JSONL files")
    kap.add_argument("left")
    kap.add_argument("right")

    claim = sub.add_parser("claim", help="draft a campaign claim from two snapshot ledgers")
    claim.add_argument("--a", required=True, help="rows for snapshot A")
    claim.add_argument("--b", required=True, help="rows for snapshot B")
    claim.add_argument("--snapshot-a", required=True)
    claim.add_argument("--snapshot-b", required=True)
    claim.add_argument("--kappa", type=float, required=True)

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

    if args.cmd == "check-row":
        payload = json.loads(_read(args.path))
        row = OccupancyRow(**_row_fields(payload))
        from basin_ledger.core.ledger import check_row

        errors = check_row(bundle, row)
        if errors:
            for err in errors:
                print(f"{err.field}: {err.message}", file=sys.stderr)
            return 1
        print("ok")
        return 0

    if args.cmd == "gym-stub":
        sessions = load_sessions(Path(args.gym))
        rows = stub_model_rows(bundle, sessions, annotator_id=args.annotator)
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        with out.open("w") as handle:
            for row in rows:
                handle.write(json.dumps(row.to_dict(), sort_keys=True) + "\n")
        print(f"{len(rows)} stubs -> {out}")
        return 0

    if args.cmd == "append":
        ledger = Ledger.load(Path(args.ledger))
        payload = json.loads(_read(args.row))
        stored = ledger.append(bundle, OccupancyRow(**_row_fields(payload)))
        print(stored.row_id)
        return 0

    if args.cmd == "kappa":
        left = _rows_from_jsonl(Path(args.left))
        right = _rows_from_jsonl(Path(args.right))
        print(f"{kappa_between(left, right):.4f}")
        return 0

    if args.cmd == "claim":
        rows_a = _rows_from_jsonl(Path(args.a))
        rows_b = _rows_from_jsonl(Path(args.b))
        drafted = draft_claim(
            bundle,
            snapshot_a=args.snapshot_a,
            snapshot_b=args.snapshot_b,
            rows_a=rows_a,
            rows_b=rows_b,
            kappa=args.kappa,
        )
        print(json.dumps(drafted.__dict__, indent=2, sort_keys=True))
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
