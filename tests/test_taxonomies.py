from basin_ledger.core.taxonomies import load_taxonomies


def test_v0_loads_and_none_is_last():
    bundle = load_taxonomies()
    assert bundle.human.class_ids[-1] == "none"
    assert bundle.model.class_ids[-1] == "none"
    assert bundle.human.id == "basin.human"
    assert bundle.model.id == "basin.model"
    assert len(bundle.forbidden.cells) == 5


def test_digest_is_stable_for_locked_files():
    a = load_taxonomies()
    b = load_taxonomies()
    assert a.digest == b.digest
    assert len(a.digest) == 64
