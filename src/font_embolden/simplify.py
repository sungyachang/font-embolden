"""Conservative X3 fallback for outlines beyond the firmware point budget."""

import itertools
from math import dist

from fontTools.misc.roundTools import otRound
from shapely import LinearRing, Polygon


def flatten(points, tolerance):
    # The Bezier curve and its chord are within the maximum control point
    # deviation from the same parameter on the chord (convex hull property).
    n = len(points) - 1
    a, b = points[0], points[-1]
    if all(
        dist(p, tuple(x + (y - x) * i / n for x, y in zip(a, b))) <= tolerance
        for i, p in enumerate(points)
    ):
        yield b
        return
    left = [a]
    right = [b]
    while len(points) > 1:
        points = [
            ((x + u) / 2, (y + v) / 2) for (x, y), (u, v) in itertools.pairwise(points)
        ]
        left.append(points[0])
        right.append(points[-1])
    yield from flatten(left, tolerance)
    yield from flatten(right[::-1], tolerance)


def simplify(paths, upm):
    error = upm * 0.002
    flat = error * 0.08
    if error - flat <= 0.71:
        return None
    original = []
    for start, *segments in paths:
        pts = [start]
        for segment in segments:
            pts.extend(flatten([pts[-1], *segment], flat))
        if len(pts) < 3:
            return None
        original.append(LinearRing(pts))
    if len(original) > 256:
        return None
    for factor in (0.6, 0.8, 1):
        result = []
        for ring in original:
            candidate = ring.simplify((error - flat - 0.71) * factor)
            coords = [(otRound(x), otRound(y)) for x, y in candidate.coords[:-1]]
            if len(coords) < 3:
                break
            new = LinearRing(coords)
            if (
                new.is_ccw != ring.is_ccw
                or ring.is_simple != new.is_simple
                or ring.hausdorff_distance(new) > error - flat
            ):
                break
            result.append(coords)
        if len(result) != len(original) or sum(map(len, result)) > 512:
            continue
        # A change of containment or crossings risks losing counters.
        new = [LinearRing(r) for r in result]
        if all(
            a.relate(b) == c.relate(d)
            and (
                not (a.is_simple and b.is_simple)
                or Polygon(a).relate(Polygon(b)) == Polygon(c).relate(Polygon(d))
            )
            for i, (a, c) in enumerate(zip(original, new))
            for b, d in zip(original[:i], new[:i])
        ):
            return result
    return None


def quadratic_ring(points, flags):
    from fontTools.pens.basePen import decomposeQuadraticSegment

    start = flags.index(1)
    points = points[start:] + points[: start + 1]
    flags = flags[start:] + flags[: start + 1]
    poly = [points[0]]
    pending = []
    for p, on in zip(points[1:], flags[1:]):
        if not on:
            pending.append(p)
        elif pending:
            for control, end in decomposeQuadraticSegment([*pending, p]):
                poly.extend(flatten([poly[-1], control, end], 0.1))
            pending = []
        else:
            poly.append(p)
    return LinearRing(poly)


def trim_quadratic(points, flags, ends, upm):
    # Drop explicit near-midpoints, or replace an almost straight quadratic
    # by its chord. Each change is isolated from adjacent edited segments.
    choices = []
    start = 0
    for end in ends:
        if end - start > 3 and any(flags[start : end + 1]):
            for i in range(start + 1, end):
                if flags[i - 1] == flags[i + 1] != flags[i]:
                    midpoint = tuple(
                        (a + b) / 2 for a, b in zip(points[i - 1], points[i + 1])
                    )
                    error = dist(points[i], midpoint) * (1 if flags[i] else 0.5)
                    if error <= upm * 0.002:
                        choices.append((error, i))
        start = end + 1
    if len(choices) < len(points) - 512:
        return None
    drop = set()
    for _, i in sorted(choices):
        if i - 1 not in drop and i + 1 not in drop:
            drop.add(i)
        if len(points) - len(drop) == 512:
            break
    if len(points) - len(drop) > 512:
        return None
    start = 0
    out = []
    tags = []
    cuts = []
    before = []
    after = []
    for end in ends:
        keep = [i for i in range(start, end + 1) if i not in drop]
        pts = [points[i] for i in keep]
        on = [flags[i] for i in keep]
        if len(pts) < 3 or not any(on):
            return None
        a = quadratic_ring(points[start : end + 1], flags[start : end + 1])
        b = quadratic_ring(pts, on)
        if a.is_ccw != b.is_ccw or a.is_simple != b.is_simple:
            return None
        before.append(a)
        after.append(b)
        out.extend(pts)
        tags.extend(on)
        cuts.append(len(out) - 1)
        start = end + 1
    for i, (a, b) in enumerate(zip(before, after)):
        for c, d in zip(before[:i], after[:i]):
            if a.relate(c) != b.relate(d):
                return None
            if (
                a.is_simple
                and c.is_simple
                and Polygon(a).relate(Polygon(c)) != Polygon(b).relate(Polygon(d))
            ):
                return None
    return out, tags, cuts
