#!/usr/bin/env python3
"""Импорт готового арта в мод: превью нарезки под требования Steam и игры.

Запуск:
    uv run --with pillow python tools/import_art.py "C:/path/to/art.png"

Делает из любого изображения:
    <версия>/poster.png   512x512  (список модов в игре)
    <версия>/icon.png     256x256  (иконка мода)
    dist/preview.png      512x512  (превью Workshop, копируется в staging скриптом stage_workshop.py)

Квадрат делается кропом по центру — композиция снимка не искажается.
"""
from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
VERSION_DIRS = [p for p in ROOT.iterdir() if p.is_dir() and p.name[:1].isdigit()]
POSTER = 512
ICON = 256
MAX_BYTES = 1000 * 1000  # лимит Steam на превью — 1 МБ


def center_square(img: Image.Image) -> Image.Image:
    w, h = img.size
    side = min(w, h)
    left = (w - side) // 2
    top = (h - side) // 2
    return img.crop((left, top, left + side, top + side))


def save_limited(img: Image.Image, path: Path) -> None:
    """Сохраняем PNG; если перебор по весу — пересохраняем с меньшей палитрой."""
    img.save(path, optimize=True)
    if path.stat().st_size > MAX_BYTES:
        img.convert("P", palette=Image.Palette.ADAPTIVE, colors=256).save(path, optimize=True)
    print(f"{path.relative_to(ROOT)}  {img.width}x{img.height}  {path.stat().st_size // 1024} KB")


def main() -> None:
    if len(sys.argv) < 2:
        print("usage: python tools/import_art.py <image.png>")
        raise SystemExit(2)
    src = Path(sys.argv[1])
    if not src.exists():
        raise SystemExit(f"нет файла: {src}")

    img = Image.open(src).convert("RGB")
    print(f"источник: {src.name}  {img.width}x{img.height}")
    square = center_square(img)

    poster = square.resize((POSTER, POSTER), Image.Resampling.LANCZOS)
    icon = square.resize((ICON, ICON), Image.Resampling.LANCZOS)

    for vdir in VERSION_DIRS:
        save_limited(poster, vdir / "poster.png")
        save_limited(icon, vdir / "icon.png")

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    save_limited(poster, dist / "preview.png")
    print("\nдальше: python tools/deploy.bat  и  python tools/stage_workshop.py")


if __name__ == "__main__":
    main()
