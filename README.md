# font-embolden

**English** · [繁體中文](README.zh-TW.md)

[![Tests](https://github.com/sungyachang/font-embolden/actions/workflows/tests.yml/badge.svg)](https://github.com/sungyachang/font-embolden/actions/workflows/tests.yml)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-blue)](https://www.python.org/)
[![MIT License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

**Give your favorite reading font a little more weight.**

When Regular feels too light and Bold too heavy, create an intermediate weight and use it in your e-reader or reading app. An offline CLI inspired by KOReader's Font Weight settings, font-embolden uses FreeType outline emboldening to generate standalone static TTF and OTF font families. The generated fonts do not require KOReader.

Originally developed for Xteink X3 and confirmed on a physical device running [Witch(hunt) Reader](https://github.com/jpirnay/witchhunt-reader).

![Original, K05, K10 and K15 font weight comparison](docs/assets/weight-comparison.png)

*Actual generated font outlines rendered at a fixed size. See [specimen details](docs/assets/SPECIMEN.md).*

## Features

- Three intermediate weights inspired by KOReader: **+½, +1, +1½**.
- Static TTF (TrueType) and OTF (CFF1, including standard CID-keyed CFF1) support for Latin and CJK fonts.
- Regular, Italic, Bold and Bold Italic each get heavier from their own source outlines. Missing styles stay absent. Use `--keep-bold` to retain the original bold faces.
- Separate, installable families with updated naming and style links.
- Choose KOReader-style advance-width expansion or preserve the original horizontal advances.
- Optional X3-specific outline simplification, with warnings for glyphs exceeding its rasterizer limits.
- Local processing, unchanged source files, and built-in verification.

## Installation

Python 3.11 or newer and FreeType (some freetype-py wheels bundle it). The following commands are for Linux/macOS:

```sh
git clone https://github.com/sungyachang/font-embolden.git
cd font-embolden
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
```

## Quick start

Supply your own static font. Replace the example name and path with your font's.

```sh
font-embolden build ./MyFont-Regular.ttf --family MyFont --no-simplify -o output
font-embolden verify output
```

For Witch(hunt) Reader on the X3, omit `--no-simplify` to enable the default X3-specific outline simplification.

```text
output/
├── MyFont-K05/
│   ├── MyFont-K05-Regular.ttf
│   └── manifest.json
├── MyFont-K10/
│   ├── MyFont-K10-Regular.ttf
│   └── manifest.json
└── MyFont-K15/
    ├── MyFont-K15-Regular.ttf
    └── manifest.json
```

Install the font files from your preferred family on your reader and select it in a reflowable book. Keep the complete output and manifests on your computer for verification.

## Weight levels

| Family suffix | Approx. KOReader step | Regular / Italic (from 400) | Bold / Bold Italic (from 700) |
| --- | ---: | ---: | ---: |
| K05 | +½ | 450 | 750 |
| K10 | +1 | 500 | 800 |
| K15 | +1½ | 550 | 850 |

Regular and Italic use fixed targets. By default this tool adds 50, 100 or 150 to the source weight of each bold face. Use `--keep-bold` for the previous behavior of changing only Regular and Italic.

KOReader can select a native Medium face; this tool synthesizes from the supplied outlines. Hinting, rendering and advance widths can affect the appearance and line breaks.

### Reading on an Xteink X3

![GenKiMin Alegreya TW at Original, K05, K10 and K15, enlarged 3× with the spacing from the X3 screenshots](docs/assets/x3/detail.png)

The same sentence in **GenKiMin Alegreya TW** on Witch(hunt) Reader. The X3 saved black-and-white screenshots. This preview reconstructs two-pass anti-aliasing at Normal darkness from the four TTF files. The gray tones are estimates.

In this example, each Chinese character advances 33 pixels in the original and 34 in all three heavier versions. That extra pixel moves the last character of the first line, 裡, to the next line. Try `--metrics preserve` to keep the original advances.

[Compare full pages](docs/assets/x3/overview.png) · [View the device screenshots and measurements](VALIDATION.md#physical-device-testing)

### Full-page X3 simulations with Alegreya and EB Garamond

Each page shows the same English adaptation of *The Bookshop After the Rain* at **16 pt with two-pass anti-aliasing and Normal darkness**. In Alegreya, *coffee.* moves to a new line at K05, leaving one less line of text on the first page.

The body text is simulated from the actual fonts. The footer comes from an X3 screenshot. Open any weight below for a **528 × 792 pixel** page. Line breaks and gray tones may vary on the device. [Rendering details](docs/assets/SPECIMEN.md#latin)

#### Alegreya

![Alegreya on X3, with Regular and K05 above K10 and K15](docs/assets/x3/alegreya.png)

[Regular](docs/assets/x3/alegreya/regular.png) · [K05](docs/assets/x3/alegreya/k05.png) · [K10](docs/assets/x3/alegreya/k10.png) · [K15](docs/assets/x3/alegreya/k15.png)

#### EB Garamond

![EB Garamond on X3, with Regular and K05 above K10 and K15](docs/assets/x3/eb-garamond.png)

[Regular](docs/assets/x3/eb-garamond/regular.png) · [K05](docs/assets/x3/eb-garamond/k05.png) · [K10](docs/assets/x3/eb-garamond/k10.png) · [K15](docs/assets/x3/eb-garamond/k15.png)

## Usage

```sh
# Inspect a source family
font-embolden inspect ./fonts/MyFont/

# Build one level from a directory containing a single family
font-embolden build ./fonts/MyFont/ --levels 1 --no-simplify -o family-output

# Keep the original Bold and Bold Italic outlines as in earlier builds
font-embolden build ./fonts/MyFont/ --keep-bold -o original-bold

# Keep the original horizontal advances
font-embolden build ./MyFont-Regular.ttf --levels 0.5 --metrics preserve --no-simplify -o fixed

# See all options
font-embolden build --help
```

Multiple explicit font files or style flags are also supported. See the [full usage guide](docs/USAGE.md) for examples, options, verification, and troubleshooting.

## Reader compatibility

Your reader must support importing the generated font format and selecting a body font. Supported sources are standalone static monochrome TrueType TTF and CFF1 OTF; TTC/OTC collections, variable fonts, CFF2 and color fonts are unsupported.

| Platform | Status |
| --- | --- |
| Xteink X3 / Witch(hunt) Reader | Author-confirmed physical device use; host rasterizer tests |
| KOReader | KOReader-style algorithm reference; output not yet device-tested |
| Kobo, FBReader | Custom-font import documented; output not yet tested |
| Other readers (including BOOX) | Compatibility depends on format support and renderer; not yet tested |

On X3, copy each generated font family (font files only) to its own directory under `/.crosspoint/fonts/` on the SD card. See the [X3 guide](docs/XTEINK-X3.md) for glyph limits, warnings and large-family memory constraints.

For other readers, `--no-simplify` is recommended; see [installation examples](docs/USAGE.md#install-on-your-reader). This tool cannot change text baked into images or PDF pages, or override a book's embedded styles.

## Documentation

- [Full usage guide](docs/USAGE.md) — examples, options, font import, verification and troubleshooting.
- [Xteink X3 guide](docs/XTEINK-X3.md) — installation, rasterizer limits and oversized glyphs.
- [Algorithm and validation](VALIDATION.md) — KOReader/FreeType references, host tests, limitations and reproducible development checks.

## License and credits

The [MIT License](LICENSE) covers project code and documentation only. Fonts retain their own licenses. Use fonts that permit modification, check redistribution terms and Reserved Font Names (RFNs), and choose a distinct `--family` name when required. See [font licenses and sources](docs/FONT-LICENSES.md).

Inspired by [KOReader](https://github.com/koreader/koreader); built on [FreeType](https://freetype.org/) and [fontTools](https://github.com/fonttools/fonttools). Thanks to [Witch(hunt) Reader](https://github.com/jpirnay/witchhunt-reader) for making custom fonts available on the X3.
