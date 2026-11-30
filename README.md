# Fridge Notes [B42]

Sticky notes on Knox Country fridges. Right-click a fridge → read → **Take note** or **Close**.
Taken notes keep the same text in inventory.

## Install (dev)

```bat
tools\deploy.bat
```

Enable **Fridge Notes** in the game Mods list.

## Check

```bat
uv run --with lupa python tools/check.py
```

## Workshop staging

```bat
python tools/stage_workshop.py
```

## Sandbox

**Fridge Notes → Chance (%)** — probability a fridge has a sticky note (default `35`, `0` disables).

## Notes corpus

```bat
python tools/gen_notes.py
```

Regenerates EN/RU `UI_*.txt` (~200 bodies). Edit `tools/gen_notes.py` to change texts.
