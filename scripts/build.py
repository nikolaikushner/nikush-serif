#!/usr/bin/env python3
"""Build Nikush Serif from its upstream base.

Nikush Serif is derived from Source Serif 4 (Adobe, SIL OFL 1.1). This script is
the whole "source" of the family: it reads the upstream variable fonts in
sources/upstream/ and applies every design decision listed in DESIGN below,
so the result is reproducible from a clean checkout.

    python3 scripts/build.py

Outputs:
    fonts/variable/NikushSerif[opsz,wght].ttf
    fonts/variable/NikushSerif-Italic[opsz,wght].ttf
    fonts/webfonts/*.woff2 + fonts/webfonts/nikush-serif.css
"""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

# Reproducible builds: fontTools stamps head.modified from this when set.
# 1796083200 = 2026-12-01T00:00:00Z, the 0.100 release date.
os.environ.setdefault("SOURCE_DATE_EPOCH", "1796083200")

from fontTools.otlLib.builder import buildStatTable
from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont, newTable
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables import ttProgram
from fontTools.ttLib.tables._f_v_a_r import NamedInstance
from fontTools.varLib import instancer
from fontTools.varLib.hvar import add_HVAR

ROOT = Path(__file__).resolve().parent.parent
UPSTREAM = ROOT / "sources" / "upstream" / "source-serif-4"
GEORGIAN_SRC = ROOT / "sources" / "upstream" / "noto-serif-georgian" / "NotoSerifGeorgian[wdth,wght].ttf"
OUT_VAR = ROOT / "fonts" / "variable"
OUT_WEB = ROOT / "fonts" / "webfonts"

FAMILY = "Nikush Serif"
PS_FAMILY = "NikushSerif"
VERSION = "0.110"
VENDOR = "NKSH"
COPYRIGHT = (
    "Copyright 2026 The Nikush Serif Project Authors (https://github.com/nikolaikushner/nikush-serif). "
    "Portions Copyright 2014 - 2023 Adobe (http://www.adobe.com/). "
    "Georgian portions Copyright 2022 The Noto Project Authors (https://github.com/notofonts/georgian)."
)
DESIGNER = (
    "Nikolai Kushner. Based on Source Serif 4 by Frank Grießhammer (Adobe); "
    "Georgian from Noto Serif Georgian (The Noto Project Authors)."
)
LICENSE_TEXT = (
    "This Font Software is licensed under the SIL Open Font License, Version 1.1. "
    "This license is available with a FAQ at: https://openfontlicense.org"
)
LICENSE_URL = "https://openfontlicense.org"
VENDOR_URL = "https://vibenglish.app"

# --------------------------------------------------------------------------
# DESIGN: how Nikush Serif differs from its base.
#
# Each axis is re-cut from the upstream design space. "src" values are
# positions in Source Serif 4's own axes; "axis" values are what Nikush Serif
# exposes. The range between them is interpolated linearly.
# --------------------------------------------------------------------------
DESIGN = {
    # Sturdier text weight: Regular starts from a slightly heavier cut than
    # upstream Regular so it holds up on phone screens, and the four weights
    # step evenly (upstream jumps sharply between 600 and 700).
    "wght": {"src": (430, 430, 700), "axis": (400, 400, 700)},
    # Calmer optical range: the display end stops well short of upstream's
    # hairline display cut, so headings keep moderate contrast; the default
    # (body text) sits a little toward the caption cut for a taller x-height.
    "opsz": {"src": (9, 17, 32), "axis": (8, 16, 48)},
    # Everything is drawn larger on the body: cap height 670 -> 700.
    "scale": 700 / 670,
}

# Georgian comes from Noto Serif Georgian (OFL), fitted to Nikush Serif:
GEORGIAN = {
    # Noto weights whose average stroke matches Nikush 400 and 700 after scaling.
    "wght": (377, 377, 628),
    # Georgian round letters (548 with overshoot) brought to Nikush's x-height (519).
    "scale": 519 / 548,
    # Georgian has no italic tradition: the italic gets it slanted to Nikush's 12 degrees.
    "italic_angle": 12.0,
}
GEORGIAN_RANGES = [(0x10A0, 0x10FF), (0x1C90, 0x1CBF), (0x2D00, 0x2D2F)]

WEIGHTS = [(400, "Regular"), (500, "Medium"), (600, "SemiBold"), (700, "Bold")]
OPSZ_STOPS = [(8, "8pt"), (16, "16pt"), (48, "48pt")]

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
    "georgian": "U+0589, U+10A0-10FF, U+1C90-1CBA, U+1CBD-1CBF, U+205A, U+2D00-2D2F, U+2E31",
    "latin": "U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, "
    "U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD",
}


def parse_ranges(spec: str) -> set[int]:
    out: set[int] = set()
    for part in spec.replace("U+", "").split(","):
        lo, _, hi = part.strip().partition("-")
        out.update(range(int(lo, 16), int(hi or lo, 16) + 1))
    return out


# Web subsets carry the features text on a page actually uses; small caps,
# superscripts and the like stay in the full files.
WEB_FEATURES = [
    "ccmp", "locl", "kern", "mark", "mkmk", "liga", "case",
    "lnum", "onum", "pnum", "tnum", "zero", "ss01", "ss02", "ss03",
]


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


def recut_axes(font: TTFont) -> None:
    """Re-cut the design space, then expose it under Nikush Serif's own axis values."""
    limits = {tag: DESIGN[tag]["src"] for tag in ("wght", "opsz")}
    instancer.instantiateVariableFont(font, limits, inplace=True, optimize=True)
    # Linear interpolation between the new ends: drop upstream's axis bending.
    if "avar" in font:
        del font["avar"]
    for axis in font["fvar"].axes:
        axis.minValue, axis.defaultValue, axis.maxValue = DESIGN[axis.axisTag]["axis"]


def rescale(font: TTFont) -> None:
    upem = font["head"].unitsPerEm
    scale_upem(font, round(upem * DESIGN["scale"]))
    font["head"].unitsPerEm = upem


def add_georgian(font: TTFont, italic: bool) -> None:
    """Merge Noto Serif Georgian's letters into the variable font, fitted in size and weight."""
    geo = TTFont(GEORGIAN_SRC)
    instancer.instantiateVariableFont(geo, {"wdth": 100, "wght": GEORGIAN["wght"]}, inplace=True)
    if "avar" in geo:
        del geo["avar"]
    upem = geo["head"].unitsPerEm
    scale_upem(geo, round(upem * GEORGIAN["scale"]))

    slant = math.tan(math.radians(GEORGIAN["italic_angle"])) if italic else 0.0
    src_glyf, src_gvar, src_hmtx = geo["glyf"], geo["gvar"], geo["hmtx"]
    glyf, gvar, hmtx = font["glyf"], font["gvar"], font["hmtx"]
    order = list(font.getGlyphOrder())
    classes = font["GDEF"].table.GlyphClassDef.classDefs
    cmaps = [t for t in font["cmap"].tables if t.isUnicode()]

    for cp, name in sorted(geo.getBestCmap().items()):
        if not any(lo <= cp <= hi for lo, hi in GEORGIAN_RANGES):
            continue
        if name not in glyf:
            glyph = src_glyf[name]
            variations = src_gvar.variations.get(name, [])
            if slant and glyph.numberOfContours > 0:
                coords, ctrl = src_glyf._getCoordinatesAndControls(name, src_hmtx.metrics, None)
                for tv in variations:
                    tv.calcInferredDeltas(coords, ctrl.endPts)
                    tv.coordinates = [
                        None if d is None else (d[0] + d[1] * slant, d[1]) for d in tv.coordinates
                    ]
                glyph.coordinates.transform(((1, 0), (slant, 1)))
                glyph.coordinates.toInt()
            for tv in variations:
                tv.roundDeltas()
            glyph.recalcBounds(src_glyf)
            glyf.glyphs[name] = glyph
            gvar.variations[name] = variations
            hmtx[name] = (src_hmtx[name][0], getattr(glyph, "xMin", 0))
            classes[name] = 1
            order.append(name)
        for table in cmaps:
            table.cmap[cp] = name

    font.setGlyphOrder(order)
    glyf.glyphOrder = order
    if "HVAR" in font:
        del font["HVAR"]
    add_HVAR(font)
    font["OS/2"].recalcUnicodeRanges(font)


def glyph_top(font: TTFont, chars: str) -> int:
    cmap = font.getBestCmap()
    return min(font["glyf"][cmap[ord(c)]].yMax for c in chars)


def set_names(font: TTFont, italic: bool) -> None:
    name = font["name"]
    fvar = font["fvar"]
    style = "Italic" if italic else "Regular"
    ps_prefix = PS_FAMILY + ("Italic" if italic else "")

    stale = {i.subfamilyNameID for i in fvar.instances}
    stale |= {i.postscriptNameID for i in fvar.instances if i.postscriptNameID != 0xFFFF}
    stale |= set(range(0, 26))
    name.names = [n for n in name.names if n.nameID not in stale]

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
    add(9, DESIGNER)
    add(11, VENDOR_URL)
    add(13, LICENSE_TEXT)
    add(14, LICENSE_URL)
    add(25, ps_prefix)

    opsz_default = DESIGN["opsz"]["axis"][1]
    fvar.instances = []
    for value, label in WEIGHTS:
        inst_name = label if not italic else ("Italic" if label == "Regular" else f"{label} Italic")
        inst = NamedInstance()
        inst.coordinates = {"wght": value, "opsz": opsz_default}
        inst.subfamilyNameID = name.addMultilingualName({"en": inst_name}, minNameID=256)
        inst.postscriptNameID = name.addMultilingualName(
            {"en": f"{PS_FAMILY}-{inst_name.replace(' ', '')}"}, minNameID=256
        )
        fvar.instances.append(inst)

    wght_values = [
        dict(value=v, name=n, **({"flags": 0x2, "linkedValue": 700} if v == 400 else {}))
        for v, n in WEIGHTS
    ]
    opsz_values = [
        dict(value=v, name=n, **({"flags": 0x2} if v == opsz_default else {})) for v, n in OPSZ_STOPS
    ]
    ital_value = (
        dict(value=1, name="Italic")
        if italic
        else dict(value=0, name="Roman", flags=0x2, linkedValue=1)
    )
    buildStatTable(
        font,
        [
            dict(tag="opsz", name="Optical Size", values=opsz_values),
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
    keep = {cp for cp in font.getBestCmap() if cp not in GREEK or cp in GREEK_KEEP}
    subset(font, keep)
    recut_axes(font)
    rescale(font)
    add_georgian(font, italic)
    set_names(font, italic)
    set_metrics(font, italic)
    set_rendering(font)

    OUT_VAR.mkdir(parents=True, exist_ok=True)
    out = OUT_VAR / f"{PS_FAMILY}{'-Italic' if italic else ''}[opsz,wght].ttf"
    from fontTools.misc.timeTools import timestampSinceEpoch

    font["head"].created = timestampSinceEpoch(int(os.environ["SOURCE_DATE_EPOCH"]))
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
    for file, italic in (("SourceSerif4Variable-Roman.ttf", False), ("SourceSerif4Variable-Italic.ttf", True)):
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
