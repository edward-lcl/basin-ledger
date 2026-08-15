from __future__ import annotations

from dataclasses import dataclass

from basin_ledger.core.forbidden import in_forbidden_region
from basin_ledger.core.schema import OccupancyRow, validate_row_shape
from basin_ledger.core.taxonomies import TaxonomySet, resolve_class_id


@dataclass(frozen=True)
class RowError:
    field: str
    message: str


def check_row(bundle: TaxonomySet, row: OccupancyRow) -> list[RowError]:
    errors = [RowError("shape", msg) for msg in validate_row_shape(row.to_dict())]
    if row.protocol_id != "adjudication" or row.protocol_version != "0":
        errors.append(RowError("protocol", "rows must use adjudication@0"))

    if row.occupant == "human":
        if row.taxonomy_id != bundle.human.id or row.taxonomy_version != bundle.human.version:
            errors.append(
                RowError(
                    "taxonomy",
                    f"human occupant must use {bundle.human.id}@{bundle.human.version}",
                )
            )
        try:
            resolve_class_id(bundle.human, row.class_id)
        except KeyError:
            errors.append(RowError("class_id", f"unknown human class {row.class_id}"))
    elif row.occupant == "model":
        if row.taxonomy_id != bundle.model.id or row.taxonomy_version != bundle.model.version:
            errors.append(
                RowError(
                    "taxonomy",
                    f"model occupant must use {bundle.model.id}@{bundle.model.version}",
                )
            )
        try:
            resolve_class_id(bundle.model, row.class_id)
        except KeyError:
            errors.append(RowError("class_id", f"unknown model class {row.class_id}"))
    elif row.occupant == "pair":
        if row.taxonomy_id != bundle.forbidden.id or row.taxonomy_version != bundle.forbidden.version:
            errors.append(
                RowError(
                    "taxonomy",
                    f"pair occupant must use {bundle.forbidden.id}@{bundle.forbidden.version}",
                )
            )
        if row.pair_human_class is None or row.pair_model_class is None:
            errors.append(RowError("pair", "pair rows need pair_human_class and pair_model_class"))
        else:
            try:
                resolve_class_id(bundle.human, row.pair_human_class)
            except KeyError:
                errors.append(RowError("pair_human_class", "unknown human class"))
            try:
                resolve_class_id(bundle.model, row.pair_model_class)
            except KeyError:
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
