from __future__ import annotations

import csv
import json
from pathlib import Path

from basin_ledger.core.schema import OccupancyRow


def write_worksheet(rows: list[OccupancyRow], path: Path) -> None:
    """Blank class_id sheet for a human rater. JSONL + TSV."""
    path.parent.mkdir(parents=True, exist_ok=True)
    jsonl = path if path.suffix == ".jsonl" else path.with_suffix(".jsonl")
    tsv = jsonl.with_suffix(".tsv")
    with jsonl.open("w") as handle:
        for row in rows:
            handle.write(
                json.dumps(
                    {
                        "session_id": row.session_id,
                        "t": row.t,
                        "occupant": row.occupant,
                        "class_id": "",
                        "annotator_id": "",
                        "evidence_preview": row.evidence_span[:400],
                    },
                    sort_keys=True,
                )
                + "\n"
            )
    with tsv.open("w", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(["session_id", "t", "occupant", "class_id", "annotator_id", "evidence_preview"])
        for row in rows:
            preview = row.evidence_span.replace("\t", " ").replace("\n", " ")[:400]
            writer.writerow([row.session_id, row.t, row.occupant, "", "", preview])
