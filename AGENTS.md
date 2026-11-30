# AGENTS.md — Fridge Notes

Правила папки `pz-mods` действуют целиком.

- Manifest: только `42/mod.info`.
- Префикс: `FN` (`FN.FridgeNote`, ModData key `FN`).
- Код: `common/media/lua/{shared,server,client}/FN/*`; предмет — `common/media/scripts/items/FN_items.txt`.
- Не подменяет ванильные предметы. Не использует `base:uninteresting`.
- Папки `Zomboid\mods` / `Workshop` руками не правим: `tools\deploy.bat`, `tools\stage_workshop.py`.
- Перед коммитом: `uv run --with lupa python tools/check.py`.
