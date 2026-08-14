from __future__ import annotations

import os
from pathlib import Path

MARKER = "pyproject.toml"


def project_root() -> Path:
    env = os.environ.get("BASIN_LEDGER_ROOT")
    if env:
        return Path(env).expanduser().resolve()
    here = Path(__file__).resolve()
    for candidate in [here, *here.parents]:
        if (candidate / MARKER).is_file() and (candidate / "taxonomies").is_dir():
            return candidate
    raise RuntimeError("could not find basin-ledger root (set BASIN_LEDGER_ROOT)")


def taxonomies_dir() -> Path:
    return project_root() / "taxonomies"
