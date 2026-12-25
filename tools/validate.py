"""Integration checks for a local build. No fixture fonts are redistributed."""

import argparse
import ctypes
import json
import subprocess
from functools import cache
from pathlib import Path

import freetype as ft
import numpy as np
import ots
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

from font_embolden.fonts import STYLES, digest

TEXT = "臺灣鬱豔龘漢體閱讀書。國永愛繁體中文測試橫豎點撇捺，：「」ABCQHfijgyéáëÅäæœß!?1234567890"
PARAGRAPHS = [
    "AVATAR office affine To WA 012345",
    "臺灣的閱讀時光，字體清晰，繁簡相映。",
    "AVATAR office affine café Noël A\u0301 e\u0308 To WA 012345",
]
SIZES = (16, 20, 24, 28, 32, 40, 48)


def canvas(size, left, top, data):
    out = np.zeros((size * 3, size * 3), dtype=np.uint8)
    x = size + left
    y = size * 2 - top
    out[y : y + len(data), x : x + data.shape[1]] = data
    return out


def render(face, cp, size, delta, flags):
    face.load_char(cp, flags | ft.FT_LOAD_NO_BITMAP)
    slot = face.glyph
    if delta:
        strength = (face.size.y_scale * face.units_per_EM + 32768) >> 16
        strength = (strength * delta + 3200) // 6400
        outline = ctypes.byref(slot.outline._FT_Outline)
        if ft.FT_Outline_Embolden(outline, strength):
            raise ValueError(cp)
        ft.FT_Outline_Translate(outline, 0, -(strength // 2))
    slot.render(ft.FT_RENDER_MODE_NORMAL)
    b = slot.bitmap
    data = np.array(b.buffer, dtype=np.uint8).reshape(b.rows, b.pitch)[:, : b.width]
    return canvas(size, slot.bitmap_left, slot.bitmap_top, data)


def shape(path, text):
    font = hb.Font(hb.Face(path.read_bytes()))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    return [
        (i.codepoint, i.cluster, p.x_advance, p.y_advance, p.x_offset, p.y_offset)
        for i, p in zip(buf.glyph_infos, buf.glyph_positions)
    ]


def comparison(source, path, entry, images, folder):
    base = ft.Face(str(source))
    face = ft.Face(str(path))
    with TTFont(source) as font:
        delta = entry["weight"] - font["OS/2"].usWeightClass
    widths = []
    for text in PARAGRAPHS:
        if any(not base.get_char_index(ord(c)) for c in text):
            continue
        old, new = shape(source, text), shape(path, text)
        assert len(old) == len(new)
        for a, b in zip(old, new):
            assert a[:2] == b[:2] and a[3:] == b[3:], (path, a, b)
            assert b[2] - a[2] == (entry["advance_delta"] if a[2] else 0), (path, a, b)
        widths.append([sum(x[2] for x in line) for line in (old, new)])
    assert widths, f"No shaping sample covered by {path}"
    chars = list(dict.fromkeys(c for c in TEXT if base.get_char_index(ord(c))))
    result = {"shaped_widths": widths, "characters": "".join(chars)}
    for mode, flags in [
        ("unhinted", ft.FT_LOAD_NO_HINTING),
        ("hinted", ft.FT_LOAD_DEFAULT),
    ]:
        result[mode] = {}
        for size in SIZES:
            for f in [base, face]:
                f.set_pixel_sizes(0, size)
            rows = []
            for c in chars:
                rows.append(
                    [
                        render(base, c, size, 0, flags),
                        render(base, c, size, delta, flags),
                        render(face, c, size, 0, flags),
                    ]
                )
            arrays = np.array(rows, dtype=float)
            ink = arrays.sum(axis=(0, 2, 3)) / 255
            diffs = np.abs(arrays[:, 1] - arrays[:, 2]).sum(axis=(1, 2)) / 255
            bounds = []
            for ref, baked in arrays[:, 1:]:
                boxes = []
                for img in (ref, baked):
                    y, x = np.nonzero(img)
                    boxes.append([x.min(), x.max(), y.min(), y.max()])
                bounds.append(np.max(np.abs(np.subtract(*boxes))))
            # Horizontal runs at half coverage estimate vertical stem thickness.
            mask = arrays >= 128
            runs = (mask[:, :, :, 1:] & ~mask[:, :, :, :-1]).sum(axis=(0, 2, 3))
            result[mode][size] = {
                "mean_horizontal_run_px": (mask.sum(axis=(0, 2, 3)) / runs).tolist(),
                "ink": ink.tolist(),
                "ink_error_pct": 100 * (ink[2] / ink[1] - 1),
                "pixel_l1_pct": 100 * diffs.sum() / ink[1],
                "max_box_delta": int(max(bounds)),
                "worst": chars[diffs.argmax()],
            }
            if mode == "unhinted" and size == 32:
                selected = [c for c in "臺灣鬱豔龘漢體閱讀書。AgHfiéQ" if c in chars]
                sheet = Image.new("L", (115 + 48 * len(selected), 4 * 56 + 24), 255)
                draw = ImageDraw.Draw(sheet)
                draw.text((8, 4), path.name, fill=0)
                for j, label in enumerate(
                    ["Original", "Runtime FT", "Baked", "X3 engine 2-bit"]
                ):
                    draw.text((8, 43 + j * 56), label, fill=0)
                for i, c in enumerate(selected):
                    for j, a in enumerate([*rows[chars.index(c)], images.get(ord(c))]):
                        xy = 115 + 48 * i, 24 + j * 56
                        if a is None:
                            draw.text(xy, "N/A", fill=0)
                        else:
                            sheet.paste(Image.fromarray(255 - a[28:84, 23:71]), xy)
                sheet.resize(
                    (sheet.width * 2, sheet.height * 2), Image.Resampling.NEAREST
                ).save(folder / (path.stem + ".png"))
    return result


@cache
def scan(engine, path):
    missing = []
    images = {}
    for line in subprocess.check_output(
        [engine, "--scan", path], text=True
    ).splitlines():
        if line.startswith("missing"):
            missing.append(int(line.split()[1]))
        else:
            cp, left, top, width, pixels = line.split()
            data = (np.frombuffer(pixels.encode(), dtype=np.uint8) - 48) * 85
            images[int(cp)] = canvas(
                32, int(left), int(top), data.reshape(-1, int(width))
            )
    return missing, images


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("sources", nargs="+", type=Path)
    parser.add_argument("--engine", type=Path, default=Path(".cache/host/reader_check"))
    parser.add_argument("--report", type=Path, default=Path("reports"))
    args = parser.parse_args()
    args.report.mkdir(exist_ok=True, parents=True)
    sources = {}
    for root in args.sources:
        for p in root.iterdir() if root.is_dir() else [root]:
            if p.suffix.lower() in (".ttf", ".otf"):
                sources[p.name] = p
    reports = {}
    previous = {}
    for manifest in sorted(args.output.glob("*-K*/manifest.json")):
        data = json.loads(manifest.read_text())
        files = data["files"]
        paths = [manifest.parent / n for n in sorted(files)]
        host = subprocess.run(
            [args.engine, *paths], capture_output=True, text=True, check=True
        )
        (args.report / (manifest.parent.name + ".txt")).write_text(host.stdout)
        for path, line in zip(
            paths, host.stdout.splitlines()[: len(paths)], strict=True
        ):
            entry = files[path.name]
            assert (
                f"style={STYLES.index(entry['style'])} weight={entry['weight']}" in line
            ), line
            source = sources[entry["source"]]
            assert (
                digest(source) == entry["source_sha256"]
                and digest(path) == entry["sha256"]
            )
            checked = ots.sanitize(str(path), capture_output=True, check=True)
            if checked.stderr:
                print(checked.stderr.decode())
            old, _ = scan(args.engine, source)
            new, images = scan(args.engine, path)
            print(path.name, len(old), "->", len(new), "unrenderable", flush=True)
            assert not set(new) - set(old), (path, set(new) - set(old))
            report = {
                "missing_source": old,
                "missing_output": new,
                "ots_warnings": checked.stderr.decode(),
            }
            preserved = "Bold" in entry["style"] and data.get("keep_bold", True)
            assert ("strength" in entry) == (not preserved), path
            if preserved:
                for text in PARAGRAPHS:
                    assert shape(source, text) == shape(path, text), path
            else:
                report.update(comparison(source, path, entry, images, args.report))
                ink = np.array([report["unhinted"][s]["ink"][2] for s in SIZES])
                original = np.array([report["unhinted"][s]["ink"][0] for s in SIZES])
                assert np.all(ink > previous.get(source, original)), path
                previous[source] = ink
            reports[path.name] = report
    if not reports:
        raise ValueError("No output fonts")
    (args.report / "metrics.json").write_text(
        json.dumps(reports, indent=2, ensure_ascii=False) + "\n"
    )


if __name__ == "__main__":
    main()
