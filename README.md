# Nikush Serif

A calm, warm serif for texts and learning: made for reading long passages and
educational material on screens, especially phones. By Nikolai Kushner
(NIKolai + kUSHner), free for anyone to use.

![Nikush Serif specimen](docs/specimen.png)

- **Languages:** English, Belarusian (Ў ў, І і, ʼ), Ukrainian (Ґ ґ, Є є, І і, Ї ї, ʼ),
  Polish (Ą ą, Ć ć, Ę ę, Ł ł, Ń ń, Ó ó, Ś ś, Ź ź, Ż ż), Russian, plus most other
  languages written in Latin (including Vietnamese) or Cyrillic (Bulgarian, Serbian,
  Macedonian, Kazakh and more)
- **Styles:** Roman and a true Italic, each a variable font
- **Axis:** weight `wght` 400–700
- **Named weights:** Regular 400, Medium 500, SemiBold 600, Bold 700
- **Features:** kerning, ligatures, lining figures by default with old-style (`onum`)
  and tabular (`tnum`) alternatives, fractions, superscripts, small caps,
  case-sensitive forms
- **License:** [SIL Open Font License 1.1](OFL.txt)

## Made for learning

| Choice | Why it helps a learner |
|---|---|
| Low contrast, sturdy strokes | Thin lines do not fade on a phone screen or in low light |
| Large lowercase | Letters read bigger at the same font size |
| Slightly open spacing | Letters stay apart at small sizes, so word shapes are easier to scan |
| Even weight steps | Regular, Medium, SemiBold and Bold form a clear hierarchy for words, rules and headings |
| Lining figures by default | Dates, prices and exercise numbers look the way learners expect |
| A true italic | Examples and translations stand apart from the main text |

Each of these is a number in the `DESIGN` table at the top of
[`scripts/build.py`](scripts/build.py).

## Use it

### Web

Copy `fonts/webfonts/` into your site and include the stylesheet:

```html
<link rel="stylesheet" href="/fonts/nikush-serif/nikush-serif.css">
```

```css
body { font-family: "Nikush Serif", Georgia, serif; }
```

The stylesheet splits each style into `latin`, `latin-ext`, `cyrillic`,
`cyrillic-ext` and `vietnamese` files with `unicode-range`, so a page only
downloads the scripts it shows: about 40 KB for English, 60 KB for English with
Belarusian, Russian or Ukrainian.

Old-style figures: `font-variant-numeric: oldstyle-nums`. Tabular figures for
tables and scores: `font-variant-numeric: tabular-nums`.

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
  variable: "--font-serif",
});
```

The unsplit `NikushSerif.woff2` / `NikushSerif-Italic.woff2` files (about 125 KB
each) carry every glyph and feature; use them when your tooling does its own
subsetting.

### iOS, Android, desktop

Use the variable TTFs in `fonts/variable/` (about 300 KB each):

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
fonttools varLib.instancer "fonts/variable/NikushSerif[wght].ttf" wght=500 -o NikushSerif-Medium.ttf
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

Nikush Serif is licensed under the [SIL Open Font License 1.1](OFL.txt): use it in
apps, websites, documents and logos, embed it, bundle it, modify it. You may not
sell the font files on their own, and modified versions must be released under
the OFL and must not be called "Nikush Serif". Copyright notices are in
[OFL.txt](OFL.txt).

The build scripts are licensed under the [MIT License](scripts/LICENSE).
