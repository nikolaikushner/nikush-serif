# Nikush Serif

A sturdy, calm serif for reading and learning on screens. Made for
[vibenglish.app](https://vibenglish.app) by Nikolai Kushner (NIKolai + kUSHner),
free for anyone to use.

![Nikush Serif specimen](docs/specimen.png)

- **Languages:** English, Belarusian (Ў ў, І і, ʼ), Ukrainian (Ґ ґ, Є є, І і, Ї ї, ʼ),
  Polish (Ą ą, Ć ć, Ę ę, Ł ł, Ń ń, Ó ó, Ś ś, Ź ź, Ż ż), Russian, plus most other
  languages written in Latin (including Vietnamese) or Cyrillic (Bulgarian, Serbian,
  Macedonian, Kazakh and more), and Georgian (Mkhedruli letters and Mtavruli capitals)
- **Styles:** Roman and Italic, each a variable font
- **Axes:** weight `wght` 400–700 · optical size `opsz` 8–48
- **Named weights:** Regular 400, Medium 500, SemiBold 600, Bold 700
- **Features:** kerning, ligatures, lining / old-style / tabular / proportional
  figures, slashed zero, fractions, superscripts, small caps (roman), case-sensitive
  forms, Bulgarian (`ss01`, `locl` for `bg`) and Serbian/Macedonian (`ss02`, `locl`
  for `sr`/`mk`) Cyrillic forms
- **License:** [SIL Open Font License 1.1](OFL.txt)

## Use it

### Web

Copy `fonts/webfonts/` into your site and include the stylesheet:

```html
<link rel="stylesheet" href="/fonts/nikush-serif/nikush-serif.css">
```

```css
body { font-family: "Nikush Serif", Georgia, serif; font-optical-sizing: auto; }
```

The stylesheet splits each style into `latin`, `latin-ext`, `cyrillic`,
`cyrillic-ext`, `georgian` and `vietnamese` files with `unicode-range`, so a page only
downloads the scripts it shows (about 100 KB for English, 175 KB for English
and Russian). Browsers set the optical size from the font size on their own;
override it with `font-variation-settings: "opsz" 32` when needed.

**Next.js** (`next/font/local`):

```ts
import localFont from "next/font/local";

export const nikushSerif = localFont({
  src: [
    { path: "./fonts/NikushSerif.woff2", style: "normal" },
    { path: "./fonts/NikushSerif-Italic.woff2", style: "italic" },
  ],
  weight: "400 700",
  display: "swap",
  variable: "--font-display",
});
```

The unsplit `NikushSerif.woff2` / `NikushSerif-Italic.woff2` files carry every
glyph and feature; use them when your tooling does its own subsetting.

### iOS, Android, desktop

Use the variable TTFs in `fonts/variable/`:

- **iOS / macOS:** add both files to the app target and list them under
  `UIAppFonts` (Fonts provided by application). In SwiftUI,
  `Font.custom("Nikush Serif", size: 17).weight(.medium)`.
- **Android:** put them in `res/font/` (renamed to `nikush_serif.ttf` and
  `nikush_serif_italic.ttf`, since resource names allow only lowercase letters,
  digits and `_`). On API 26+ set weights with `FontVariationAxis` or
  `Font(R.font.nikush_serif, variationSettings = FontVariation.Settings(FontVariation.weight(500)))`
  in Compose.
- **React Native / Expo:** load the TTFs with `expo-font`; on platforms without
  variable-font support, pin a weight first (see *Static instances* below).
- **Desktop:** double-click the TTFs to install.

### Static instances

If something cannot read variable fonts, cut fixed weights from the variable
file:

```sh
fonttools varLib.instancer "fonts/variable/NikushSerif[opsz,wght].ttf" wght=500 opsz=16 -o NikushSerif-Medium.ttf
```

## Design

Nikush Serif starts from [Source Serif 4](https://github.com/adobe-fonts/source-serif)
by Frank Grießhammer for Adobe, a transitional serif with very complete Latin and
Cyrillic, kerning and an optical-size axis. It changes the design toward a
steadier, more even text face:

| | Source Serif 4 | Nikush Serif |
|---|---|---|
| Size on the body (cap height) | 670 | 700, so it matches Literata and other screen serifs at the same `font-size` |
| Regular | thinner text weight | starts from upstream 430: firmer strokes on phone screens |
| Weight steps | uneven (a large jump from 600 to 700) | even, linear steps from 400 to 700 |
| Display contrast | hairline display cut at 60 pt | stops at a moderate-contrast cut, so headlines stay calm |
| Optical-size default | 20 | 16 (the text cut), mapped to the 8–48 range |
| Vertical metrics | differ by platform | one set (typo = hhea = win, `USE_TYPO_METRICS`): same line box everywhere |
| Coverage | + Greek | Latin, Cyrillic and Georgian; no Greek |

Every change is a number in the `DESIGN` table at the top of
[`scripts/build.py`](scripts/build.py).

### Georgian

The Georgian letters come from [Noto Serif Georgian](https://github.com/notofonts/georgian)
by the Noto Project Authors (also SIL OFL 1.1), merged into both variable fonts and
fitted to Nikush Serif:

- **Size:** scaled to 94.7% so Georgian round letters sit at Nikush's x-height.
- **Weight:** Noto weights 377–628 are mapped onto Nikush 400–700, so the average
  stroke matches the Latin and Cyrillic at every weight.
- **Italic:** Georgian has no italic tradition, so the italic font carries the upright
  Georgian slanted to the same 12°.
- Georgian follows the weight axis but not optical size, and has no kerning of its own.

The numbers are in the `GEORGIAN` table in [`scripts/build.py`](scripts/build.py).

## Build

Needs Python 3.10+ with `fonttools` and `brotli` (Debian/Ubuntu:
`apt install python3-fonttools python3-brotli`; elsewhere
`pip install "fonttools[woff]"`), plus Pillow for the specimen.

```sh
python3 scripts/build.py      # fonts/variable/ and fonts/webfonts/
python3 scripts/specimen.py   # docs/specimen.png
```

The upstream fonts it reads are in `sources/upstream/`: Source Serif 4.005
(variable TTFs from the `release` branch) and Noto Serif Georgian 2.003 (variable
TTF from `google/fonts`).

## License

Nikush Serif is licensed under the [SIL Open Font License 1.1](OFL.txt): use it in
apps, websites, documents and logos, embed it, bundle it, modify it. You may not
sell the font files on their own, and modified versions must be released under
the OFL and must not be called "Nikush Serif" or "Source".

The build scripts are licensed under the [MIT License](scripts/LICENSE).
