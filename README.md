# Piaro Serif

A calm, warm serif for texts and learning: made for reading long passages and
educational material on screens, especially phones. *Piaro* (пяро) is Belarusian for
a pen, the tool of both study and craft. By Nikolai Kushner, free for anyone to use.

![Piaro Serif specimen](docs/specimen.png)

- **Languages:** English, Belarusian (Ў ў, І і, ʼ), Ukrainian (Ґ ґ, Є є, І і, Ї ї, ʼ),
  Polish (Ą ą, Ć ć, Ę ę, Ł ł, Ń ń, Ó ó, Ś ś, Ź ź, Ż ż), Russian, plus most other
  languages written in Latin (including Vietnamese) or Cyrillic (Bulgarian, Serbian,
  Macedonian, Kazakh and more)
- **Styles:** Roman and a true Italic, each a variable font
- **Axis:** weight `wght` 400–700
- **Named weights:** Regular 400, Medium 500, SemiBold 600, Bold 700
- **Features:** kerning, ligatures, lining figures by default with old-style (`onum`)
  and tabular (`tnum`) alternatives, arrows from `->` and `<-`, fractions,
  superscripts, small caps, case-sensitive forms
- **License:** [SIL Open Font License 1.1](OFL.txt)

## Made for learning

| Choice | Why it helps a learner |
|---|---|
| Low contrast, sturdy strokes | Thin lines do not fade on a phone screen or in low light |
| Large lowercase | Letters read bigger at the same font size |
| Slightly open spacing | Letters stay apart at small sizes, so word shapes are easier to scan |
| Even weight steps | Regular, Medium, SemiBold and Bold form a clear hierarchy for words, rules and headings |
| Lining figures by default | Dates, prices and exercise numbers look the way learners expect |
| No look-alikes | The figure 1 has a long flag and the 0 is a narrow oval, so 1, I, l and 0, O are never confused |
| Arrows from `->` and `<-` | "word → translation" pairs can be typed on any keyboard |
| A true italic | Examples and translations stand apart from the main text |

One detail is a signature: the short mark on **ў** and **й** is drawn as a single
flick of a pen, thin where the pen lands and swelling to the right.

Each of these is a setting in the `DESIGN` table at the top of
[`scripts/build.py`](scripts/build.py).

## Use it

### Web

Copy `fonts/webfonts/` into your site and include the stylesheet:

```html
<link rel="stylesheet" href="/fonts/piaro-serif/piaro-serif.css">
```

```css
body { font-family: "Piaro Serif", Georgia, serif; }
```

The stylesheet splits each style into `latin`, `latin-ext`, `cyrillic`,
`cyrillic-ext` and `vietnamese` files with `unicode-range`, so a page only
downloads the scripts it shows: about 40 KB for English, 60 KB for English with
Belarusian, Russian or Ukrainian.

Old-style figures: `font-variant-numeric: oldstyle-nums`. Tabular figures for
tables and scores: `font-variant-numeric: tabular-nums`. To keep `->` and `<-` as
typed, for example in code: `font-feature-settings: "calt" 0`.

**Next.js** (`next/font/local`):

```ts
import localFont from "next/font/local";

export const piaroSerif = localFont({
  src: [
    { path: "./fonts/PiaroSerif.text.woff2", style: "normal" },
    { path: "./fonts/PiaroSerif-Italic.text.woff2", style: "italic" },
  ],
  weight: "400 700",
  display: "swap",
  variable: "--font-serif",
});
```

When your tooling cannot split a family by `unicode-range` (as with
`next/font/local`), use the one-file text bundle `PiaroSerif.text.woff2` /
`PiaroSerif-Italic.text.woff2` (about 72 KB each): Latin, Latin Extended and
Cyrillic with the text features. The unsplit `PiaroSerif.woff2` /
`PiaroSerif-Italic.woff2` files (about 125 KB each) carry every glyph and feature.

### iOS, Android, desktop

Use the variable TTFs in `fonts/variable/` (about 300 KB each):

- **iOS / macOS:** add both files to the app target and list them under
  `UIAppFonts` (Fonts provided by application). In SwiftUI,
  `Font.custom("Piaro Serif", size: 17).weight(.medium)`.
- **Android:** put them in `res/font/` (renamed to `piaro_serif.ttf` and
  `piaro_serif_italic.ttf`, since resource names allow only lowercase letters,
  digits and `_`). On API 26+ set weights with `FontVariationAxis` or
  `Font(R.font.piaro_serif, variationSettings = FontVariation.Settings(FontVariation.weight(500)))`
  in Compose.
- **React Native / Expo:** load the TTFs with `expo-font`; on platforms without
  variable-font support, pin a weight first (see *Static instances* below).
- **Desktop:** double-click the TTFs to install.

### Static instances

If something cannot read variable fonts, cut fixed weights from the variable
file:

```sh
fonttools varLib.instancer "fonts/variable/PiaroSerif[wght].ttf" wght=500 -o PiaroSerif-Medium.ttf
```

## Build

Needs Python 3.10+ with `fonttools` and `brotli` (Debian/Ubuntu:
`apt install python3-fonttools python3-brotli`; elsewhere
`pip install "fonttools[woff]"`), plus Pillow for the specimen.

```sh
python3 scripts/build.py      # fonts/variable/ and fonts/webfonts/
python3 scripts/specimen.py   # docs/specimen.png
```

The build reads the upstream fonts in `sources/upstream/` and is reproducible:
the same sources always give the same files.

## License

Piaro Serif is licensed under the [SIL Open Font License 1.1](OFL.txt): use it in
apps, websites, documents and logos, embed it, bundle it, modify it. You may not
sell the font files on their own, and modified versions must be released under
the OFL and must not be called "Piaro Serif". Copyright notices are in
[OFL.txt](OFL.txt).

The build scripts are licensed under the [MIT License](scripts/LICENSE).
