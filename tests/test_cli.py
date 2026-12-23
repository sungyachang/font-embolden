"""End-to-end regression tests with small, original in-memory outlines."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from fontTools.fontBuilder import FontBuilder
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont

from font_embolden.fonts import digest, discover
from font_embolden.simplify import trim_quadratic


def fixture(path, weight=400):
    tt = path.suffix == ".ttf"
    fb = FontBuilder(1000, isTTF=tt)
    names = [".notdef", "space", "A", "acute", "Aacute"]
    fb.setupGlyphOrder(names)
    fb.setupCharacterMap({32: "space", 65: "A", 193: "Aacute", 769: "acute"})
    metrics = {
        name: (0 if name == "acute" else 600, 0 if name in [".notdef", "space"] else 50)
        for name in names
    }
    glyphs = {}
    for name in names:
        pen = TTGlyphPen(glyphs) if tt else T2CharStringPen(metrics[name][0], None)
        if name == "Aacute" and tt:
            pen.addComponent("A", (1, 0, 0, 1, 0, 0))
            pen.addComponent("acute", (1, 0, 0, 1, 0, 600))
        elif name not in ["space", ".notdef"]:
            pen.moveTo((50, 0))
            pen.lineTo((50, 100))
            pen.lineTo((250, 100))
            pen.lineTo((250, 0))
            pen.closePath()
        glyphs[name] = pen.glyph() if tt else pen.getCharString()
    if tt:
        fb.setupGlyf(glyphs)
    else:
        fb.setupCFF("Fixture-Regular", {}, glyphs, {})
    fb.setupHorizontalMetrics(metrics)
    fb.setupHorizontalHeader(ascent=800, descent=-200)
    fb.setupNameTable(
        {
            "familyName": "Fixture",
            "styleName": "Regular",
            "psName": "Fixture-Regular",
            "fullName": "Fixture Regular",
        }
    )
    fb.setupOS2(usWeightClass=weight)
    fb.setupPost()
    fb.save(path)
    return path


class TestCLI(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.out = self.root / "out"
        self.src = fixture(self.root / "R.ttf")

    def invoke(self, *args, ok=True):
        result = subprocess.run(
            [sys.executable, "-m", "font_embolden.cli", *args],
            capture_output=True,
            check=False,
            text=True,
        )
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        return result.stdout

    def build(self, *args, **kwargs):
        return self.invoke("build", "-o", self.out, *args, **kwargs)

    def test_weights(self):
        original = digest(self.src)
        self.build(self.src)
        self.assertEqual(digest(self.src), original)
        for level, weight, grow in [("05", 450, 8), ("10", 500, 16), ("15", 550, 23)]:
            family = "Fixture-K" + level
            folder = self.out / family
            with TTFont(folder / (family + "-Regular.ttf")) as font:
                self.assertEqual(font["OS/2"].usWeightClass, weight)
                self.assertEqual(font["name"].getBestFamilyName(), family)
                self.assertEqual(font["hmtx"]["space"][0], 600 + grow)
                self.assertEqual(font["hmtx"]["acute"][0], 0)
                self.assertEqual(font["glyf"]["A"].xMax, 250 + grow)
                self.assertEqual(font["glyf"]["Aacute"].numberOfContours, 2)
                self.assertEqual(font["glyf"]["space"].numberOfContours, 0)
                self.assertEqual(len(list(folder.glob("*.ttf"))), 1)
        self.invoke("verify", self.out)

    def test_weight_only_bold(self):
        bold = fixture(self.root / "B.ttf", 700)
        self.build(self.root, "--levels", "1")
        folder = self.out / "Fixture-K10"
        with TTFont(folder / "Fixture-K10-Bold.ttf") as f, TTFont(bold) as base:
            self.assertEqual(f.reader["glyf"], base.reader["glyf"])
            self.assertEqual(f["head"].macStyle, 1)
            self.assertEqual(f["OS/2"].fsSelection & 32, 32)
        self.assertEqual(
            len(json.loads((folder / "manifest.json").read_text())["files"]), 2
        )

    def test_cff_and_preserve(self):
        otf = fixture(self.root / "R.otf")
        self.build("--italic", otf, "--levels", "1", "--metrics", "preserve")
        with TTFont(self.out / "Fixture-K10/Fixture-K10-Italic.otf") as f:
            self.assertEqual(f["head"].macStyle, 2)
            self.assertEqual(f["hmtx"]["A"][0], 600)
            self.assertEqual(f["CFF "].cff.fontNames, ["Fixture-K10-Italic"])
            cs = f["CFF "].cff.topDictIndex[0].CharStrings["A"]
            self.assertEqual(cs.calcBounds(None), (42, -8, 258, 108))

    def test_protect_existing_files(self):
        self.build(self.src)
        self.build(self.src, ok=False)
        self.build(self.src, "--force")
        folder = self.out / "Fixture-K10"
        path = next(folder.glob("*.ttf"))
        self.build(
            "--regular",
            path,
            "--family",
            "Fixture",
            "--levels",
            "1",
            "--force",
            ok=False,
        )
        path.write_bytes(b"changed")
        self.invoke("verify", self.out, ok=False)
        self.build(self.src, "--force", ok=False)
        self.assertEqual(path.read_bytes(), b"changed")

    def test_conflict_and_unsupported(self):
        other = fixture(self.root / "R2.ttf")
        with self.assertRaises(ValueError):
            discover([self.src, other], {})
        self.build(self.root / "font.ttc", ok=False)
        with TTFont(other) as font:
            from fontTools.ttLib.tables.DefaultTable import DefaultTable

            font["fvar"] = DefaultTable("fvar")
            font["fvar"].data = b""
            font.save(other)
        self.build(other, ok=False)
        self.assertFalse(self.out.exists())

    def test_oversize(self):
        points = [(x, 0) for x in range(511)] + [(510, 100), (0, 100)]
        flags = [1] * 513
        self.assertIsNone(trim_quadratic(points, flags, [512], 1000))
        flags[1] = 0
        trimmed = trim_quadratic(points, flags, [512], 1000)
        self.assertEqual(len(trimmed[0]), 512)
