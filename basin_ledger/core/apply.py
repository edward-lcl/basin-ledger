from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from basin_ledger.core.schema import OccupancyRow
from basin_ledger.core.store import row_id_for
from basin_ledger.core.taxonomies import TaxonomySet, canonicalize_occupant_class


@dataclass(frozen=True)
class Label:
    session_id: str
    t: int
    occupant: str
    class_id: str
    annotator_id: str
    pair_human_class: str | None = None
    pair_model_class: str | None = None


def load_labels(path: Path) -> list[Label]:
    labels: list[Label] = []
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        raw = json.loads(line)
        labels.append(
            Label(
                session_id=raw["session_id"],
                t=int(raw["t"]),
                occupant=raw["occupant"],
                class_id=raw["class_id"],
                annotator_id=raw["annotator_id"],
                pair_human_class=raw.get("pair_human_class"),
                pair_model_class=raw.get("pair_model_class"),
            )
        )
    return labels


def apply_labels(
    stubs: list[OccupancyRow],
    labels: list[Label],
    bundle: TaxonomySet | None = None,
) -> list[OccupancyRow]:
    index: dict[tuple[str, int, str], OccupancyRow] = {}
    for stub in stubs:
        index[(stub.session_id, stub.t, stub.occupant)] = stub
    out: list[OccupancyRow] = []
    for label in labels:
        stub = index.get((label.session_id, label.t, label.occupant))
        if stub is None:
            raise KeyError(
                f"no stub for session={label.session_id} t={label.t} occupant={label.occupant}"
            )
        class_id = label.class_id
        pair_human = label.pair_human_class or stub.pair_human_class
        pair_model = label.pair_model_class or stub.pair_model_class
        if bundle is not None:
            class_id = canonicalize_occupant_class(bundle, label.occupant, class_id)
            if pair_human:
                pair_human = canonicalize_occupant_class(bundle, "human", pair_human)
            if pair_model:
                pair_model = canonicalize_occupant_class(bundle, "model", pair_model)
        payload = stub.to_dict()
        payload.update(
            {
                "class_id": class_id,
                "annotator_id": label.annotator_id,
                "supersedes": row_id_for(stub),
                "row_id": None,
                "pair_human_class": pair_human,
                "pair_model_class": pair_model,
            }
        )
        out.append(OccupancyRow(**{k: payload.get(k) for k in OccupancyRow.__dataclass_fields__}))
    return out
