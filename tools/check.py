#!/usr/bin/env python3
"""Быстрые проверки структуры мода перед деплоем и коммитом.

Запуск: python tools/check.py
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MOD_ID = "FridgeNotes"
HAS_ITEMS = True
LANGS = ("EN", "RU")
problems: list[str] = []
notes: list[str] = []


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig", errors="replace")


root_info = ROOT / "mod.info"
if root_info.exists():
    problems.append("mod.info в корне мода: B42 читает манифест только из папки версии")
manifests = sorted(p for p in ROOT.glob("*/mod.info") if p.parent.name[:1].isdigit())
if not manifests:
    problems.append("нет ни одного <версия>/mod.info")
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
            problems.append(f"{info.relative_to(ROOT)}: пустое поле {key}")
    if fields.get("id") != MOD_ID:
        problems.append(f"{info.relative_to(ROOT)}: id должен остаться {MOD_ID}")
    if not fields.get("versionMin"):
        problems.append(f"{info.relative_to(ROOT)}: нет versionMin")
    mv = fields.get("modversion")
    if mv:
        versions[str(info.relative_to(ROOT))] = mv
    for key in ("poster", "icon"):
        ref = fields.get(key)
        if ref and not (vdir / ref).exists() and not (ROOT / ref).exists():
            problems.append(f"{info.relative_to(ROOT)}: {key}={ref}, но файла нет")
uniq = set(versions.values())
if len(uniq) > 1:
    problems.append("разный modversion в папках версии: " + ", ".join(f"{p}={v}" for p, v in sorted(versions.items())))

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
        problems.append(f"{script.relative_to(ROOT)}: тег base:uninteresting запрещён")
    for name in re.findall(r"^\s*item\s+([A-Za-z0-9_]+)", text, re.M):
        module = re.search(r"module\s+([A-Za-z0-9_]+)", text)
        full = f"{module.group(1)}.{name}" if module else name
        if full not in items:
            items[full] = script

if not items and HAS_ITEMS:
    problems.append("не найдено ни одного предмета в */media/scripts/*.txt")

names: dict[str, dict[str, str]] = {}
for lang in LANGS:
    sb = list(ROOT.glob(f"*/media/lua/shared/Translate/{lang}/Sandbox_{lang}.txt"))
    if not sb:
        problems.append(f"нет перевода песочницы для {lang}")
    if not HAS_ITEMS:
        continue
    path = ROOT / "common" / "media" / "lua" / "shared" / "Translate" / lang / "ItemName.json"
    if not path.exists():
        problems.append(f"нет локализации {lang}: {path.relative_to(ROOT)}")
        continue
    try:
        names[lang] = json.loads(read(path))
    except json.JSONDecodeError as exc:
        problems.append(f"{path.relative_to(ROOT)}: битый JSON ({exc})")

base = names.get("EN", {})
for item in items:
    if base and item not in base:
        problems.append(f"нет EN-перевода для {item}")
for lang, table in names.items():
    for item in items:
        if item not in table:
            problems.append(f"нет перевода {item} в {lang}")

for lua in ROOT.rglob("*.lua"):
    if ".git" in lua.parts:
        continue
    text = lua.read_text(encoding="utf-8", errors="replace")
    if "\t" in text:
        problems.append(f"{lua.relative_to(ROOT)}: табы вместо пробелов")

try:
    import lupa  # type: ignore

    runtime = lupa.LuaRuntime()
    for lua_file in ROOT.rglob("*.lua"):
        if ".git" in lua_file.parts:
            continue
        try:
            runtime.compile(lua_file.read_text(encoding="utf-8-sig", errors="replace"))
        except Exception as exc:  # noqa: BLE001
            problems.append(f"{lua_file.relative_to(ROOT)}: синтаксис Lua — {str(exc).splitlines()[0][:140]}")
except ImportError:
    notes.append("lupa не установлен — синтаксис Lua не проверялся (uv run --with lupa python tools/check.py)")

print(f"предметов: {len(items)} | локалей: {len(names)}")
for n in notes:
    print(f"  примечание: {n}")
if problems:
    print("\nПРОБЛЕМЫ:")
    for p in problems:
        print(f"  ✗ {p}")
    sys.exit(1)
print("OK: структура валидна")
