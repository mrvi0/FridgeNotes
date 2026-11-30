#!/usr/bin/env python3
"""Сборка чистого архива мода для бэкапа."""
from __future__ import annotations

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
EXCLUDE_DIRS = {".git", "tools", "docs", "dist", "__pycache__", ".venv"}
EXCLUDE_FILES = {"AGENTS.md", "README.md", "CHANGELOG.md", "WORKSHOP.md", ".gitignore", ".gitattributes"}


def mod_version() -> str:
    for info in ROOT.glob("*/mod.info"):
        for line in info.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("modversion="):
                return line.split("=", 1)[1].strip()
    return "0.0.0"


def main() -> None:
    version = mod_version()
    DIST.mkdir(exist_ok=True)
    out = DIST / f"FridgeNotes-{version}.zip"
    count = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(ROOT.rglob("*")):
            rel = path.relative_to(ROOT)
            if any(part in EXCLUDE_DIRS for part in rel.parts):
                continue
            if path.is_dir() or rel.name in EXCLUDE_FILES or rel.suffix == ".log":
                continue
            if rel.suffix == ".zip":
                continue
            zf.write(path, arcname=str(Path("FridgeNotes") / rel))
            count += 1
    print(f"собрано файлов: {count}")
    print(f"архив: {out} ({out.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
