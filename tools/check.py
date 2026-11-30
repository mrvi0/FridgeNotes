#!/usr/bin/env python3
"""Quick structure checks before deploy and commit.

Run: python tools/check.py
Checks: manifest, locales, item IDs, Lua tabs, translation keys, uninteresting tag.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _config import load, mod_root

ROOT = mod_root()
CFG = load(ROOT)
MOD_ID = CFG["id"]
HAS_ITEMS = bool(CFG.get("has_items", True))
LANGS = ("EN", "RU")
problems: list[str] = []
notes: list[str] = []


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


# 1. Manifest lives in the version folder (e.g. 42/mod.info), not the mod root.
root_info = ROOT / "mod.info"
if root_info.exists():
    problems.append("mod.info in mod root: B42 only reads the version folder (e.g. 42/mod.info)")
manifests = sorted(p for p in ROOT.glob("*/mod.info") if p.parent.name[:1].isdigit())
if not manifests:
    problems.append("no <version>/mod.info found — mod will not appear in the list")
versions: dict[str, str] = {}
for info in manifests:
    vdir = info.parent
    fields = {}
    for line in read(info).splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            fields[k.strip()] = v.strip()
    for key in ("name", "id", "description", "modversion", "author"):
        if not fields.get(key):
            problems.append(f"{info.relative_to(ROOT)}: empty field {key}")
    if fields.get("id") != MOD_ID:
        problems.append(f"{info.relative_to(ROOT)}: id must stay {MOD_ID} (public contract)")
    if not fields.get("versionMin"):
        problems.append(f"{info.relative_to(ROOT)}: missing versionMin")
    mv = fields.get("modversion")
    if mv:
        versions[str(info.relative_to(ROOT))] = mv
    for key in ("poster", "icon"):
        ref = fields.get(key)
        if ref and not (vdir / ref).exists() and not (ROOT / ref).exists():
            problems.append(f"{info.relative_to(ROOT)}: {key}={ref}, but file is missing next to the manifest")

uniq = set(versions.values())
if len(uniq) > 1:
    problems.append(
        "different modversion across version folders: "
        + ", ".join(f"{p}={v}" for p, v in sorted(versions.items()))
        + " (game may show the older one if 42.22 lags)"
    )

# 2. Item scripts
items: dict[str, Path] = {}
script_files = list(ROOT.glob("common/media/scripts/**/*.txt")) + list(ROOT.glob("*/media/scripts/**/*.txt"))
seen_scripts: set[Path] = set()
for script in script_files:
    script = script.resolve()
    if script in seen_scripts or "xui" in script.parts:
        continue
    seen_scripts.add(script)
    text = read(script)
    code = "\n".join(l for l in text.splitlines() if not l.strip().startswith(("--", "//", ";")))
    if "base:uninteresting" in code:
        problems.append(f"{script.relative_to(ROOT)}: tag base:uninteresting is forbidden")
    # Item definitions: `item Foo` / `item Foo {`. Skip recipe inputs: `item 1 [Base.X]`.
    for name in re.findall(r"^\s*item\s+([A-Za-z][A-Za-z0-9_]*)\b(?!\s*\[)", text, re.M):
        module = re.search(r"module\s+([A-Za-z0-9_]+)", text)
        full = f"{module.group(1)}.{name}" if module else name
        if full not in items:
            items[full] = script

if not items and HAS_ITEMS:
    problems.append("no items found in */media/scripts/*.txt")

# 3. Locales
names: dict[str, dict[str, str]] = {}
for lang in LANGS:
    if not HAS_ITEMS:
        sb = list(ROOT.glob(f"*/media/lua/shared/Translate/{lang}/Sandbox_{lang}.txt"))
        sb += list(ROOT.glob(f"common/media/lua/shared/Translate/{lang}/Sandbox_{lang}.txt"))
        if not sb:
            # Sandbox optional for brand-new scaffolds; warn only if Lua mentions Sandbox
            notes.append(f"no sandbox locale for {lang} (ok if the mod has no sandbox options)")
        continue
    path = ROOT / "common" / "media" / "lua" / "shared" / "Translate" / lang / "ItemName.json"
    if not path.exists():
        problems.append(f"missing {lang} locale: {path.relative_to(ROOT)}")
        continue
    try:
        names[lang] = json.loads(read(path))
    except json.JSONDecodeError as exc:
        problems.append(f"{path.relative_to(ROOT)}: bad JSON ({exc})")

base = names.get("EN", {})
for item in items:
    if base and item not in base:
        problems.append(f"missing EN translation for {item}")
for lang, table in names.items():
    for item in items:
        if item not in table:
            problems.append(f"missing {item} in {lang}")
    missing = set(base) - set(table)
    if missing:
        notes.append(f"{lang}: keys missing vs EN: {sorted(missing)}")

# 4. Lua hygiene
for lua in ROOT.rglob("*.lua"):
    if ".git" in lua.parts:
        continue
    text = lua.read_text(encoding="utf-8", errors="replace")
    if "\t" in text:
        problems.append(f"{lua.relative_to(ROOT)}: tabs instead of spaces")

# 5. Lua syntax (optional lupa)
try:
    import lupa  # type: ignore

    runtime = lupa.LuaRuntime()
    for lua_file in ROOT.rglob("*.lua"):
        if ".git" in lua_file.parts:
            continue
        try:
            runtime.compile(lua_file.read_text(encoding="utf-8-sig", errors="replace"))
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{lua_file.relative_to(ROOT)}: Lua syntax — {str(exc).splitlines()[0][:140]}")
except ImportError:
    notes.append("lupa not installed — Lua syntax skipped (uv run --with lupa python tools/check.py)")

# 6. Summary
print(f"items: {len(items)} | locales: {len(names)} | id: {MOD_ID}")
for n in notes:
    print(f"  note: {n}")
if problems:
    print("\nPROBLEMS:")
    for p in problems:
        print(f"  x {p}")
    sys.exit(1)
print("OK: structure is valid")
