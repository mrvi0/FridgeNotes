#!/usr/bin/env python3
"""Workshop metadata: multilingual descriptions + tags/categories.

Source of truth in the mod repo:
  b4d.toml                          → title, tags, workshop_id, visibility
  docs/workshop-description.bbcode  → English body (also used by stage_workshop → workshop.txt)
  docs/workshop-descriptions.json   → localized bodies (en, ru, zh, …)

Commands:
  python tools/workshop.py check              # local vs live (EN) + print tags
  python tools/workshop.py pull               # download EN (+ locales if API key works)
  python tools/workshop.py push               # push all local locales + tags via Steam Web API
  python tools/workshop.py push --lang ru     # one language
  python tools/workshop.py tags               # show tags that will go into workshop.txt

Tags are written into Zomboid/Workshop/<id>/workshop.txt by stage_workshop.py so the
in-game PZ uploader applies categories on every Create/Update without picking them by hand.

Push needs STEAM_WEB_API_KEY. Personal keys often cannot edit PZ items — then use the
in-game uploader for EN+tags (workshop.txt) and set other languages on the Steam site,
or obtain a key that is allowed to Update the item.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _config import load, mod_root

ROOT = mod_root()
CFG = load(ROOT)

LANGS = {
    "en": 0,
    "de": 1,
    "fr": 2,
    "es": 5,
    "zh": 6,
    "ru": 8,
    "pl": 12,
    "tr": 21,
    "ptbr": 22,
    "uk": 25,
}

BBCODE = ROOT / "docs" / "workshop-description.bbcode"
JSON_FILE = ROOT / "docs" / "workshop-descriptions.json"
GET_DETAILS = "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/"
UPDATE = "https://api.steampowered.com/IPublishedFileService/Update/v1/"
PZ_APPID = 108600


def tags_list() -> list[str]:
    raw = CFG.get("tags", "Build 42")
    if isinstance(raw, list):
        return [str(t).strip() for t in raw if str(t).strip()]
    text = str(raw).replace(",", ";")
    return [p.strip() for p in text.split(";") if p.strip()] or ["Build 42"]


def tags_csv() -> str:
    """Human-readable list. workshop.txt uses tags_workshop() (semicolons)."""
    return ", ".join(tags_list())


def tags_workshop() -> str:
    """Delimiter required by SteamWorkshopItem.readWorkshopTxt (semicolon)."""
    return ";".join(tags_list())


def api_key() -> str:
    return (os.environ.get("STEAM_WEB_API_KEY") or os.environ.get("STEAM_API_KEY") or "").strip()


def item_id() -> str:
    wid = str(CFG.get("workshop_id") or "").strip()
    if not wid:
        raise SystemExit("workshop_id is empty in b4d.toml")
    return wid


def visibility_int() -> int | None:
    raw = str(CFG.get("visibility") or "public").strip().lower()
    return {"public": 0, "friends": 1, "private": 2}.get(raw)


def _post(url: str, fields: dict) -> dict:
    data = urllib.parse.urlencode(fields, doseq=True).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/x-www-form-urlencoded")
    req.add_header("User-Agent", "B4D-workshop/0.1")
    with urllib.request.urlopen(req, timeout=45) as resp:
        return json.loads(resp.read().decode("utf-8", "replace"))


def fetch_public(fid: str) -> dict:
    last = ""
    for attempt in range(4):
        try:
            data = _post(GET_DETAILS, {"itemcount": 1, "publishedfileids[0]": fid})
            detail = data["response"]["publishedfiledetails"][0]
            if detail.get("result") != 1:
                raise SystemExit(f"item not found (result={detail.get('result')})")
            return detail
        except (urllib.error.URLError, TimeoutError, KeyError, json.JSONDecodeError) as exc:
            last = str(exc)
            time.sleep(2 * (attempt + 1))
    raise SystemExit(f"Steam API did not respond: {last}")


def load_local_json() -> dict[str, str]:
    if not JSON_FILE.exists():
        return {}
    return json.loads(JSON_FILE.read_text(encoding="utf-8"))


def save_local_json(data: dict[str, str]) -> None:
    JSON_FILE.parent.mkdir(parents=True, exist_ok=True)
    JSON_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def ensure_en_bbcode(en: str) -> None:
    BBCODE.parent.mkdir(parents=True, exist_ok=True)
    BBCODE.write_text(en.replace("\r\n", "\n"), encoding="utf-8", newline="\n")


def cmd_tags(_args: argparse.Namespace) -> int:
    print(f"id: {CFG['id']}")
    print(f"workshop_id: {CFG.get('workshop_id') or '(empty)'}")
    print(f"title: {CFG.get('title')}")
    print(f"visibility: {CFG.get('visibility', 'public')}")
    print(f"tags ({len(tags_list())}): {tags_csv()}")
    print(f"workshop.txt line: tags={tags_workshop()}")
    print("PZ splits tags= on ';' — commas will not check any category in the uploader")
    return 0


def cmd_check(_args: argparse.Namespace) -> int:
    fid = item_id()
    live = fetch_public(fid)
    live_desc = (live.get("description") or "").replace("\r\r\n", "\n").replace("\r\n", "\n")
    local = BBCODE.read_text(encoding="utf-8") if BBCODE.exists() else ""
    live_tags = live.get("tags") or []
    if live_tags and isinstance(live_tags[0], dict):
        live_tag_names = [t.get("tag", "") for t in live_tags]
    else:
        live_tag_names = [str(t) for t in live_tags]

    same_desc = live_desc.strip() == local.strip()
    local_tags = tags_list()
    print(f"EN description match: {same_desc} (live {len(live_desc)} / local {len(local)})")
    print(f"local tags: {local_tags}")
    print(f"live tags:  {live_tag_names}")
    missing = [t for t in local_tags if t not in live_tag_names]
    extra = [t for t in live_tag_names if t not in local_tags]
    if missing:
        print(f"tags missing on Steam: {missing}")
    if extra:
        print(f"tags only on Steam: {extra}")
    ok = same_desc and not missing
    return 0 if ok else 1


def cmd_pull(args: argparse.Namespace) -> int:
    fid = item_id()
    detail = fetch_public(fid)
    en = (detail.get("description") or "").replace("\r\r\n", "\n").replace("\r\n", "\n")
    ensure_en_bbcode(en)
    data = load_local_json()
    data["en"] = en
    # Public API returns one language; keep other keys intact
    save_local_json(data)
    print(f"saved EN → {BBCODE.relative_to(ROOT)} and {JSON_FILE.relative_to(ROOT)}")
    live_tags = detail.get("tags") or []
    if live_tags and isinstance(live_tags[0], dict):
        print("live tags:", ", ".join(t.get("tag", "") for t in live_tags))
    if args.sync_tags and live_tags:
        names = [t.get("tag", str(t)) if isinstance(t, dict) else str(t) for t in live_tags]
        print("note: update b4d.toml tags manually to:", ",".join(names))
    return 0


def push_one(fid: str, lang: str, text: str, *, with_tags: bool) -> None:
    key = api_key()
    if not key:
        raise SystemExit("set STEAM_WEB_API_KEY (https://steamcommunity.com/dev/apikey)")
    fields = {
        "key": key,
        "appid": PZ_APPID,
        "publishedfileid": fid,
        "file_description": text,
        "language": LANGS[lang],
    }
    if lang == "en":
        fields["title"] = CFG.get("title") or CFG["id"]
        vis = visibility_int()
        if vis is not None:
            fields["visibility"] = vis
    if with_tags:
        fields["update_tags"] = "true"
        for i, tag in enumerate(tags_list()):
            fields[f"tags[{i}]"] = tag
    try:
        _post(UPDATE, fields)
    except urllib.error.HTTPError as exc:
        body = exc.read().decode("utf-8", "replace")[:400]
        raise SystemExit(
            f"Update failed HTTP {exc.code} for lang={lang}: {body}\n"
            "If this is a personal Web API key, Steam may refuse PZ workshop edits.\n"
            "Fallback: stage_workshop.py → in-game Upload (EN + tags from workshop.txt),\n"
            "then set other languages on the Steam Workshop page."
        ) from exc


def cmd_push(args: argparse.Namespace) -> int:
    fid = item_id()
    data = load_local_json()
    if BBCODE.exists():
        data["en"] = BBCODE.read_text(encoding="utf-8").replace("\r\n", "\n")
    if not data.get("en"):
        raise SystemExit(f"missing English description ({BBCODE})")

    langs = [args.lang] if args.lang else [k for k in LANGS if data.get(k)]
    if args.lang and args.lang not in data:
        raise SystemExit(f"no local text for lang={args.lang} in {JSON_FILE.name}")

    tags_once = True
    for lang in langs:
        text = data[lang]
        print(f"pushing {lang} ({len(text)} chars)" + (" + tags" if tags_once else ""))
        push_one(fid, lang, text, with_tags=tags_once)
        tags_once = False
        time.sleep(0.4)
    print("done")
    print(f"tags sent: {tags_csv()}")
    return 0


def main() -> None:
    ap = argparse.ArgumentParser(description="Workshop descriptions and tags")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("check", help="compare local EN + tags with live Workshop")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("pull", help="download live EN description into docs/")
    p.add_argument("--sync-tags", action="store_true", help="print live tags for b4d.toml")
    p.set_defaults(func=cmd_pull)

    p = sub.add_parser("push", help="upload local descriptions (+ tags) to Steam")
    p.add_argument("--lang", choices=sorted(LANGS), help="one language only")
    p.set_defaults(func=cmd_push)

    p = sub.add_parser("tags", help="show tags from b4d.toml (workshop.txt categories)")
    p.set_defaults(func=cmd_tags)

    args = ap.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
