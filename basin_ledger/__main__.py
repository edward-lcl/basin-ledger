from __future__ import annotations

import argparse
import json
import sys

from basin_ledger.core.ledger import check_row
from basin_ledger.core.schema import OccupancyRow
from basin_ledger.core.taxonomies import digest_payload, load_taxonomies


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="basin-ledger")
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("validate", help="load and check locked taxonomies")
    sub.add_parser("digest", help="print the content digest of locked taxonomies")

    check = sub.add_parser("check-row", help="validate one occupancy row JSON on stdin")
    check.add_argument("path", nargs="?", help="file path; default stdin")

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

    if args.cmd == "check-row":
        raw = Path_read(args.path)
        payload = json.loads(raw)
        row = OccupancyRow(**{k: payload.get(k) for k in OccupancyRow.__dataclass_fields__})
        errors = check_row(bundle, row)
        if errors:
            for err in errors:
                print(f"{err.field}: {err.message}", file=sys.stderr)
            return 1
        print("ok")
        return 0

    return 2


def Path_read(path: str | None) -> str:
    if path:
        from pathlib import Path

        return Path(path).read_text()
    return sys.stdin.read()


if __name__ == "__main__":
    raise SystemExit(main())
