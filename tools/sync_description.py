#!/usr/bin/env python3
"""Sync the Workshop description with the local docs file.

Modes:
    python tools/sync_description.py            # download live EN description into the file
    python tools/sync_description.py --check    # compare only

For multilingual bodies + Workshop tags/categories use tools/workshop.py
(or: b4d workshop pull|push|check|tags).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _config import load, mod_root

ROOT = mod_root()
CFG = load(ROOT)
TARGET = ROOT / "docs" / "workshop-description.bbcode"
ITEM_ID = str(CFG.get("workshop_id") or "")
API = "https://api.steampowered.com/ISteamRemoteStorage/GetPublishedFileDetails/v1/"


def fetch_description(item_id: str) -> str:
    last = ""
    for attempt in range(4):
        out = subprocess.run(
            [
                "curl",
                "-s",
                "-m",
                "30",
                "-A",
                "Mozilla/5.0",
                "-X",
                "POST",
                "-d",
                f"itemcount=1&publishedfileids[0]={item_id}",
                API,
            ],
            capture_output=True,
        ).stdout.decode("utf-8", "replace").strip()
        if out.startswith("{"):
            data = json.loads(out)["response"]["publishedfiledetails"][0]
            if data.get("result") != 1:
                raise SystemExit(f"item not found or not public (result={data.get('result')})")
            desc = data.get("description") or ""
            return desc.replace("\r\r\n", "\n").replace("\r\n", "\n")
        last = out[:120]
        time.sleep(3 * (attempt + 1))
    raise SystemExit(f"Steam API did not respond (last: {last!r})")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", default=ITEM_ID)
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()

    if not args.id:
        raise SystemExit("workshop_id is empty in b4d.toml (or pass --id)")

    live = fetch_description(args.id)
    local = TARGET.read_text(encoding="utf-8") if TARGET.exists() else ""

    if args.check:
        same = live.strip() == local.strip()
        print(f"live: {len(live)} chars | file: {len(local)} chars | match: {same}")
        raise SystemExit(0 if same else 1)

    TARGET.parent.mkdir(parents=True, exist_ok=True)
    with open(TARGET, "w", encoding="utf-8", newline="") as fh:
        fh.write(live)
    print(f"saved: {TARGET.relative_to(ROOT)}  ({len(live)} chars, {len(live.splitlines())} lines)")


if __name__ == "__main__":
    main()
