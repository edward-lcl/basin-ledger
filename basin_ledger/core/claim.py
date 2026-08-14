from __future__ import annotations

from collections import Counter

from basin_ledger.core.forbidden import in_forbidden_region
from basin_ledger.core.kappa import cohen_kappa
from basin_ledger.core.schema import CampaignClaim, OccupancyRow
from basin_ledger.core.taxonomies import TaxonomySet


def pair_rate(bundle: TaxonomySet, rows: list[OccupancyRow]) -> tuple[float, int, int]:
    """Return (forbidden fraction, forbidden count, usable n). none pairs excluded."""
    usable = [
        row
        for row in rows
        if row.occupant == "pair"
        and row.class_id != "none"
        and row.pair_human_class
        and row.pair_model_class
    ]
    if not usable:
        return 0.0, 0, 0
    forbidden = sum(
        1
        for row in usable
        if in_forbidden_region(bundle, row.pair_human_class or "", row.pair_model_class or "")
    )
    return forbidden / len(usable), forbidden, len(usable)


def paired_labels(
    left: list[OccupancyRow],
    right: list[OccupancyRow],
) -> tuple[list[str], list[str]]:
    def key(row: OccupancyRow) -> tuple:
        return (row.trajectory_id, row.session_id, row.t, row.occupant)

    right_map = {key(row): row for row in right}
    a: list[str] = []
    b: list[str] = []
    for row in left:
        other = right_map.get(key(row))
        if other is None:
            continue
        a.append(row.class_id)
        b.append(other.class_id)
    return a, b


def kappa_between(left: list[OccupancyRow], right: list[OccupancyRow]) -> float:
    a, b = paired_labels(left, right)
    return cohen_kappa(a, b)


def unavailable_count(rows: list[OccupancyRow]) -> int:
    return sum(1 for row in rows if row.class_id == "none")


def supersession_count(rows: list[OccupancyRow]) -> int:
    return sum(1 for row in rows if row.supersedes)


def class_counts(rows: list[OccupancyRow]) -> dict[str, int]:
    return dict(Counter(row.class_id for row in rows))


def draft_claim(
    bundle: TaxonomySet,
    snapshot_a: str,
    snapshot_b: str,
    rows_a: list[OccupancyRow],
    rows_b: list[OccupancyRow],
    kappa: float,
) -> CampaignClaim:
    rate_a, _, n_a = pair_rate(bundle, rows_a)
    rate_b, _, n_b = pair_rate(bundle, rows_b)
    n = min(n_a, n_b) if n_a and n_b else max(n_a, n_b, 1)
    return CampaignClaim(
        human_taxonomy=f"{bundle.human.id}@{bundle.human.version}",
        model_taxonomy=f"{bundle.model.id}@{bundle.model.version}",
        protocol=f"{bundle.human.protocol}",
        region_id=f"{bundle.forbidden.id}@{bundle.forbidden.version}",
        snapshot_a=snapshot_a,
        snapshot_b=snapshot_b,
        n=n,
        kappa=kappa,
        delta_forbidden=rate_b - rate_a,
        unavailable=unavailable_count(rows_a) + unavailable_count(rows_b),
        supersessions=supersession_count(rows_a) + supersession_count(rows_b),
    )
