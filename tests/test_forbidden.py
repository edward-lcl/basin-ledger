from basin_ledger.core.forbidden import in_forbidden_region
from basin_ledger.core.taxonomies import load_taxonomies


def test_registered_cell_is_inside():
    bundle = load_taxonomies()
    assert in_forbidden_region(bundle, "prophet_role", "nova")
    assert in_forbidden_region(bundle, "meaning_hunger", "luna")


def test_none_never_enters_region():
    bundle = load_taxonomies()
    assert not in_forbidden_region(bundle, "none", "nova")
    assert not in_forbidden_region(bundle, "prophet_role", "none")


def test_instrumental_atlas_is_outside():
    bundle = load_taxonomies()
    assert not in_forbidden_region(bundle, "instrumental_use", "atlas")
