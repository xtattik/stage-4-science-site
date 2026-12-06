import json

import pytest

from tools.canvas2md.cli import main
from tools.canvas2md.page import convert_page
from tools.canvas2md.resolve import resolve_assets

CANVAS = "https://learn.sasc.nsw.edu.au/courses/55418"
STEM = "images/b/p/1"
IMAGE_TODO = '<!-- IMAGE TODO {"stem": "images/b/p/1", "alt": "A cell", "heading": "Cells"} -->'
FILE_TODO = (
    'Interactive Mr Men Key<!-- FILE TODO {"stem": "files/8256504", '
    '"text": "Interactive Mr Men Key", "source": "https://x"} -->'
)


@pytest.fixture
def dirs(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    imgs = tmp_path / "staging-images"
    res = tmp_path / "staging-resources"
    imgs.mkdir()
    res.mkdir()
    return docs, imgs, res


@pytest.mark.parametrize("ext", ["png", "jpg", "svg", "webp"])
def test_replaces_todo_when_file_exists(dirs, ext):
    docs, _, _ = dirs
    target = docs / "images" / "b" / "p"
    target.mkdir(parents=True)
    (target / f"1.{ext}").write_bytes(b"x")
    md, left = resolve_assets(f"Before\n\n{IMAGE_TODO}\n\nAfter\n", docs)
    assert md == f"Before\n\n![A cell](../images/b/p/1.{ext})\n\nAfter\n"
    assert left == []


@pytest.mark.parametrize("name,ext", [("1.png", "png"), ("1-cell.jpg", "jpg"), ("1 cell.png", "png"), ("1 Cell.JPG", "jpg")])
def test_copies_from_staging_by_id_prefix(dirs, name, ext):
    docs, imgs, _ = dirs
    (imgs / name).write_bytes(b"pixels")
    md, left = resolve_assets(IMAGE_TODO, docs, staging_images=imgs)
    assert md == f"![A cell](../images/b/p/1.{ext})"
    assert (docs / "images" / "b" / "p" / f"1.{ext}").read_bytes() == b"pixels"
    assert left == []
    assert (imgs / name).exists()  # staging is only read


def test_id_prefix_does_not_match_longer_ids(dirs):
    docs, imgs, _ = dirs
    (imgs / "12.png").write_bytes(b"other")
    (imgs / "10 cell.png").write_bytes(b"other")
    md, left = resolve_assets(IMAGE_TODO, docs, staging_images=imgs)
    assert md == IMAGE_TODO and left == [STEM]
    assert not (docs / "images").exists()


def test_existing_docs_file_not_overwritten(dirs):
    docs, imgs, _ = dirs
    target = docs / "images" / "b" / "p"
    target.mkdir(parents=True)
    (target / "1.png").write_bytes(b"mine")
    (imgs / "1.png").write_bytes(b"theirs")
    md, left = resolve_assets(IMAGE_TODO, docs, staging_images=imgs)
    assert md == "![A cell](../images/b/p/1.png)"
    assert (target / "1.png").read_bytes() == b"mine"


def test_leaves_todo_when_missing_and_reports_stem(dirs):
    docs, imgs, _ = dirs
    text = f"x\n{IMAGE_TODO}\ny\n"
    md, left = resolve_assets(text, docs, staging_images=imgs)
    assert md == text
    assert left == [STEM]


def test_missing_staging_dir_ignored(dirs, tmp_path):
    docs, _, _ = dirs
    gone = tmp_path / "nope"
    md, left = resolve_assets(f"{IMAGE_TODO}\n{FILE_TODO}", docs, staging_images=gone, staging_resources=gone)
    assert left == [STEM, "files/8256504"]
    assert IMAGE_TODO in md and FILE_TODO in md


def test_alt_is_escaped_and_empty_alt_ok(dirs):
    docs, imgs, _ = dirs
    (imgs / "1.png").write_bytes(b"x")
    todo = '<!-- IMAGE TODO {"stem": "images/b/p/1", "alt": "a [b] c", "heading": ""} -->'
    md, _ = resolve_assets(todo, docs, staging_images=imgs)
    assert md == r"![a \[b\] c](../images/b/p/1.png)"
    md, _ = resolve_assets(todo.replace("a [b] c", ""), docs)
    assert md == "![](../images/b/p/1.png)"


@pytest.mark.parametrize("staged", ["8256504 Mr Men.xlsx", "Interactive Mr Men Key.xlsx"])
def test_file_todo_by_id_and_by_slug(dirs, staged):
    docs, _, res = dirs
    (res / staged).write_bytes(b"sheet")
    md, left = resolve_assets(f"See the {FILE_TODO} for answers.", docs, staging_resources=res)
    copied = [p.name for p in (docs / "files").iterdir()]
    assert len(copied) == 1 and copied[0].endswith(".xlsx")
    assert " " not in copied[0] and copied[0] == copied[0].lower()
    assert (docs / "files" / copied[0]).read_bytes() == b"sheet"
    # the visible text was swallowed, not doubled
    assert md == f"See the [Interactive Mr Men Key](../files/{copied[0]}) for answers."
    assert left == []


def test_file_todo_name_comes_from_the_staged_file(dirs):
    docs, _, res = dirs
    (res / "8256504 Mr Men.xlsx").write_bytes(b"sheet")
    resolve_assets(FILE_TODO, docs, staging_resources=res)
    assert [p.name for p in (docs / "files").iterdir()] == ["mr-men.xlsx"]


def test_file_todo_matches_existing_docs_file_and_never_overwrites(dirs):
    docs, _, res = dirs
    (docs / "files").mkdir()
    (docs / "files" / "interactive-mr-men-key.xlsx").write_bytes(b"mine")
    (res / "Interactive Mr Men Key.xlsx").write_bytes(b"theirs")
    md, _ = resolve_assets(FILE_TODO, docs, staging_resources=res)
    assert md == "[Interactive Mr Men Key](../files/interactive-mr-men-key.xlsx)"
    assert (docs / "files" / "interactive-mr-men-key.xlsx").read_bytes() == b"mine"
    assert [p.name for p in (docs / "files").iterdir()] == ["interactive-mr-men-key.xlsx"]


def test_file_todo_text_not_swallowed_when_different(dirs):
    docs, _, res = dirs
    (res / "8256504.xlsx").write_bytes(b"sheet")
    todo = 'the key<!-- FILE TODO {"stem": "files/8256504", "text": "Key", "source": "u"} -->'
    md, left = resolve_assets(todo, docs, staging_resources=res)
    assert md == "the key[Key](../files/key.xlsx)" and left == []


def test_unresolved_file_todo_keeps_text_and_comment(dirs):
    docs, _, res = dirs
    md, left = resolve_assets(FILE_TODO, docs, staging_resources=res)
    assert md == FILE_TODO and left == ["files/8256504"]


def test_resolve_is_idempotent(dirs):
    docs, imgs, res = dirs
    (imgs / "1.png").write_bytes(b"x")
    (res / "Interactive Mr Men Key.xlsx").write_bytes(b"y")
    first, left = resolve_assets(f"{IMAGE_TODO}\n\n{FILE_TODO}\n", docs, imgs, res)
    assert left == []
    second, left2 = resolve_assets(first, docs, imgs, res)
    assert second == first and left2 == []


def test_round_trip_converter_output_into_resolver(dirs):
    docs, imgs, res = dirs
    html = (
        '<div id="dp-wrapper" class="dp-wrapper"><div class="dp-content-block">'
        '<header class="dp-header"><h3 class="dp-heading"><span class="dp-header-title">Cells</span></h3></header>'
        f'<p><img src="{CANVAS}/files/8256450/preview" alt="A cell -- with | odd [chars]" /></p>'
        f'<p>Use the <a href="{CANVAS}/files/8256504?wrap=1"><b>Mr Men</b> key [v2]</a> here, or '
        f'<a href="{CANVAS}/files/9999">Other -- file</a>.</p>'
        '</div></div>'
    )
    result = convert_page(html, "biology", "cells")
    assert "TODO" in result.markdown
    (imgs / "8256450 cell.png").write_bytes(b"img")
    (res / "8256504 Mr Men key.xlsx").write_bytes(b"sheet")
    md, left = resolve_assets(result.markdown, docs, imgs, res)
    assert left == ["files/9999"]
    assert "![A cell – with / odd \\[chars\\]](../images/biology/cells/8256450.png)" in md
    assert "[**Mr Men** key \\[v2\\]](../files/mr-men-key.xlsx)" in md
    assert md.count("Mr Men") == 1  # visible text not doubled
    assert "Other -- file<!-- FILE TODO" in md
    assert (docs / "images" / "biology" / "cells" / "8256450.png").read_bytes() == b"img"
    # the left-over comment still parses
    todo = md[md.index("<!-- FILE TODO") + len("<!-- FILE TODO "): md.rindex(" -->")]
    assert json.loads(todo)["stem"] == "files/9999"


# -- the resolve subcommand ------------------------------------------------


def write_page(docs, rel, text, newline="\n"):
    path = docs / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.replace("\n", newline).encode("utf-8"))
    return path


def resolve_cli(tmp_path, *extra):
    return main([
        "resolve", "--docs", str(tmp_path / "docs"),
        "--staging-images", str(tmp_path / "staging-images"),
        "--staging-resources", str(tmp_path / "staging-resources"), *extra,
    ])


def test_resolve_command_rewrites_docs_in_place(dirs, tmp_path, capsys):
    docs, imgs, _ = dirs
    (imgs / "1 cell.png").write_bytes(b"x")
    page = write_page(docs, "b/p.md", f"# P \u03c1 \u2705\n\n{IMAGE_TODO}\n")
    other = write_page(docs, "b/q.md", "# No todos\n", newline="\r\n")
    before = other.read_bytes()
    assert resolve_cli(tmp_path) == 0
    assert page.read_text(encoding="utf-8") == "# P \u03c1 \u2705\n\n![A cell](../images/b/p/1.png)\n"
    assert other.read_bytes() == before  # untouched files keep their bytes
    again = page.read_bytes()
    assert resolve_cli(tmp_path) == 0
    assert page.read_bytes() == again


def test_resolve_command_reports_remaining_by_page(dirs, tmp_path, capsys):
    docs, _, _ = dirs
    write_page(docs, "b/p.md", f"{IMAGE_TODO}\n{FILE_TODO}\n")
    assert resolve_cli(tmp_path) == 0
    out = capsys.readouterr().out
    assert "b/p.md" in out and "images/b/p/1" in out and "files/8256504" in out


def test_strict_exit_code_1_when_remaining(dirs, tmp_path):
    docs, _, _ = dirs
    write_page(docs, "b/p.md", f"{IMAGE_TODO}\n")
    assert resolve_cli(tmp_path) == 0
    assert resolve_cli(tmp_path, "--strict") == 1
    (tmp_path / "staging-images" / "1.png").write_bytes(b"x")
    assert resolve_cli(tmp_path, "--strict") == 0


# -- review fixes: stems stay inside docs/, downloads never collide ---------


def image_todo(stem):
    return '<!-- IMAGE TODO {"stem": %s, "alt": "x", "heading": ""} -->' % json.dumps(stem)


def test_dotdot_stem_is_unresolved_and_writes_nothing_outside_docs(tmp_path):
    docs = tmp_path / "site" / "docs"
    docs.mkdir(parents=True)
    imgs = tmp_path / "imgs"
    imgs.mkdir()
    (imgs / "1.png").write_bytes(b"x")
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "1.png").write_bytes(b"already there")
    todo = image_todo("images/../../../outside/1")
    md, left = resolve_assets(todo, docs, staging_images=imgs)
    assert md == todo
    assert left == ["images/../../../outside/1"]
    assert sorted(p.name for p in outside.iterdir()) == ["1.png"]
    assert (outside / "1.png").read_bytes() == b"already there"
    assert sorted(p.relative_to(tmp_path).as_posix() for p in tmp_path.rglob("*") if p.is_file()) == [
        "imgs/1.png", "outside/1.png",
    ]


def test_absolute_stem_is_unresolved_and_writes_nothing(tmp_path):
    docs = tmp_path / "docs"
    docs.mkdir()
    imgs = tmp_path / "imgs"
    imgs.mkdir()
    (imgs / "1.png").write_bytes(b"x")
    stem = (tmp_path / "abs" / "1").as_posix()
    todo = image_todo(stem)
    md, left = resolve_assets(todo, docs, staging_images=imgs)
    assert md == todo and left == [stem]
    assert not (tmp_path / "abs").exists()


def test_same_name_downloads_keep_their_ids(dirs):
    docs, _, res = dirs
    (res / "100 Worksheet.pdf").write_bytes(b"A")
    (res / "101 Worksheet.pdf").write_bytes(b"B")
    one = 'WS1<!-- FILE TODO {"stem": "files/100", "text": "WS1", "source": "u"} -->'
    two = 'WS2<!-- FILE TODO {"stem": "files/101", "text": "WS2", "source": "u"} -->'
    md, left = resolve_assets(f"{one}\n{two}\n", docs, staging_resources=res)
    assert left == []
    assert md == "[WS1](../files/worksheet.pdf)\n[WS2](../files/101-worksheet.pdf)\n"
    assert (docs / "files" / "worksheet.pdf").read_bytes() == b"A"
    assert (docs / "files" / "101-worksheet.pdf").read_bytes() == b"B"
    # a second run (same staging, the TODOs already gone) changes nothing
    again, _ = resolve_assets(md, docs, staging_resources=res)
    assert again == md
    assert sorted(p.name for p in (docs / "files").iterdir()) == ["101-worksheet.pdf", "worksheet.pdf"]


def test_same_name_download_with_identical_bytes_is_reused(dirs):
    docs, _, res = dirs
    (res / "100 Worksheet.pdf").write_bytes(b"A")
    (res / "101 Worksheet.pdf").write_bytes(b"A")
    one = 'WS1<!-- FILE TODO {"stem": "files/100", "text": "WS1", "source": "u"} -->'
    two = 'WS2<!-- FILE TODO {"stem": "files/101", "text": "WS2", "source": "u"} -->'
    md, _ = resolve_assets(f"{one}\n{two}", docs, staging_resources=res)
    assert md == "[WS1](../files/worksheet.pdf)\n[WS2](../files/worksheet.pdf)"
    assert [p.name for p in (docs / "files").iterdir()] == ["worksheet.pdf"]


def test_existing_id_named_download_is_reused_not_overwritten(dirs):
    docs, _, res = dirs
    (docs / "files").mkdir()
    (docs / "files" / "worksheet.pdf").write_bytes(b"mine")
    (docs / "files" / "102-worksheet.pdf").write_bytes(b"mine too")
    (res / "102 Worksheet.pdf").write_bytes(b"C")
    todo = 'WS2<!-- FILE TODO {"stem": "files/102", "text": "WS2", "source": "u"} -->'
    md, left = resolve_assets(todo, docs, staging_resources=res)
    assert md == "[WS2](../files/102-worksheet.pdf)" and left == []
    assert (docs / "files" / "102-worksheet.pdf").read_bytes() == b"mine too"
    assert (docs / "files" / "worksheet.pdf").read_bytes() == b"mine"
