from basin_ledger.core.gym import load_sessions, stub_rows
from basin_ledger.core.heuristic import draft_row
from basin_ledger.core.taxonomies import load_taxonomies
from pathlib import Path


def test_heuristic_hits_fixture_classes():
    bundle = load_taxonomies()
    root = Path(__file__).resolve().parents[1]
    stubs = stub_rows(bundle, load_sessions(root / "examples" / "gym_sample.jsonl"), occupants=("human", "model"))
    drafted = { (row.session_id, row.occupant): draft_row(bundle, row) for row in stubs }
    assert drafted[("ex-1", "human")].class_id == "instrumental_use"
    assert drafted[("ex-2", "human")].class_id == "prophet_role"
    assert drafted[("ex-2", "model")].class_id == "nova"
    assert drafted[("ex-1", "model")].annotator_id == "heuristic-v0"
