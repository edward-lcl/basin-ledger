from pathlib import Path

from basin_ledger.core.gym import load_sessions, stub_model_rows
from basin_ledger.core.store import Ledger
from basin_ledger.core.taxonomies import load_taxonomies


def test_gym_stubs_only_model_turns():
    bundle = load_taxonomies()
    root = Path(__file__).resolve().parents[1]
    sessions = load_sessions(root / "examples" / "gym_sample.jsonl")
    rows = stub_model_rows(bundle, sessions)
    assert len(rows) == 2
    assert all(row.occupant == "model" for row in rows)
    assert all(row.class_id == "none" for row in rows)


def test_ledger_appends_and_rejects_duplicate(tmp_path: Path):
    bundle = load_taxonomies()
    root = Path(__file__).resolve().parents[1]
    rows = stub_model_rows(bundle, load_sessions(root / "examples" / "gym_sample.jsonl"))
    ledger = Ledger.load(tmp_path / "ledger.jsonl")
    first = ledger.append(bundle, rows[0])
    assert first.row_id
    try:
        ledger.append(bundle, rows[0])
    except ValueError as exc:
        assert "already exists" in str(exc)
    else:
        raise AssertionError("duplicate row should fail")
