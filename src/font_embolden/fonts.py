"""Family discovery, naming and integrity checks."""

import hashlib
import re

import freetype as ft
from fontTools.ttLib import TTFont
from fontTools.ttLib.sfnt import calcChecksum

STYLES = ("Regular", "Bold", "Italic", "BoldItalic")
LAYOUT = ("cmap", "GSUB", "GPOS", "GDEF", "BASE", "kern", "MATH")


def digest(path):
    with open(path, "rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def describe(path):
    if path.suffix.lower() not in (".otf", ".ttf"):
        raise ValueError(f"{path}: expected standalone .otf or .ttf")
    with TTFont(path, lazy=True) as font:
        if (
            font.flavor
            or any(k in font for k in ("fvar", "CFF2", "COLR", "SVG "))
            or ("glyf" in font) == ("CFF " in font)
        ):
            raise ValueError(f"{path}: expected static monochrome glyf or CFF1")
        names = font["name"]
        family = names.getBestFamilyName()
        weight = font["OS/2"].usWeightClass
        flags = font["OS/2"].fsSelection
        mac = font["head"].macStyle
        sub = (names.getBestSubFamilyName() or "").lower()
        italic = bool(
            flags & 513
            or mac & 2
            or re.search("italic|oblique", sub)
            or re.search("(?:italic|oblique|[-_]it)$", path.stem, re.IGNORECASE)
        )
        bold = bool(
            flags & 32
            or mac & 1
            or weight == 700
            or sub in ("bold", "bold italic", "b")
            or re.search("[-_]bold(?:italic)?$", path.stem, re.IGNORECASE)
        )
        style = (
            STYLES[2 * italic + bold]
            if weight in (400, 700)
            or bold
            and weight in (600, 800)
            and sub.startswith("bold")
            else None
        )
        return {
            "family": family,
            "style": style,
            "weight": weight,
            "glyphs": font["maxp"].numGlyphs,
            "upm": font["head"].unitsPerEm,
            "format": "ttf" if "glyf" in font else "otf",
        }


def discover(inputs, overrides):
    selected = {}
    ignored = []
    families = set()
    for item in inputs:
        paths = (
            sorted(p for p in item.iterdir() if p.suffix.lower() in (".ttf", ".otf"))
            if item.is_dir()
            else [item]
        )
        for path in paths:
            info = describe(path)
            style = info["style"]
            if not style or style in overrides or path.resolve() in overrides.values():
                ignored.append(str(path))
                continue
            if style in selected:
                raise ValueError(
                    f"Multiple candidates for {style}, specify explicit style paths"
                )
            selected[style] = path.resolve()
            families.add(info["family"])
    if len(families) > 1:
        raise ValueError("Multiple families, use explicit style paths")
    selected.update(overrides)
    if not selected:
        raise ValueError("No matching styles")
    if len(set(selected.values())) != len(selected):
        raise ValueError("A source cannot serve multiple styles")
    info = {s: describe(p) for s, p in selected.items()}
    family = info.get("Regular", next(iter(info.values())))["family"]
    slug = re.sub("[^a-zA-Z0-9]", "", family or "")
    return selected, slug, ignored


def rename(font, family, style, weight, *, preserve):
    bold = "Bold" in style
    italic = "Italic" in style
    label = "Bold Italic" if style == "BoldItalic" else style
    full = f"{family} {label}"
    ps = f"{family}-{style}"
    names = font["name"]
    values = {
        1: family,
        2: label,
        3: f"{font['head'].fontRevision:.4f};{ps}",
        4: full,
        6: ps,
        16: family,
        17: label,
        18: full,
        21: family,
        22: label,
    }
    for record in list(names.names):
        if record.nameID in values:
            names.setName(
                values[record.nameID],
                record.nameID,
                record.platformID,
                record.platEncID,
                record.langID,
            )
    for key in (1, 2, 3, 4, 6, 16, 17):
        names.setName(values[key], key, 3, 1, 0x409)
    os2 = font["OS/2"]
    os2.usWeightClass = weight
    os2.fsSelection = (
        (os2.fsSelection & ~0x261)
        | (32 if bold else 0)
        | (1 if italic else 0)
        | (64 if not bold and not italic else 0)
    )
    font["head"].macStyle = (font["head"].macStyle & ~3) | int(bold) | 2 * italic
    if "CFF " in font:
        cff = font["CFF "].cff
        cff.fontNames[0] = ps
        top = cff.topDictIndex[0]
        top.FamilyName = family
        top.FullName = full
        top.Weight = "Bold" if bold else "Regular"
        for n, fd in enumerate(getattr(top, "FDArray", [])):
            fd.FontName = f"{ps}-{n}"
    if "glyf" in font:
        maxp = font["maxp"]
        if not preserve:
            # All components were expanded and all programs removed.
            maxp.maxZones = 1
            for field in (
                "maxTwilightPoints",
                "maxStorage",
                "maxFunctionDefs",
                "maxInstructionDefs",
                "maxStackElements",
                "maxSizeOfInstructions",
            ):
                setattr(maxp, field, 0)
        elif maxp.maxZones == 0:
            maxp.maxZones = 1
    if "DSIG" in font:
        del font["DSIG"]


def check(path, source=None, advance_delta=0, *, preserve=False):
    if calcChecksum(path.read_bytes()) != 0xB1B0AFBA:
        raise ValueError(f"{path}: invalid sfnt checksum")
    with TTFont(path, lazy=True, checkChecksums=2) as font:
        for tag in font.reader.tables:
            font.reader[tag]
        if source:
            with TTFont(source, lazy=True) as base:
                if base.getGlyphOrder() != font.getGlyphOrder():
                    raise ValueError("Glyph order changed")
                for tag in ("hhea", "vhea"):
                    if tag in base and any(
                        getattr(base[tag], field) != getattr(font[tag], field)
                        for field in ("ascent", "descent", "lineGap")
                    ):
                        raise ValueError(f"Changed line metrics: {tag}")
                if "vmtx" in base and any(
                    font["vmtx"][g][0] != h
                    for g, (h, _) in base["vmtx"].metrics.items()
                ):
                    raise ValueError("Changed vertical advances")
                for tag in LAYOUT:
                    if (base.reader[tag] if tag in base else None) != (
                        font.reader[tag] if tag in font else None
                    ):
                        raise ValueError(f"Changed {tag}")
                for name, (w, bearing) in base["hmtx"].metrics.items():
                    actual = font["hmtx"][name]
                    if actual[0] != w + (advance_delta if w else 0) or (
                        preserve and actual[1] != bearing
                    ):
                        raise ValueError(f"Unexpected metrics: {name}")
                if (
                    preserve
                    and "glyf" in base
                    and base.reader["glyf"] != font.reader["glyf"]
                ):
                    raise ValueError("Changed bold glyf")
                if preserve and "CFF " in base:
                    old = base["CFF "].cff.topDictIndex[0].CharStrings
                    new = font["CFF "].cff.topDictIndex[0].CharStrings
                    if any(
                        old[g].bytecode != new[g].bytecode for g in base.getGlyphOrder()
                    ):
                        raise ValueError("Changed bold CharStrings")
        face = ft.Face(str(path))
        if face.num_glyphs != font["maxp"].numGlyphs:
            raise ValueError("Glyph count mismatch")
        oversize = {}
        for gid in range(face.num_glyphs):
            face.load_glyph(gid, ft.FT_LOAD_NO_SCALE | ft.FT_LOAD_NO_BITMAP)
            shape = face.glyph.outline._FT_Outline
            if shape.n_points > 512 or shape.n_contours > 256:
                oversize[gid] = [shape.n_points, shape.n_contours]
        cps = {}
        for cp, name in font.getBestCmap().items():
            gid = font.getGlyphID(name)
            if gid in oversize:
                cps[f"U+{cp:04X}"] = gid
        return {"oversize": oversize, "at_risk": cps}
