"""HTML fragment to Markdown (text, lists, tables).

``html_to_md`` walks a BeautifulSoup tree.  Block elements are separated by one
blank line; inline content is flattened to Markdown.  Links, images, inline SVG
and iframes are delegated to optional ``Hooks`` so the page-level converter can
decide how to render (and report) them.  With no hooks, links keep their visible
text and the other three produce nothing.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Callable, Optional

from bs4 import BeautifulSoup
from bs4.element import NavigableString, PreformattedString, Tag

BS = chr(92)  # a single backslash

# A hook receives the tag and a function that renders that tag's children as
# inline Markdown, and returns the Markdown (already final: it is not escaped).
Hook = Callable[[Tag, Callable[[Tag], str]], str]


@dataclass(frozen=True)
class Hooks:
    """Optional renderers for the tags the inline converter does not own."""

    a: Optional[Hook] = None
    img: Optional[Hook] = None
    svg: Optional[Hook] = None
    iframe: Optional[Hook] = None


_HOOKED = ("a", "img", "svg", "iframe")
# Block-level HTML from the iframe hook (a video embed) is fenced in private-use marks while
# the paragraph is assembled, then lifted out into a block of its own.
_OPEN, _CLOSE = chr(0xE000), chr(0xE001)
_BLOCK_MARK = re.compile(_OPEN + "(.*?)" + _CLOSE, re.S)
_PARA_BREAK = re.compile(r"\n(?: *\n)+ *")  # two or more <br> in a row
_SKIPPED = {"script", "style", "head", "title", "template", "noscript"}
_HEADINGS = {f"h{n}" for n in range(1, 7)}
_BLOCK_TAGS = _HEADINGS | {
    "p", "div", "ul", "ol", "li", "table", "thead", "tbody", "tfoot", "tr", "td",
    "th", "pre", "blockquote", "hr", "section", "header", "footer", "article",
    "aside", "nav", "main", "figure", "figcaption", "dl", "dt", "dd", "details",
    "summary",
}
_MONOSPACE = re.compile(r"font-family\s*:[^;]*(monospace|courier|consolas)", re.I)
_WS = re.compile(r"[\s\xa0]+")
_TEXT_ESCAPE = re.compile("([" + BS + BS + r"*_`\[\]])")
# an ampersand that Markdown would read as the start of an entity (&copy; &#169; &#xA9;)
_ENTITY_AMP = re.compile(r"&(?=(?:[A-Za-z][A-Za-z0-9]*|#[0-9]{1,7}|#[xX][0-9a-fA-F]{1,6});)")


def md_escape_cell(text: str) -> str:
    """Make text safe inside a Markdown table cell: escape pipes, newlines -> <br>."""
    text = text.replace("|", BS + "|")
    return re.sub(r" *\r?\n", "<br>", text)


def html_to_md(fragment: str, *, heading_offset: int = 0, hooks: Optional[Hooks] = None) -> str:
    """Convert an HTML fragment to Markdown (no trailing newline).

    ``<hN>`` becomes ``#`` x ``max(3, min(6, N + heading_offset))``.
    """
    soup = BeautifulSoup(fragment, "html.parser")
    return _Converter(heading_offset, hooks or Hooks()).document(soup)


def _escape_text(text: str) -> str:
    text = _TEXT_ESCAPE.sub(lambda m: BS + m.group(1), text)
    text = _ENTITY_AMP.sub("&amp;", text)
    return text.replace("<", "&lt;")


def _escape_block_start(text: str) -> str:
    """Stop a paragraph that begins like a list item, heading or quote becoming one."""
    m = re.match(r"(\d+)([.)])(\s)", text)
    if m:
        return m.group(1) + BS + m.group(2) + text[m.end(2):]
    if re.match(r"([-+>]|#{1,6})(\s|$)", text):
        return BS + text
    return text


def _wrap(inner: str, mark: str) -> str:
    """Wrap in an emphasis marker, keeping edge whitespace outside the markers."""
    core = inner.strip()
    if not core:
        return inner
    lead = inner[: len(inner) - len(inner.lstrip())]
    trail = inner[len(inner.rstrip()):]
    return f"{lead}{mark}{core}{mark}{trail}"


def _code_span(text: str) -> str:
    longest = max((len(r) for r in re.findall("`+", text)), default=0)
    fence = "`" * (longest + 1)
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{fence}{pad}{text}{pad}{fence}"


def _fenced(lines: list[str]) -> str:
    longest = max((len(r) for line in lines for r in re.findall("`+", line)), default=0)
    fence = "`" * max(3, longest + 1)
    return "\n".join([f"{fence}text", *lines, fence])


Block = tuple[str, str]  # (kind, markdown); kind is "p", "list" or "code"


class _Converter:
    def __init__(self, heading_offset: int, hooks: Hooks) -> None:
        self.heading_offset = heading_offset
        self.hooks = hooks
        self.in_cell = 0

    # -- blocks ------------------------------------------------------------

    def document(self, root: Tag) -> str:
        return self._join(self._blocks(root))

    @staticmethod
    def _join(blocks: list[Block], tight: bool = False) -> str:
        out = ""
        for i, (kind, text) in enumerate(blocks):
            if i:
                out += "\n" if tight and kind == "list" else "\n\n"
            out += text
        return out

    def _has_block(self, tag: Tag) -> bool:
        return any(isinstance(d, Tag) and d.name in _BLOCK_TAGS for d in tag.descendants)

    def _is_block(self, node) -> bool:
        if not isinstance(node, Tag) or node.name in _SKIPPED:
            return False
        if node.name in _BLOCK_TAGS:
            return True
        if node.name in _HOOKED or node.name in ("strong", "b", "em", "i", "code", "sub", "sup", "br"):
            return False
        return self._has_block(node)  # unknown wrapper around blocks acts as a container

    def _blocks(self, node: Tag) -> list[Block]:
        out: list[Block] = []
        run: list = []

        def flush() -> None:
            if run:
                out.extend(self._paragraphs("".join(self._inline(n) for n in run)))
                run.clear()

        for child in node.children:
            if isinstance(child, PreformattedString) or (
                isinstance(child, Tag) and child.name in _SKIPPED
            ):
                continue
            if self._is_block(child):
                flush()
                out.extend(self._block(child))
            else:
                run.append(child)
        flush()
        return out

    def _block(self, tag: Tag) -> list[Block]:
        name = tag.name
        if name in _HEADINGS:
            parts = _BLOCK_MARK.split(self._children(tag))  # text, block, text, ...
            text = " ".join(self._lines(" ".join(parts[0::2])))
            blocks: list[Block] = [("p", b) for b in parts[1::2]]  # embeds are hoisted after it
            if not text:
                return blocks
            if self.in_cell:
                return [("p", f"**{text}**"), *blocks]
            level = max(3, min(6, int(name[1]) + self.heading_offset))
            return [("p", "#" * level + " " + text), *blocks]
        if name in ("ul", "ol"):
            text = self._list(tag)
            return [("list", text)] if text else []
        if name == "table":
            text = self._table(tag)
            return [("p", text)] if text else []
        if name == "hr":
            return [("p", "---")]
        if name == "pre" or (name == "p" and _MONOSPACE.search(tag.get("style", ""))):
            return self._code(tag)
        if name == "blockquote":
            inner = self._join(self._blocks(tag))
            if not inner:
                return []
            quoted = "\n".join(("> " + line).rstrip() for line in inner.split("\n"))
            return [("p", quoted)]
        # p, div and every other container: paragraphs first, then recurse if it holds blocks
        return self._blocks(tag)

    def _code(self, tag: Tag) -> list[Block]:
        lines = self._code_lines(tag)
        if not lines:
            return []
        if self.in_cell:  # a fenced block would break the table row
            return [("p", "<br>".join(_code_span(line) for line in lines))]
        return [("code", _fenced(lines))]

    def _code_lines(self, tag: Tag) -> list[str]:
        raw = [""]
        for node in tag.descendants:
            if isinstance(node, PreformattedString):
                continue
            if isinstance(node, Tag) and node.name == "br":
                raw.append("")
            elif isinstance(node, NavigableString):
                raw[-1] += node
        lines = []
        for line in raw:
            line = re.sub(r"[ \t\r\n\f]+", " ", line).strip(" ")
            lines.append(line.replace("\xa0", " ").rstrip())
        while lines and not lines[0]:
            lines.pop(0)
        while lines and not lines[-1]:
            lines.pop()
        return lines

    def _list(self, tag: Tag) -> str:
        ordered = tag.name == "ol"
        try:
            number = int(tag.get("start", 1))
        except (TypeError, ValueError):
            number = 1
        items = []
        for li in tag.find_all("li", recursive=False):
            blocks = self._blocks(li)
            text = self._join(blocks, tight=True)
            if not text:
                continue
            if [kind for kind, _ in blocks] == ["list"]:
                # an editor's indent: an item holding nothing but a list. It belongs to the
                # item before it, or is just the list when it comes first.
                if items:
                    items[-1] += "\n" + "\n".join(("    " + r) if r else r for r in text.split("\n"))
                else:
                    items.append(text)
                continue
            marker = f"{number}. " if ordered else "- "
            number += 1
            first, *rest = text.split("\n")
            items.append("\n".join([marker + first, *(("    " + r) if r else r for r in rest)]))
        return "\n".join(items)

    def _table(self, tag: Tag) -> str:
        rows: list[list[str]] = []
        for tr in tag.find_all("tr"):
            if tr.find_parent("table") is not tag:
                continue
            cells: list[str] = []
            for cell in tr.find_all(["td", "th"], recursive=False):
                self.in_cell += 1
                try:
                    blocks = self._blocks(cell)
                finally:
                    self.in_cell -= 1
                cells.append(md_escape_cell("\n".join(text for _, text in blocks)))
                try:
                    span = max(1, int(cell.get("colspan", 1)))
                except (TypeError, ValueError):
                    span = 1
                cells.extend([""] * (span - 1))
            if any(cells) or not rows and cells:
                rows.append(cells)
        width = max((len(r) for r in rows), default=0)
        if not width:
            return ""
        rows = [r + [""] * (width - len(r)) for r in rows]

        def line(cells: list[str]) -> str:
            return "| " + " | ".join(cells) + " |"

        # Markdown tables need a header row, so the first row always plays that part.
        return "\n".join([line(rows[0]), line(["---"] * width), *(line(r) for r in rows[1:])])

    # -- inline ------------------------------------------------------------

    def _inline_text(self, text: str) -> str:
        """Tidy one paragraph of inline output; ``\\n`` marks a <br>."""
        return "  \n".join(self._lines(text))

    def _paragraphs(self, raw: str) -> list[Block]:
        """Split one run of inline output into paragraphs and hoisted block embeds."""
        out: list[Block] = []
        for i, piece in enumerate(_BLOCK_MARK.split(raw)):
            if i % 2:
                out.append(("p", piece))
                continue
            for para in _PARA_BREAK.split(piece):
                text = self._inline_text(para)
                if text.strip("* "):  # nothing, or emphasis markers left empty by a hoisted embed
                    out.append(("p", _escape_block_start(text)))
        return out

    @staticmethod
    def _lines(text: str) -> list[str]:
        lines = (re.sub(r" +", " ", line).strip() for line in text.split("\n"))
        return [line for line in lines if line]

    def _children(self, tag: Tag) -> str:
        return "".join(self._inline(c) for c in tag.children)

    def _inline(self, node) -> str:
        if isinstance(node, PreformattedString):  # comments, CDATA, doctype
            return ""
        if isinstance(node, NavigableString):
            return _escape_text(_WS.sub(" ", node.replace(_OPEN, "").replace(_CLOSE, "")))
        if not isinstance(node, Tag) or node.name in _SKIPPED:
            return ""
        name = node.name
        if name == "br":
            return "\n"
        if name in ("strong", "b"):
            return _wrap(self._children(node), "**")
        if name in ("em", "i"):
            return _wrap(self._children(node), "*")
        if name in ("sub", "sup"):
            inner = self._children(node)
            return f"<{name}>{inner}</{name}>" if inner.strip() else inner
        if name == "code":
            text = _WS.sub(" ", node.get_text()).strip()
            return _code_span(text) if text else ""
        if name in _HOOKED:
            hook = getattr(self.hooks, name)
            if hook is None:
                return self._children(node) if name == "a" else ""
            out = hook(node, self._children)
            if name == "iframe" and out.startswith("<div"):
                return _OPEN + out + _CLOSE
            return out
        inner = self._children(node)
        # a block tag met inside inline content: keep its words apart from its neighbours
        return f" {inner} " if name in _BLOCK_TAGS else inner
