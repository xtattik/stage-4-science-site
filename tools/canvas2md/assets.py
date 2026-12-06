"""Links, images, inline SVG and video for the Canvas converter.

``make_hooks(ctx)`` returns the ``Hooks`` that ``html_to_md`` needs.  Every
decision the converter takes about a link or a picture is recorded on the
``PageContext`` (``assets``, ``svgs``, ``warnings``) so the page-level converter
can report it and Nathan can resolve it later.

Nothing here ever emits a Canvas URL into Markdown: Canvas pages become plain
text, Canvas files and images become TODO comments for the resolver.
"""

from __future__ import annotations

import html
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal, Optional
from urllib.parse import quote, urlparse

from bs4 import BeautifulSoup
from bs4.element import Tag

from .inline import Hooks

CANVAS_HOST = "learn.sasc.nsw.edu.au"
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
_VIDEO_HOSTS = {
    "www.youtube.com", "youtube.com", "www.youtube-nocookie.com", "player.vimeo.com",
}
_FILE_ID = re.compile(r"/files/(\d+)(?=/|$)")
# an alt that is just a file name ("image.png", "Screenshot 2024-03-08 120601.png")
_FILENAME_ALT = re.compile(r"[^\s/\\][^/\\]*\.(?:png|jpe?g|gif|webp|svg)", re.I)
_SVG_NS = "http://www.w3.org/2000/svg"
# html.parser lower-cases these; a standalone .svg is XML, where case matters
_SVG_CAMEL = {
    name.lower(): name
    for name in (
        "viewBox", "preserveAspectRatio", "gradientUnits", "gradientTransform", "patternUnits",
        "patternContentUnits", "patternTransform", "clipPathUnits", "maskUnits", "maskContentUnits",
        "markerWidth", "markerHeight", "markerUnits", "refX", "refY", "stdDeviation", "textLength",
        "lengthAdjust", "pathLength", "startOffset", "baseFrequency", "numOctaves", "tableValues",
        "spreadMethod", "filterUnits", "primitiveUnits", "baseProfile", "repeatCount",
        "attributeName", "calcMode", "keyTimes", "keySplines",
    )
}
_SVG_TAGS = {
    name.lower(): name
    for name in (
        "linearGradient", "radialGradient", "clipPath", "textPath", "foreignObject",
        "feGaussianBlur", "feOffset", "feBlend", "feColorMatrix", "feComposite", "feFlood",
        "feMerge", "feMergeNode", "feMorphology", "feTurbulence", "animateTransform", "animateMotion",
    )
}
_SVG_ATTR_RE = re.compile(r"(?<=\s)(" + "|".join(_SVG_CAMEL) + r")(?==)")
_SVG_TAG_RE = re.compile(r"(</?)(" + "|".join(_SVG_TAGS) + r")(?=[\s/>])")


def _standalone_svg(markup: str) -> str:
    """Undo html.parser's lower-casing and make sure the SVG declares its namespace."""
    markup = _SVG_ATTR_RE.sub(lambda m: _SVG_CAMEL[m.group(1)], markup)
    markup = _SVG_TAG_RE.sub(lambda m: m.group(1) + _SVG_TAGS[m.group(2)], markup)
    if not re.match(r"<svg\b[^>]*\sxmlns\s*=", markup):
        markup = markup.replace("<svg", f'<svg xmlns="{_SVG_NS}"', 1)
    return markup

LinkKind = Literal["canvas-page", "canvas-file", "external"]


@dataclass(frozen=True)
class AssetRef:
    kind: Literal["image", "svg", "file"]
    source: str  # Canvas URL, or "inline-svg"
    path: str  # docs-relative stem or path, e.g. "images/biology/cells/8256450"
    alt: str
    heading: str  # nearest preceding heading text
    page: str  # "biology/cells"


@dataclass
class ConvertResult:
    markdown: str
    assets: list[AssetRef]
    svgs: dict[str, str]  # docs-relative path -> SVG text
    warnings: list[str]


@dataclass
class PageContext:
    """Where we are in a conversion, and what has been found so far."""

    branch: str
    slug: str
    docs_dir: Optional[Path] = None
    heading: str = ""
    assets: list[AssetRef] = field(default_factory=list)
    svgs: dict[str, str] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)

    @property
    def page(self) -> str:
        return f"{self.branch}/{self.slug}"


# -- helpers ---------------------------------------------------------------


def _is_canvas(url: str) -> bool:
    parts = urlparse(url.strip())
    if parts.netloc:
        return (parts.hostname or "").lower() == CANVAS_HOST
    return parts.path.startswith("/courses/")  # site-relative Canvas link


def _file_id(url: str) -> Optional[str]:
    m = _FILE_ID.search(urlparse(url.strip()).path)
    return m.group(1) if m else None


def _slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def _clean(text: str) -> str:
    """Make text safe for a TODO comment and a table cell: no ``--``, newline or ``|``."""
    text = text.replace("--", "–").replace("|", "/")
    return re.sub(r"\s+", " ", text).strip()


def _md_alt(alt: str) -> str:
    return alt.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]")


def _md_url(url: str) -> str:
    return url.strip().replace(" ", "%20").replace("(", "%28").replace(")", "%29")


def _todo(kind: str, payload: dict[str, str]) -> str:
    """``<!-- KIND TODO {json} -->`` with no ``--`` inside, whatever the payload holds."""
    body = json.dumps(payload, ensure_ascii=False)
    body = re.sub(r"-(?=-)", "\\\\u002d", body)  # still valid JSON, never closes the comment
    return f"<!-- {kind} TODO {body} -->"


def _ref(ctx: PageContext, kind: str, source: str, path: str, alt: str) -> None:
    ctx.assets.append(
        AssetRef(kind=kind, source=source, path=path, alt=alt, heading=ctx.heading, page=ctx.page)
    )


# -- links -----------------------------------------------------------------


def classify_link(href: str) -> LinkKind:
    if not _is_canvas(href):
        return "external"
    if "/files/" in urlparse(href.strip()).path:
        return "canvas-file"
    return "canvas-page"


def render_link(href: str, text: str, ctx: PageContext) -> str:
    kind = classify_link(href)
    if kind == "canvas-page":
        return text
    if kind == "external":
        return f"[{text}]({_md_url(href)})" if text.strip() else ""
    fid = _file_id(href)
    if fid is None:
        ctx.warnings.append(f"{ctx.page}: Canvas folder link kept as text only: {href}")
        return text
    stem = f"files/{fid}"
    ctx.warnings.append(f"{ctx.page}: Canvas file link needs a download in docs/files: {href}")
    _ref(ctx, "file", href, stem, text)
    return text + _todo("FILE", {"stem": stem, "text": text, "source": href})


# -- images ----------------------------------------------------------------


def _find_staged(ctx: PageContext, fid: str) -> Optional[str]:
    """Name of ``docs/images/<branch>/<slug>/<fid>*.<ext>`` if one is already there."""
    if ctx.docs_dir is None:
        return None
    folder = Path(ctx.docs_dir) / "images" / ctx.branch / ctx.slug
    if not folder.is_dir():
        return None
    prefix = re.compile(re.escape(fid) + r"(?!\d)")
    for path in sorted(folder.iterdir()):
        if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS and prefix.match(path.name):
            return path.name
    return None


def render_image(src: str, alt: str, ctx: PageContext) -> str:
    alt = _clean(alt)
    if _FILENAME_ALT.fullmatch(alt):  # Canvas fills alt with the file name ("image.png"): not alt text
        alt = ""
    if not _is_canvas(src):
        if src.strip().lower().startswith("data:"):
            ctx.warnings.append(f"{ctx.page}: embedded data-URI image dropped (alt: {alt!r})")
            return ""
        ctx.warnings.append(f"{ctx.page}: hotlinked image kept: {src}")
        return f"![{_md_alt(alt)}]({_md_url(src)})"
    fid = _file_id(src)
    if fid is None:
        ctx.warnings.append(f"{ctx.page}: Canvas image has no file id, dropped: {src}")
        return ""
    stem = f"images/{ctx.branch}/{ctx.slug}/{fid}"
    _ref(ctx, "image", src, stem, alt)
    name = _find_staged(ctx, fid)
    if name:
        return f"![{_md_alt(alt)}](../images/{ctx.branch}/{ctx.slug}/{quote(name)})"
    return _todo("IMAGE", {"stem": stem, "alt": alt, "heading": _clean(ctx.heading)})


def render_svg(svg_markup: str, ctx: PageContext) -> str:
    svg = BeautifulSoup(svg_markup, "html.parser").find("svg")
    label = ""
    if svg is not None:
        label = _clean(str(svg.get("aria-label") or ""))
        if not label and svg.find("title"):
            label = _clean(svg.find("title").get_text())
    if not label:
        ctx.warnings.append(f"{ctx.page}: inline SVG has no aria-label; named 'diagram'")
    base = _slugify(label) or "diagram"
    folder = f"images/{ctx.branch}/{ctx.slug}"
    path = f"{folder}/{base}.svg"
    n = 2
    while path in ctx.svgs:
        path = f"{folder}/{base}-{n}.svg"
        n += 1
    alt = label or "Diagram"
    ctx.svgs[path] = svg_markup
    _ref(ctx, "svg", "inline-svg", path, alt)
    return f"![{_md_alt(alt)}](../{path})"


# -- iframes ---------------------------------------------------------------


def _is_video(src: str) -> bool:
    parts = urlparse(src.strip())
    if (parts.hostname or "").lower() not in _VIDEO_HOSTS or parts.scheme not in ("http", "https"):
        return False
    return parts.path.startswith("/embed/") or parts.hostname == "player.vimeo.com"


def render_iframe(src: str, title: str = "") -> str:
    """A video embed becomes a responsive ``.video`` div; other iframes become a link or nothing."""
    src = src.strip()
    if not src or _is_canvas(src):
        return ""
    if not _is_video(src):
        return f"[Embedded content]({_md_url(src)})"
    label = html.escape(_clean(title) or "Embedded video", quote=True)
    return (
        '<div class="video"><iframe src="' + html.escape(src, quote=True) + '"'
        f' title="{label}" loading="lazy" allowfullscreen></iframe></div>'
    )


# -- hooks -----------------------------------------------------------------


def _edge_trimmed(text: str, wrap) -> str:
    core = text.strip()
    if not core:
        return text
    lead = text[: len(text) - len(text.lstrip())]
    trail = text[len(text.rstrip()):]
    return lead + wrap(core) + trail


def make_hooks(ctx: PageContext) -> Hooks:
    """``Hooks`` for ``html_to_md`` bound to one page's context."""

    def a(tag: Tag, render) -> str:
        text = render(tag)
        href = (tag.get("href") or "").strip()
        if not href or href.startswith("#"):
            return text
        return _edge_trimmed(text, lambda core: render_link(href, core, ctx))

    def img(tag: Tag, render) -> str:
        return render_image((tag.get("src") or "").strip(), tag.get("alt") or "", ctx)

    def svg(tag: Tag, render) -> str:
        return render_svg(_standalone_svg(str(tag)), ctx)

    def iframe(tag: Tag, render) -> str:
        src = (tag.get("src") or "").strip()
        out = render_iframe(src, tag.get("title") or "")
        if src and not out.startswith('<div class="video">'):
            what = "dropped" if not out else "replaced with a link"
            ctx.warnings.append(f"{ctx.page}: iframe {what}: {src}")
        return out

    return Hooks(a=a, img=img, svg=svg, iframe=iframe)
