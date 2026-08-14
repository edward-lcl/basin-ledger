from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from basin_ledger.core.ledger import check_row
from basin_ledger.core.schema import OccupancyRow
from basin_ledger.core.snapshot import digest_text
from basin_ledger.core.taxonomies import TaxonomySet


def row_id_for(row: OccupancyRow) -> str:
    if row.row_id:
        return row.row_id
    key = "|".join(
        [
            row.trajectory_id,
            row.session_id,
            str(row.t),
            row.occupant,
            row.annotator_id,
            row.taxonomy_id,
            row.taxonomy_version,
            row.protocol_id,
            row.protocol_version,
        ]
    )
    return digest_text(key)


@dataclass
class Ledger:
    path: Path
    rows: list[OccupancyRow]

    @classmethod
    def load(cls, path: Path) -> Ledger:
        rows: list[OccupancyRow] = []
        if path.is_file():
            for line in path.read_text().splitlines():
                if not line.strip():
                    continue
                payload = json.loads(line)
                rows.append(OccupancyRow(**_row_fields(payload)))
        return cls(path=path, rows=rows)

    def ids(self) -> set[str]:
        return {row_id_for(row) for row in self.rows}

    def superseded_ids(self) -> set[str]:
        return {row.supersedes for row in self.rows if row.supersedes}

    def current(self) -> list[OccupancyRow]:
        dead = self.superseded_ids()
        return [row for row in self.rows if row_id_for(row) not in dead]

    def append(self, bundle: TaxonomySet, row: OccupancyRow) -> OccupancyRow:
        stored = OccupancyRow(**{**row.to_dict(), "row_id": row_id_for(row)})
        errors = check_row(bundle, stored)
        if errors:
            raise ValueError("; ".join(f"{e.field}: {e.message}" for e in errors))
        known = self.ids()
        if stored.row_id in known:
            raise ValueError(f"row_id already exists: {stored.row_id}")
        if stored.supersedes and stored.supersedes not in known:
            raise ValueError(f"supersedes unknown row: {stored.supersedes}")
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a") as handle:
            handle.write(json.dumps(stored.to_dict(), sort_keys=True) + "\n")
        self.rows.append(stored)
        return stored


def _row_fields(payload: dict) -> dict:
    return {k: payload.get(k) for k in OccupancyRow.__dataclass_fields__}
