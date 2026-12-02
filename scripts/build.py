#!/usr/bin/env python3
"""Build Nikush Serif.

This script is the whole "source" of the family: it reads the upstream
variable fonts in sources/upstream/ and applies every design decision listed
in DESIGN below, so the result is reproducible from a clean checkout.

    python3 scripts/build.py

Outputs:
    fonts/variable/NikushSerif[wght].ttf
    fonts/variable/NikushSerif-Italic[wght].ttf
    fonts/webfonts/*.woff2 + fonts/webfonts/nikush-serif.css
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Reproducible builds: fontTools stamps head.modified from this when set.
# 1796169600 = 2026-12-02T00:00:00Z, the 0.200 release date.
os.environ.setdefault("SOURCE_DATE_EPOCH", "1796169600")

from fontTools.misc.timeTools import timestampSinceEpoch
from fontTools.otlLib.builder import buildStatTable
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.varLib import instancer

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "sources" / "upstream" / "alegreya"
OUT_VAR = ROOT / "fonts" / "variable"
OUT_WEB = ROOT / "fonts" / "webfonts"

FAMILY = "Nikush Serif"
PS_FAMILY = "NikushSerif"
VERSION = "0.200"
VENDOR = "NKSH"
COPYRIGHT = (
    "Copyright 2026 The Nikush Serif Project Authors (https://github.com/nikolaikushner/nikush-serif). "
    "Portions Copyright 2011 The Alegreya Project Authors (https://github.com/huertatipografica/Alegreya)."
)
LICENSE_TEXT = (
    "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
    "This license is available with a FAQ at: https://openfontlicense.org"
)
LICENSE_URL = "https://openfontlicense.org"
VENDOR_URL = "https://github.com/nikolaikushner/nikush-serif"

# --------------------------------------------------------------------------
# DESIGN: what makes Nikush Serif a face for learning on small screens.
# --------------------------------------------------------------------------
DESIGN = {
    # Weight. "src" is the position in the upstream weight axis, "axis" is what
    # Nikush Serif exposes. Regular starts a little heavier so thin strokes hold
    # up on phone screens, and the four weights step evenly (upstream jumps
    # sharply between 400 and 500).
    "wght": {"src": (420, 420, 720), "axis": (400, 400, 700)},
    # Size on the body. Letters are drawn 8% larger, so lowercase reads bigger
    # at the same font size: x-height 452 -> 488, cap height 637 -> 688.
    "scale": 1.08,
    # Letter spacing, in font units added to every letter. Slightly open
    # spacing keeps letters apart at small sizes.
    "tracking": 8,
    # Figures. Lining figures (all the same height) are the default, because
    # they are what learners expect in dates, prices and exercises. Old-style
    # figures stay available through the `onum` feature.
    "lining_figures": True,
}

WEIGHTS = [(400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")]

# Latin + Cyrillic. Greek is dropped, apart from a few signs used as symbols.
GREEK = set(range(0x370, 0x400)) | set(range(0x1F00, 0x2000))
GREEK_KEEP = {0x03C0, 0x03A9, 0x0394, 0x03BC}

# Web subsets, following the unicode-range slicing Google Fonts uses.
WEB_SUBSETS = {
    "cyrillic-ext": "U+0460-052F, U+1C80-1C8A, U+20B4, U+2DE0-2DFF, U+A640-A69F, U+FE2E-FE2F",
    "cyrillic": "U+0301, U+0400-045F, U+0490-0491, U+04B0-04B1, U+2116",
    "vietnamese": "U+0102-0103, U+0110-0111, U+0128-0129, U+0168-0169, U+01A0-01A1, U+01AF-01B0, "
    "U+0300-0301, U+0303-0304, U+0308-0309, U+0323, U+0329, U+1EA0-1EF9, U+20AB",
    "latin-ext": "U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, "
    "U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, "
    "U+2C60-2C7F, U+A720-A7FF",
    "latin": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, "
    "U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD",
}

# Web subsets carry the features text on a page actually uses; small caps,
# superscripts and the like stay in the full files.
WEB_FEATURES = [
    "ccmp", "locl", "rvrn", "kern", "mark", "mkmk", "liga", "case",
    "lnum", "onum", "pnum", "tnum", "ss01",
]

DIGITS = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]


def parse_ranges(spec: str) -> set[int]:
    out: set[int] = set()
    for part in spec.replace("U+", "").split(","):
        lo, _, hi = part.strip().partition("-")
        out.update(range(int(lo, 16), int(hi or lo, 16) + 1))
    return out


def subset(font: TTFont, unicodes: set[int], features: list[str] | None = None) -> None:
    opts = Options()
    opts.layout_features = features or ["*"]
    opts.layout_scripts = ["*"]
    opts.name_IDs = ["*"]
    opts.name_languages = ["*"]
    opts.notdef_outline = True
    opts.glyph_names = True
    opts.recalc_bounds = True
    opts.drop_tables += ["DSIG"]
    sub = Subsetter(opts)
    sub.populate(unicodes=sorted(unicodes))
    sub.subset(font)


def lining_figures_default(font: TTFont) -> None:
    """Make 0-9 produce lining figures, and keep every figure feature working from them."""
    lining = {d: f"{d}.lf" for d in DIGITS}
    for table in font["cmap"].tables:
        if table.isUnicode():
            for i, d in enumerate(DIGITS):
                table.cmap[0x30 + i] = lining[d]

    def widen(coverage) -> None:
        if coverage is None or not set(DIGITS) & set(coverage.glyphs):
            return
        glyphs = set(coverage.glyphs) | {lining[d] for d in DIGITS if d in coverage.glyphs}
        coverage.glyphs = sorted(glyphs, key=font.getGlyphID)

    # Superscripts, fractions, ordinals and the rest were written for the old
    # default figures; teach them the new default too.
    for lookup in font["GSUB"].table.LookupList.Lookup:
        for st in lookup.SubTable:
            st = getattr(st, "ExtSubTable", st)
            mapping = getattr(st, "mapping", None)
            if mapping is not None:
                for d in DIGITS:
                    if d in mapping and lining[d] not in mapping and mapping[d] != lining[d]:
                        mapping[lining[d]] = mapping[d]
            alternates = getattr(st, "alternates", None)
            if alternates is not None:
                for d in DIGITS:
                    if d in alternates and lining[d] not in alternates:
                        alternates[lining[d]] = [d] + [g for g in alternates[d] if g != lining[d]]
            for attr in ("BacktrackCoverage", "InputCoverage", "LookAheadCoverage"):
                for coverage in getattr(st, attr, None) or []:
                    widen(coverage)


def recut_weight(font: TTFont) -> None:
    """Re-cut the weight range, then expose it under Nikush Serif's own axis values."""
    instancer.instantiateVariableFont(font, {"wght": DESIGN["wght"]["src"]}, inplace=True, optimize=True)
    # Linear interpolation between the new ends: drop upstream's axis bending.
    if "avar" in font:
        del font["avar"]
    for axis in font["fvar"].axes:
        axis.minValue, axis.defaultValue, axis.maxValue = DESIGN[axis.axisTag]["axis"]


def rescale(font: TTFont) -> None:
    upem = font["head"].unitsPerEm
    scale_upem(font, round(upem * DESIGN["scale"]))
    font["head"].unitsPerEm = upem


def add_tracking(font: TTFont, amount: int) -> None:
    """Open the spacing: every letter gets `amount` units, half on each side."""
    half = amount // 2
    glyf, hmtx = font["glyf"], font["hmtx"]
    spacing = {name for name in font.getGlyphOrder() if hmtx[name][0] > 0}

    for name in font.getGlyphOrder():
        if name not in spacing:
            continue  # combining marks keep zero width and stay where they are
        glyph = glyf[name]
        if glyph.isComposite():
            # Letters inside the composite have moved already; marks have not.
            for component in glyph.components:
                if component.glyphName not in spacing:
                    component.x += half
        elif glyph.numberOfContours > 0:
            glyph.coordinates.translate((half, 0))
        hmtx[name] = (hmtx[name][0] + amount, hmtx[name][1])
    for name in font.getGlyphOrder():
        glyph = glyf[name]
        glyph.recalcBounds(glyf)
        hmtx[name] = (hmtx[name][0], getattr(glyph, "xMin", 0) if glyph.numberOfContours else 0)

    # Anchors live in the letter's own coordinates, so they move with it.
    def shift(anchor, glyph_name) -> None:
        if anchor is not None and glyph_name in spacing:
            anchor.XCoordinate += half

    if "GPOS" in font:
        for lookup in font["GPOS"].table.LookupList.Lookup:
            for st in lookup.SubTable:
                st = getattr(st, "ExtSubTable", st)
                kind = type(st).__name__
                if kind == "MarkBasePos":
                    for g, rec in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
                        shift(rec.MarkAnchor, g)
                    for g, rec in zip(st.BaseCoverage.glyphs, st.BaseArray.BaseRecord):
                        for anchor in rec.BaseAnchor:
                            shift(anchor, g)
                elif kind == "MarkLigPos":
                    for g, rec in zip(st.MarkCoverage.glyphs, st.MarkArray.MarkRecord):
                        shift(rec.MarkAnchor, g)
                    for g, lig in zip(st.LigatureCoverage.glyphs, st.LigatureArray.LigatureAttach):
                        for comp in lig.ComponentRecord:
                            for anchor in comp.LigatureAnchor:
                                shift(anchor, g)
                elif kind == "MarkMarkPos":
                    for g, rec in zip(st.Mark1Coverage.glyphs, st.Mark1Array.MarkRecord):
                        shift(rec.MarkAnchor, g)
                    for g, rec in zip(st.Mark2Coverage.glyphs, st.Mark2Array.Mark2Record):
                        for anchor in rec.Mark2Anchor:
                            shift(anchor, g)
                elif kind == "CursivePos":
                    for g, rec in zip(st.Coverage.glyphs, st.EntryExitRecord):
                        shift(rec.EntryAnchor, g)
                        shift(rec.ExitAnchor, g)


def glyph_top(font: TTFont, chars: str) -> int:
    cmap = font.getBestCmap()
    return min(font["glyf"][cmap[ord(c)]].yMax for c in chars)


def set_names(font: TTFont, italic: bool) -> None:
    name = font["name"]
    fvar = font["fvar"]
    style = "Italic" if italic else "Regular"

    stale = {i.subfamilyNameID for i in fvar.instances}
    stale |= {i.postscriptNameID for i in fvar.instances if i.postscriptNameID != 0xFFFF}
    stale |= set(range(0, 26))
    if "STAT" in font:
        stat = font["STAT"].table
        stale |= {v.ValueNameID for v in stat.AxisValueArray.AxisValue} if stat.AxisValueArray else set()
        stale |= {stat.ElidedFallbackNameID}
    keep_axis_names = {axis.axisNameID for axis in fvar.axes}
    name.names = [n for n in name.names if n.nameID not in stale - keep_axis_names]

    def add(name_id: int, text: str) -> None:
        name.setName(text, name_id, 3, 1, 0x409)

    add(0, COPYRIGHT)
    add(1, FAMILY)
    add(2, style)
    add(3, f"{VERSION};{VENDOR};{PS_FAMILY}-{style}")
    add(4, FAMILY if not italic else f"{FAMILY} Italic")
    add(5, f"Version {VERSION}")
    add(6, f"{PS_FAMILY}-{style}")
    add(8, "Nikolai Kushner")
    add(11, VENDOR_URL)
    add(13, LICENSE_TEXT)
    add(14, LICENSE_URL)
    add(25, PS_FAMILY + ("Italic" if italic else ""))

    fvar.instances = []
    for value, label in WEIGHTS:
        inst_name = label if not italic else ("Italic" if label == "Regular" else f"{label} Italic")
        inst = NamedInstance()
        inst.coordinates = {"wght": value}
        inst.subfamilyNameID = name.addMultilingualName({"en": inst_name}, minNameID=256)
        inst.postscriptNameID = name.addMultilingualName(
            {"en": f"{PS_FAMILY}-{inst_name.replace(' ', '')}"}, minNameID=256
        )
        fvar.instances.append(inst)

    wght_values = [
        dict(value=v, name=n, **({"flags": 0x2, "linkedValue": 700} if v == 400 else {}))
        for v, n in WEIGHTS
    ]
    ital_value = (
        dict(value=1, name="Italic")
        if italic
        else dict(value=0, name="Roman", flags=0x2, linkedValue=1)
    )
    buildStatTable(
        font,
        [
            dict(tag="wght", name="Weight", values=wght_values),
            dict(tag="ital", name="Italic", values=[ital_value]),
        ],
        elidedFallbackName=2,
    )


def set_metrics(font: TTFont, italic: bool) -> None:
    os2, hhea, head = font["OS/2"], font["hhea"], font["head"]
    os2.achVendID = VENDOR
    os2.usWeightClass = 400
    os2.sxHeight = glyph_top(font, "xz")
    os2.sCapHeight = glyph_top(font, "HI")
    # One set of vertical metrics everywhere, so line boxes match across platforms.
    hhea.ascent, hhea.descent, hhea.lineGap = os2.sTypoAscender, os2.sTypoDescender, 0
    os2.sTypoLineGap = 0
    os2.usWinAscent, os2.usWinDescent = os2.sTypoAscender, -os2.sTypoDescender
    os2.fsSelection = (0x01 if italic else 0x40) | 0x80  # ITALIC / REGULAR + USE_TYPO_METRICS
    head.macStyle = 0x02 if italic else 0
    major, _, minor = VERSION.partition(".")
    head.fontRevision = int(major) + int(minor) / 1000
    head.created = timestampSinceEpoch(int(os.environ["SOURCE_DATE_EPOCH"]))


def set_rendering(font: TTFont) -> None:
    """Unhinted outlines: ask rasterisers for smoothing at every size."""
    gasp = newTable("gasp")
    gasp.gaspRange = {0xFFFF: 0x000F}
    font["gasp"] = gasp
    prep = newTable("prep")
    prep.program = ttProgram.Program()
    prep.program.fromBytecode(bytes([0xB8, 0x01, 0xFF, 0x85, 0xB0, 0x04, 0x8D]))
    font["prep"] = prep
    font["head"].flags |= 1 << 3


def build_one(src: Path, italic: bool) -> Path:
    font = TTFont(src)
    if DESIGN["lining_figures"]:
        lining_figures_default(font)
    keep = {cp for cp in font.getBestCmap() if cp not in GREEK or cp in GREEK_KEEP}
    subset(font, keep)
    recut_weight(font)
    rescale(font)
    add_tracking(font, DESIGN["tracking"])
    set_names(font, italic)
    set_metrics(font, italic)
    set_rendering(font)

    OUT_VAR.mkdir(parents=True, exist_ok=True)
    out = OUT_VAR / f"{PS_FAMILY}{'-Italic' if italic else ''}[wght].ttf"
    font.save(out)
    return out


def build_web(ttf: Path, italic: bool) -> list[str]:
    OUT_WEB.mkdir(parents=True, exist_ok=True)
    stem = f"{PS_FAMILY}{'-Italic' if italic else ''}"
    style = "italic" if italic else "normal"
    lo, hi = DESIGN["wght"]["axis"][0], DESIGN["wght"]["axis"][2]

    full = TTFont(ttf)
    full.flavor = "woff2"
    full.save(OUT_WEB / f"{stem}.woff2")
    have = set(full.getBestCmap())

    css = []
    for label, spec in WEB_SUBSETS.items():
        wanted = parse_ranges(spec) & have
        if not wanted:
            continue
        font = TTFont(ttf)
        subset(font, wanted, WEB_FEATURES)
        font.flavor = "woff2"
        file = f"{stem}.{label}.woff2"
        font.save(OUT_WEB / file)
        css.append(
            f"/* {label} */\n@font-face {{\n"
            f"  font-family: '{FAMILY}';\n  font-style: {style};\n  font-weight: {lo} {hi};\n"
            f"  font-display: swap;\n  src: url('{file}') format('woff2');\n"
            f"  unicode-range: {spec};\n}}\n"
        )
    return css


def main() -> int:
    css: list[str] = []
    for file, italic in (("Alegreya[wght].ttf", False), ("Alegreya-Italic[wght].ttf", True)):
        out = build_one(UPSTREAM / file, italic)
        print(f"built {out.relative_to(ROOT)}  {out.stat().st_size / 1024:.0f} KB")
        css += build_web(out, italic)
    header = f"/* {FAMILY} {VERSION} — SIL Open Font License 1.1 */\n\n"
    (OUT_WEB / "nikush-serif.css").write_text(header + "\n".join(css))
    for f in sorted(OUT_WEB.glob("*.woff2")):
        print(f"  {f.relative_to(ROOT)}  {f.stat().st_size / 1024:.0f} KB")
    return 0


if __name__ == "__main__":
    sys.exit(main())
