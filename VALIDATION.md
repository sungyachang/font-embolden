[English README](README.md) · [繁體中文說明](README.zh-TW.md)

# Algorithm and validation

## Reference

[KOReader's UI](https://github.com/koreader/koreader/blob/7bf98a874b/frontend/ui/data/creoptions.lua) sends the selected step to [CreDocument](https://github.com/koreader/koreader/blob/7bf98a874b/frontend/document/credocument.lua), which uses `floor(400 + 100 * step)`. The selected [koreader-base revision](https://github.com/koreader/koreader-base/tree/1c19eea26149170b7679320ee2d4f435b72dd368/thirdparty/kpvcrlib) pins crengine at `5c7c6e0269`. See its [strength calculation](https://github.com/koreader/crengine/blob/5c7c6e026938a4bc87d0b54bceeee47363e75bbe/crengine/src/lvfntman.cpp#L2247-L2261), [outline translation](https://github.com/koreader/crengine/blob/5c7c6e026938a4bc87d0b54bceeee47363e75bbe/crengine/src/lvfntman.cpp#L2647-L2652) and [HarfBuzz advance adjustment](https://github.com/koreader/crengine/blob/5c7c6e026938a4bc87d0b54bceeee47363e75bbe/crengine/src/lvfntman.cpp#L3293-L3306).

The default applies the same nominal step to the bold faces. Regular and Italic target 450, 500 and 550. Bold and Bold Italic start from their own weight class and add 50, 100 or 150. This is a family-wide policy for offline builds. KOReader's choice of a face for emphasized text depends on the book and the fonts available. With `--keep-bold`, the build checks the original bold outlines and metrics instead of synthesizing them.

The CLI loads each glyph unhinted at UPM pixels per em. FreeType thus works at 64 subunits per design unit. It applies [FT_Outline_Embolden](https://freetype.org/freetype2/docs/reference/ft2-outline_processing.html#ft_outline_embolden) with strength `round(64 * UPM * (target - source) / 6400)`, then translates down by half that strength. The horizontal origin stays fixed except in preserve mode and for zero-width marks, where expansion is centered. Nonzero advances grow by the rounded strength in design units by default.

The TrueType writer keeps explicit and implicit quadratic points, flattens components once, and removes stale hint programs. The CFF1 writer rebuilds Type 2 cubic charstrings using the original private dictionaries and FD selection. It removes unused subroutines. Both keep the glyph order and layout tables. Renaming removes invalidated DSIG signatures. Modifying the underlying paths can affect hinting, precise mark placement, tight counters and acute corners. Runtime crengine can select a real Medium face and apply hinting before synthesis. Its per-size rounding and shaping adjustments cannot all be encoded in one static file.

The [Reader rasterizer](https://github.com/jpirnay/witchhunt-reader/blob/0bdc113eb/lib/EpdFont/ttf/TtfRasterizer.h) allows 512 points and 256 contours. Its own missing-bold synthesis uses a different horizontal expansion. The CLI never requests that operation for Regular. Over-budget TrueType glyphs may lose explicit near-midpoints or nearly straight quadratic controls. CFF may use a bounded polyline approximation. The error budget is 0.002 em relative to the baked outline. Orientation, simplicity and pairwise contour relations are checked on sampled paths. These checks cannot prove topology for every self-intersecting curve. Unsafe or ineffective reductions leave the original baked outline and a warning.

## Reproduce

The unit tests need only the installed CLI and its dependencies. Run `python -m unittest discover -s tests -v` from the project root. The optional host comparison below needs a C++20 compiler, CMake, a checkout of [Witch(hunt) Reader](https://github.com/jpirnay/witchhunt-reader/tree/0bdc113eb81f204570b70dd8109af0cc7a9edaa7) with its pinned FreeInk SDK, and your own fonts. It does not flash a device.

Check the [font licenses and sources](docs/FONT-LICENSES.md) and supply only files you have permission to modify. For the reference matrix, place the Iansui Regular file, GenKiMin2TW R and B, the PT Serif family and the four Bitter Pro OTF faces in the directories shown below. Adjust the paths for your system. Use a fresh output directory containing only these five test families. The script scans all matching manifests, so including an unrelated family that exceeds the X3 budget will stop the test.

```sh
python -m pip install '.[validation]'
READER="$(cd ../witchhunt-reader && pwd)"
SDK="$READER/freeink-sdk"
# If the pinned SDK is unpacked separately, set SDK to its absolute path.
cmake -S tools -B .cache/host -DREADER="$READER" -DSDK="$SDK" -DCMAKE_BUILD_TYPE=Release
cmake --build .cache/host -j4

F="./fonts"
N="$READER/assets/sd-fonts/NotoSerifTC"
OUT="output/reference"
font-embolden build "$F/Iansui-Regular.ttf" -o "$OUT"
font-embolden build "$F/GenKiMin2TW-R.ttf" "$F/GenKiMin2TW-B.ttf" -o "$OUT"
font-embolden build "$F/PT Serif" --family PageSerif -o "$OUT"
font-embolden build "$F/Bitter Pro" --family MeadowSerif -o "$OUT"
font-embolden build "$N/NotoSerifTC-Regular.otf" --levels 1 -o "$OUT"
font-embolden verify "$OUT"
python tools/validate.py "$OUT" "$F" "$F/PT Serif" "$F/Bitter Pro" "$N"
python tools/specimen.py
```

The integration script expects the default metrics policy and original filenames. Run Python with assertions enabled. It verifies source and output hashes, OpenType Sanitizer acceptance, style assignment, X3 flash fit and family loading with 32 mapping pages and 3,473,408 usable bytes. It probes the body family at 10, 12, 16 and 18 pt and renders every glyph ID with the firmware rasterizer at 32 ppem, rejecting new failures. Family logs include absent sample characters even when the source does not cover their script. Use the GID comparison for regressions.

HarfBuzz checks covered paragraphs for cluster and glyph identity, offsets, and expected advance differences. The independent FreeType reference applies the crengine calls after loading at 16, 20, 24, 28, 32, 40 and 48 ppem. Three columns of numerical data in `reports/metrics.json` follow the order original, runtime reference, offline font. Ink is summed grayscale coverage in equivalent black pixels. The pixel L1 metric sums absolute coverage differences relative to runtime ink. Horizontal runs at half coverage are a stroke-width proxy. The PNGs include a fourth row from the actual firmware's 2-bit rasterizer at 32 ppem, before optional stem fitting or panel processing.

## Local results

Tested with Python 3.13, FreeType 2.13.2, freetype-py 2.5.1, fontTools 4.69.1, Shapely 2.2.0, uharfbuzz 0.57.0 and OpenType Sanitizer 9.2.0. Firmware source `0bdc113eb81f204570b70dd8109af0cc7a9edaa7` and SDK `d953619250b42db69860d53af0ab9be248f0a6df` were used. All 34 files in 13 families passed sanitation without warnings and loaded in the host test. No newly unrenderable glyphs appeared in the complete 32 ppem scan.

| Source | Files | Unrenderable GIDs, source → K05 / K10 / K15 | Max absolute unhinted ink error | Max unhinted pixel L1 |
| --- | ---: | --- | ---: | ---: |
| Iansui | 3 | 25 → 4 / 5 / 5 | 0.265% | 0.688% |
| GenKiMin2TW Regular | 3 | 4 → 2 / 2 / 3 | 0.367% | 0.766% |
| GenKiMin2TW Bold | 3 | 4 → 2 / 2 / 3 | 0.290% | 0.546% |
| PT Serif | 12 | 0 → 0 / 0 / 0 | 0.296% | 0.701% |
| Bitter Pro | 12 | 0 → 0 / 0 / 0 | 0.305% | 0.664% |
| Noto Serif TC (CID) | 1 | 1 → K10 only 1 | 0.387% | 0.724% |

Errors are maxima over sample sets per size and face, not bounds on individual characters. Across 238 unhinted comparisons the largest ink-box edge difference was one pixel. Default FreeType hinting raised maximum absolute aggregate ink error to 10.168% and pixel L1 to 52.467%. The numbers compare FreeType paths, not photographed devices or a running KOReader session.

The host drew 灣, 鬱 and 豔 in all three Iansui outputs. 龘 remains oversized and 癴 also exceeds the limit at K05. GenKiMin2TW Regular and Bold still exceed the cap for 𰻞 and 𱁬, plus 𰻝 at K15. The three emboldened Bold faces rendered 龘 in the host test. Noto Serif TC still lacks a drawable 龘. Unencoded glyphs also count toward the totals.

## Additional family checks

A separate historical run covered Alegreya and a locally supplied composite named GenKiMin Alegreya TW, including both italic styles, at all three levels. The exact composite font files and their licensing documentation are not included here; the individual upstream components are open fonts, but the composite release's license has not been independently confirmed. This name identifies the historical sample only. All 24 files passed OpenType Sanitizer. GenKiMin Alegreya TW retained its source fonts’ layout tag-order warnings. The per-file scan found no new rendering failures at 32 ppem.

The complete Alegreya families loaded. The original and generated four-face GenKiMin Alegreya TW families exceeded the host model’s mapping budget. Regular and Bold loaded together at every level. To test a similar Regular/Bold pair, build a family you have permission to modify, set `D` to its generated directory, and run the host binary directly.

```sh
D="output/LargeReading-K10"
.cache/host/reader_check "$D"/*-Regular.ttf "$D"/*-Bold.ttf
```

## Physical device testing

The author captured the first page of 《雨後的書店》 on an Xteink X3 running Witch(hunt) Reader with four Regular TTF files from the GenKiMin Alegreya TW family. Each link opens the original 528 × 792 monochrome capture converted losslessly from BMP to PNG. The exact device firmware revision was not recorded.

| X3 screenshot | Advance in font units (1,000 per em) | Observed step between 午 and 後 | First body line ends with |
| --- | ---: | ---: | --- |
| [Original](docs/assets/x3/original.png) | 1,000 | 33 px | 巷弄裡 |
| [K05 (+½)](docs/assets/x3/k05.png) | 1,008 | 34 px | 巷弄 |
| [K10 (+1)](docs/assets/x3/k10.png) | 1,016 | 34 px | 巷弄 |
| [K15 (+1½)](docs/assets/x3/k15.png) | 1,023 | 34 px | 巷弄 |

The advances are the horizontal metrics of the characters in 午後三點，雨終於停了。 The pixel step measures the distance between the leftmost ink pixels of the first two characters. At this size the three expanded widths produce the same pixel step. Other sizes and readers may break lines differently.

### Reconstructing the grayscale preview

![Four full pages with simulated two-pass anti-aliasing at Normal darkness](docs/assets/x3/overview.png)

The host reconstruction used Witch(hunt) Reader’s [TTF rasterizer](https://github.com/jpirnay/witchhunt-reader/blob/0bdc113eb81f204570b70dd8109af0cc7a9edaa7/lib/EpdFont/ttf/TtfRasterizer.cpp) with stem fitting at 16 pt (2,133/64 pixels per em). Each glyph was placed at its matching screenshot position. Treating all nonwhite glyph pixels as black reproduced the title and body of each screenshot with **zero differing pixels**. The footer stays monochrome.

The [Normal darkness setting](https://github.com/jpirnay/witchhunt-reader/blob/0bdc113eb81f204570b70dd8109af0cc7a9edaa7/lib/GfxRenderer/GfxRenderer.cpp#L315-L422) keeps four coverage levels. The preview maps them to 255, 170, 85 and 0 from white to black. The match verifies the ink footprint only. The captures cannot establish panel brightness, ghosting or the precise gray tones seen on the device.

### Additional device checks

Copy the family directories and `reports/reading.epub` to the X3. Keep margins, line spacing, size and contrast fixed. Compare the same paragraph across the original and three levels. Check fine gaps, punctuation, baselines, combining marks, line breaks, explicit bold and italic, and page turns after reopening the book. For a KOReader comparison, expose only the same Regular/Italic sources, disable hinting and embedded book fonts, and match actual pixels per em. Record firmware revision, size and display settings. A host run cannot establish e-ink appearance or physical cache behavior.
