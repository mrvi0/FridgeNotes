#!/usr/bin/env bash
# Deploy repository into the Windows Zomboid mods folder + Workshop staging.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
MOD_ID="$(python3 "$SRC/tools/_config.py" id 2>/dev/null || python "$SRC/tools/_config.py" id)"

resolve_zomboid() {
  local profile=""
  if [[ -n "${USERPROFILE:-}" ]]; then
    profile="$USERPROFILE"
  elif [[ -n "${ZOMBOID_USERPROFILE:-}" ]]; then
    profile="$ZOMBOID_USERPROFILE"
  fi
  if [[ -n "$profile" ]]; then
    if [[ "$profile" =~ ^([A-Za-z]):[\\/](.*) ]]; then
      local drive="${BASH_REMATCH[1],,}"
      local rest="${BASH_REMATCH[2]//\\//}"
      profile="/mnt/${drive}/${rest}"
    fi
    echo "${profile%/}/Zomboid"
    return
  fi
  if [[ "$SRC" =~ ^(/mnt/[a-zA-Z]/Users/[^/]+) ]]; then
    echo "${BASH_REMATCH[1]}/Zomboid"
    return
  fi
  echo "${HOME}/Zomboid"
}

ZOMBOID="$(resolve_zomboid)"
DST="${ZOMBOID}/mods/${MOD_ID}"

[[ -f "$SRC/42/mod.info" ]] || {
  echo "[B4D] ERROR: 42/mod.info not found in $SRC (B42 reads the manifest only from the version folder)" >&2
  exit 1
}
mkdir -p "$(dirname "$DST")"

if command -v rsync >/dev/null 2>&1; then
  rsync -a --delete \
    --exclude '.git/' --exclude 'tools/' --exclude 'docs/' --exclude '__pycache__/' --exclude '.venv/' --exclude 'dist/' \
    --exclude 'AGENTS.md' --exclude 'README.md' --exclude 'CHANGELOG.md' --exclude '.gitignore' \
    --exclude '.gitattributes' --exclude 'b4d.toml' \
    --exclude '*.zip' --exclude '*.log' \
    "$SRC"/ "$DST"/
else
  rm -rf "$DST"
  mkdir -p "$DST"
  (cd "$SRC" && tar -cf - --exclude=.git --exclude=tools --exclude=docs --exclude=dist \
     --exclude=AGENTS.md --exclude=README.md --exclude=CHANGELOG.md --exclude=.gitignore \
     --exclude=b4d.toml .) | (cd "$DST" && tar -xf -)
fi

echo "[B4D] deployed $MOD_ID to $DST"
ls -1 "$DST"

if command -v python3 >/dev/null 2>&1; then
  python3 "$SRC/tools/stage_workshop.py" || echo "[B4D] WARN: stage_workshop.py failed — mods deployed, staging may be stale"
elif command -v python >/dev/null 2>&1; then
  python "$SRC/tools/stage_workshop.py" || echo "[B4D] WARN: stage_workshop.py failed — mods deployed, staging may be stale"
else
  echo "[B4D] WARN: python not found — skip Workshop staging"
fi
