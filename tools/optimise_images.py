"""Keep the site's PNG and JPEG images to a sensible web size.

Run from the repo root:

    venv/Scripts/python.exe -m tools.optimise_images [--dry-run] [--max-width N] [PATH ...]

PATH is a file or a folder (searched recursively) and defaults to ``docs/images``.
For each PNG or JPEG: if it is wider than ``--max-width`` (default 1000 px) it is scaled
down to that width keeping its aspect ratio (never scaled up); it is then re-saved with
lossless PNG optimisation, or JPEG quality 85 (progressive). The new file only replaces
the old one if it is smaller. File name and format never change, transparency is kept,
and animated images, SVGs and everything else are left alone.

Needs Pillow, which is in requirements-dev.txt only (the site build does not need it).
"""

from __future__ import annotations

import argparse
import io
import os
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageOps

DEFAULT_PATH = Path("docs/images")
DEFAULT_MAX_WIDTH = 1000
JPEG_QUALITY = 85
FORMATS = {".png": "PNG", ".jpg": "JPEG", ".jpeg": "JPEG"}


@dataclass
class Result:
    path: Path
    before: int  # bytes on disk before
    after: int  # bytes on disk after (or would be, in a dry run)
    changed: bool
    status: str
    size_before: tuple[int, int] | None = None  # (width, height) in pixels
    size_after: tuple[int, int] | None = None


def _encode(img: Image.Image, fmt: str, info: dict) -> bytes:
    """Encode ``img`` as optimised PNG or progressive JPEG and return the bytes."""
    buf = io.BytesIO()
    kwargs: dict = {}
    if info.get("icc_profile"):
        kwargs["icc_profile"] = info["icc_profile"]
    if fmt == "PNG":
        if img.mode == "P" and "transparency" in img.info:  # the image's own, not the original's
            kwargs["transparency"] = img.info["transparency"]
        img.save(buf, "PNG", optimize=True, **kwargs)
    else:
        if img.mode not in ("RGB", "L", "CMYK"):
            img = img.convert("RGB")
        img.save(buf, "JPEG", quality=JPEG_QUALITY, optimize=True, progressive=True, **kwargs)
    return buf.getvalue()


def _resize(img: Image.Image, width: int) -> Image.Image:
    """Scale to ``width`` keeping aspect ratio; a palette image stays a palette image."""
    height = max(1, round(img.height * width / img.width))
    if img.mode != "P":
        return img.resize((width, height), Image.Resampling.LANCZOS)
    has_alpha = "transparency" in img.info
    big = img.convert("RGBA" if has_alpha else "RGB").resize((width, height), Image.Resampling.LANCZOS)
    if has_alpha:
        return big.quantize(256, method=Image.Quantize.FASTOCTREE)
    return big.quantize(256)


def optimise_file(path: Path, max_width: int = DEFAULT_MAX_WIDTH, dry_run: bool = False) -> Result:
    path = Path(path)
    fmt = FORMATS.get(path.suffix.lower())
    before = path.stat().st_size
    if fmt is None:
        return Result(path, before, before, False, "skipped (not PNG/JPEG)")
    try:
        with Image.open(path) as opened:
            if getattr(opened, "is_animated", False) or getattr(opened, "n_frames", 1) > 1:
                return Result(path, before, before, False, "skipped (animated)", opened.size, opened.size)
            opened.load()
            img = ImageOps.exif_transpose(opened) if fmt == "JPEG" else opened.copy()
            info = dict(opened.info)
    except Exception as exc:  # unreadable or corrupt: report it, never crash the batch
        return Result(path, before, before, False, f"skipped (unreadable: {type(exc).__name__})")

    original_size = (img.width, img.height)
    if img.width > max_width:
        img = _resize(img, max_width)
    new_bytes = _encode(img, fmt, info)

    new_size = (img.width, img.height)
    if len(new_bytes) >= before:
        return Result(path, before, before, False, "kept (not smaller)", original_size, original_size)
    if not dry_run:
        _write_atomic(path, new_bytes)
    status = "would optimise" if dry_run else "optimised"
    return Result(path, before, len(new_bytes), True, status, original_size, new_size)


def _write_atomic(path: Path, data: bytes) -> None:
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=path.name + ".", suffix=".tmp")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        os.replace(tmp, path)
    except BaseException:
        if os.path.exists(tmp):
            os.unlink(tmp)
        raise


def find_images(paths: list[Path]) -> list[Path]:
    found: list[Path] = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            found += [f for f in p.rglob("*") if f.is_file() and f.suffix.lower() in FORMATS]
        elif p.is_file() and p.suffix.lower() in FORMATS:
            found.append(p)
    return sorted(set(found))


def optimise_paths(paths: list[Path], max_width: int = DEFAULT_MAX_WIDTH, dry_run: bool = False) -> list[Result]:
    return [optimise_file(f, max_width, dry_run) for f in find_images(paths)]


def _kb(n: int) -> str:
    return f"{n / 1024:,.0f} KB"


def _dims(r: Result) -> str:
    if r.size_before is None:
        return "-"
    a = "x".join(map(str, r.size_before))
    b = "x".join(map(str, r.size_after or r.size_before))
    return a if a == b else f"{a} -> {b}"


def format_report(results: list[Result], dry_run: bool) -> str:
    rows = [("File", "Before", "After", "Pixels", "Result")]
    for r in results:
        rows.append((r.path.as_posix(), _kb(r.before), _kb(r.after), _dims(r), r.status))
    widths = [max(len(row[i]) for row in rows) for i in range(5)]
    lines = []
    for i, row in enumerate(rows):
        lines.append("  ".join(c.ljust(widths[j]) if j in (0, 3, 4) else c.rjust(widths[j]) for j, c in enumerate(row)))
        if i == 0:
            lines.append("  ".join("-" * w for w in widths))
    tb = sum(r.before for r in results)
    ta = sum(r.after for r in results)
    saved = tb - ta
    pct = f" ({saved / tb:.0%})" if tb else ""
    label = "Total (dry run, nothing written)" if dry_run else "Total"
    lines.append("")
    lines.append(f"{label}: {len(results)} images, {_kb(tb)} -> {_kb(ta)}, saving {_kb(saved)}{pct}")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(prog="tools.optimise_images", description=__doc__.split("\n\n")[0])
    ap.add_argument("paths", nargs="*", type=Path, help=f"files or folders (default {DEFAULT_PATH.as_posix()})")
    ap.add_argument("--dry-run", action="store_true", help="report only; write nothing")
    ap.add_argument("--max-width", type=int, default=DEFAULT_MAX_WIDTH, help="widest allowed image in px (default 1000)")
    args = ap.parse_args(argv)
    if args.max_width < 1:
        ap.error("--max-width must be at least 1")
    paths = args.paths or [DEFAULT_PATH]
    missing = [p for p in paths if not p.exists()]
    if missing:
        for p in missing:
            print(f"error: {p} does not exist", file=sys.stderr)
        return 2
    results = optimise_paths(paths, args.max_width, args.dry_run)
    if not results:
        print("No PNG or JPEG images found.")
        return 0
    print(format_report(results, args.dry_run))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
