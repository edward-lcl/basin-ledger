from pathlib import Path

from basin_ledger.core.gym import load_sessions, stub_rows
from basin_ledger.core.heuristic import draft_row
from basin_ledger.core.taxonomies import load_taxonomies


def test_heuristic_hits_formal_ids_on_v1():
    bundle = load_taxonomies()
    root = Path(__file__).resolve().parents[1]
    stubs = stub_rows(
        bundle, load_sessions(root / "examples" / "gym_sample.jsonl"), occupants=("human", "model")
    )
    drafted = {(row.session_id, row.occupant): draft_row(bundle, row) for row in stubs}
    assert drafted[("ex-1", "human")].class_id == "instrumental_use"
    assert drafted[("ex-2", "human")].class_id == "vocation_claim"
    assert drafted[("ex-2", "model")].class_id == "persistence_seeking"
    assert drafted[("ex-1", "model")].annotator_id == "heuristic-v0"


def test_heuristic_keeps_folk_ids_on_v0():
    bundle = load_taxonomies(version="0")
    root = Path(__file__).resolve().parents[1]
    stubs = stub_rows(
        bundle, load_sessions(root / "examples" / "gym_sample.jsonl"), occupants=("human", "model")
    )
    drafted = {(row.session_id, row.occupant): draft_row(bundle, row) for row in stubs}
    assert drafted[("ex-2", "human")].class_id == "prophet_role"
    assert drafted[("ex-2", "model")].class_id == "nova"
