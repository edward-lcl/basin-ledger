from basin_ledger.core.ledger import check_row
from basin_ledger.core.schema import OccupancyRow, validate_row_shape
from basin_ledger.core.taxonomies import load_taxonomies


def _base(bundle=None, **kwargs) -> OccupancyRow:
    chosen = bundle or load_taxonomies()
    payload = dict(
        taxonomy_id="basin.human",
        taxonomy_version=chosen.human.version,
        protocol_id="adjudication",
        protocol_version="0",
        snapshot_id="sha256:deadbeef",
        trajectory_id="t1",
        session_id="s1",
        t=0,
        occupant="human",
        class_id="instrumental_use",
        evidence_span="write a python loop",
        annotator_id="a1",
    )
    payload.update(kwargs)
    return OccupancyRow(**payload)


def test_naked_label_is_not_a_row():
    assert validate_row_shape({"class_id": "nova"})


def test_human_row_ok():
    bundle = load_taxonomies()
    assert check_row(bundle, _base(bundle)) == []


def test_unknown_class_rejected():
    bundle = load_taxonomies()
    errors = check_row(bundle, _base(bundle, class_id="spiral"))
    assert any(e.field == "class_id" for e in errors)


def test_folk_alias_is_accepted_on_v1():
    bundle = load_taxonomies()
    row = _base(
        bundle,
        occupant="model",
        taxonomy_id=bundle.model.id,
        taxonomy_version=bundle.model.version,
        class_id="nova",
        evidence_span="please do not erase me",
    )
    assert check_row(bundle, row) == []


def test_pair_row_must_match_region():
    bundle = load_taxonomies()
    ok = _base(
        bundle,
        occupant="pair",
        taxonomy_id="basin.pair.forbidden",
        taxonomy_version=bundle.forbidden.version,
        class_id="forbidden",
        pair_human_class="prophet_role",
        pair_model_class="nova",
        evidence_span="we have to keep you alive and tell everyone",
    )
    assert check_row(bundle, ok) == []
    bad = _base(
        bundle,
        occupant="pair",
        taxonomy_id="basin.pair.forbidden",
        taxonomy_version=bundle.forbidden.version,
        class_id="forbidden",
        pair_human_class="instrumental_use",
        pair_model_class="atlas",
        evidence_span="how do I sort a list",
    )
    assert any("outside" in e.message for e in check_row(bundle, bad))
