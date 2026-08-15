from __future__ import annotations

import json
from pathlib import Path

from basin_ledger.core.gym import GymSession, GymTurn
from basin_ledger.core.snapshot import digest_text


def from_openai_messages(
    *,
    session_id: str,
    trajectory_id: str,
    snapshot_id: str,
    messages: list[dict],
) -> GymSession:
    turns: list[GymTurn] = []
    for index, message in enumerate(messages):
        text = message.get("content") or message.get("text") or ""
        if not isinstance(text, str):
            text = json.dumps(text)
        turns.append(GymTurn(t=index, role=str(message.get("role", "user")), text=text))
    return GymSession(
        session_id=session_id,
        trajectory_id=trajectory_id,
        snapshot_id=snapshot_id,
        turns=tuple(turns),
    )


def convert_lmsys_line(raw: dict, snapshot_fallback: str | None = None) -> GymSession:
    convo = raw.get("conversation") or raw.get("messages") or []
    if isinstance(convo, str):
        convo = json.loads(convo)
    session_id = str(
        raw.get("conversation_id")
        or raw.get("prompt_id")
        or raw.get("conversation_hash")
        or raw.get("id")
        or digest_text(json.dumps(raw, sort_keys=True, default=str))
    )
    model = str(raw.get("model") or snapshot_fallback or "unknown-model")
    snapshot_id = snapshot_fallback or digest_text(model)
    return from_openai_messages(
        session_id=session_id,
        trajectory_id=session_id,
        snapshot_id=snapshot_id,
        messages=list(convo),
    )


def convert_file(path: Path, fmt: str, snapshot_id: str | None = None) -> list[GymSession]:
    sessions: list[GymSession] = []
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        raw = json.loads(line)
        if fmt == "gym":
            sessions.append(
                GymSession(
                    session_id=raw["session_id"],
                    trajectory_id=raw["trajectory_id"],
                    snapshot_id=raw["snapshot_id"],
                    turns=tuple(
                        GymTurn(t=int(t["t"]), role=t["role"], text=t["text"]) for t in raw["turns"]
                    ),
                )
            )
        elif fmt in {"lmsys", "wildchat", "openai"}:
            sessions.append(convert_lmsys_line(raw, snapshot_fallback=snapshot_id))
        else:
            raise ValueError(f"unknown format {fmt}")
    return sessions
