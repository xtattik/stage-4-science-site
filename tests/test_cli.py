from pathlib import Path

import pytest

from tools.canvas2md.assets import AssetRef
from tools.canvas2md.cli import build_manifest, main

FIXTURE = Path(__file__).parent / "fixtures" / "mini-canvas-page.html"
CANVAS = "https://learn.sasc.nsw.edu.au/courses/55418"


def canvas_page(body: str, header: str = "Test Page") -> str:
    return (
        '<div id="dp-wrapper" class="dp-wrapper"><div class="dp-content-block">'
        '<header class="dp-header"><h3 class="dp-heading">'
        f'<span class="dp-header-title">{header}</span></h3></header>{body}</div></div>'
    )


@pytest.fixture
def tree(tmp_path):
    """A small source tree (built from the fixture) plus docs with a sentinel page."""
    src = tmp_path / "src"
    for rel in ("Bio/cells-page.html", "Chem/mini-page.html"):
        target = src / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")
    docs = tmp_path / "docs"
    (docs / "biology").mkdir(parents=True)
    (docs / "biology" / "cells.md").write_text("SENTINEL restructured page\n", encoding="utf-8")
    return tmp_path


def run(tree, *extra):
    argv = [
        "--src", str(tree / "src"), "--out", str(tree / "drafts"),
        "--docs", str(tree / "docs"), "--manifest", str(tree / "audit" / "image-manifest.md"),
        *extra,
    ]
    return main(argv)


def manifest_rows(tree):
    text = (tree / "audit" / "image-manifest.md").read_text(encoding="utf-8")
    return [line for line in text.splitlines() if line.startswith("| ") and "---" not in line][1:]


def test_writes_drafts_not_docs(tree):
    assert run(tree) == 0
    draft = tree / "drafts" / "biology" / "cells.md"
    assert draft.read_text(encoding="utf-8").startswith("# Mini Topic\n")
    assert (tree / "drafts" / "chemistry" / "mini.md").is_file()
    # the restructured docs page is untouched and no other .md appeared under docs/
    assert (tree / "docs" / "biology" / "cells.md").read_text(encoding="utf-8") == "SENTINEL restructured page\n"
    assert [p.relative_to(tree / "docs").as_posix() for p in (tree / "docs").rglob("*.md")] == ["biology/cells.md"]


def test_page_arguments_select_pages(tree):
    assert run(tree, "chemistry/mini") == 0
    assert (tree / "drafts" / "chemistry" / "mini.md").is_file()
    assert not (tree / "drafts" / "biology" / "cells.md").exists()


def test_unknown_page_argument_is_an_error(tree, capsys):
    assert run(tree, "biology/nope") == 2
    assert "biology/nope" in capsys.readouterr().err
    assert not (tree / "drafts").exists()


def test_subset_run_keeps_manifest_complete(tree):
    run(tree)
    full = manifest_rows(tree)
    run(tree, "chemistry/mini")
    assert manifest_rows(tree) == full


def test_skips_images_variant_and_maps_space(tree, capsys):
    page = canvas_page("<p>Hello</p>")
    for rel in (
        "Physics/electrical-circuits-page.html", "Physics/electrical-circuits-page-images.html",
        "Physics/space-page.html", "Earth/rock-cycle-page.html", "Skills/science-skills-page.html",
    ):
        (tree / "src" / rel).parent.mkdir(parents=True, exist_ok=True)
        (tree / "src" / rel).write_text(page, encoding="utf-8")
    assert run(tree) == 0
    found = sorted(p.relative_to(tree / "drafts").as_posix() for p in (tree / "drafts").rglob("*.md"))
    assert found == [
        "biology/cells.md", "chemistry/mini.md", "earth-and-space/rock-cycle.md",
        "earth-and-space/space.md", "physics/electrical-circuits.md", "skills/science-skills.md",
    ]
    assert "electrical-circuits-page-images.html" in capsys.readouterr().out  # reported as skipped


def test_svgs_written_to_docs_images_without_overwrite(tree, capsys):
    svg = '<svg viewBox="0 0 10 10" aria-label="Wire symbol"><path d="M0 5L10 5"/></svg>'
    svg2 = '<svg viewBox="0 0 10 10" aria-label="Lamp symbol"><circle r="4"/></svg>'
    page = tree / "src" / "Physics" / "electrical-circuits-page.html"
    page.parent.mkdir(parents=True)
    page.write_text(canvas_page(f"<p>{svg}</p><p>{svg2}</p>"), encoding="utf-8")
    existing = tree / "docs" / "images" / "physics" / "electrical-circuits" / "wire-symbol.svg"
    existing.parent.mkdir(parents=True)
    existing.write_text("<svg>mine</svg>", encoding="utf-8")

    assert run(tree) == 0
    out = capsys.readouterr()
    assert existing.read_text(encoding="utf-8") == "<svg>mine</svg>"
    assert "wire-symbol.svg" in out.out + out.err  # warned, not silent
    written = existing.parent / "lamp-symbol.svg"
    assert written.is_file() and "<circle" in written.read_text(encoding="utf-8")
    # re-running writes nothing new and still never overwrites
    assert run(tree) == 0
    assert existing.read_text(encoding="utf-8") == "<svg>mine</svg>"


def test_manifest_rows(tree):
    # a page with a pipe in the alt text, a repeated image, a file link and an inline SVG
    body = (
        f'<p><img src="{CANVAS}/files/2001/preview" alt="a | b" /></p>'
        f'<p><img src="{CANVAS}/files/2001/preview" alt="a | b" /></p>'
        f'<p><a href="{CANVAS}/files/2002?wrap=1">Mr Men key</a></p>'
        '<p><svg viewBox="0 0 1 1" aria-label="Wire"><g/></svg></p>'
    )
    (tree / "src" / "Earth").mkdir()
    (tree / "src" / "Earth" / "water-cycle-page.html").write_text(canvas_page(body), encoding="utf-8")
    # a staged image already in docs counts as present
    present = tree / "docs" / "images" / "earth-and-space" / "water-cycle" / "2001.png"
    present.parent.mkdir(parents=True)
    present.write_bytes(b"\x89PNG")

    assert run(tree) == 0
    manifest = (tree / "audit" / "image-manifest.md").read_text(encoding="utf-8")
    header = [ln for ln in manifest.splitlines() if ln.startswith("| page")]
    assert header == ["| page | asset path | kind | alt | after heading | Canvas source | status |"]

    rows = [r for r in manifest_rows(tree) if r.startswith("| earth-and-space/water-cycle ")]
    assert len(rows) == 3  # the repeated image is listed once
    image = next(r for r in rows if "images/earth-and-space/water-cycle/2001" in r)
    assert "| a / b |" in image  # the converter already neutralises the pipe in alt text
    assert f"{CANVAS}/files/2001/preview" in image
    assert image.endswith("| present |")
    other = next(r for r in rows if "files/2002" in r)
    assert "| file |" in other and other.endswith("| missing |")
    svg = next(r for r in rows if ".svg" in r)
    assert "| svg |" in svg and "inline-svg" in svg

    def cells(row):
        return [c for c in row.strip().strip("|").replace("\\|", "\0").split("|")]

    for row in rows:
        assert len(cells(row)) == 7


def test_manifest_is_utf8_and_uses_lf(tree):
    body = f'<p><img src="{CANVAS}/files/3001/preview" alt="density \u03c1 \u2705" /></p>'
    (tree / "src" / "Chem" / "density-page.html").write_text(canvas_page(body), encoding="utf-8")
    run(tree)
    raw = (tree / "audit" / "image-manifest.md").read_bytes()
    assert "\u03c1 \u2705".encode("utf-8") in raw
    assert b"\r" not in raw
    assert b"\r" not in (tree / "drafts" / "chemistry" / "density.md").read_bytes()


def test_summary_and_exit_code(tree, capsys):
    assert run(tree) == 0
    out = capsys.readouterr().out
    assert "2 pages" in out
    assert "6 images" in out and "0 files" in out and "0 svgs" in out
    assert "warnings" in out


def test_manifest_cells_escape_pipes_and_newlines(tmp_path):
    asset = AssetRef(kind="image", source="https://x/a|b", path="images/b/p/1", alt="a | b\nc",
                     heading="h | i", page="b/p")
    text = build_manifest([asset, asset], tmp_path)
    row = [ln for ln in text.splitlines() if ln.startswith("| b/p")]
    assert len(row) == 1  # repeats are listed once
    assert row[0] == r"| b/p | images/b/p/1 | image | a \| b<br>c | h \| i | https://x/a\|b | missing |"
