"""Bake FreeType's synthetic weight at 64 subunits per design unit."""

from ctypes import byref

import freetype as ft
from fontTools.misc.roundTools import otRound
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.ttLib.tables._g_l_y_f import Glyph, GlyphCoordinates
from fontTools.ttLib.tables.ttProgram import Program

from .simplify import simplify, trim_quadratic


def simple_glyph(points, flags, ends):
    glyph = Glyph()
    glyph.numberOfContours = len(ends)
    glyph.endPtsOfContours = ends
    glyph.coordinates = GlyphCoordinates(points)
    glyph.flags = bytearray(flags)
    glyph.program = Program()
    return glyph


def contours(outline):
    """Use FreeType's implicit on-curve expansion only for CFF and oversized glyphs."""
    paths = []

    def point(p):
        return p.x / 64, p.y / 64

    outline.decompose(
        move_to=lambda p, _: paths.append([point(p)]),
        line_to=lambda p, _: paths[-1].append((point(p),)),
        conic_to=lambda p, q, _: paths[-1].append((point(p), point(q))),
        cubic_to=lambda p, q, r, _: paths[-1].append((point(p), point(q), point(r))),
    )
    return paths


def charstring(top, name, paths, width):
    private = top.CharStrings[name].private
    pen = T2CharStringPen(
        None if width == private.defaultWidthX else width - private.nominalWidthX, None
    )
    for start, *segments in paths:
        pen.moveTo(start)
        for segment in segments:
            if len(segment) == 1:
                pen.lineTo(*segment)
            else:
                pen.curveTo(*segment)
        pen.closePath()
    return pen.getCharString(private, top.GlobalSubrs)


def bake(font, source, target, metrics, reduce):
    upm = font["head"].unitsPerEm
    delta = target - font["OS/2"].usWeightClass
    if delta <= 0:
        raise ValueError(f"{source}: target {target} must exceed the source weight")
    strength = otRound(upm * 64 * delta / 6400)
    half = strength // 2
    preserve = metrics == "preserve"
    grow = 0 if preserve else otRound(strength / 64)
    face = ft.Face(str(source))
    face.set_pixel_sizes(0, upm)
    glyf = font.get("glyf")
    top = None if glyf is not None else font["CFF "].cff.topDictIndex[0]
    if top is not None and (
        any(
            abs(a - b) > 1e-8
            for a, b in zip(top.FontMatrix, [1 / upm, 0, 0, 1 / upm, 0, 0])
        )
        or any("FontMatrix" in fd.rawDict for fd in getattr(top, "FDArray", []))
    ):
        raise ValueError("Unsupported nonstandard CFF FontMatrix")
    hmtx = font["hmtx"].metrics
    vmtx = font["vmtx"].metrics if "vmtx" in font else None
    report = {
        "strength": strength / 64,
        "advance_delta": grow,
        "simplified": [],
        "degenerate": [],
    }
    for gid, name in enumerate(font.getGlyphOrder()):
        face.load_glyph(gid, ft.FT_LOAD_NO_HINTING | ft.FT_LOAD_NO_BITMAP)
        outline = face.glyph.outline
        raw = outline._FT_Outline
        advance, lsb = hmtx[name]
        width = advance + grow if advance else 0
        if raw.n_points:
            oldbox = outline.get_cbox()
            if ft.FT_Outline_Embolden(byref(raw), strength):
                # FreeType cannot orient some zero-area contours.
                report["degenerate"].append(gid)
            else:
                ft.FT_Outline_Translate(
                    byref(raw), -half if preserve or not advance else 0, -half
                )
        rings = None
        if reduce and raw.n_points > 512 and top is not None:
            rings = simplify(contours(outline), upm)
            if rings:
                report["simplified"].append(gid)
        if glyf is not None:
            points = [(otRound(x / 64), otRound(y / 64)) for x, y in outline.points]
            data = points, [tag & 1 for tag in outline.tags], outline.contours
            if reduce and len(points) > 512:
                trimmed = trim_quadratic(*data, upm)
                if trimmed:
                    report["simplified"].append(gid)
                    data = trimmed
            glyph = simple_glyph(*data)
            glyf[name] = glyph
            if points:
                glyph.recalcBounds(glyf)
                xmin, ymax = glyph.xMin, glyph.yMax
        else:
            paths = (
                [[ring[0], *((p,) for p in ring[1:])] for ring in rings]
                if rings
                else contours(outline)
            )
            cs = charstring(top, name, paths, width)
            top.CharStrings[name] = cs
            if paths:
                bounds = cs.calcBounds(top.CharStrings)
                xmin, ymax = otRound(bounds[0]), otRound(bounds[3])
        if raw.n_points:
            # Keep the original vertical origin. FreeType returns x coordinates relative to the pen.
            lsb = xmin
            if vmtx is not None:
                height, tsb = vmtx[name]
                vmtx[name] = (height, tsb + otRound(oldbox.yMax / 64) - ymax)
        hmtx[name] = (width, lsb)
    if top is not None:
        top.GlobalSubrs.items.clear()
        for private in (
            [fd.Private for fd in top.FDArray]
            if hasattr(top, "FDArray")
            else [top.Private]
        ):
            if hasattr(private, "Subrs"):
                del private.Subrs
                private.rawDict.pop("Subrs", None)
    for tag in (
        "fpgm",
        "prep",
        "cvt ",
        "hdmx",
        "LTSH",
        "VDMX",
        "cvar",
        "EBDT",
        "EBLC",
        "EBSC",
        "sbix",
        "CBLC",
        "CBDT",
    ):
        if tag in font:
            del font[tag]
    font["head"].flags &= ~0x1C
    font["OS/2"].recalcAvgCharWidth(font)
    return report
