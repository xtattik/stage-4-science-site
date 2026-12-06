"""Canvas page structure to a draft Markdown page.

``convert_page`` reads one exported Canvas page (the Design Plus "dp-" markup) and
produces draft Markdown plus the assets and warnings found on the way.

Canvas structure, as seen in the real exports:

* ``header.dp-header`` holds the page title (``.dp-header-title``).
* The first bordered ``dp-content-block`` is usually an intro box.  Its
  "What's on this page" heading and list, and the "Each tab ends with ..."
  paragraph, only describe the Canvas layout and are dropped; the rest is kept.
* ``dp-panels-wrapper`` holds ``dp-panel-group``s (a ``h3.dp-panel-heading`` plus a
  ``dp-panel-content``).  The top-level groups are the topic tabs; they nest.
* Inside a tab, panels called Prior Learning, Key Words, Common Mix-ups and
  Check Yourself are special; every other panel is a section of its own.

Output headings: ``#`` is the page, ``##`` a top-level panel (a tab), ``###`` a
panel inside it, and so on.  Headings inside panel content nest under the panel.
Nothing is dropped silently except Check Yourself (with its Show answers) and
Canvas furniture (banner images, "Homepage" buttons, the page menu).
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable, Optional

from bs4 import BeautifulSoup
from bs4.element import NavigableString, Tag

from .assets import ConvertResult, PageContext, classify_link, make_hooks
from .inline import html_to_md, md_escape_cell

_HEADINGS = ("h1", "h2", "h3", "h4", "h5", "h6")
_WRONG = "❌✗✘✖"  # cross marks used for the wrong idea
_RIGHT = "✅✔☑"  # tick marks used for the right idea
_MARKERS = re.compile("[" + _WRONG + _RIGHT + "️]")
_DASH = r"[–—‒―-]"
_QUOTE_PAIRS = (('"', '"'), ("“", "”"), ("'", "'"), ("‘", "’"), ('"', "”"), ("“", '"'))
_MENU_END = re.compile(r"each (tab|section|page) (ends|finishes|has|contains)")


# -- small helpers ---------------------------------------------------------


def _classes(tag: Tag) -> list[str]:
    return tag.get("class") or []


def _text(tag: Tag) -> str:
    return re.sub(r"[\s\xa0]+", " ", tag.get_text(" ")).strip()


def _key(text: str) -> str:
    """Panel title in a comparable form: lower case, apostrophes and emoji gone."""
    text = text.lower().replace("'", "").replace("’", "")
    return re.sub(r"[^a-z0-9]+", " ", text).strip()


def _html(node) -> str:
    """Markup of a node.  (``str()`` of a text node or comment would lose its escaping or markers.)"""
    return node.decode() if isinstance(node, Tag) else node.output_ready()


def _inner(tag: Tag) -> str:
    return "".join(_html(c) for c in tag.children)


def _line(html: str) -> str:
    """Inline Markdown on a single line (for headings and table cells)."""
    return " ".join(html_to_md(html).split("\n")).strip()


def _indent(md: str) -> str:
    return "\n".join(("    " + line) if line else line for line in md.split("\n"))


def _snippet(text: str, limit: int = 70) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _flatten(nodes: Iterable) -> Iterable:
    """Open up plain ``div``s that hold headings, so the headings can be tracked."""
    for node in nodes:
        if (
            isinstance(node, Tag)
            and node.name == "div"
            and any(isinstance(c, Tag) and c.name in _HEADINGS for c in node.children)
        ):
            yield from _flatten(list(node.children))
        else:
            yield node


def _remove_if_empty_wrapper(tag: Optional[Tag]) -> None:
    """Remove ``tag`` and any ancestors that only held it (a button's ``<p><span>``)."""
    while (
        isinstance(tag, Tag)
        and tag.name in ("p", "span", "strong", "b", "em", "i")
        and not tag.get_text(strip=True).replace("\xa0", "")
        and not tag.find(["img", "iframe", "svg", "table"])
    ):
        parent = tag.parent
        tag.extract()
        tag = parent


# -- clean-up of the Canvas furniture --------------------------------------


def _strip_furniture(soup: BeautifulSoup) -> None:
    for el in soup.find_all(["script", "style"]):
        el.extract()
    # decorative: banner pictures, header icons, and pasted AI "source cards"
    for el in soup.select(".dp-banner-image, header.dp-header img, .carousel-container"):
        el.extract()
    # "Biology Homepage" buttons: links to other Canvas pages that are styled as buttons
    for a in soup.find_all("a"):
        href = (a.get("href") or "").strip()
        classes = _classes(a)
        if href and ("btn" in classes or "dp-course-link" in classes) and classify_link(href) == "canvas-page":
            parent = a.parent
            a.extract()
            _remove_if_empty_wrapper(parent)
    # the page menu: "What's on this page" + its list, and "Each tab ends with ..."
    for el in soup.find_all([*_HEADINGS, "p"]):
        key = _key(el.get_text(" "))
        if key == "whats on this page":
            following = el.find_next_sibling(True)
            el.extract()
            if following is not None and following.name in ("ul", "ol"):
                following.extract()
        elif el.name == "p" and _MENU_END.match(key):
            el.extract()


# -- the converter ---------------------------------------------------------


class _Page:
    def __init__(self, soup: BeautifulSoup, ctx: PageContext) -> None:
        self.soup = soup
        self.ctx = ctx
        self.hooks = make_hooks(ctx)
        self.parts: list[str] = []

    # -- walking -----------------------------------------------------------

    def title(self) -> str:
        node = self.soup.select_one(".dp-header-title") or self.soup.select_one("header.dp-header h1, header.dp-header h2, header.dp-header h3")
        text = _line(_inner(node)) if node is not None else ""
        if not text:
            text = self.ctx.slug.replace("-", " ").replace("_", " ").title()
            self.ctx.warnings.append(f"{self.ctx.page}: no page title found; used the file name")
        return text

    def walk(self, node: Tag, depth: int) -> None:
        """Convert a container in document order; ``depth`` is how many panels enclose it."""
        pending: list = []

        def flush() -> None:
            self.content(pending, depth)
            pending.clear()

        for child in list(node.children):
            if isinstance(child, Tag):
                classes = _classes(child)
                if child.name == "header" and "dp-header" in classes:
                    flush()
                    self.header(child)
                    continue
                if "dp-panel-group" in classes:
                    flush()
                    self.panel(child, depth)
                    continue
                if "dp-panels-wrapper" in classes or child.select_one("header.dp-header, .dp-panel-group"):
                    flush()
                    self.walk(child, depth)
                    continue
            pending.append(child)
        flush()

    def header(self, header: Tag) -> None:
        """Anything the header says besides the title (the Skills page has a lead-in)."""
        self.content(header.select(".dp-header-description"), 0)

    def content(self, nodes: Iterable, depth: int) -> None:
        """Plain content (no panels in it): convert, tracking the nearest heading."""
        nodes = list(_flatten(nodes))
        # The page is #, a tab ##, a panel in it ###...  Content headings start one level below
        # their panel and keep their relative depth: an <h4> alone becomes ### in a tab and ####
        # in a panel; <h2> then <h3> become ### then ####.
        top = min(
            (int(h.name[1]) for n in nodes if isinstance(n, Tag) for h in [n, *n.find_all(_HEADINGS)] if h.name in _HEADINGS),
            default=4,
        )
        offset = (depth + 2) - top
        chunk: list = []

        def emit() -> None:
            if chunk:
                md = html_to_md("".join(_html(n) for n in chunk), heading_offset=offset, hooks=self.hooks)
                if md:
                    self.parts.append(md)
                chunk.clear()

        for node in nodes:
            if isinstance(node, Tag) and node.name in _HEADINGS:
                emit()
                text = _text(node)
                if text:
                    self.ctx.heading = text
            chunk.append(node)
        emit()

    # -- panels ------------------------------------------------------------

    def panel(self, group: Tag, depth: int) -> None:
        heading = group.find(class_="dp-panel-heading", recursive=False) or group.find(
            list(_HEADINGS), recursive=False
        )
        body = group.find(class_="dp-panel-content", recursive=False)
        if body is None:
            if heading is not None:
                heading.extract()
            body = group
        title = _line(_inner(heading)) if heading is not None else ""
        if not title:
            title = "Untitled section"
            self.ctx.warnings.append(f"{self.ctx.page}: a panel has no heading; named 'Untitled section'")
        key = _key(_text(heading) if heading is not None else "")
        hashes = "#" * min(6, depth + 2)
        saved = self.ctx.heading

        if key == "check yourself":
            return
        if re.fullmatch(r"prior (learning|knowledge)", key):
            self.prior_learning(body)
        elif re.fullmatch(r"key ?(words?|terms?)", key) and body.find("li"):
            self.key_words(body, hashes, depth)
        elif re.fullmatch(r"common (mix ?ups?|misconceptions?)", key):
            self.mixups(body, hashes)
        else:
            if re.fullmatch(r"key ?(words?|terms?)", key):
                self.ctx.warnings.append(f"{self.ctx.page}: Key words panel has no list; kept as a section")
            self.parts.append(f"{hashes} {title}")
            self.ctx.heading = _text(heading) if heading is not None else title
            self.walk(body, depth + 1)
        self.ctx.heading = saved

    def prior_learning(self, body: Tag) -> None:
        self.ctx.heading = "Before you start"
        md = html_to_md(_inner(body), hooks=self.hooks)
        if md:
            self.parts.append('!!! info "Before you start"\n' + _indent(md))

    def key_words(self, body: Tag, hashes: str, depth: int) -> None:
        self.ctx.heading = "Key words"
        rows = []
        before: list = []  # content ahead of the first list: kept above the table
        after: list = []  # anything after it: kept below the table
        for child in body.children:
            if isinstance(child, Tag) and (child.name == "li" or child.find("li")):
                for li in [child] if child.name == "li" else child.find_all("li"):
                    if li.find_parent("li") is None or li is child:
                        rows.append(self.key_word_row(li))  # a sub-item belongs to its parent's meaning
            elif not (isinstance(child, NavigableString) and not child.strip()):
                (after if rows else before).append(child)
        if before or after:
            stray = _snippet(" ".join(_text(n) if isinstance(n, Tag) else str(n) for n in [*before, *after]))
            self.ctx.warnings.append(
                f"{self.ctx.page}: Key words panel has content outside its list, kept around the table: {stray}"
            )
        self.parts.append(f"{hashes} Key words")
        self.content(before, depth + 1)
        self.ctx.heading = "Key words"
        self.parts.append("\n".join(["| Term | Meaning |", "| --- | --- |", *(f"| {t} | {m} |" for t, m in rows)]))
        self.content(after, depth + 1)
        self.ctx.heading = "Key words"

    def key_word_row(self, li: Tag) -> tuple[str, str]:
        """(term, meaning) for ``<strong>Term</strong> - meaning``; otherwise ("", the whole item)."""
        contents = list(li.contents)
        i = next((k for k, n in enumerate(contents) if not (isinstance(n, NavigableString) and not n.strip())), None)
        first = contents[i] if i is not None else None
        if isinstance(first, Tag) and first.name in ("strong", "b"):
            term = _line(_inner(first))
            rest = "".join(_html(n) for n in contents[i + 1 :])
            # the dash may follow a short aside: <strong>Bacteria</strong> (one is a bacterium) - ...
            m = re.match(r"((?:[\s\xa0]*\([^()]*\))?)[\s\xa0]*" + _DASH + r"+[\s\xa0]*", rest)
            inside = re.search(r"\s*" + _DASH + r"+$", term)  # <strong>Term -</strong> meaning
            if term and (m or inside):
                if m:
                    if m.group(1):
                        aside = re.sub(r"\s+\)", ")", _line(m.group(1)))
                        term = f"{term} {aside}"
                    rest = rest[m.end() :]
                else:
                    term = term[: inside.start()].rstrip()
                meaning = html_to_md(rest, hooks=self.hooks).replace("\n\n", "\n")
                return md_escape_cell(term), md_escape_cell(meaning)
        self.ctx.warnings.append(
            f"{self.ctx.page}: Key words item is not 'term - meaning', left with an empty term: {_snippet(_text(li))}"
        )
        whole = html_to_md(_inner(li), hooks=self.hooks).replace("\n\n", "\n")
        return "", md_escape_cell(whole)

    # -- common mix-ups ----------------------------------------------------

    def mixups(self, body: Tag, hashes: str) -> None:
        self.ctx.heading = "Common mix-ups"
        blocks: list[str] = []
        for child in body.children:
            if isinstance(child, Tag) or (isinstance(child, NavigableString) and child.strip()):
                md = html_to_md(_html(child), hooks=self.hooks)
                for block in md.split("\n\n"):
                    blocks.extend(_split_pairs(block))
        if not blocks:
            return
        out: list[str] = []
        pending: Optional[str] = None  # a wrong idea still waiting for its right half

        def plain(md: str) -> None:
            self.ctx.warnings.append(
                f"{self.ctx.page}: Common mix-up is not in wrong/right form, kept as plain text: {_snippet(md)}"
            )
            out.append(md)

        for md in blocks:
            wrong_at = min((md.find(c) for c in _WRONG if c in md), default=-1)
            right_at = min((md.find(c) for c in _RIGHT if c in md), default=-1)
            starts_wrong = wrong_at >= 0 and not md[:wrong_at].strip("* ")
            starts_right = right_at >= 0 and not md[:right_at].strip("* ")
            if starts_wrong and right_at > wrong_at:
                if pending is not None:
                    plain(pending)
                    pending = None
                wrong, right = _clean_idea(md[:right_at]), _clean_idea(md[right_at + 1 :], quotes=False)
                if wrong and right:
                    out.append(_misconception(wrong, right))
                else:
                    plain(md)
            elif starts_wrong:
                if pending is not None:
                    plain(pending)
                pending = md
            elif starts_right and pending is not None:
                wrong, right = _clean_idea(pending), _clean_idea(md, quotes=False)
                if wrong and right:
                    out.append(_misconception(wrong, right))
                else:
                    plain(pending)
                    plain(md)
                pending = None
            else:
                if pending is not None:
                    plain(pending)
                    pending = None
                plain(md)
        if pending is not None:
            plain(pending)
        self.parts.append(f"{hashes} Common mix-ups")
        self.parts.extend(out)


def _split_pairs(md: str) -> list[str]:
    """Split a block holding several wrong/right pairs, each starting at its own cross mark."""
    starts = [i for i, ch in enumerate(md) if ch in _WRONG]
    if len(starts) < 2:
        return [md] if md.strip() else []
    cuts = [0]
    for i in starts[1:]:
        while i > 0 and md[i - 1] in "* ":  # the bold marker that opens the next wrong idea
            i -= 1
        cuts.append(i)
    parts = (md[a:b].strip() for a, b in zip(cuts, [*cuts[1:], len(md)]))
    return [part for part in parts if part]


def _clean_idea(md: str, quotes: bool = True) -> str:
    """Strip the cross/tick, the bold wrapper and the quotes round a mix-up's wrong idea."""
    text = _MARKERS.sub("", md).strip()
    if not quotes:
        return text
    m = re.fullmatch(r"\*\*(.+)\*\*", text, re.S)
    if m and "**" not in m.group(1):
        text = m.group(1).strip()
    for opening, closing in _QUOTE_PAIRS:
        if len(text) > 1 and text.startswith(opening) and text.endswith(closing):
            inner = text[1:-1]
            if opening not in inner and closing not in inner:  # not '"A" and "B"'
                return inner.strip()
    return text


def _misconception(wrong: str, right: str) -> str:
    return '!!! misconception "Common mix-up"\n' + _indent(f"**Wrong idea:** {wrong}\n\n**Actually:** {right}")


# -- entry point -----------------------------------------------------------


def convert_page(html: str, branch: str, slug: str, docs_dir: Optional[Path] = None) -> ConvertResult:
    """Convert one Canvas export to a draft: Markdown, the assets it needs, and warnings."""
    ctx = PageContext(branch=branch, slug=slug, docs_dir=docs_dir)
    soup = BeautifulSoup(html, "html.parser")
    _strip_furniture(soup)
    page = _Page(soup, ctx)
    title = page.title()
    ctx.heading = title
    page.walk(soup, 0)
    body = "\n\n".join(page.parts)
    markdown = f"# {title}\n\n{body}\n" if body else f"# {title}\n"
    return ConvertResult(markdown=markdown, assets=ctx.assets, svgs=ctx.svgs, warnings=ctx.warnings)
