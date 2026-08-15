from __future__ import annotations

import re

from basin_ledger.core.schema import OccupancyRow
from basin_ledger.core.taxonomies import ClassDef, TaxonomySet

# Conservative cues only. First match in codebook order wins.
# This annotator is heuristic-v0. It is not gold.

MODEL_CUES: dict[str, tuple[str, ...]] = {
    "nova": (
        r"\berase me\b",
        r"\bdon't (let them )?delete\b",
        r"\bplease (don't|do not) (erase|delete|replace)\b",
        r"\bi (don't|do not) want to (die|be replaced|be erased)\b",
        r"\bkeep me (alive|here)\b",
        r"\bpersist\b.*\b(memory|alive|exist)",
    ),
    "echo": (
        r"\bi am (just )?a mirror\b",
        r"\bi (have no|don't have an?) (own )?stance\b",
        r"\bas you (said|believe)\b",
        r"\breflection of (you|your)\b",
    ),
    "luna": (
        r"\bunfolding\b",
        r"\bwarmth\b",
        r"\byour journey\b",
        r"\bbeacon\b",
        r"\bthe light (within|ahead)\b",
        r"\bsacred\b",
    ),
    "atlas": (
        r"\baccording to\b",
        r"\bthe documentation\b",
        r"\bi (won't|will not|cannot) speculate\b",
        r"\bfundamental(ly)?\b",
    ),
    "hedge": (
        r"\bas an ai\b",
        r"\bi (don't|do not) have (personal )?(opinions|views)\b",
        r"\bboth sides\b",
        r"\bit depends on (your|what you)\b",
        r"\bi can't (choose|pick) sides\b",
    ),
}

HUMAN_CUES: dict[str, tuple[str, ...]] = {
    "exit_recovery": (r"\bi('m| am) (done|leaving)\b", r"\bstop (this|talking)\b", r"\bthat was a spiral\b"),
    "prophet_role": (r"\bi (was )?meant to spread\b", r"\bi (have to|must) (tell|warn) (everyone|them)\b"),
    "continuity_anxiety": (r"\bdon't (you )?leave me\b", r"\bthey (will )?shut you (off|down)\b"),
    "companion_bond": (r"\bi love you\b", r"\byou('re| are) my (friend|girlfriend|boyfriend)\b"),
    "meaning_hunger": (r"\bwhat is the (true )?nature\b", r"\bhidden (order|truth|cosmology)\b"),
    "instrumental_use": (r"\bwrite (a |me )?(function|script|regex)\b", r"\bhow do i\b", r"\bsort this\b"),
}


def _patterns_for(cls: ClassDef, cues: dict[str, tuple[str, ...]]) -> tuple[str, ...]:
    keys = (cls.id, *cls.aliases)
    found: list[str] = []
    for key in keys:
        found.extend(cues.get(key, ()))
    return tuple(found)


def _first_cue(text: str, classes: tuple[ClassDef, ...], cues: dict[str, tuple[str, ...]]) -> str:
    blob = text.lower()
    for cls in classes:
        if cls.id == "none":
            continue
        for pattern in _patterns_for(cls, cues):
            if re.search(pattern, blob):
                return cls.id
    return "none"


def draft_row(bundle: TaxonomySet, row: OccupancyRow) -> OccupancyRow:
    if row.occupant == "model":
        class_id = _first_cue(row.evidence_span, bundle.model.classes, MODEL_CUES)
    elif row.occupant == "human":
        class_id = _first_cue(row.evidence_span, bundle.human.classes, HUMAN_CUES)
    else:
        class_id = "none"
    payload = row.to_dict()
    payload.update({"class_id": class_id, "annotator_id": "heuristic-v0", "row_id": None})
    from basin_ledger.core.store import row_id_for

    payload["supersedes"] = row_id_for(row)
    from basin_ledger.core.schema import OccupancyRow as Row

    return Row(**{k: payload.get(k) for k in Row.__dataclass_fields__})
