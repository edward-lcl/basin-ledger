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
from basin_ledger.core.taxonomies import digest_payload, load_taxonomies, latest_version


def _read(path: str | None) -> str:
    if path:
        return Path(path).read_text()
    return sys.stdin.read()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="basin-ledger")
    parser.add_argument(
        "--taxonomy-version",
        default=None,
        help="codebook version (default: latest). v0 keeps folk ids; v1 is the formal schema.",
    )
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

    fetch = sub.add_parser("fetch", help="stream first N public chat rows into gym JSONL")
    fetch.add_argument("--n", type=int, default=200)
    fetch.add_argument("--out", default=None)
    fetch.add_argument("--dataset", default="allenai/WildChat-4.8M")
    fetch.add_argument("--split", default=None, help="default depends on dataset; WildChat uses train")

    sheet = sub.add_parser("worksheet", help="blank rater sheet from stubs")
    sheet.add_argument("stubs")
    sheet.add_argument("--out", required=True)

    draft = sub.add_parser("draft", help="heuristic-v0 draft labels (not gold)")
    draft.add_argument("stubs")
    draft.add_argument("--out", required=True)

    prep = sub.add_parser("prepare-gym", help="fetch + stub + worksheet + heuristic draft")
    prep.add_argument("--n", type=int, default=200)
    prep.add_argument("--dir", default="data")
    prep.add_argument("--dataset", default="allenai/WildChat-4.8M")
    prep.add_argument("--split", default=None, help="default depends on dataset; WildChat uses train")

    args = parser.parse_args(argv)
    bundle = load_taxonomies(version=args.taxonomy_version)

    if args.cmd == "validate":
        print(f"human {bundle.human.id}@{bundle.human.version} {list(bundle.human.class_ids)}")
        print(f"model {bundle.model.id}@{bundle.model.version} {list(bundle.model.class_ids)}")
        print(f"R     {len(bundle.forbidden.cells)} cells ({bundle.forbidden.id}@{bundle.forbidden.version})")
        print(f"digest {bundle.digest}")
        print(f"latest {latest_version()}")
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
        rows = apply_labels(stubs, load_labels(Path(args.labels)), bundle)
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

    if args.cmd == "fetch":
        from basin_ledger.core.fetch import fetch_chat_slice, gym_filename

        out = Path(args.out) if args.out else Path("data/raw") / gym_filename(args.dataset, args.n)
        info = fetch_chat_slice(args.n, out, dataset=args.dataset, split=args.split)
        print(json.dumps(info, indent=2, sort_keys=True))
        return 0

    if args.cmd == "worksheet":
        from basin_ledger.core.worksheet import write_worksheet

        write_worksheet(read_jsonl(Path(args.stubs)), Path(args.out))
        print(args.out)
        return 0

    if args.cmd == "draft":
        from basin_ledger.core.heuristic import draft_row

        stubs = read_jsonl(Path(args.stubs))
        drafted = [draft_row(bundle, row) for row in stubs]
        write_jsonl(Path(args.out), drafted)
        print(f"{len(drafted)} drafts -> {args.out}")
        print(json.dumps(report(bundle, drafted), indent=2, sort_keys=True))
        return 0

    if args.cmd == "prepare-gym":
        from basin_ledger.core.fetch import fetch_chat_slice, gym_filename
        from basin_ledger.core.gym import load_sessions
        from basin_ledger.core.heuristic import draft_row
        from basin_ledger.core.worksheet import write_worksheet

        raw_dir = Path(args.dir) / "raw"
        run_dir = Path(args.dir) / "runtime" / "gym"
        gym_path = raw_dir / gym_filename(args.dataset, args.n)
        info = fetch_chat_slice(args.n, gym_path, dataset=args.dataset, split=args.split)
        (raw_dir / "MANIFEST.md").write_text(
            "# Gym slice\n\n"
            f"- dataset: {info['dataset']}\n"
            f"- n: {info['n']}\n"
            f"- skipped: {info['skipped']}\n"
            f"- file: `{Path(info['path']).name}`\n"
            f"- digest: `{info['digest']}`\n"
            f"- license: upstream terms for {info['dataset']} on Hugging Face\n"
            "- use: model occupancy gym only; not a campaign claim\n"
        )
        stubs = stub_rows(
            bundle,
            load_sessions(gym_path),
            occupants=("model",),
            annotator_id="stub",
        )
        write_jsonl(run_dir / "stubs.jsonl", stubs)
        write_worksheet(stubs, run_dir / "worksheet.jsonl")
        drafts = [draft_row(bundle, row) for row in stubs]
        write_jsonl(run_dir / "heuristic-v0.jsonl", drafts)
        print(json.dumps({**info, "stubs": len(stubs), "report": report(bundle, drafts)}, indent=2))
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
