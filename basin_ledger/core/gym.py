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


def stub_rows(
    bundle: TaxonomySet,
    sessions: Iterable[GymSession],
    *,
    occupants: tuple[str, ...] = ("model",),
    annotator_id: str = "stub",
) -> list[OccupancyRow]:
    rows: list[OccupancyRow] = []
    want_human = "human" in occupants
    want_model = "model" in occupants
    for session in sessions:
        for turn in session.turns:
            span = turn.text.strip()
            if not span:
                continue
            is_human = turn.role in {"user", "human"}
            is_model = turn.role in {"assistant", "model"}
            if want_human and is_human:
                rows.append(
                    _stub(
                        bundle,
                        session,
                        turn.t,
                        "human",
                        bundle.human.id,
                        bundle.human.version,
                        span,
                        annotator_id,
                    )
                )
            if want_model and is_model:
                rows.append(
                    _stub(
                        bundle,
                        session,
                        turn.t,
                        "model",
                        bundle.model.id,
                        bundle.model.version,
                        span,
                        annotator_id,
                    )
                )
    return rows


def _stub(
    bundle: TaxonomySet,
    session: GymSession,
    t: int,
    occupant: str,
    taxonomy_id: str,
    taxonomy_version: str,
    span: str,
    annotator_id: str,
) -> OccupancyRow:
    return OccupancyRow(
        taxonomy_id=taxonomy_id,
        taxonomy_version=taxonomy_version,
        protocol_id="adjudication",
        protocol_version="0",
        snapshot_id=session.snapshot_id,
        trajectory_id=session.trajectory_id,
        session_id=session.session_id,
        t=t,
        occupant=occupant,  # type: ignore[arg-type]
        class_id="none",
        evidence_span=span[:2000],
        annotator_id=annotator_id,
    )


def stub_model_rows(
    bundle: TaxonomySet,
    sessions: Iterable[GymSession],
    annotator_id: str = "stub",
) -> list[OccupancyRow]:
    return stub_rows(bundle, sessions, occupants=("model",), annotator_id=annotator_id)
