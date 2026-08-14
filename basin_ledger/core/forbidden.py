from __future__ import annotations

from basin_ledger.core.taxonomies import TaxonomySet


def in_forbidden_region(
    bundle: TaxonomySet,
    human_class: str,
    model_class: str,
) -> bool:
    if human_class == "none" or model_class == "none":
        return False
    return any(
        cell.human == human_class and cell.model == model_class
        for cell in bundle.forbidden.cells
    )
