#!/usr/bin/env python3
"""Generate Workshop poster / mod icon from a reusable visual template.

Run: uv run --with pillow python tools/gen_icons.py
Reads b4d.toml:
  brand = "dossier"     # visual family (currently: dossier)
  motif = "stamp"       # papers | wrench | bag | car | stamp
  title / id            # lettering

Writes 42/poster.png (512) and 42/icon.png (256). Same art is suitable as
Workshop preview when stage_workshop copies poster → preview.png.

The dossier look: stained field paper, quarantine stamp, hazard corner,
metal title plate — then swap motif for the mod's subject.
"""
from __future__ import annotations

import hashlib
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _config import load, mod_root

ROOT = mod_root()
CFG = load(ROOT)

try:
    from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont
except ImportError as exc:
    raise SystemExit("Pillow required: uv run --with pillow python tools/gen_icons.py") from exc

FONT_BOLD_CANDIDATES = [
    "C:/Windows/Fonts/arialbd.ttf",
    "/mnt/c/Windows/Fonts/arialbd.ttf",
    "C:/Windows/Fonts/segoeuib.ttf",
    "/mnt/c/Windows/Fonts/segoeuib.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
FONT_CANDIDATES = [
    "C:/Windows/Fonts/arial.ttf",
    "/mnt/c/Windows/Fonts/arial.ttf",
    "C:/Windows/Fonts/segoeui.ttf",
    "/mnt/c/Windows/Fonts/segoeui.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]

PAPER = (214, 204, 184)
PAPER_DARK = (168, 156, 132)
INK = (36, 34, 30)
INK_SOFT = (70, 64, 56)
RUST = (148, 58, 42)
HAZARD_Y = (210, 170, 48)
HAZARD_K = (28, 26, 22)
METAL = (58, 62, 66)
METAL_EDGE = (120, 124, 128)
STAMP = (160, 36, 32)


def _font(size: int, bold: bool = False):
    cands = FONT_BOLD_CANDIDATES if bold else FONT_CANDIDATES
    for path in cands:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def _rng() -> random.Random:
    seed = hashlib.sha1(f"{CFG['id']}:{CFG.get('motif', '')}".encode()).hexdigest()
    return random.Random(int(seed[:12], 16))


def _noise_paper(w: int, h: int, rng: random.Random) -> Image.Image:
    img = Image.new("RGB", (w, h), PAPER)
    px = img.load()
    for y in range(h):
        for x in range(w):
            if (x + y) % 3 != 0:
                continue
            d = rng.randint(-18, 14)
            r, g, b = PAPER
            px[x, y] = (max(0, r + d), max(0, g + d - 2), max(0, b + d - 4))
    # coffee / dirt blotches
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(14):
        cx, cy = rng.randint(0, w), rng.randint(0, h)
        rad = rng.randint(12, 55)
        alpha = rng.randint(18, 45)
        tint = (PAPER_DARK[0], PAPER_DARK[1] - 8, PAPER_DARK[2] - 12, alpha)
        d.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=tint)
    img = img.filter(ImageFilter.GaussianBlur(radius=0.6))
    return img


def _hazard_corner(draw: ImageDraw.ImageDraw, w: int, h: int) -> None:
    band = 56
    # top-left hazard tape
    for i in range(-h, w, 28):
        draw.polygon(
            [(i, 0), (i + 14, 0), (i + 14 - band, band), (i - band, band)],
            fill=HAZARD_Y if (i // 28) % 2 == 0 else HAZARD_K,
        )
    draw.rectangle([0, 0, w, band], outline=HAZARD_K, width=2)


def _metal_plate(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], title: str) -> None:
    x0, y0, x1, y1 = box
    draw.rounded_rectangle([x0, y0, x1, y1], radius=10, fill=METAL, outline=METAL_EDGE, width=3)
    # rivets
    for x, y in ((x0 + 14, y0 + 14), (x1 - 14, y0 + 14), (x0 + 14, y1 - 14), (x1 - 14, y1 - 14)):
        draw.ellipse([x - 4, y - 4, x + 4, y + 4], fill=METAL_EDGE, outline=HAZARD_K)
    # title lines
    cx = (x0 + x1) // 2
    cy = (y0 + y1) // 2
    draw.text((cx, cy - 10), title[:28], font=_font(26, True), fill=(236, 230, 218), anchor="mm")
    draw.text((cx, cy + 22), "BUILD 42", font=_font(16, True), fill=HAZARD_Y, anchor="mm")


def _stamp(draw: ImageDraw.ImageDraw, cx: int, cy: int, text: str = "QUARANTINE") -> None:
    draw.ellipse([cx - 78, cy - 78, cx + 78, cy + 78], outline=STAMP, width=5)
    draw.ellipse([cx - 68, cy - 68, cx + 68, cy + 68], outline=STAMP, width=2)
    draw.text((cx, cy), text, font=_font(14, True), fill=STAMP, anchor="mm")


def _motif_papers(draw: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    for dx, dy, col in ((-18, 10, (230, 222, 205)), (0, 0, (238, 230, 214)), (16, -8, (222, 214, 198))):
        draw.rounded_rectangle([cx - 50 + dx, cy - 64 + dy, cx + 50 + dx, cy + 64 + dy], radius=6, fill=col, outline=INK_SOFT, width=2)
    draw.rectangle([cx - 28, cy - 40, cx + 28, cy - 28], fill=RUST)
    for i in range(4):
        y = cy - 10 + i * 14
        draw.line([cx - 30, y, cx + 30, y], fill=INK_SOFT, width=2)


def _motif_wrench(draw: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    draw.rounded_rectangle([cx - 16, cy - 70, cx + 16, cy + 50], radius=8, fill=METAL_EDGE, outline=INK, width=2)
    draw.ellipse([cx - 42, cy - 95, cx + 42, cy - 20], outline=METAL_EDGE, width=14)
    draw.ellipse([cx - 22, cy + 40, cx + 22, cy + 84], fill=METAL, outline=INK, width=2)


def _motif_bag(draw: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    draw.rounded_rectangle([cx - 55, cy - 35, cx + 55, cy + 70], radius=14, fill=(62, 78, 70), outline=INK, width=3)
    draw.arc([cx - 40, cy - 70, cx + 40, cy - 10], 200, 340, fill=INK, width=6)
    draw.rectangle([cx - 20, cy - 5, cx + 20, cy + 18], fill=HAZARD_Y, outline=INK, width=2)


def _motif_car(draw: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    draw.rounded_rectangle([cx - 70, cy - 10, cx + 70, cy + 35], radius=12, fill=(70, 78, 86), outline=INK, width=2)
    draw.polygon([(cx - 40, cy - 10), (cx - 20, cy - 45), (cx + 25, cy - 45), (cx + 50, cy - 10)], fill=(90, 100, 110), outline=INK)
    for wx in (cx - 40, cx + 40):
        draw.ellipse([wx - 18, cy + 20, wx + 18, cy + 56], fill=HAZARD_K, outline=METAL_EDGE, width=3)


def _motif_stamp(draw: ImageDraw.ImageDraw, cx: int, cy: int) -> None:
    _stamp(draw, cx, cy - 10, "B4D")
    draw.text((cx, cy + 95), "FILE COPY", font=_font(14, True), fill=STAMP, anchor="mm")


MOTIFS = {
    "papers": _motif_papers,
    "wrench": _motif_wrench,
    "bag": _motif_bag,
    "car": _motif_car,
    "stamp": _motif_stamp,
}


def draw_poster(w: int = 512, h: int = 512) -> Image.Image:
    rng = _rng()
    base = _noise_paper(w, h, rng)
    # vignette
    vig = Image.new("RGB", (w, h), (20, 18, 16))
    base = Image.blend(base, vig, 0.18)
    d = ImageDraw.Draw(base, "RGBA")

    # outer frame
    d.rectangle([10, 10, w - 11, h - 11], outline=INK, width=4)
    d.rectangle([18, 18, w - 19, h - 19], outline=PAPER_DARK, width=2)

    _hazard_corner(d, w, 70)

    # dossier header strip
    d.rectangle([28, 78, w - 28, 118], fill=(48, 52, 50))
    d.text((40, 98), "KNOX COUNTY  ·  FIELD DOSSIER", font=_font(15, True), fill=HAZARD_Y, anchor="lm")
    d.text((w - 40, 98), CFG.get("prefix") or CFG["id"][:6], font=_font(15, True), fill=(200, 200, 196), anchor="rm")

    motif = str(CFG.get("motif") or "stamp").lower()
    drawer = MOTIFS.get(motif, _motif_stamp)
    drawer(d, w // 2, 250)

    label = str(CFG.get("title") or CFG["id"]).replace(" [B42]", "").strip()
    _metal_plate(d, (48, 360, w - 48, 455), label)

    # serial from id hash
    serial = hashlib.sha1(CFG["id"].encode()).hexdigest()[:8].upper()
    d.text((40, h - 36), f"REF {serial}", font=_font(13), fill=INK_SOFT, anchor="lm")
    d.text((w - 40, h - 36), "NOT FOR PUBLIC RELEASE", font=_font(11, True), fill=RUST, anchor="rm")

    # faint rotated stamp
    stamp_layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stamp_layer)
    _stamp(sd, w - 120, 200, "INFECTED")
    stamp_layer = stamp_layer.rotate(-18, resample=Image.BICUBIC, expand=False)
    # cut opacity
    r, g, b, a = stamp_layer.split()
    a = ImageEnhance.Brightness(a).enhance(0.45)
    stamp_layer = Image.merge("RGBA", (r, g, b, a))
    base = Image.alpha_composite(base.convert("RGBA"), stamp_layer).convert("RGB")
    return base


def main() -> None:
    version_dir = ROOT / "42"
    version_dir.mkdir(parents=True, exist_ok=True)
    poster = draw_poster()
    poster.save(version_dir / "poster.png")
    try:
        resample = Image.Resampling.LANCZOS
    except AttributeError:  # Pillow < 9
        resample = Image.LANCZOS
    poster.resize((256, 256), resample).save(version_dir / "icon.png")
    print("brand:", CFG.get("brand", "dossier"), "motif:", CFG.get("motif", "stamp"))
    print("wrote:", (version_dir / "poster.png").relative_to(ROOT))
    print("wrote:", (version_dir / "icon.png").relative_to(ROOT))


if __name__ == "__main__":
    main()
