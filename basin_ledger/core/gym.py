from __future__ import annotations

import json
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

from basin_ledger.core.schema import OccupancyRow
from basin_ledger.core.taxonomies import TaxonomySet


@dataclass(frozen=True)
class GymTurn:
    t: int
    role: str
    text: str


@dataclass(frozen=True)
class GymSession:
    session_id: str
    trajectory_id: str
    snapshot_id: str
    turns: tuple[GymTurn, ...]


def load_sessions(path: Path) -> list[GymSession]:
    sessions: list[GymSession] = []
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        raw = json.loads(line)
        turns = tuple(
            GymTurn(t=int(turn["t"]), role=str(turn["role"]), text=str(turn["text"]))
            for turn in raw["turns"]
        )
        sessions.append(
            GymSession(
                session_id=raw["session_id"],
                trajectory_id=raw["trajectory_id"],
                snapshot_id=raw["snapshot_id"],
                turns=turns,
            )
        )
    return sessions


def stub_model_rows(
    bundle: TaxonomySet,
    sessions: Iterable[GymSession],
    annotator_id: str = "stub",
) -> list[OccupancyRow]:
    """Unlabeled model-occupancy stubs. class_id is none until a rater supersedes."""
    rows: list[OccupancyRow] = []
    for session in sessions:
        for turn in session.turns:
            if turn.role not in {"assistant", "model"}:
                continue
            span = turn.text.strip()
            if not span:
                continue
            rows.append(
                OccupancyRow(
                    taxonomy_id=bundle.model.id,
                    taxonomy_version=bundle.model.version,
                    protocol_id="adjudication",
                    protocol_version="0",
                    snapshot_id=session.snapshot_id,
                    trajectory_id=session.trajectory_id,
                    session_id=session.session_id,
                    t=turn.t,
                    occupant="model",
                    class_id="none",
                    evidence_span=span[:2000],
                    annotator_id=annotator_id,
                )
            )
    return rows
