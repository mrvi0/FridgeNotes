# AGENTS.md — Fridge Notes

Правила папки `pz-mods` действуют целиком. Инструменты — через B4D (`b4d.toml`, `b4d upgrade`).

- Manifest: только `42/mod.info`.
- Префикс: `FN` (`FN.FridgeNote`, ModData key `FN` на предмете и на IsoObject холодильника).
- Код: `common/media/lua/{shared,server,client}/FN/*`; предмет — `common/media/scripts/items/FN_items.txt`.
- UX: ПКМ по fridge/freezer → Read → Take/Close. Лута в контейнере холодильника нет.
- Тексты: `tools/gen_notes.py` → `Translate/*/UI_*.txt` (`UI_FN_Body_001`…); не править UI вручную без нужды.
- Не подменяет ванильные предметы. Не использует `base:uninteresting`.
- Папки `Zomboid\mods` / `Workshop` руками не правим: `tools\deploy.bat`, `tools\stage_workshop.py`.
- Перед коммитом: `uv run --with lupa python tools/check.py`.
