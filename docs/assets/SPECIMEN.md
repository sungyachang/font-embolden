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
