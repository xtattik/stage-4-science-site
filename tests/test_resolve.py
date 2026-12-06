import json

import pytest

from tools.canvas2md.cli import main
from tools.canvas2md.page import convert_page
from tools.canvas2md.resolve import check_image_map, load_image_map, resolve_assets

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


# -- staging subfolders and the explicit image map ----------------------------


def test_nested_staging_folders_are_scanned_by_id_prefix(dirs):
    docs, imgs, _ = dirs
    (imgs / "bio" / "cells").mkdir(parents=True)
    (imgs / "bio" / "cells" / "1 animal cell.png").write_bytes(b"deep")
    md, left = resolve_assets(IMAGE_TODO, docs, staging_images=imgs)
    assert md == "![A cell](../images/b/p/1.png)" and left == []
    assert (docs / "images" / "b" / "p" / "1.png").read_bytes() == b"deep"


def test_top_level_id_prefix_file_still_wins_over_nested_one(dirs):
    docs, imgs, _ = dirs
    (imgs / "sub").mkdir()
    (imgs / "sub" / "1.png").write_bytes(b"nested")
    (imgs / "1.png").write_bytes(b"top")
    resolve_assets(IMAGE_TODO, docs, staging_images=imgs)
    assert (docs / "images" / "b" / "p" / "1.png").read_bytes() == b"top"


def test_nested_staging_resources_are_scanned(dirs):
    docs, _, res = dirs
    (res / "bio").mkdir()
    (res / "bio" / "8256504 Mr Men.xlsx").write_bytes(b"sheet")
    md, left = resolve_assets(FILE_TODO, docs, staging_resources=res)
    assert md == "[Interactive Mr Men Key](../files/mr-men.xlsx)" and left == []


def test_dotfiles_and_dot_folders_in_staging_are_ignored(dirs):
    docs, imgs, _ = dirs
    (imgs / ".gitkeep").write_bytes(b"")
    (imgs / ".1.png").write_bytes(b"x")
    (imgs / ".hidden").mkdir()
    (imgs / ".hidden" / "1.png").write_bytes(b"x")
    md, left = resolve_assets(IMAGE_TODO, docs, staging_images=imgs)
    assert md == IMAGE_TODO and left == [STEM]


def test_map_entry_resolves_a_descriptively_named_file(dirs):
    docs, imgs, _ = dirs
    (imgs / "bio" / "cells").mkdir(parents=True)
    (imgs / "bio" / "cells" / "animal-cell-example-1.png").write_bytes(b"cell")
    md, left = resolve_assets(IMAGE_TODO, docs, staging_images=imgs,
                              image_map={STEM: "bio/cells/animal-cell-example-1.png"})
    assert md == "![A cell](../images/b/p/1.png)" and left == []
    assert (docs / "images" / "b" / "p" / "1.png").read_bytes() == b"cell"


def test_map_entry_keeps_the_extension_of_the_staged_file(dirs):
    docs, imgs, _ = dirs
    (imgs / "Pic.SVG").write_bytes(b"<svg/>")
    md, _ = resolve_assets(IMAGE_TODO, docs, staging_images=imgs, image_map={STEM: "Pic.SVG"})
    assert md == "![A cell](../images/b/p/1.svg)"


def test_map_entry_beats_id_prefix_match(dirs):
    docs, imgs, _ = dirs
    (imgs / "1 by id.png").write_bytes(b"by id")
    (imgs / "sub").mkdir()
    (imgs / "sub" / "chosen.png").write_bytes(b"chosen")
    resolve_assets(IMAGE_TODO, docs, staging_images=imgs, image_map={STEM: "sub/chosen.png"})
    assert (docs / "images" / "b" / "p" / "1.png").read_bytes() == b"chosen"


def test_unmapped_stems_still_use_id_prefix_when_a_map_is_given(dirs):
    docs, imgs, _ = dirs
    (imgs / "1.png").write_bytes(b"by id")
    md, left = resolve_assets(IMAGE_TODO, docs, staging_images=imgs, image_map={"images/b/p/other": "x.png"})
    assert md == "![A cell](../images/b/p/1.png)" and left == []


def test_map_entry_with_missing_target_leaves_todo_and_does_not_fall_back(dirs):
    docs, imgs, _ = dirs
    (imgs / "1.png").write_bytes(b"by id")  # would match by prefix, but the explicit entry rules
    md, left = resolve_assets(IMAGE_TODO, docs, staging_images=imgs, image_map={STEM: "gone/pic.png"})
    assert md == IMAGE_TODO and left == [STEM]
    assert not (docs / "images").exists()
    problems, warnings = check_image_map({STEM: "gone/pic.png"}, imgs)
    assert len(problems) == 1 and STEM in problems[0] and "gone/pic.png" in problems[0] and warnings == []


@pytest.mark.parametrize("target", ["../outside.png", "/abs/outside.png", "C:/abs/outside.png", "notes.txt", ""])
def test_map_entry_must_be_an_image_inside_the_staging_folder(dirs, tmp_path, target):
    docs, imgs, _ = dirs
    (tmp_path / "outside.png").write_bytes(b"x")
    (imgs / "notes.txt").write_bytes(b"x")
    problems, _ = check_image_map({STEM: target}, imgs)
    assert len(problems) == 1
    md, left = resolve_assets(IMAGE_TODO, docs, staging_images=imgs, image_map={STEM: target})
    assert md == IMAGE_TODO and left == [STEM]
    assert not (docs / "images").exists()


def test_map_accepts_backslash_separators(dirs):
    docs, imgs, _ = dirs
    (imgs / "bio").mkdir()
    (imgs / "bio" / "a.png").write_bytes(b"x")
    assert check_image_map({STEM: "bio\\a.png"}, imgs) == ([], [])
    md, _ = resolve_assets(IMAGE_TODO, docs, staging_images=imgs, image_map={STEM: "bio\\a.png"})
    assert md == "![A cell](../images/b/p/1.png)"


def test_two_stems_mapped_to_one_file_is_a_warning_not_a_problem(dirs):
    docs, imgs, _ = dirs
    (imgs / "a.png").write_bytes(b"x")
    problems, warnings = check_image_map({"images/b/p/1": "a.png", "images/b/p/2": "a.png"}, imgs)
    assert problems == []
    assert len(warnings) == 1 and "a.png" in warnings[0] and "images/b/p/1" in warnings[0] and "images/b/p/2" in warnings[0]
    two = IMAGE_TODO.replace("p/1", "p/2")
    md, left = resolve_assets(f"{IMAGE_TODO}\n{two}", docs, staging_images=imgs,
                              image_map={"images/b/p/1": "a.png", "images/b/p/2": "a.png"})
    assert md == "![A cell](../images/b/p/1.png)\n![A cell](../images/b/p/2.png)" and left == []


def test_map_alt_text_comes_from_the_todo_and_empty_alt_stays_empty(dirs):
    docs, imgs, _ = dirs
    (imgs / "pic.png").write_bytes(b"x")
    todo = '<!-- IMAGE TODO {"stem": "images/b/p/1", "alt": "a [b] c", "heading": "H"} -->'
    mapping = {STEM: "pic.png"}
    md, _ = resolve_assets(todo, docs, staging_images=imgs, image_map=mapping)
    assert md == r"![a \[b\] c](../images/b/p/1.png)"
    md, _ = resolve_assets(todo.replace("a [b] c", ""), docs, staging_images=imgs, image_map=mapping)
    assert md == "![](../images/b/p/1.png)"


def test_map_resolve_is_idempotent_and_never_overwrites(dirs):
    docs, imgs, _ = dirs
    (imgs / "pic.png").write_bytes(b"first")
    mapping = {STEM: "pic.png"}
    first, _ = resolve_assets(IMAGE_TODO, docs, staging_images=imgs, image_map=mapping)
    (imgs / "pic.png").write_bytes(b"changed in staging")
    second, left = resolve_assets(first, docs, staging_images=imgs, image_map=mapping)
    assert second == first and left == []
    # even a page that still carries the TODO reuses the copy already in docs/
    again, _ = resolve_assets(IMAGE_TODO, docs, staging_images=imgs, image_map=mapping)
    assert again == first
    assert (docs / "images" / "b" / "p" / "1.png").read_bytes() == b"first"


def test_load_image_map_absent_file_is_fine(tmp_path):
    assert load_image_map(tmp_path / "image-map.json") == ({}, [])
    assert load_image_map(None) == ({}, [])


def test_load_image_map_reads_entries(tmp_path):
    path = tmp_path / "image-map.json"
    path.write_text(json.dumps({STEM: "a/b.png"}), encoding="utf-8")
    assert load_image_map(path) == ({STEM: "a/b.png"}, [])
    path.write_bytes(b"\xef\xbb\xbf" + json.dumps({STEM: "a/b.png"}).encode())  # Notepad's BOM
    assert load_image_map(path) == ({STEM: "a/b.png"}, [])


@pytest.mark.parametrize("content", [
    "{not json", "", '["a", "b"]', '"just a string"', '{"images/b/p/1": 5}', '{"images/b/p/1": null}',
])
def test_load_image_map_reports_unreadable_or_invalid_content(tmp_path, content):
    path = tmp_path / "image-map.json"
    path.write_text(content, encoding="utf-8")
    entries, problems = load_image_map(path)
    assert entries == {} and len(problems) >= 1
    assert "image-map.json" in problems[0]


def test_load_image_map_reports_non_utf8_bytes(tmp_path):
    path = tmp_path / "image-map.json"
    path.write_bytes(b"\xff\xfe\x00{")
    entries, problems = load_image_map(path)
    assert entries == {} and problems


def map_cli(tmp_path, *extra):
    return resolve_cli(tmp_path, *extra)


def test_cli_uses_image_map_next_to_the_staging_folder_by_default(dirs, tmp_path):
    docs, imgs, _ = dirs
    (imgs / "bio").mkdir()
    (imgs / "bio" / "cell.png").write_bytes(b"x")
    (imgs / "image-map.json").write_text(json.dumps({STEM: "bio/cell.png"}), encoding="utf-8")
    page = write_page(docs, "b/p.md", f"{IMAGE_TODO}\n")
    assert map_cli(tmp_path) == 0
    assert page.read_text(encoding="utf-8") == "![A cell](../images/b/p/1.png)\n"
    again = page.read_bytes()
    assert map_cli(tmp_path) == 0
    assert page.read_bytes() == again


def test_cli_image_map_option_names_another_file(dirs, tmp_path):
    docs, imgs, _ = dirs
    (imgs / "cell.png").write_bytes(b"x")
    other = tmp_path / "elsewhere.json"
    other.write_text(json.dumps({STEM: "cell.png"}), encoding="utf-8")
    page = write_page(docs, "b/p.md", f"{IMAGE_TODO}\n")
    assert map_cli(tmp_path, "--image-map", str(other)) == 0
    assert page.read_text(encoding="utf-8") == "![A cell](../images/b/p/1.png)\n"


def test_cli_reports_missing_map_target_loudly_and_exits_1(dirs, tmp_path, capsys):
    docs, imgs, _ = dirs
    (imgs / "image-map.json").write_text(json.dumps({STEM: "nope/missing.png"}), encoding="utf-8")
    page = write_page(docs, "b/p.md", f"{IMAGE_TODO}\n")
    assert map_cli(tmp_path) == 1
    captured = capsys.readouterr()
    text = captured.out + captured.err
    assert "problem" in text.lower() and "nope/missing.png" in text and STEM in text
    assert page.read_text(encoding="utf-8") == f"{IMAGE_TODO}\n"


def test_cli_invalid_map_stops_before_changing_anything(dirs, tmp_path, capsys):
    docs, imgs, _ = dirs
    (imgs / "1.png").write_bytes(b"x")
    (imgs / "image-map.json").write_text("{oops", encoding="utf-8")
    page = write_page(docs, "b/p.md", f"{IMAGE_TODO}\n")
    assert map_cli(tmp_path) == 2
    captured = capsys.readouterr()
    assert "image-map.json" in captured.err
    assert page.read_text(encoding="utf-8") == f"{IMAGE_TODO}\n"
    assert not (docs / "images").exists()


def test_cli_prints_duplicate_target_warning_but_exits_0(dirs, tmp_path, capsys):
    docs, imgs, _ = dirs
    (imgs / "a.png").write_bytes(b"x")
    (imgs / "image-map.json").write_text(
        json.dumps({"images/b/p/1": "a.png", "images/b/p/2": "a.png"}), encoding="utf-8")
    write_page(docs, "b/p.md", f"{IMAGE_TODO}\n")
    assert map_cli(tmp_path) == 0
    captured = capsys.readouterr()
    assert "warning" in (captured.out + captured.err).lower()


def test_cli_without_a_map_file_behaves_as_before(dirs, tmp_path):
    docs, imgs, _ = dirs
    (imgs / "sub").mkdir()
    (imgs / "sub" / "1 cell.png").write_bytes(b"x")
    page = write_page(docs, "b/p.md", f"{IMAGE_TODO}\n")
    assert map_cli(tmp_path) == 0
    assert page.read_text(encoding="utf-8") == "![A cell](../images/b/p/1.png)\n"
