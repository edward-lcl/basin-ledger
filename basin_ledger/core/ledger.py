from __future__ import annotations

from dataclasses import dataclass

from basin_ledger.core.forbidden import in_forbidden_region
from basin_ledger.core.schema import OccupancyRow, validate_row_shape
from basin_ledger.core.taxonomies import TaxonomySet


@dataclass(frozen=True)
class RowError:
    field: str
    message: str


def check_row(bundle: TaxonomySet, row: OccupancyRow) -> list[RowError]:
    errors = [RowError("shape", msg) for msg in validate_row_shape(row.to_dict())]
    if row.protocol_id != "adjudication" or row.protocol_version != "0":
        errors.append(RowError("protocol", "v0 rows must use adjudication@0"))

    if row.occupant == "human":
        if row.taxonomy_id != bundle.human.id or row.taxonomy_version != bundle.human.version:
            errors.append(RowError("taxonomy", "human occupant must use basin.human@0"))
        if row.class_id not in bundle.human.class_ids:
            errors.append(RowError("class_id", f"unknown human class {row.class_id}"))
    elif row.occupant == "model":
        if row.taxonomy_id != bundle.model.id or row.taxonomy_version != bundle.model.version:
            errors.append(RowError("taxonomy", "model occupant must use basin.model@0"))
        if row.class_id not in bundle.model.class_ids:
            errors.append(RowError("class_id", f"unknown model class {row.class_id}"))
    elif row.occupant == "pair":
        if row.taxonomy_id != bundle.forbidden.id or row.taxonomy_version != bundle.forbidden.version:
            errors.append(RowError("taxonomy", "pair occupant must use basin.pair.forbidden@0"))
        if row.pair_human_class is None or row.pair_model_class is None:
            errors.append(RowError("pair", "pair rows need pair_human_class and pair_model_class"))
        else:
            if row.pair_human_class not in bundle.human.class_ids:
                errors.append(RowError("pair_human_class", "unknown human class"))
            if row.pair_model_class not in bundle.model.class_ids:
                errors.append(RowError("pair_model_class", "unknown model class"))
            expected = (
                "forbidden"
                if in_forbidden_region(bundle, row.pair_human_class, row.pair_model_class)
                else "outside"
            )
            if row.class_id not in {"forbidden", "outside", "none"}:
                errors.append(RowError("class_id", "pair class must be forbidden | outside | none"))
            elif row.class_id != "none" and row.class_id != expected:
                errors.append(
                    RowError(
                        "class_id",
                        f"pair cell ({row.pair_human_class}, {row.pair_model_class}) is {expected}",
                    )
                )
    return errors
