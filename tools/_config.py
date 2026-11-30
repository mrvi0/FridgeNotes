#!/usr/bin/env python3
"""Load b4d.toml from the mod repository root (parent of tools/)."""
from __future__ import annotations

import sys
from pathlib import Path

try:
    import tomllib
except ModuleNotFoundError:  # pragma: no cover
    import tomli as tomllib  # type: ignore


def mod_root() -> Path:
    return Path(__file__).resolve().parent.parent


def load(root: Path | None = None) -> dict:
    root = root or mod_root()
    path = root / "b4d.toml"
    if not path.exists():
        raise SystemExit(f"b4d.toml not found in {root}")
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    if not data.get("id"):
        raise SystemExit("b4d.toml: missing required field 'id'")
    data.setdefault("title", data["id"])
    data.setdefault("prefix", "")
    data.setdefault("tags", "Build 42")
    data.setdefault("has_items", True)
    data.setdefault("version_dirs", ["42", "42.22"])
    data.setdefault("author", "")
    data.setdefault("workshop_id", "")
    data.setdefault("version_min", "42.20")
    return data


if __name__ == "__main__":
    # tools/deploy.bat uses: python tools/_config.py id
    key = sys.argv[1] if len(sys.argv) > 1 else "id"
    cfg = load()
    val = cfg.get(key, "")
    if isinstance(val, list):
        print(",".join(str(x) for x in val))
    elif isinstance(val, bool):
        print("1" if val else "0")
    else:
        print(val)
