#!/usr/bin/env python3
"""Build the Steam Workshop staging folder from the repository.

Run: python tools/stage_workshop.py
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _config import load, mod_root

ROOT = mod_root()
CFG = load(ROOT)
MOD_NAME = CFG["id"]
MOD_DIRS = tuple(CFG.get("version_dirs") or ["42", "42.22"]) + ("common",)
# dedupe while preserving order
_seen: set[str] = set()
MOD_DIRS = tuple(d for d in MOD_DIRS if not (d in _seen or _seen.add(d)))
TITLE = CFG.get("title") or MOD_NAME


def _tags_list(raw: object) -> list[str]:
    """Parse b4d.toml tags; PZ workshop.txt requires semicolon separators."""
    if isinstance(raw, list):
        parts = [str(t).strip() for t in raw if str(t).strip()]
    else:
        text = str(raw or "Build 42").replace(",", ";")
        parts = [p.strip() for p in text.split(";") if p.strip()]
    return parts or ["Build 42"]


def _allowed_workshop_tags() -> set[str] | None:
    """Load media/WorkshopTags.txt from a local PZ install when present."""
    candidates = [
        Path(r"C:/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/WorkshopTags.txt"),
        Path("/mnt/c/Program Files (x86)/Steam/steamapps/common/ProjectZomboid/media/WorkshopTags.txt"),
    ]
    for path in candidates:
        if path.is_file():
            return {ln.strip() for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()}
    return None


_tag_parts = _tags_list(CFG.get("tags") or "Build 42")
_allowed = _allowed_workshop_tags()
if _allowed is not None:
    _bad = [t for t in _tag_parts if t not in _allowed]
    if _bad:
        print(f"[B4D] WARN: unknown Workshop tags (not in WorkshopTags.txt): {', '.join(_bad)}")
        _tag_parts = [t for t in _tag_parts if t in _allowed] or ["Build 42"]
# SteamWorkshopItem.readWorkshopTxt splits tags= on ';' (not commas).
TAGS = ";".join(_tag_parts)
VISIBILITY = str(CFG.get("visibility") or "public").strip().lower() or "public"


def _running_in_wsl() -> bool:
    if os.environ.get("WSL_DISTRO_NAME") or os.environ.get("WSL_INTEROP"):
        return True
    try:
        return "microsoft" in Path("/proc/version").read_text(encoding="utf-8").lower()
    except OSError:
        return False


def _win_path_to_wsl(path: str) -> Path:
    s = path.replace("\\", "/")
    if len(s) >= 2 and s[1] == ":" and s[0].isalpha():
        return Path(f"/mnt/{s[0].lower()}") / s[2:].lstrip("/")
    return Path(path)


def zomboid_home() -> Path:
    raw = os.environ.get("ZOMBOID_USERPROFILE") or os.environ.get("USERPROFILE")
    if raw:
        if _running_in_wsl():
            return _win_path_to_wsl(raw) / "Zomboid"
        return Path(raw) / "Zomboid"

    parts = ROOT.parts
    if "Users" in parts:
        i = parts.index("Users")
        if i + 1 < len(parts):
            return Path(*parts[: i + 2]) / "Zomboid"
    return Path.home() / "Zomboid"


def mod_version() -> str:
    for info in ROOT.glob("*/mod.info"):
        for line in info.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("modversion="):
                return line.split("=", 1)[1].strip()
    return "0.0.0"


DESCRIPTION_FILE = ROOT / "docs" / "workshop-description.bbcode"


def build_workshop_txt(version: str) -> str:
    if DESCRIPTION_FILE.exists():
        desc_lines = DESCRIPTION_FILE.read_text(encoding="utf-8").replace("\r\n", "\n").split("\n")
        if desc_lines and desc_lines[-1] == "":
            desc_lines.pop()
    else:
        desc_lines = [TITLE]

    lines = ["version=1"]
    wid = str(CFG.get("workshop_id") or "").strip()
    if wid:
        # Required after first publish — without it the next Upload creates a new item.
        lines.append(f"id={wid}")
    lines.append(f"title={TITLE}")
    lines += [f"description={line}" for line in desc_lines]
    # tags=… are the Workshop categories the in-game PZ uploader applies on Create/Update
    lines += [f"tags={TAGS}", f"visibility={VISIBILITY}", f"modversion={version}"]
    return "\r\n".join(lines) + "\r\n"


def _remove_bogus_mnt_staging() -> None:
    up = os.environ.get("USERPROFILE") or ""
    candidates = [
        Path("/mnt/c/mnt/c/Users/vital/Zomboid/Workshop") / MOD_NAME,
        Path(r"C:\mnt\c\Users\vital\Zomboid\Workshop") / MOD_NAME,
    ]
    if up:
        drive = Path(up).drive
        if drive:
            candidates.append(
                Path(f"{drive}/mnt/c") / Path(up).relative_to(Path(up).anchor) / "Zomboid" / "Workshop" / MOD_NAME
            )
    for bogus in candidates:
        if bogus.exists():
            shutil.rmtree(bogus, ignore_errors=True)
            print(f"removed bogus staging: {bogus}", file=sys.stderr)


def main() -> None:
    workshop_root = zomboid_home() / "Workshop"
    stage = workshop_root / MOD_NAME

    _remove_bogus_mnt_staging()

    if stage.exists():
        shutil.rmtree(stage)
    mod_target = stage / "Contents" / "mods" / MOD_NAME
    mod_target.mkdir(parents=True)

    copied = 0
    for name in MOD_DIRS:
        src = ROOT / name
        if not src.is_dir():
            continue
        for path in src.rglob("*"):
            if path.is_dir():
                continue
            rel = path.relative_to(ROOT)
            dest = mod_target / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, dest)
            copied += 1

    preview_candidates = [ROOT / "dist" / "preview.png", ROOT / "42" / "poster.png"]
    preview_src = next((p for p in preview_candidates if p.exists()), None)
    if preview_src:
        shutil.copy2(preview_src, stage / "preview.png")

    version = mod_version()
    with open(stage / "workshop.txt", "w", encoding="utf-8", newline="") as fh:
        fh.write(build_workshop_txt(version))

    print(f"staging: {stage}")
    print(f"mod files: {copied} | version: {version}")
    print(f"preview.png: {'yes' if (stage / 'preview.png').exists() else 'NO'}")
    print(f"tags: {TAGS}")
    print(f"visibility: {VISIBILITY}")
    print("in the PZ uploader pick folder:", MOD_NAME)


if __name__ == "__main__":
    main()
