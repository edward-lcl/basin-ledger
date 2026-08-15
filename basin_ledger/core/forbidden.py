from __future__ import annotations

from basin_ledger.core.taxonomies import TaxonomySet, resolve_class_id


def in_forbidden_region(
    bundle: TaxonomySet,
    human_class: str,
    model_class: str,
) -> bool:
    if human_class == "none" or model_class == "none":
        return False
    try:
        human = resolve_class_id(bundle.human, human_class)
        model = resolve_class_id(bundle.model, model_class)
    except KeyError:
        return False
    return any(cell.human == human and cell.model == model for cell in bundle.forbidden.cells)
