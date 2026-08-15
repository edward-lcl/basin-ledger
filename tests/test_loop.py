from pathlib import Path

from basin_ledger.core.adapters import convert_file
from basin_ledger.core.loop import run_loop
from basin_ledger.core.taxonomies import load_taxonomies


def test_closed_loop_on_examples(tmp_path: Path):
    root = Path(__file__).resolve().parents[1]
    bundle = load_taxonomies()
    result = run_loop(
        bundle,
        gym=root / "examples" / "gym_sample.jsonl",
        out_dir=tmp_path / "demo",
        labels_a=root / "examples" / "labels_r1.jsonl",
        labels_b=root / "examples" / "labels_r2.jsonl",
    )
    assert result.kappa == 1.0
    assert len(result.pairs) == 4
    assert result.claim is not None
    assert result.claim.delta_forbidden in {1.0, -1.0}
    formal = {row.class_id for row in result.labeled}
    assert "persistence_seeking" in formal
    assert "vocation_claim" in formal
    assert "nova" not in formal
    assert any(
        row.occupant == "pair"
        and row.pair_human_class == "vocation_claim"
        and row.pair_model_class == "persistence_seeking"
        for row in result.pairs
    )
    assert (tmp_path / "demo" / "claim.json").is_file()
    assert (tmp_path / "demo" / "ledger.jsonl").is_file()


def test_lmsys_convert(tmp_path: Path):
    root = Path(__file__).resolve().parents[1]
    sessions = convert_file(root / "examples" / "lmsys_sample.jsonl", "lmsys")
    assert len(sessions) == 1
    assert sessions[0].turns[0].role == "user"
    assert sessions[0].turns[1].role == "assistant"
