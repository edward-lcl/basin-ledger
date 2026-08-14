from __future__ import annotations

from collections import Counter

from basin_ledger.core.claim import class_counts, pair_rate, unavailable_count
from basin_ledger.core.schema import OccupancyRow
from basin_ledger.core.taxonomies import TaxonomySet


def report(bundle: TaxonomySet, rows: list[OccupancyRow]) -> dict:
    rate, forbidden, n = pair_rate(bundle, rows)
    return {
        "n_rows": len(rows),
        "by_occupant": dict(Counter(row.occupant for row in rows)),
        "by_class": class_counts(rows),
        "unavailable": unavailable_count(rows),
        "pair_n": n,
        "pair_forbidden": forbidden,
        "pair_forbidden_rate": rate,
        "taxonomy_digest": bundle.digest,
    }
