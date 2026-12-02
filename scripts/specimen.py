#!/usr/bin/env python3
"""Render docs/specimen.png from the built fonts (needs Pillow with libraqm)."""
from __future__ import annotations

from pathlib import Path

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
ROMAN = ROOT / "fonts" / "variable" / "PiaroSerif[wght].ttf"
ITALIC = ROOT / "fonts" / "variable" / "PiaroSerif-Italic[wght].ttf"

PAPER, INK, MUTED, ACCENT = "#FBFAF6", "#2B2D3A", "#8C8A84", "#E08A3C"
WIDTH, MARGIN = 2000, 110


def face(path: Path, size: int, wght: int) -> ImageFont.FreeTypeFont:
    font = ImageFont.truetype(str(path), size, layout_engine=ImageFont.Layout.RAQM)
    axes = TTFont(path)["fvar"].axes
    want = {"wght": wght}
    font.set_variation_by_axes(
        [min(max(want[a.axisTag], a.minValue), a.maxValue) for a in axes]
    )
    return font


def main() -> None:
    rows: list[tuple] = []  # (font, text, fill, advance, features)

    def add(path, size, wght, text, fill=INK, lead=1.3, gap=0, features=None):
        font = face(path, size, wght)
        for line in text.split("\n"):
            rows.append((font, line, fill, round(size * lead), features))
        rows.append((None, "", fill, gap, None))

    add(ROMAN, 34, 600, "PIARO SERIF  ·  VERSION 0.220", MUTED, gap=30, features=["case"])
    add(ROMAN, 170, 500, "Say what you like", lead=1.12)
    add(ITALIC, 170, 500, "Скажы, што любіш", lead=1.12, gap=60)
    add(
        ROMAN, 56, 400,
        "A calm, warm serif for texts and learning on screens. 12 words,\n"
        "3 verbs, 2 phrases, and 3 rules are due for review — “don’t” & “won’t”.",
        lead=1.5, gap=30,
    )
    add(
        ROMAN, 56, 400,
        "Спакойная антыква для чытання і навучання з экрана. У рудога\n"
        "вераб’я ў сховішчы пад фатэлем ляжаць нейкія зёлкі: № 1, 25 €, 100 ₽.",
        lead=1.5, gap=60,
    )
    for wght, label in ((400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")):
        add(ROMAN, 88, wght, f"{label} Hamburgefonstiv Объявление", lead=1.2)
        add(ITALIC, 88, wght, f"{label} Italic Hamburgefonstiv Объявление", lead=1.2, gap=14)
    rows.append((None, "", INK, 46, None))
    add(ROMAN, 30, 600, "SMALL TEXT", MUTED, gap=24, features=["case"])
    add(
        ROMAN, 36, 400,
        "Learning a language means reading the same shapes thousands of times, so every letter has to be calm,\n"
        "open and easy to tell apart. Мова вучыцца чытаннем, а чытанне любіць спакой.",
        lead=1.6,
    )
    rows.append((None, "", INK, 46, None))
    add(ROMAN, 30, 600, "NO LOOK-ALIKES · ARROWS", MUTED, gap=24, features=["case"])
    add(ROMAN, 112, 400, "Il1  O0  1010  Illinois 2011", lead=1.25)
    add(ROMAN, 76, 400, "cat -> кот   дом <- house", lead=1.3)
    rows.append((None, "", INK, 46, None))
    add(ROMAN, 30, 600, "BELARUSIAN · RUSSIAN · UKRAINIAN · POLISH", MUTED, gap=24, features=["case"])
    add(ROMAN, 52, 400, "У рудога вераб’я ў сховішчы пад фатэлем ляжаць нейкія гаючыя зёлкі.", lead=1.5)
    add(ROMAN, 52, 400, "Съешь же ещё этих мягких французских булок, да выпей чаю.", lead=1.5)
    add(ROMAN, 52, 400, "Чуєш їх, доцю, га? Кумедна ж ти, прощайся без ґольфів!", lead=1.5)
    add(ROMAN, 52, 400, "Pchnąć w tę łódź jeża lub ośm skrzyń fig. Zażółć gęślą jaźń.", lead=1.5)
    add(ITALIC, 96, 500, "Ўў Іі Ґґ Єє Її Ąą Ęę Łł Śś Żż", lead=1.35)
    rows.append((None, "", INK, 46, None))
    add(ROMAN, 30, 600, "FIGURES", MUTED, gap=24, features=["case"])
    add(ROMAN, 76, 400, "0123456789  lining (default)", lead=1.25)
    add(ROMAN, 76, 400, "0123456789  old-style", lead=1.25, features=["onum"])
    add(ROMAN, 76, 400, "0123456789  tabular", lead=1.25, features=["tnum"])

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
