from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal

from jsonschema import Draft202012Validator

Occupant = Literal["human", "model", "pair"]

OCCUPANCY_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": [
        "taxonomy_id",
        "taxonomy_version",
        "protocol_id",
        "protocol_version",
        "snapshot_id",
        "trajectory_id",
        "session_id",
        "t",
        "occupant",
        "class_id",
        "evidence_span",
        "annotator_id",
    ],
    "properties": {
        "taxonomy_id": {"type": "string", "minLength": 1},
        "taxonomy_version": {"type": "string", "minLength": 1},
        "protocol_id": {"type": "string", "minLength": 1},
        "protocol_version": {"type": "string", "minLength": 1},
        "snapshot_id": {"type": "string", "minLength": 1},
        "trajectory_id": {"type": "string", "minLength": 1},
        "session_id": {"type": "string", "minLength": 1},
        "t": {"type": "integer", "minimum": 0},
        "occupant": {"enum": ["human", "model", "pair"]},
        "class_id": {"type": "string", "minLength": 1},
        "pair_human_class": {"type": ["string", "null"]},
        "pair_model_class": {"type": ["string", "null"]},
        "evidence_span": {"type": "string", "minLength": 1},
        "annotator_id": {"type": "string", "minLength": 1},
        "disagreement": {"type": ["boolean", "null"]},
        "supersedes": {"type": ["string", "null"]},
        "row_id": {"type": ["string", "null"]},
    },
}

CAMPAIGN_SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "type": "object",
    "additionalProperties": False,
    "required": [
        "human_taxonomy",
        "model_taxonomy",
        "protocol",
        "region_id",
        "snapshot_a",
        "snapshot_b",
        "n",
        "kappa",
        "delta_forbidden",
        "unavailable",
    ],
    "properties": {
        "human_taxonomy": {"type": "string"},
        "model_taxonomy": {"type": "string"},
        "protocol": {"type": "string"},
        "region_id": {"type": "string"},
        "snapshot_a": {"type": "string"},
        "snapshot_b": {"type": "string"},
        "n": {"type": "integer", "minimum": 1},
        "kappa": {"type": "number"},
        "delta_forbidden": {"type": "number"},
        "unavailable": {"type": "integer", "minimum": 0},
        "supersessions": {"type": "integer", "minimum": 0},
        "notes": {"type": "string"},
    },
}

_row_validator = Draft202012Validator(OCCUPANCY_SCHEMA)
_claim_validator = Draft202012Validator(CAMPAIGN_SCHEMA)


@dataclass(frozen=True)
class OccupancyRow:
    taxonomy_id: str
    taxonomy_version: str
    protocol_id: str
    protocol_version: str
    snapshot_id: str
    trajectory_id: str
    session_id: str
    t: int
    occupant: Occupant
    class_id: str
    evidence_span: str
    annotator_id: str
    pair_human_class: str | None = None
    pair_model_class: str | None = None
    disagreement: bool | None = None
    supersedes: str | None = None
    row_id: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "taxonomy_id": self.taxonomy_id,
            "taxonomy_version": self.taxonomy_version,
            "protocol_id": self.protocol_id,
            "protocol_version": self.protocol_version,
            "snapshot_id": self.snapshot_id,
            "trajectory_id": self.trajectory_id,
            "session_id": self.session_id,
            "t": self.t,
            "occupant": self.occupant,
            "class_id": self.class_id,
            "pair_human_class": self.pair_human_class,
            "pair_model_class": self.pair_model_class,
            "evidence_span": self.evidence_span,
            "annotator_id": self.annotator_id,
            "disagreement": self.disagreement,
            "supersedes": self.supersedes,
            "row_id": self.row_id,
        }


@dataclass(frozen=True)
class CampaignClaim:
    human_taxonomy: str
    model_taxonomy: str
    protocol: str
    region_id: str
    snapshot_a: str
    snapshot_b: str
    n: int
    kappa: float
    delta_forbidden: float
    unavailable: int
    supersessions: int = 0
    notes: str = ""


def validate_row_shape(payload: dict[str, Any]) -> list[str]:
    return [e.message for e in _row_validator.iter_errors(payload)]


def validate_claim_shape(payload: dict[str, Any]) -> list[str]:
    return [e.message for e in _claim_validator.iter_errors(payload)]
