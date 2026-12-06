"""Swap the converter's TODO comments for real images and download links.

The converter leaves ``<!-- IMAGE TODO {...} -->`` and ``text<!-- FILE TODO {...} -->``
comments wherever a Canvas picture or file needs a local copy.  Nathan drops the
real files into his staging folders (named by Canvas file ID, see
``audit/image-manifest.md``) and ``resolve_assets`` copies them into ``docs/`` and
rewrites the comments.  Nothing in ``docs/`` ever points back at the staging folders.

Staged files may sit in any subfolder of the staging folders.  An image is matched
either by an entry in ``image-map.json`` (TODO stem -> staged path, relative to the
staging images folder) or, failing that, by a file name that starts with the Canvas
file ID.  A map entry always wins.

Rules: existing files in ``docs/`` are never overwritten; a TODO whose file cannot
be found is left exactly as it was (and its stem reported); running again changes
nothing.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from typing import Optional
from urllib.parse import quote

from .assets import IMAGE_EXTENSIONS, _md_alt, _slugify

_TODO = re.compile(r"<!-- (IMAGE|FILE) TODO (\{.*?\}) -->")  # payloads never contain "--"


def _id_prefix(fid: str) -> re.Pattern:
    """A file name that starts with the Canvas ID (but not with a longer number)."""
    return re.compile(re.escape(fid) + r"(?!\d)")


def _files(folder: Optional[Path], recursive: bool = False) -> list[Path]:
    """Regular files in ``folder`` (dotfiles skipped); with ``recursive``, in its subfolders too."""
    if folder is None or not Path(folder).is_dir():
        return []
    folder = Path(folder)
    found = []
    for p in (folder.rglob("*") if recursive else folder.iterdir()):
        parts = p.relative_to(folder).parts
        if p.is_file() and not any(part.startswith(".") for part in parts):
            found.append(p)
    return sorted(found, key=lambda p: [part.lower() for part in p.relative_to(folder).parts])


def _is_image(path: Path) -> bool:
    return path.suffix.lower() in IMAGE_EXTENSIONS


def find_image(folder: Optional[Path], fid: str, recursive: bool = False) -> Optional[Path]:
    """The image in ``folder`` whose name starts with ``fid`` (an exact ``<fid>.<ext>`` first).

    Files directly in ``folder`` beat files in subfolders (searched when ``recursive``).
    """
    prefix = _id_prefix(fid)
    hits = [p for p in _files(folder, recursive) if _is_image(p) and prefix.match(p.name)]
    hits.sort(key=lambda p: (p.parent != Path(folder), p.stem != fid))  # stable: path order after that
    return hits[0] if hits else None


def find_file(folder: Optional[Path], fid: str, text: str, recursive: bool = False) -> Optional[Path]:
    """The download in ``folder`` named by Canvas ID prefix or by the slug of the link text."""
    prefix = _id_prefix(fid)
    slug = _slugify(text)
    hits = [p for p in _files(folder, recursive) if prefix.match(p.name) or (slug and _slugify(p.stem) == slug)]
    hits.sort(key=lambda p: (not prefix.match(p.name), p.parent != Path(folder)))  # stable: path order after that
    return hits[0] if hits else None


# -- the explicit image map --------------------------------------------------

ImageMap = dict[str, str]


def load_image_map(path: Optional[Path]) -> tuple[ImageMap, list[str]]:
    """Read ``image-map.json``: ``{TODO stem: staged path relative to the staging images folder}``.

    Returns ``(entries, problems)``.  A missing file is fine (no entries, no problems);
    a file that cannot be read or is not a JSON object of strings is a problem and yields
    no entries at all.
    """
    if path is None or not Path(path).is_file():
        return {}, []
    name = Path(path).name
    try:
        data = json.loads(Path(path).read_bytes().decode("utf-8-sig"))
    except (OSError, UnicodeDecodeError) as exc:
        return {}, [f"{name}: cannot read the file ({exc})"]
    except ValueError as exc:
        return {}, [f"{name}: not valid JSON ({exc})"]
    if not isinstance(data, dict):
        return {}, [f"{name}: must be a JSON object mapping image stems to file paths, not {type(data).__name__}"]
    bad = [str(k) for k, v in data.items() if not isinstance(v, str)]
    if bad:
        return {}, [f"{name}: the value for {', '.join(bad)} must be a string (a path inside the staging images folder)"]
    return dict(data), []


def _mapped_path(staging: Optional[Path], target: str) -> Optional[Path]:
    """The staged image ``target`` names (relative, forward or back slashes), or None if it is not usable."""
    if staging is None:
        return None
    rel = target.strip().replace("\\", "/")
    parts = rel.split("/")
    if (not rel or rel.startswith("/") or re.match(r"^[A-Za-z]:", rel)
            or any(part in ("", ".", "..") for part in parts)):
        return None
    path = Path(staging).joinpath(*parts)
    return path if path.is_file() and _is_image(path) else None


def check_image_map(image_map: ImageMap, staging: Optional[Path]) -> tuple[list[str], list[str]]:
    """``(problems, warnings)`` for a loaded map.

    A problem is an entry that cannot be used (target missing, not an image, or outside the
    staging folder); a warning is two stems mapped to one file (allowed, but often a slip).
    """
    problems: list[str] = []
    warnings: list[str] = []
    users: dict[str, list[str]] = {}
    for stem, target in image_map.items():
        if _mapped_path(staging, target) is None:
            problems.append(
                f"{stem}: mapped to {target!r}, but there is no image file at that path inside the "
                f"staging images folder (paths are relative to it, use forward slashes, images only)")
        else:
            users.setdefault(target.strip().replace("\\", "/").lower(), []).append(stem)
    for target, stems in users.items():
        if len(stems) > 1:
            warnings.append(f"{target} is mapped to {len(stems)} placeholders: {', '.join(stems)}")
    return problems, warnings


def _copy(source: Path, target: Path) -> None:
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)


def _download_name(staged: Path, fid: str, text: str) -> str:
    """``docs/files`` name for a staged download: its own slugified name, minus any leading Canvas ID."""
    stem = staged.stem
    if _id_prefix(fid).match(stem):
        stem = re.sub(r"^[\s._-]+", "", stem[len(fid):])
    name = _slugify(stem) or _slugify(text) or f"file-{fid}"
    return name + staged.suffix.lower()


def _download_target(folder: Path, staged: Path, fid: str, text: str) -> Optional[Path]:
    """Where a staged download goes in ``folder``, or None if every candidate name is taken.

    The plain name is used when free or when it already holds the same bytes (a re-run).
    If it holds a different file (two downloads that differ only by Canvas ID), the ID is
    kept in the name instead: ``101-worksheet.pdf``.
    """
    plain = _download_name(staged, fid, text)
    for name in (plain, f"{fid}-{plain}"):
        target = folder / name
        if not target.exists() or _same_bytes(target, staged):
            return target
    return None


def _same_bytes(a: Path, b: Path) -> bool:
    return a.stat().st_size == b.stat().st_size and a.read_bytes() == b.read_bytes()


def _resolve_image(payload: dict, docs_dir: Path, staging: Optional[Path],
                   image_map: Optional[ImageMap] = None) -> Optional[str]:
    stem = payload["stem"]
    folder = docs_dir / Path(stem).parent
    if not folder.resolve().is_relative_to(docs_dir.resolve()):  # "..", or an absolute path
        return None
    fid = Path(stem).name
    existing = find_image(folder, fid)
    if existing is None:
        if image_map and stem in image_map:  # an explicit entry wins, and never falls back to the ID match
            staged = _mapped_path(staging, image_map[stem])
        else:
            staged = find_image(staging, fid, recursive=True)
        if staged is None:
            return None
        existing = folder / (fid + staged.suffix.lower())
        _copy(staged, existing)
    alt = _md_alt(str(payload.get("alt", "")))
    return f"![{alt}](../{Path(stem).parent.as_posix()}/{quote(existing.name)})"


def _resolve_file(payload: dict, docs_dir: Path, staging: Optional[Path]) -> Optional[str]:
    fid = Path(payload["stem"]).name
    text = str(payload.get("text", ""))
    folder = docs_dir / "files"
    existing = find_file(folder, fid, text)
    if existing is None:
        staged = find_file(staging, fid, text, recursive=True)
        if staged is None:
            return None
        existing = _download_target(folder, staged, fid, text)
        if existing is None:
            return None
        _copy(staged, existing)
    label = text.strip() or existing.stem
    return f"[{label}](../files/{quote(existing.name)})"


def resolve_assets(
    markdown: str,
    docs_dir: Path,
    staging_images: Optional[Path] = None,
    staging_resources: Optional[Path] = None,
    image_map: Optional[ImageMap] = None,
) -> tuple[str, list[str]]:
    """Rewrite the TODO comments in ``markdown`` that can be resolved.

    Returns the new Markdown and the stems still unresolved (in order, repeats included once).
    """
    docs_dir = Path(docs_dir)
    staging_images = Path(staging_images) if staging_images else None
    staging_resources = Path(staging_resources) if staging_resources else None
    out: list[str] = []
    left: list[str] = []
    pos = 0
    for m in _TODO.finditer(markdown):
        before = markdown[pos:m.start()]
        try:
            payload = json.loads(m.group(2))
            stem = payload["stem"]
        except (ValueError, KeyError, TypeError):
            payload, stem = None, "(unreadable TODO comment)"
        replacement = None
        if payload is not None:
            if m.group(1) == "IMAGE":
                replacement = _resolve_image(payload, docs_dir, staging_images, image_map)
            else:
                replacement = _resolve_file(payload, docs_dir, staging_resources)
        if replacement is None:
            if stem not in left:
                left.append(stem)
            out.append(before + m.group(0))
        else:
            text = payload.get("text") if m.group(1) == "FILE" else None
            if text and before.endswith(text):  # the visible text is now the link: don't double it
                before = before[: len(before) - len(text)]
            out.append(before + replacement)
        pos = m.end()
    out.append(markdown[pos:])
    return "".join(out), left


def resolve_docs(
    docs_dir: Path,
    staging_images: Optional[Path] = None,
    staging_resources: Optional[Path] = None,
    image_map: Optional[ImageMap] = None,
) -> dict[str, list[str]]:
    """Resolve every ``docs/**/*.md`` in place.  Returns ``{relative path: unresolved stems}``."""
    docs_dir = Path(docs_dir)
    remaining: dict[str, list[str]] = {}
    for path in sorted(docs_dir.rglob("*.md")):
        original = path.read_bytes().decode("utf-8")
        text, left = resolve_assets(original, docs_dir, staging_images, staging_resources, image_map)
        if text != original:
            path.write_bytes(text.encode("utf-8"))
        if left:
            remaining[path.relative_to(docs_dir).as_posix()] = left
    return remaining
