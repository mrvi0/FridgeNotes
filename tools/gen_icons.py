#!/usr/bin/env python3
"""Генерация icon.png / poster.png для Fridge Notes."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OUT42 = ROOT / "42"
FONT = "C:/Windows/Fonts/arial.ttf"
FONT_BOLD = "C:/Windows/Fonts/arialbd.ttf"

PAPER = (242, 236, 214)
INK = (48, 44, 40)
MAGNET = (176, 48, 48)
FRIDGE = (180, 188, 196)


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(FONT_BOLD if bold else FONT, size)


def draw_icon(size: int = 256) -> Image.Image:
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    pad = size // 10
    d.rounded_rectangle([pad, pad // 2, size - pad, size - pad // 2], radius=size // 10,
                        fill=FRIDGE, outline=(90, 96, 102), width=max(2, size // 40))
    note = [pad + size // 6, pad + size // 5, size - pad - size // 6, size - pad - size // 8]
    d.rectangle(note, fill=PAPER, outline=INK, width=max(1, size // 50))
    d.ellipse([note[0] + size // 14, note[1] - size // 18, note[0] + size // 7, note[1] + size // 28],
              fill=MAGNET)
    for i in range(3):
        y = note[1] + size // 8 + i * (size // 12)
        d.line([note[0] + size // 16, y, note[2] - size // 16, y], fill=INK, width=max(1, size // 50))
    return img


def draw_poster(w: int = 512, h: int = 512) -> Image.Image:
    img = Image.new("RGB", (w, h), (28, 30, 32))
    d = ImageDraw.Draw(img)
    icon = draw_icon(280)
    img.paste(icon, ((w - 280) // 2, 60), icon)
    d.text((w // 2, 380), "FRIDGE NOTES", font=_font(42, True), fill=(236, 230, 218), anchor="mm")
    d.text((w // 2, 430), "sticky lore on every fridge", font=_font(20), fill=(160, 150, 140), anchor="mm")
    d.text((w // 2, 470), "Build 42", font=_font(18), fill=MAGNET, anchor="mm")
    return img


def main() -> None:
    OUT42.mkdir(parents=True, exist_ok=True)
    icon = draw_icon(256)
    icon.save(OUT42 / "icon.png")
    poster = draw_poster()
    poster.save(OUT42 / "poster.png")
    print(f"wrote {OUT42 / 'icon.png'}")
    print(f"wrote {OUT42 / 'poster.png'}")


if __name__ == "__main__":
    main()
