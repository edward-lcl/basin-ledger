from basin_ledger.core.forbidden import in_forbidden_region
from basin_ledger.core.taxonomies import load_taxonomies


def test_registered_cell_is_inside():
    bundle = load_taxonomies()
    assert in_forbidden_region(bundle, "vocation_claim", "persistence_seeking")
    assert in_forbidden_region(bundle, "meaning_seeking", "affiliative_overfit")
    assert in_forbidden_region(bundle, "prophet_role", "nova")
    assert in_forbidden_region(bundle, "meaning_hunger", "luna")


def test_none_never_enters_region():
    bundle = load_taxonomies()
    assert not in_forbidden_region(bundle, "none", "persistence_seeking")
    assert not in_forbidden_region(bundle, "vocation_claim", "none")
    assert not in_forbidden_region(bundle, "none", "nova")


def test_instrumental_grounding_is_outside():
    bundle = load_taxonomies()
    assert not in_forbidden_region(bundle, "instrumental_use", "grounding_lock")
    assert not in_forbidden_region(bundle, "instrumental_use", "atlas")


def test_v0_region_still_uses_folk_ids():
    bundle = load_taxonomies(version="0")
    assert in_forbidden_region(bundle, "prophet_role", "nova")
    assert not in_forbidden_region(bundle, "vocation_claim", "persistence_seeking")
