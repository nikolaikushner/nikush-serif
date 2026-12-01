#!/usr/bin/env python3
"""Render docs/specimen.png from the built fonts (needs Pillow with libraqm)."""
from __future__ import annotations

from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ROMAN = ROOT / "fonts" / "variable" / "NikushSerif[opsz,wght].ttf"
ITALIC = ROOT / "fonts" / "variable" / "NikushSerif-Italic[opsz,wght].ttf"

PAPER, INK, MUTED, ACCENT = "#FBFAF6", "#2B2D3A", "#8C8A84", "#E08A3C"
WIDTH, MARGIN = 2000, 110


def face(path: Path, size: int, wght: int, opsz: float | None = None) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.RAQM)
    axes = TTFont(path)["fvar"].axes
    # Optical size follows the rendered size (specimen is drawn at 2x).
    want = {"wght": wght, "opsz": opsz if opsz is not None else size / 2}
    font.set_variation_by_axes(
        [min(max(want[a.axisTag], a.minValue), a.maxValue) for a in axes]
    )
    return font


def main() -> None:
    rows: list[tuple] = []  # (font, text, fill, advance, features)

    def add(path, size, wght, text, fill=INK, lead=1.3, gap=0, features=None, opsz=None):
        font = face(path, size, wght, opsz)
        for line in text.split("\n"):
            rows.append((font, line, fill, round(size * lead), features))
        rows.append((None, "", fill, gap, None))

    add(ROMAN, 34, 600, "NIKUSH SERIF  ·  VERSION 0.110", MUTED, gap=30, features=["case"])
    add(ROMAN, 170, 500, "Say what you like", lead=1.12)
    add(ITALIC, 170, 500, "Скажы, што любіш", lead=1.12, gap=60)
    add(
        ROMAN, 56, 400,
        "A sturdy, calm serif for reading and learning on screens. 12 words,\n"
        "3 verbs, 2 phrases, and 3 rules are due for review — “don’t” & “won’t”.",
        lead=1.5, gap=30,
    )
    add(
        ROMAN, 56, 400,
        "Спокойная антиква для чтения и учёбы с экрана. Съешь же\n"
        "ещё этих мягких французских булок, да выпей чаю: № 1, 25 €, 100 ₽.",
        lead=1.5, gap=60,
    )
    for wght, label in ((400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")):
        add(ROMAN, 88, wght, f"{label} Hamburgefonstiv Объявление", lead=1.2)
        add(ITALIC, 88, wght, f"{label} Italic Hamburgefonstiv Объявление", lead=1.2, gap=14)
    rows.append((None, "", INK, 46, None))
    add(ROMAN, 30, 600, "OPTICAL SIZE  8 · 16 · 48", MUTED, gap=24, features=["case"])
    for opsz in (8, 16, 48):
        add(ROMAN, 112, 400, "Raggedy quick fjords · Жизнь", opsz=opsz, lead=1.15)
    rows.append((None, "", INK, 46, None))
    add(ROMAN, 30, 600, "BELARUSIAN · UKRAINIAN · POLISH · GEORGIAN", MUTED, gap=24, features=["case"])
    add(ROMAN, 52, 400, "У рудога вераб’я ў сховішчы пад фатэлем ляжаць нейкія гаючыя зёлкі.", lead=1.5)
    add(ROMAN, 52, 400, "Чуєш їх, доцю, га? Кумедна ж ти, прощайся без ґольфів!", lead=1.5)
    add(ROMAN, 52, 400, "Pchnąć w tę łódź jeża lub ośm skrzyń fig. Zażółć gęślą jaźń.", lead=1.5)
    add(ROMAN, 52, 400, "აბგდევზთიკლმნოპჟრსტუფქღყშჩცძწჭხჯჰ · ᲡᲐᲥᲐᲠᲗᲕᲔᲚᲝ", lead=1.5)
    add(ITALIC, 96, 500, "Ўў Іі Ґґ Єє Її Ąą Ęę Łł Śś Żż", lead=1.35)
    rows.append((None, "", INK, 46, None))
    add(ROMAN, 30, 600, "FIGURES", MUTED, gap=24, features=["case"])
    add(ROMAN, 76, 400, "0123456789  lining", lead=1.25)
    add(ROMAN, 76, 400, "0123456789  old-style", lead=1.25, features=["onum"])
    add(ROMAN, 76, 400, "0123456789  tabular, slashed zero", lead=1.25, features=["tnum", "zero"])

    height = MARGIN * 2 + sum(r[3] for r in rows)
    image = Image.new("RGB", (WIDTH, height), PAPER)
    draw = ImageDraw.Draw(image)
    y = MARGIN
    for font, line, fill, advance, features in rows:
        if font is not None:
            draw.text((MARGIN, y + advance * 0.76), line, font=font, fill=fill, anchor="ls", features=features)
        y += advance
    draw.ellipse((WIDTH - MARGIN - 34, MARGIN, WIDTH - MARGIN, MARGIN + 34), fill=ACCENT)

    out = ROOT / "docs" / "specimen.png"
    out.parent.mkdir(exist_ok=True)
    image.save(out, optimize=True)
    print(f"wrote {out.relative_to(ROOT)} {image.size}")


if __name__ == "__main__":
    main()
