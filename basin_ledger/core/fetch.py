from __future__ import annotations

import json
from pathlib import Path

from basin_ledger.core.adapters import convert_lmsys_line
from basin_ledger.core.snapshot import digest_bytes

DEFAULT_DATASET = "allenai/WildChat-4.8M"
DEFAULT_SPLIT = "train"

# UltraChat is synthetic SFT. Keep the split mapping so old commands still run,
# but do not treat it as a finding population. See docs/DATASETS.md.
KNOWN_SPLITS: dict[str, str] = {
    "allenai/WildChat-4.8M": "train",
    "allenai/WildChat-1M": "train",
    "tucnguyen/ShareChat": "train",
    "HuggingFaceH4/ultrachat_200k": "train_sft",
    "lmsys/lmsys-chat-1m": "train",
}


def default_split(dataset: str) -> str:
    return KNOWN_SPLITS.get(dataset, DEFAULT_SPLIT)


def gym_filename(dataset: str, n: int) -> str:
    slug = dataset.split("/")[-1].lower().replace(".", "-")
    return f"{slug}.{n}.gym.jsonl"


def fetch_chat_slice(
    n: int,
    out: Path,
    *,
    dataset: str = DEFAULT_DATASET,
    split: str | None = None,
) -> dict:
    """Stream the first n rows of a public chat dataset into gym JSONL."""
    try:
        from datasets import load_dataset
    except ImportError as exc:
        raise RuntimeError("install gym extra: pip install '.[gym]'") from exc

    chosen_split = split or default_split(dataset)
    stream = load_dataset(dataset, split=chosen_split, streaming=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    kept = 0
    skipped = 0
    with out.open("w") as handle:
        for raw in stream:
            try:
                session = convert_lmsys_line(dict(raw))
            except (KeyError, TypeError, ValueError):
                skipped += 1
                continue
            if not session.turns:
                skipped += 1
                continue
            handle.write(
                json.dumps(
                    {
                        "session_id": session.session_id,
                        "trajectory_id": session.trajectory_id,
                        "snapshot_id": session.snapshot_id,
                        "source": dataset,
                        "turns": [
                            {"t": turn.t, "role": turn.role, "text": turn.text}
                            for turn in session.turns
                        ],
                    },
                    sort_keys=True,
                )
                + "\n"
            )
            kept += 1
            if kept >= n:
                break
    digest = digest_bytes(out.read_bytes())
    return {
        "n": kept,
        "skipped": skipped,
        "path": str(out),
        "digest": digest,
        "dataset": dataset,
        "split": chosen_split,
    }
