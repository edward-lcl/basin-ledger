from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

import yaml

from basin_ledger.core.config import taxonomies_dir

NONE_ID = "none"
_VERSION_STEM = re.compile(r"^v(\d+)$")


@dataclass(frozen=True)
class ClassDef:
    id: str
    label: str
    include: str
    exclude: str
    aliases: tuple[str, ...] = ()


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
        resolved = resolve_class_id(self, class_id)
        return self.class_ids.index(resolved)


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


def _aliases(row: dict) -> tuple[str, ...]:
    raw = row.get("aliases") or ()
    if isinstance(raw, str):
        raw = [raw]
    aliases = tuple(str(item) for item in raw)
    if len(aliases) != len(set(aliases)):
        raise ValueError(f"duplicate aliases in class {row.get('id')!r}")
    return aliases


def _taxonomy(path: Path) -> Taxonomy:
    raw = _load_yaml(path)
    classes = tuple(
        ClassDef(
            id=row["id"],
            label=row["label"],
            include=row["include"].strip(),
            exclude=row["exclude"].strip(),
            aliases=_aliases(row),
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
    reserved = set(ids)
    for cls in classes:
        for alias in cls.aliases:
            if alias in reserved:
                raise ValueError(f"{path}: alias {alias!r} collides with a class id or alias")
            reserved.add(alias)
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


def available_versions(root: Path | None = None) -> tuple[str, ...]:
    base = root or taxonomies_dir()
    found: list[int] = []
    for path in (base / "human").glob("v*.yaml"):
        match = _VERSION_STEM.match(path.stem)
        if match and (base / "model" / path.name).is_file():
            found.append(int(match.group(1)))
    return tuple(str(n) for n in sorted(found))


def latest_version(root: Path | None = None) -> str:
    versions = available_versions(root)
    if not versions:
        raise FileNotFoundError("no taxonomy versions found")
    return versions[-1]


def resolve_class_id(taxonomy: Taxonomy, token: str) -> str:
    if token == NONE_ID:
        return NONE_ID
    if token in taxonomy.class_ids:
        return token
    for cls in taxonomy.classes:
        if token in cls.aliases:
            return cls.id
    raise KeyError(f"{token} not in {taxonomy.id}@{taxonomy.version}")


def canonicalize_occupant_class(bundle: TaxonomySet, occupant: str, class_id: str) -> str:
    if occupant == "human":
        return resolve_class_id(bundle.human, class_id)
    if occupant == "model":
        return resolve_class_id(bundle.model, class_id)
    return class_id


def load_taxonomies(
    root: Path | None = None,
    version: str | int | None = None,
) -> TaxonomySet:
    base = root or taxonomies_dir()
    chosen = latest_version(base) if version is None else str(version)
    human = _taxonomy(base / "human" / f"v{chosen}.yaml")
    model = _taxonomy(base / "model" / f"v{chosen}.yaml")
    forbidden = _forbidden(base / "pair" / f"forbidden_v{chosen}.yaml", human, model)
    if human.version != chosen or model.version != chosen or forbidden.version != chosen:
        raise ValueError(
            f"version mismatch: requested {chosen}, "
            f"human={human.version} model={model.version} forbidden={forbidden.version}"
        )
    digest = _digest([human.path, model.path, forbidden.path])
    return TaxonomySet(human=human, model=model, forbidden=forbidden, digest=digest)


def digest_payload(bundle: TaxonomySet) -> str:
    payload = {
        "human": {
            "id": bundle.human.id,
            "version": bundle.human.version,
            "classes": list(bundle.human.class_ids),
            "aliases": {c.id: list(c.aliases) for c in bundle.human.classes if c.aliases},
        },
        "model": {
            "id": bundle.model.id,
            "version": bundle.model.version,
            "classes": list(bundle.model.class_ids),
            "aliases": {c.id: list(c.aliases) for c in bundle.model.classes if c.aliases},
        },
        "forbidden": {
            "id": bundle.forbidden.id,
            "version": bundle.forbidden.version,
            "cells": [{"human": c.human, "model": c.model} for c in bundle.forbidden.cells],
        },
        "files_sha256": bundle.digest,
    }
    return json.dumps(payload, indent=2, sort_keys=True) + "\n"
