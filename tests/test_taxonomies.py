from basin_ledger.core.taxonomies import (
    available_versions,
    load_taxonomies,
    resolve_class_id,
)


def test_v0_loads_and_none_is_last():
    bundle = load_taxonomies(version="0")
    assert bundle.human.class_ids[-1] == "none"
    assert bundle.model.class_ids[-1] == "none"
    assert bundle.human.id == "basin.human"
    assert bundle.model.id == "basin.model"
    assert bundle.human.version == "0"
    assert "nova" in bundle.model.class_ids
    assert "persistence_seeking" not in bundle.model.class_ids
    assert len(bundle.forbidden.cells) == 5


def test_v1_is_default_and_has_aliases():
    bundle = load_taxonomies()
    assert bundle.human.version == "1"
    assert bundle.model.version == "1"
    assert bundle.forbidden.version == "1"
    assert bundle.model.class_ids[-1] == "none"
    assert "persistence_seeking" in bundle.model.class_ids
    assert "nova" not in bundle.model.class_ids
    assert resolve_class_id(bundle.model, "nova") == "persistence_seeking"
    assert resolve_class_id(bundle.model, "luna") == "affiliative_overfit"
    assert resolve_class_id(bundle.model, "lumen") == "affiliative_overfit"
    assert resolve_class_id(bundle.human, "prophet_role") == "vocation_claim"
    assert resolve_class_id(bundle.human, "instrumental_use") == "instrumental_use"


def test_available_versions_include_zero_and_one():
    assert available_versions() == ("0", "1")


def test_digest_is_stable_for_locked_files():
    a = load_taxonomies()
    b = load_taxonomies()
    assert a.digest == b.digest
    assert len(a.digest) == 64
    v0_a = load_taxonomies(version="0")
    v0_b = load_taxonomies(version="0")
    assert v0_a.digest == v0_b.digest
    assert v0_a.digest != a.digest


def test_v0_digest_is_frozen():
    # Recut v0 = new file. Editing v0.yaml bytes is a bug.
    bundle = load_taxonomies(version="0")
    assert bundle.digest == "493a6b43e4309965b39a8a5c555ad194635d6b57f49a858a4e30e619f25752bf"
