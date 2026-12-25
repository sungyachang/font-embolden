# Xteink X3 / Witch(hunt) Reader

[Project home](../README.md) · [Usage guide](USAGE.md) · [繁體中文](XTEINK-X3.zh-TW.md)

## Installation and limits

This project started with **Witch(hunt) Reader**. The [firmware host tests](../VALIDATION.md) use its actual loader and rasterizer. The project author has also confirmed that generated fonts can be used on a physical X3 running Witch(hunt) Reader. The exact firmware version, tested families and levels have not yet been recorded. The following instructions apply to this firmware only.

- **Build** without `--no-simplify`. The tested rasterizer allows 512 points and 256 contours per glyph. The tool attempts to simplify emboldened outlines above 512 points. If it cannot safely reduce one, it keeps the baked outline and reports the risk.
- **Install** one folder per family under `/.crosspoint/fonts/` on the SD card. For the example below, the file goes at `/.crosspoint/fonts/IansuiX3-K10/IansuiX3-K10-Regular.ttf`. Keep `manifest.json` on your computer.

### Inspect oversized glyphs

After the [quick start](USAGE.md#quick-start), build a second **+1** family named `IansuiX3`. Omit `--no-simplify` this time to enable the default X3 reduction.

```sh
font-embolden build ./fonts/Iansui-Regular.ttf --family IansuiX3 \
  --levels 1 -o output
font-embolden verify output/IansuiX3-K10
```

To see which characters correspond to the warnings, read the two manifests with Python.

```sh
python - <<'PY'
import json
from pathlib import Path

for family in ("Iansui-K10", "IansuiX3-K10"):
    path = Path("output") / family / "manifest.json"
    files = json.loads(path.read_text(encoding="utf-8"))["files"]
    for name, info in files.items():
        print(name, len(info["oversize"]), "oversized glyphs")
        for code, gid in info["at_risk"].items():
            print(code, chr(int(code[2:], 16)), "GID", gid)
PY
```

For the tested Iansui release, `IansuiX3-K10` had five oversized glyphs. Only one had a direct Unicode mapping, `U+9F98 龘`. In `Iansui-K10` from the quick start, 25 glyphs exceeded the limit, including 灣, 鬱 and 豔. Counts vary by font version.

### Large CJK families

Use a large static TrueType CJK family with documented permission to modify (replace the placeholder path with your own files). Build all four styles at **+1**. If the directory also contains Medium and Medium Italic, automatic selection skips them. All four selected faces are emboldened. Add `--keep-bold` to preserve the native bold faces.

```sh
F="./fonts/My CJK Family"
font-embolden build "$F" --family LargeReading --levels 1 -o output
font-embolden verify output/LargeReading-K10
```

In the [X3 host test](../VALIDATION.md#additional-family-checks), a local composite family (GenKiMin Alegreya TW) exceeded the memory mapping budget with all four faces; the exact composite release's license has not been confirmed. If your large family has the same limitation, keep the full family on your computer and prepare a separate Regular/Bold folder for the device. The next commands create a **local folder** and stop if the target family directory already exists.

```sh
family=LargeReading-K10
src="output/$family"
dest="sd-ready/$family"
font-embolden verify "$src" &&
  mkdir -p sd-ready &&
  mkdir "$dest" &&
  cp "$src/$family-Regular.ttf" "$src/$family-Bold.ttf" "$dest/"
```

Copy `sd-ready/LargeReading-K10/` into `/.crosspoint/fonts/` on the card. The two italic files remain in `output/LargeReading-K10/`. The reduced copy has no manifest, so run `verify` on the original output folder.

