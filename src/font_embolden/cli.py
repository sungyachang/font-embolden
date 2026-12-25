import argparse
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import fontTools
import freetype as ft
from fontTools.ttLib import TTFont, TTLibError

from .fonts import STYLES, check, describe, digest, discover, rename
from .outline import bake

STEPS = {"0.5": 50, "1": 100, "1.5": 150}


class OutputFont(TTFont):
    def getTableData(self, tag):
        # OS/2 compilation reads cmap, which otherwise gets re-encoded on save.
        if tag == "cmap":
            return self.reader[tag]
        return super().getTableData(tag)


def guard(dest, sources, force):
    if dest.is_symlink() or any(dest in p.parents for p in sources.values()):
        raise ValueError(f"Unsafe output: {dest}")
    if dest.exists():
        if not force:
            raise FileExistsError(dest)
        manifest = dest / "manifest.json"
        if manifest.is_symlink() or not manifest.is_file():
            raise ValueError(f"Unmanaged output: {dest}")
        files = json.loads(manifest.read_text())["files"]
        if not files or any(
            n
            not in {
                f"{dest.name}-{style}.{ext}"
                for style in STYLES
                for ext in ("ttf", "otf")
            }
            for n in files
        ):
            raise ValueError(f"Unexpected manifest: {dest}")
        if set(files) | {"manifest.json"} != {p.name for p in dest.iterdir()} or any(
            (dest / n).is_symlink() or digest(dest / n) != f["sha256"]
            for n, f in files.items()
        ):
            raise ValueError(f"Modified output: {dest}")


def build(args):
    overrides = {s: getattr(args, s).resolve() for s in STYLES if getattr(args, s)}
    sources, slug, ignored = discover(args.inputs, overrides)
    for path in ignored:
        print("Ignored", path, file=sys.stderr)
    slug = args.family or slug
    if not re.fullmatch("[a-zA-Z0-9]{1,40}", slug):
        raise ValueError("Supply --family with 1 to 40 ASCII letters or digits")
    out = args.output.resolve()
    out.mkdir(parents=True, exist_ok=True)
    jobs = {}
    for level in dict.fromkeys(args.levels):
        family = f"{slug}-K{int(float(level) * 10):02d}"
        dest = out / family
        guard(dest, sources, args.force)
        jobs[family] = level
    with TemporaryDirectory(dir=out) as temp:
        stage = Path(temp)
        for family, level in jobs.items():
            folder = stage / family
            folder.mkdir()
            report = {
                "family": family,
                "level": level,
                "metrics": args.metrics,
                "keep_bold": args.keep_bold,
                "reduce": not args.no_simplify,
                "ignored": [Path(p).name for p in ignored],
                "freetype": ft.version(),
                "fonttools": fontTools.__version__,
                "files": {},
            }
            for style, source in sources.items():
                info = describe(source)
                path = folder / f"{family}-{style}.{info['format']}"
                print("Building", path.name, flush=True)
                bold = "Bold" in style
                preserve = bold and args.keep_bold
                # Body targets follow KOReader's 400 baseline. Bold starts at its own weight.
                weight = info["weight"] if bold else 400
                if not preserve:
                    weight += STEPS[level]
                    if weight > 1000:
                        raise ValueError(
                            f"{source}: target weight {weight} exceeds 1000"
                        )
                with OutputFont(
                    source, recalcBBoxes=not preserve, recalcTimestamp=False
                ) as font:
                    changes = (
                        {}
                        if preserve
                        else bake(
                            font, source, weight, args.metrics, not args.no_simplify
                        )
                    )
                    rename(font, family, style, weight, preserve=preserve)
                    font.save(path)
                audit = check(
                    path, source, changes.get("advance_delta", 0), preserve=preserve
                )
                if audit["oversize"] or changes.get("degenerate"):
                    print(
                        f"{path.name}: {len(audit['oversize'])} over X3 limits, {len(changes.get('degenerate', []))} degenerate. See manifest.json",
                        file=sys.stderr,
                    )
                report["files"][path.name] = dict(
                    style=style,
                    source=source.name,
                    source_sha256=digest(source),
                    sha256=digest(path),
                    weight=weight,
                    **changes,
                    **audit,
                )
            (folder / "manifest.json").write_text(json.dumps(report, indent=2) + "\n")
        for family in jobs:
            dest = out / family
            backup = stage / (family + ".old")
            guard(dest, sources, args.force)
            if dest.exists():
                dest.rename(backup)
            try:
                (stage / family).rename(dest)
            except BaseException:
                if backup.exists():
                    backup.rename(dest)
                raise


def verify(root):
    root = root.absolute() if root.name else root.resolve()
    manifests = (
        [root / "manifest.json"]
        if (root / "manifest.json").is_file()
        else sorted(root.glob("*/manifest.json"))
    )
    if not manifests:
        raise ValueError("No output manifests")
    for manifest in manifests:
        guard(manifest.parent, {}, True)
        data = json.loads(manifest.read_text())
        for name, info in data["files"].items():
            path = manifest.parent / name
            if Path(name).name != name or digest(path) != info["sha256"]:
                raise ValueError(f"Unexpected file or digest: {name}")
            audit = check(path)
            print(name, "OK, X3 risks:", len(audit["oversize"]))


def main():
    parser = argparse.ArgumentParser(
        prog="font-embolden",
        description="Bake KOReader synthetic weights into standalone static font families.",
    )
    commands = parser.add_subparsers(dest="cmd", required=True)
    b = commands.add_parser(
        "build",
        help="Generate and validate families from one or more files or a directory.",
    )
    b.add_argument(
        "inputs",
        nargs="*",
        type=Path,
        help="Static TTF or CFF1 OTF files, or non-recursive family directories.",
    )
    b.add_argument("-o", "--output", required=True, type=Path)
    b.add_argument(
        "--levels",
        nargs="+",
        choices=STEPS,
        default=list(STEPS),
        help="Weight steps for all supplied styles (default: all three). Place after inputs.",
    )
    b.add_argument(
        "--keep-bold",
        action="store_true",
        help="Keep the original Bold and Bold Italic outlines, weights and advances.",
    )
    b.add_argument(
        "--metrics",
        choices=("koreader", "preserve"),
        default="koreader",
        help="Grow nonzero advances (default) or keep original widths and center outlines.",
    )
    b.add_argument(
        "--family", help="Override the ASCII family prefix (letters and digits)."
    )
    b.add_argument(
        "--no-simplify",
        action="store_true",
        help="Keep oversized outlines even if the X3 cannot render them.",
    )
    b.add_argument(
        "--force",
        action="store_true",
        help="Replace only verified, unmodified output families.",
    )
    for style in STYLES:
        b.add_argument(
            "--" + style.lower().replace("bolditalic", "bold-italic"),
            dest=style,
            help=f"Assign a file to {style}, overriding automatic discovery.",
            type=Path,
        )
    commands.add_parser(
        "inspect", help="Show source formats, families, weights and inferred styles."
    ).add_argument("inputs", type=Path, nargs="+")
    commands.add_parser(
        "verify", help="Check output files against manifests and scan for X3 limits."
    ).add_argument("root", type=Path)
    args = parser.parse_args()
    try:
        if args.cmd == "build":
            build(args)
        elif args.cmd == "verify":
            verify(args.root)
        else:
            for item in args.inputs:
                for path in sorted(item.iterdir()) if item.is_dir() else [item]:
                    if path.suffix.lower() in (".ttf", ".otf") or not item.is_dir():
                        print(path, json.dumps(describe(path), ensure_ascii=False))
    except (
        OSError,
        ValueError,
        KeyError,
        TTLibError,
        ft.FT_Exception,
        AssertionError,
    ) as exc:
        parser.exit(1, f"{type(exc).__name__}: {exc}\n")


if __name__ == "__main__":
    main()
