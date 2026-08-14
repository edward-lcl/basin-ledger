from __future__ import annotations

import json
from pathlib import Path

from basin_ledger.core.schema import OccupancyRow
from basin_ledger.core.store import _row_fields


def write_jsonl(path: Path, rows: list[OccupancyRow]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as handle:
        for row in rows:
            handle.write(json.dumps(row.to_dict(), sort_keys=True) + "\n")


def read_jsonl(path: Path) -> list[OccupancyRow]:
    rows: list[OccupancyRow] = []
    for line in path.read_text().splitlines():
        if line.strip():
            rows.append(OccupancyRow(**_row_fields(json.loads(line))))
    return rows
