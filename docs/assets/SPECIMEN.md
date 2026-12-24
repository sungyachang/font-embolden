# Font weight specimen

[English README](../../README.md) · [繁體中文 README](../../README.zh-TW.md)

The [comparison image](weight-comparison.png) uses the original font files and the actual output of font-embolden 0.1.0. No image filter, artificial stroke, or simulated CSS weight was applied.

| Source | Version | Outline type |
| --- | --- | --- |
| [Merriweather Regular](https://github.com/SorkinType/Merriweather) | 2.100 | Static TrueType |
| [Noto Serif CJK TC Regular](https://github.com/notofonts/noto-cjk) | 2.003 | Static CFF1 |

Both original faces have OS/2 weight 400. For the Chinese specimen, the Traditional Chinese face was extracted from Noto Serif CJK's regular TTC and subset to the displayed sentence using fontTools before building. The subset is used for both the original and generated samples; the CLI itself does not accept TTC inputs.

The Latin source is the full static Merriweather Regular face. Both sources were processed with the default advance-width policy and without X3-specific point reduction:

```sh
font-embolden build Merriweather-Regular.ttf --family QuietReading --no-simplify -o output
font-embolden build NotoSerifTC-Regular.otf --family LanternReading --no-simplify -o output
font-embolden verify output
```

All six generated files passed verification. The original and generated files were rendered with Pillow 13.0.0 / FreeType 2.14.3 at 32 pixels per em, using the same text, grayscale rendering and baseline placement for each weight. Outline generation used freetype-py 2.5.1 (FreeType 2.13.2) and fontTools 4.61.1.

These are desktop-rendered samples, not photographs of an X3, nor a pixel-exact replication of KOReader or any other reader. Actual appearance depends on the source font, hinting, size, layout and reader rendering engine.

Both specimen font projects use the SIL Open Font License (see [font licenses and sources](../FONT-LICENSES.md)). The reproduction commands use distinct output names; the displayed labels identify the original font sources. Only the rasterized comparison image is included in this repository; no source or generated font files are distributed here.

<a id="latin"></a>
## Latin reading samples on X3

The [Alegreya](x3/alegreya.png) and [EB Garamond](x3/eb-garamond.png) simulations use the standalone static Regular TTFs, versions 2.003 and 1.003 respectively. Each row uses the original face or one of the three outputs built directly from that face with default metrics and point reduction. Source and output hashes were checked against the build manifests.

Each page uses the 528 × 792 pixel canvas of the [original X3 capture](x3/original.png). The English adaptation of *The Bookshop After the Rain* uses 16 px side margins, a 33 px first-line indent, and 12 baselines starting at y = 50 px with a 61 px step. These settings approximate the layout seen in the Chinese capture. The bottom 47 rows, including the Chinese book title, time, battery level and progress, are copied unchanged from that capture.

HarfBuzz shaped the text at 16 pt (2,133/64 pixels per em). Words wrap at the last space that fits the available width, without justification or hyphenation. Each glyph origin was rounded to the nearest pixel after accumulating advances. The [Witch(hunt) Reader rasterizer](https://github.com/jpirnay/witchhunt-reader/blob/0bdc113eb81f204570b70dd8109af0cc7a9edaa7/lib/EpdFont/ttf/TtfRasterizer.cpp) rendered the resulting glyph IDs with stem fitting. The four coverage levels map to 255, 170, 85 and 0, following the [Normal darkness preview](../../VALIDATION.md#reconstructing-the-grayscale-preview). The comparison grids preserve the original pixels of all eight pages. Open the individual PNGs from the README to inspect them at native resolution.

Only the footer is from the device. Differences in the reader’s Latin shaping, line spacing and wrapping can affect how much text fits on the page. The simulated gray levels cannot establish physical panel contrast.
