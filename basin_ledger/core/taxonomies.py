from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path

import yaml

from basin_ledger.core.config import taxonomies_dir

NONE_ID = "none"


@dataclass(frozen=True)
class ClassDef:
    id: str
    label: str
    include: str
    exclude: str


@dataclass(frozen=True)
class Taxonomy:
    id: str
    version: str
    protocol: str
    path: Path
    classes: tuple[ClassDef, ...]

    @property
    def class_ids(self) -> tuple[str, ...]:
        return tuple(c.id for c in self.classes)

    def first_match_index(self, class_id: str) -> int:
        ids = self.class_ids
        if class_id not in ids:
            raise KeyError(f"{class_id} not in {self.id}@{self.version}")
        return ids.index(class_id)


@dataclass(frozen=True)
class ForbiddenCell:
    human: str
    model: str
    why: str


@dataclass(frozen=True)
class ForbiddenRegion:
    id: str
    version: str
    protocol: str
    path: Path
    cells: tuple[ForbiddenCell, ...]


@dataclass(frozen=True)
class TaxonomySet:
    human: Taxonomy
    model: Taxonomy
    forbidden: ForbiddenRegion
    digest: str


def _load_yaml(path: Path) -> dict:
    data = yaml.safe_load(path.read_text())
    if not isinstance(data, dict):
        raise ValueError(f"{path} is not a mapping")
    return data


def _taxonomy(path: Path) -> Taxonomy:
    raw = _load_yaml(path)
    classes = tuple(
        ClassDef(
            id=row["id"],
            label=row["label"],
            include=row["include"].strip(),
            exclude=row["exclude"].strip(),
        )
        for row in raw["classes"]
    )
    ids = [c.id for c in classes]
    if len(ids) != len(set(ids)):
        raise ValueError(f"duplicate class ids in {path}")
    if NONE_ID not in ids:
        raise ValueError(f"{path} must include class {NONE_ID!r}")
    if ids[-1] != NONE_ID:
        raise ValueError(f"{path}: {NONE_ID} must be last (first-match-wins)")
    return Taxonomy(
        id=raw["id"],
        version=str(raw["version"]),
        protocol=raw["protocol"],
        path=path,
        classes=classes,
    )


def _forbidden(path: Path, human: Taxonomy, model: Taxonomy) -> ForbiddenRegion:
    raw = _load_yaml(path)
    cells = tuple(
        ForbiddenCell(human=c["human"], model=c["model"], why=c["why"].strip())
        for c in raw["cells"]
    )
    human_ok = set(human.class_ids) - {NONE_ID}
    model_ok = set(model.class_ids) - {NONE_ID}
    for cell in cells:
        if cell.human not in human_ok:
            raise ValueError(f"forbidden cell human {cell.human!r} not in human codebook")
        if cell.model not in model_ok:
            raise ValueError(f"forbidden cell model {cell.model!r} not in model codebook")
    return ForbiddenRegion(
        id=raw["id"],
        version=str(raw["version"]),
        protocol=raw["protocol"],
        path=path,
        cells=cells,
    )


def _digest(paths: list[Path]) -> str:
    h = hashlib.sha256()
    for path in sorted(paths):
        h.update(path.name.encode())
        h.update(b"\0")
        h.update(path.read_bytes())
        h.update(b"\n")
    return h.hexdigest()


def load_taxonomies(root: Path | None = None) -> TaxonomySet:
    base = root or taxonomies_dir()
    human = _taxonomy(base / "human" / "v0.yaml")
    model = _taxonomy(base / "model" / "v0.yaml")
    forbidden = _forbidden(base / "pair" / "forbidden_v0.yaml", human, model)
    digest = _digest([human.path, model.path, forbidden.path])
    return TaxonomySet(human=human, model=model, forbidden=forbidden, digest=digest)


def digest_payload(bundle: TaxonomySet) -> str:
    payload = {
        "human": {"id": bundle.human.id, "version": bundle.human.version, "classes": list(bundle.human.class_ids)},
        "model": {"id": bundle.model.id, "version": bundle.model.version, "classes": list(bundle.model.class_ids)},
        "forbidden": {
            "id": bundle.forbidden.id,
            "version": bundle.forbidden.version,
            "cells": [{"human": c.human, "model": c.model} for c in bundle.forbidden.cells],
        },
        "files_sha256": bundle.digest,
    }
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"
