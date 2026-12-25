# Usage guide

[Project home](../README.md) · [繁體中文](USAGE.zh-TW.md)

## Will it work with my reader?

Check two things before building a whole library of fonts.

1. **Can you import your own fonts?** The reader must accept the output format. A TrueType source produces a TTF and a CFF1 source produces an OTF. If the reader accepts only TTF, start with a TrueType font.
2. **Can you change the body font in this book?** Try a reflowable EPUB with a selectable reading font. The CLI changes font files only. It cannot change text baked into page images, rewrite a PDF or override a book’s embedded styles.

For general use, start with `--no-simplify`. This skips the default point-reduction step designed for [Witch(hunt) Reader on the Xteink X3](XTEINK-X3.md). The CLI still reports X3 limits. Other readers can have different limits.

See [installation examples](#install-on-your-reader) for Kobo, FBReader and KOReader, or choose a task below.

| Goal | Example |
| --- | --- |
| Start with one Regular file | [Iansui](#quick-start) |
| Try one level with a real Bold face | [GenKiMin2TW](#genkimin2tw) |
| Detect all four styles in one directory | [PT Serif](#pt-serif) |
| Select a family by filename with a wildcard | [Alegreya (wildcard)](#select-files-with-a-wildcard) |
| Pick just two OTF faces | [Bitter Pro](#bitter-pro) |
| Select specific files in a mixed directory | [Alegreya](#alegreya) |
| Prepare a large family for the X3 | [Large CJK family](XTEINK-X3.md#large-cjk-families) |
| Compare line breaks at the same weight | [Compare widths](#compare-widths) |
| Process several families in one shell command | [Batch builds](#batch-builds) |
| Find characters that may be missing on the X3 | [Inspect oversized glyphs](XTEINK-X3.md#inspect-oversized-glyphs) |

## Quick start

Use Python 3.11 or newer. From the project root on Linux or macOS, create a virtual environment and install the CLI. FreeType must be available to `freetype-py`. Some wheels bundle it.

```sh
git clone https://github.com/sungyachang/font-embolden.git
cd font-embolden
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
font-embolden --help
```

Supply your own static fonts. Set `FONT` to an existing file, then run the following commands. Replace `Iansui` in `--family` with your own prefix. Only omit the option if the source license allows using its name in a modified version.

```sh
FONT="./fonts/Iansui-Regular.ttf"
font-embolden inspect "$FONT"
font-embolden build "$FONT" --family Iansui --no-simplify -o output
font-embolden verify output
```

```text
output/
├── Iansui-K05/
│   ├── Iansui-K05-Regular.ttf
│   └── manifest.json
├── Iansui-K10/
│   ├── Iansui-K10-Regular.ttf
│   └── manifest.json
└── Iansui-K15/
    ├── Iansui-K15-Regular.ttf
    └── manifest.json
```

Start with **K05** for a subtle change or **K10** for a stronger effect. Check dense characters and punctuation at your usual reading size before choosing K15.

## How the levels work

For a Regular or Italic source at weight 400, the nominal stroke growth is as follows.

| Suffix | KOReader setting | OS/2 target | Growth at 1000 units per em |
| ------ | ---------------- | ----------: | --------------------------: |
| K05    | +½               |         450 |                      7.8125 |
| K10    | +1               |         500 |                      15.625 |
| K15    | +1½              |         550 |                     23.4375 |

Regular and Italic use fixed targets of 450, 500 and 550, which must exceed their source weights. Bold and Bold Italic each add 50, 100 or 150 to their own source weight. At K10 a 700 Bold becomes 800 and a 600 Bold becomes 700. For targets above 1000, choose a smaller step or `--keep-bold`.

KOReader can select an installed Medium face. This tool always synthesizes the requested change from the selected outlines. It does not interpolate between weights or create variable-font instances. Font metadata, style links and bounds are updated for each new family.

## Examples

Use one family per invocation. Supported inputs are standalone static monochrome TTF or OTF files with TrueType `glyf` or CFF1 outlines, including standard CID-keyed CFF1. Collections (TTC/OTC), variable fonts, CFF2, color fonts and nonstandard CFF scaling matrices are outside the supported set.

Choose the example that matches your files. Replace `./fonts` with your own input directory. The examples use separate family names or destinations so they can run in sequence. If you have already built a family, use a fresh output directory for another trial.

### GenKiMin2TW

To try **+½** with a Regular/Bold pair, pass both files and use `--levels 0.5`. The tool infers the styles even when the filenames end in `-R` and `-B`.

```sh
font-embolden build ./fonts/GenKiMin2TW-R.ttf ./fonts/GenKiMin2TW-B.ttf \
  --family GenKiMin2TW --levels 0.5 --no-simplify -o output
font-embolden verify output/GenKiMin2TW-K05
```

Regular goes from 400 to 450 and Bold from 700 to 750. Add `--keep-bold` to retain the original 700 Bold.

```text
output/GenKiMin2TW-K05/
├── GenKiMin2TW-K05-Regular.ttf
├── GenKiMin2TW-K05-Bold.ttf
└── manifest.json
```

### PT Serif

Use a directory when it contains one family. Inspect the inferred styles before building all three levels.

```sh
font-embolden inspect "./fonts/PT Serif"
font-embolden build "./fonts/PT Serif" --family PageSerif --no-simplify -o output
```

With Regular, Italic, Bold and Bold Italic, this produces **12 font files** across three folders. Discovery scans only the first directory level. It uses names, weights, style flags and filenames. A style of `null` in the inspection output means the tool will skip that face during discovery.

### Select files with a wildcard

When Alegreya, Alegreya Sans and Alegreya SC share a directory, use `Alegreya-*.ttf` to select only static fonts with the `Alegreya-` filename prefix. This example assumes that naming convention; adjust the pattern for your actual files.

```sh
font-embolden inspect "$HOME/Documents/Fonts/Alegreya Family"/Alegreya-*.ttf

font-embolden build "$HOME/Documents/Fonts/Alegreya Family"/Alegreya-*.ttf \
  --family QuietPage --no-simplify -o output/wildcard
```

Bash and Zsh expand the wildcard before the CLI runs. If a directory name contains spaces, quote the directory path and leave the wildcard outside the quotes.

### Bitter Pro

If you need Regular and Italic from a larger collection, list those two OTF files. Both receive the **+1** adjustment. The output stays in CFF1 format.

```sh
F="./fonts/Bitter Pro"
font-embolden build "$F/BitterPro-Regular.otf" "$F/BitterPro-Italic.otf" \
  --family MeadowSerif --levels 1 --no-simplify -o output
font-embolden verify output/MeadowSerif-K10
```

### Alegreya

A folder containing Alegreya, Alegreya Sans, Alegreya SC or macOS `._` sidecars can be ambiguous or fail inspection. Select the serif family explicitly and request only **+½** and **+1½**.

```sh
F="./fonts/Alegreya Family"
font-embolden build \
  --regular "$F/Alegreya-Regular.ttf" \
  --italic "$F/Alegreya-Italic.ttf" \
  --bold "$F/Alegreya-Bold.ttf" \
  --bold-italic "$F/Alegreya-BoldItalic.ttf" \
  --family RiverText --levels 0.5 1.5 --no-simplify -o output
```

Explicit paths override automatic discovery. Omit any unavailable styles. Here you get four files in each of `RiverText-K05` and `RiverText-K15`, including both italic styles.

### Compare widths

Build Iansui twice at **+1**. Different names let you switch between the versions in the reader without replacing either one.

```sh
FONT="./fonts/Iansui-Regular.ttf"
font-embolden build "$FONT" --family IansuiFlow --metrics koreader --levels 1 --no-simplify -o output/comparison
font-embolden build "$FONT" --family IansuiFixed --metrics preserve --levels 1 --no-simplify -o output/comparison
font-embolden verify output/comparison
```

Compare the same paragraph at identical margins and size. For the tested Iansui file, a full-width character with an advance of 1000 units uses 1016 in `IansuiFlow-K10` and 1000 in `IansuiFixed-K10`. Check where the lines break and whether neighboring characters touch.

### Batch builds

Use a shell loop for multiple families. Each invocation handles one directory. The subshell stops on the first failure and leaves your shell settings unchanged.

```sh
(
  set -e
  for pair in "PT Serif|PageSerif" "Bitter Pro|MeadowSerif"; do
    dir=${pair%|*}
    family=${pair#*|}
    font-embolden build "./fonts/$dir" --family "$family" --levels 0.5 --no-simplify -o output/batch
  done
  font-embolden verify output/batch
)
```

## Compare the two bold policies

Start both builds from the original files. Use distinct family names to install both versions side by side.

```sh
font-embolden build "./fonts/PT Serif" --family AllStyles --levels 1 -o output
font-embolden build "./fonts/PT Serif" --family NativeBold --keep-bold --levels 1 -o output
```

The manifest records the policy in `keep_bold`. Each processed style has a `strength` entry even when `--metrics preserve` keeps its advance delta at zero.

## Build options

| Option | Behavior |
| --- | --- |
| `-o DIR`, `--output DIR` | Required output root. Each level gets its own subdirectory. |
| `--levels 0.5 1 1.5` | All three by default. Put the list after positional inputs. |
| `--family NAME` | Override the prefix with 1–40 ASCII letters or digits. The default strips other characters from the source family name. |
| `--keep-bold` | Retain the Bold and Bold Italic outlines, weights and advances while updating family names and style links. |
| `--metrics koreader` | Default. Increase nonzero horizontal advances, including spaces. Line breaks can change. |
| `--metrics preserve` | Keep original advances and center the added width. Closely spaced outlines can touch. |
| `--no-simplify` | Skip X3 point reduction. Recommended for other readers. This does not change the weight or width policy. |
| `--force` | Replace an existing managed family only if its files still match the manifest. |

Run `font-embolden build --help` for all flags, including the four explicit style options.

## Install on your reader

Run `font-embolden verify output` for the quick start. Keep the full output directories and their manifests on your computer. For a first trial, install just the font files from one level, such as `output/Iansui-K10/`. If you built a multi-style family, include the matching italic and bold files.

The following links document **custom font import**. These readers have not been tested with this project’s output.

| Reader | Where to put the files |
| --- | --- |
| [Kobo eReaders](https://help.kobo.com/hc/en-us/articles/13009477876631-Load-fonts-onto-your-Kobo-eReader) | Connect over USB and copy the TTF or OTF files directly into the device’s `fonts` folder. Create it if needed. |
| [FBReader for Android 3.8+](https://fbreader.org/en/faq/question/preferences/fonts) | Copy the TTF or OTF files into a folder on the memory card and select the folder under **Settings → Fonts**. |
| [KOReader](https://koreader.rocks/koreader-user-guide.pdf#page=13) | Copy supported font files into the `fonts` directory inside the KOReader installation. KOReader can apply its own weight adjustment, so the final weight can differ from the file’s nominal weight. |

On other devices, follow the app’s font import instructions. A family folder in `output/` is a way to organize the files on your computer. The destination layout depends on the reader.

**Check the result in a book.** Select the new family, keep the size and margins fixed, and compare the same paragraph. Check line breaks, punctuation, accents, dense characters and all four styles. If the text looks unchanged, check whether the book forces a publisher font. If it looks too dark, check for additional weight or contrast adjustments in the reader.

## What the checks cover

Builds use a temporary directory and validate files before publishing each family. The tool preserves the sources, checks glyph order, character maps, layout tables and advances, and checks preserved bold outlines against the originals when using `--keep-bold`. It removes obsolete hint programs from changed TrueType outlines and invalidated signatures. Avoid simultaneous builds to the same destination.

`verify` checks the file set, SHA-256 digests, font checksums and glyph loading. The `X3 risks` count refers only to glyphs exceeding the tested X3 firmware’s limits. A nonzero count can coexist with a valid font, and zero does not guarantee that a particular reader will load the family. Inspect each file’s entry in `manifest.json` for details.

| Field | Meaning |
| --- | --- |
| `simplified` | Glyph IDs reduced to meet the point budget. |
| `degenerate` | Glyph IDs whose outlines FreeType could not embolden. |
| `oversize` | Glyph IDs still above a limit, with point and contour counts. |
| `at_risk` | Unicode mappings to oversized glyphs. Some glyphs have no direct mapping. |

### Common errors

| Message | What to do |
| --- | --- |
| `Multiple candidates` or `Multiple families` | Use the [explicit style options](#alegreya) to select files. |
| `FileExistsError` | Choose a new output directory. Use `--force` only to replace a verified family you no longer need. |
| `Modified output` | Keep your changes and build into another directory. Even an extra file can trigger this check. |
| `No output manifests` | Pass the generated family folder or its immediate parent. A copy containing only fonts cannot be verified this way. |

## Accuracy and development

In a separate earlier Linux check, all 54 font files from the then-current examples passed OpenType Sanitizer. Fontconfig identified the expected family and style for each file. This checks file structure and naming. It does not test a reader’s font selection or page rendering.

In the [reference tests](../VALIDATION.md), maximum absolute aggregate ink difference across 238 unhinted comparisons was **0.387%**. It reached **10.168%** with default FreeType hinting. These figures compare sampled glyphs against a FreeType implementation of crengine’s runtime calls. Rounding, hinting, shaping, the reader’s rendering engine and the display can all affect the result. These figures measure the tested samples, not accuracy on a particular device.

The basic tests generate their own fonts. Run them after installation from the project root.

```sh
python -m unittest discover -s tests -v
```

See [Algorithm and validation](../VALIDATION.md) for upstream source links, test fonts, optional Reader host tests, comparison images and a sample EPUB generator.

## License

The [MIT License](../LICENSE) covers project code and documentation only, not input or output fonts. Confirm that the source license permits modification and any intended redistribution. If Reserved Font Names (RFNs) apply, use `--family` to choose a distinct family name; adding K05/K10/K15 alone is not sufficient. The tool does not determine or enforce font licensing. See [font licenses and sources](FONT-LICENSES.md).
