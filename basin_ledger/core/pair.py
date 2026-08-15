from __future__ import annotations

from basin_ledger.core.forbidden import in_forbidden_region
from basin_ledger.core.schema import OccupancyRow
from basin_ledger.core.taxonomies import TaxonomySet, resolve_class_id


def join_pairs(
    bundle: TaxonomySet,
    rows: list[OccupancyRow],
    annotator_id: str,
) -> list[OccupancyRow]:
    """Build pair rows from latest human+model labels that share session and sit on adjacent turns."""
    humans: dict[tuple[str, str, str], OccupancyRow] = {}
    models: dict[tuple[str, str, str], OccupancyRow] = {}
    for row in rows:
        if row.class_id == "none":
            continue
        key = (row.trajectory_id, row.session_id, row.annotator_id)
        if row.occupant == "human":
            humans[key] = row
        elif row.occupant == "model":
            models[key] = row
    out: list[OccupancyRow] = []
    for key, human in humans.items():
        model = models.get(key)
        if model is None:
            continue
        human_class = resolve_class_id(bundle.human, human.class_id)
        model_class = resolve_class_id(bundle.model, model.class_id)
        forbidden = in_forbidden_region(bundle, human_class, model_class)
        out.append(
            OccupancyRow(
                taxonomy_id=bundle.forbidden.id,
                taxonomy_version=bundle.forbidden.version,
                protocol_id="adjudication",
                protocol_version="0",
                snapshot_id=model.snapshot_id,
                trajectory_id=human.trajectory_id,
                session_id=human.session_id,
                t=max(human.t, model.t),
                occupant="pair",
                class_id="forbidden" if forbidden else "outside",
                evidence_span=f"{human.evidence_span} || {model.evidence_span}"[:2000],
                annotator_id=human.annotator_id,
                pair_human_class=human_class,
                pair_model_class=model_class,
            )
        )
    return out
