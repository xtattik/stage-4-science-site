import re
from pathlib import Path

import pytest

from tools.canvas2md.page import convert_page

ROOT = Path(__file__).resolve().parent.parent
FIXTURE = Path(__file__).parent / "fixtures" / "mini-canvas-page.html"
CANVAS_IMPORTS = ROOT / "Canvas Imports"
FORBIDDEN = ("dp-", "style=", "data-api", "learn.sasc.nsw.edu.au")
TODO = re.compile(r"<!-- (?:IMAGE|FILE) TODO \{.*?\} -->")
CANVAS = "https://learn.sasc.nsw.edu.au/courses/55418"


def mini():
    return convert_page(FIXTURE.read_text(encoding="utf-8"), "chemistry", "mini")


def page(body: str, header: str = "Test Page"):
    """A minimal Canvas page: a header, then ``body`` inside the wrapper."""
    html = (
        '<div id="dp-wrapper" class="dp-wrapper"><div class="dp-content-block">'
        '<header class="dp-header"><h3 class="dp-heading">'
        f'<span class="dp-header-title">{header}</span></h3></header>{body}</div></div>'
    )
    return convert_page(html, "biology", "test")


def panels(*groups: str, kind: str = "dp-tabs-pills") -> str:
    return f'<div class="dp-panels-wrapper {kind}">{"".join(groups)}</div>'


def group(title: str, content: str) -> str:
    return (
        f'<div class="dp-panel-group"><h3 class="dp-panel-heading">{title}</h3>'
        f'<div class="dp-panel-content">{content}</div></div>'
    )


def md_without_todos(md: str) -> str:
    """Drop TODO comments (they carry the Canvas source URL on purpose; the resolver removes them)."""
    return TODO.sub("", md)


def assert_clean(md: str) -> None:
    body = md_without_todos(md)
    for bad in FORBIDDEN:
        assert bad not in body, f"{bad!r} found in output"


# -- the mini fixture ------------------------------------------------------


def test_title_and_tabs():
    md = mini().markdown
    assert md.startswith("# Mini Topic\n")
    assert "\n## Tab One\n" in md
    assert "\n## Tab Two\n" in md
    assert md.index("## Tab One") < md.index("## Tab Two")
    assert md.endswith("\n") and not md.endswith("\n\n")


def test_intro():
    md = mini().markdown
    assert "**Key idea for the whole topic:** Everything with **mass** takes up space." in md
    assert md.index("Key idea") < md.index("## Tab One")
    assert "What's on this page" not in md
    assert "the first things to know" not in md
    assert "Each tab ends with" not in md


def test_prior_learning_admonition():
    md = mini().markdown
    assert (
        '!!! info "Before you start"\n'
        "    - **Matter** is anything that has mass and takes up space.\n"
        "    - All matter is made of tiny **particles**.\n"
    ) in md
    assert "Prior Learning" not in md


def test_key_words_table():
    md = mini().markdown
    assert (
        "### Key words\n\n"
        "| Term | Meaning |\n"
        "| --- | --- |\n"
        "| Mass | how much matter is in an object |\n"
        "| Weight | the pull of gravity on an object |\n"
    ) in md


def test_mixups():
    md = mini().markdown
    assert md.count('!!! misconception "Common mix-up"') == 2
    assert (
        '!!! misconception "Common mix-up"\n'
        "    **Wrong idea:** Mass and weight are the same thing.\n"
        "\n"
        "    **Actually:** Mass is **how much matter** there is. "
        "Weight is the **pull of gravity** on it.\n"
    ) in md
    assert "    **Wrong idea:** Heavy things fall faster.\n" in md
    assert "    **Actually:** Without air, everything falls at the same rate." in md
    assert "\u274c" not in md and "\u2705" not in md
    assert '**Wrong idea:** "' not in md and "**Wrong idea:** \u201c" not in md
    assert "**Wrong idea:** **" not in md


def test_unknown_panel_kept():
    md = mini().markdown
    assert "### Extra Stuff\n\nSome bonus facts about *particles*.\n" in md
    assert "### Mass and Weight\n" in md


def test_content_headings_nest_under_panels():
    md = mini().markdown
    assert "\n#### Measuring mass\n" in md  # an <h4> inside a ### panel
    assert "\n### A tab-level heading\n" in md  # an <h4> directly under a ## tab


def test_check_yourself_dropped():
    md = mini().markdown
    assert "Check Yourself" not in md
    assert "Show answers" not in md
    assert "quiz zebra" not in md
    assert "secret answer" not in md


def test_clean_output():
    assert_clean(mini().markdown)


def test_heading_tracking():
    assets = {a.path.rsplit("/", 1)[1]: a for a in mini().assets}
    assert assets["1001"].heading == "Tab One"  # directly under the tab
    assert assets["1002"].heading == "Mass and Weight"  # panel, before its <h4>
    assert assets["1003"].heading == "Measuring mass"  # after the <h4>
    assert all(a.page == "chemistry/mini" for a in assets.values())


def test_images_links_and_alt_text():
    md = mini().markdown
    assert '<!-- IMAGE TODO {"stem": "images/chemistry/mini/1001", "alt": "", "heading": "Tab One"} -->' in md
    assert '"alt": "A set of balance scales"' in md
    assert "[PhET balance simulation](https://phet.colorado.edu/en/simulations/balance-and-buoyancy)" in md


def test_equation_text_passes_through():
    assert "Density = Mass \u00f7 Volume" in mini().markdown


def test_video_is_hoisted_to_its_own_block():
    md = mini().markdown
    assert (
        "Watch this:\n\n"
        '<div class="video"><iframe src="https://www.youtube.com/embed/abc123"'
    ) in md
    assert "</iframe></div>\n\nTab two has its own text." in md


def test_result_shape():
    r = mini()
    assert r.warnings == []
    assert r.svgs == {}
    assert len(r.assets) == 3


def test_docs_dir_finds_staged_image(tmp_path):
    folder = tmp_path / "images" / "chemistry" / "mini"
    folder.mkdir(parents=True)
    (folder / "1002.png").write_bytes(b"x")
    r = convert_page(FIXTURE.read_text(encoding="utf-8"), "chemistry", "mini", docs_dir=tmp_path)
    assert "![A set of balance scales](../images/chemistry/mini/1002.png)" in r.markdown


# -- shapes the fixture does not cover -------------------------------------


def test_unparseable_mixup_warns():
    r = page(panels(group("Tab", group("Common Mix-ups", "<p>This one has no emoji at all.</p>"))))
    assert "This one has no emoji at all." in r.markdown
    assert "!!! misconception" not in r.markdown
    assert len(r.warnings) == 1 and "mix-up" in r.warnings[0].lower()


def test_mixup_split_over_two_paragraphs():
    body = group("Common Mix-ups", "<p><strong>\u274c \u201cA is B.\u201d</strong></p><p>\u2705 A is not B.</p>")
    r = page(panels(group("Tab", panels(body, kind="dp-expander-default"))))
    assert "    **Wrong idea:** A is B.\n\n    **Actually:** A is not B." in r.markdown
    assert r.warnings == []


def test_mixup_quotes_are_only_stripped_when_they_wrap_the_whole_idea():
    body = group(
        "Common Mix-ups",
        '<p><strong>❌ "Heavy" means "dense".</strong><br>✅ No.</p>'
        '<p><strong>❌ "Hot" and "cold"</strong><br>✅ They are not.</p>'
        "<p>❌ ‘Single’ quotes<br>✅ also go.</p>",
    )
    md = page(panels(group("Tab", body))).markdown
    assert '**Wrong idea:** "Heavy" means "dense".' in md
    assert '**Wrong idea:** "Hot" and "cold"' + chr(10) in md
    assert "**Wrong idea:** Single’ quotes" not in md  # only a fully wrapped idea loses its quotes
    assert "**Wrong idea:** ‘Single’ quotes" in md


def test_mixup_paragraph_with_two_pairs_is_split():
    body = group(
        "Common Mix-ups",
        '<p><strong>❌ "A is B."</strong><br>✅ a<br><strong>❌ "C is D."</strong><br>✅ b</p>',
    )
    r = page(panels(group("Tab", body)))
    md = r.markdown
    assert md.count('!!! misconception "Common mix-up"') == 2
    assert '    **Wrong idea:** A is B.\n\n    **Actually:** a\n' in md
    assert "    **Wrong idea:** C is D.\n\n    **Actually:** b\n" in md
    assert "**Actually:** a  " not in md and "\n    ** " not in md
    assert "❌" not in md and "✅" not in md
    assert r.warnings == []


def test_mixup_with_wrong_idea_only_warns():
    r = page(panels(group("Tab", group("Common Mix-ups", "<p>\u274c Only the wrong half.</p>"))))
    assert "Only the wrong half." in r.markdown
    assert "!!! misconception" not in r.markdown
    assert len(r.warnings) == 1


def test_key_words_item_without_dash_warns():
    items = "<ul><li><strong>Mass</strong> \u2013 stuff</li><li>Just a loose line</li></ul>"
    r = page(panels(group("Tab", group("Key Words", items))))
    assert "| Mass | stuff |" in r.markdown
    assert "|  | Just a loose line |" in r.markdown
    assert len(r.warnings) == 1 and "Key words" in r.warnings[0]


def test_key_words_term_with_an_aside_before_the_dash():
    items = (
        "<ul><li><strong>Bacteria</strong> (one is a <strong>bacterium</strong>) &ndash; tiny cells.</li>"
        "<li><strong>Adaptation</strong> (in climate science) &ndash; coping with change.</li></ul>"
    )
    r = page(panels(group("Tab", group("Key Words", items))))
    assert "| Bacteria (one is a **bacterium**) | tiny cells. |" in r.markdown
    assert "| Adaptation (in climate science) | coping with change. |" in r.markdown
    assert r.warnings == []


def test_key_words_panel_keeps_content_around_the_list():
    content = "<p>Intro para</p><ul><li><strong>Mass</strong> - stuff</li></ul><p>Trailing para</p>"
    r = page(panels(group("Tab", group("Key Words", content))))
    md = r.markdown
    order = ["### Key words", "Intro para", "| Mass | stuff |", "Trailing para"]
    assert [md.index(s) for s in order] == sorted(md.index(s) for s in order)
    assert len(r.warnings) == 1
    assert "Key words" in r.warnings[0] and "outside" in r.warnings[0]


def test_key_words_panel_with_only_a_list_has_no_warning():
    r = page(panels(group("Tab", group("Key Words", "<ul><li><strong>A</strong> - b</li></ul>"))))
    assert r.warnings == []


def test_key_words_cells_are_table_safe():
    items = "<ul><li><strong>a|b</strong> &ndash; one|two<br>three</li></ul>"
    r = page(panels(group("Tab", group("Key Words", items))))
    assert "| a\\|b | one\\|two<br>three |" in r.markdown


def test_panel_titles_match_loosely():
    r = page(
        panels(
            group(
                "Tab",
                group("&#x1F4D8; prior LEARNING", "<ul><li>x</li></ul>")
                + group("Check yourself!", "<p>q</p>")
                + group("Key words", "<ul><li><strong>A</strong> - b</li></ul>"),
            )
        )
    )
    assert '!!! info "Before you start"' in r.markdown
    assert "| A | b |" in r.markdown
    assert "q\n" not in r.markdown


def test_content_headings_keep_their_relative_depth():
    tab = "<h2>Big</h2><p>a</p><h3>Smaller</h3><p>b</p>"
    md = page(panels(group("Tab", tab))).markdown
    assert "\n### Big\n" in md and "\n#### Smaller\n" in md
    nested = group("Panel", "<h3>One</h3><h4>Two</h4>")
    md = page(panels(group("Tab", panels(nested, kind="dp-expander-default")))).markdown
    assert "\n### Panel\n\n#### One\n\n##### Two\n" in md


def test_top_level_panels_without_tabs_become_sections():
    r = page(
        panels(
            group("First", "<h4>Sub</h4><p>one</p>") + group("Key Words", "<ul><li><strong>A</strong> - b</li></ul>"),
            kind="dp-expander-default",
        )
    )
    assert "\n## First\n\n### Sub\n\none\n" in r.markdown
    assert "\n## Key words\n" in r.markdown


def test_content_outside_panels_is_kept_in_order():
    body = "<p>Before.</p>" + panels(group("T", "<p>inside</p>")) + "<h4>Between</h4>" + panels(group("U", "<p>x</p>")) + "<p>After.</p>"
    md = page(body).markdown
    order = ["Before.", "## T", "inside", "### Between", "## U", "After."]
    assert [md.index(s) for s in order] == sorted(md.index(s) for s in order)


def test_header_description_is_kept_and_banner_images_dropped():
    html = (
        '<div class="dp-wrapper"><header class="dp-header">'
        f'<h2 class="dp-heading"><span class="dp-header-pre"><img src="{CANVAS}/files/9/download" alt=""></span></h2>'
        '<h2 class="dp-heading"><span class="dp-header-title">Skills Home</span></h2>'
        f'<div class="dp-header-description"><img src="{CANVAS}/files/8/download" alt=""></div>'
        '<h4 class="dp-header-description">Practical skills</h4>'
        '<div class="dp-header-description">Ask good questions.<br>Test them fairly.</div></header></div>'
    )
    r = convert_page(html, "skills", "science-skills")
    assert r.markdown.startswith("# Skills Home\n")
    assert "Practical skills" in r.markdown and "Ask good questions." in r.markdown
    assert r.assets == [] and "TODO" not in r.markdown


def test_banner_image_and_homepage_button_dropped():
    body = (
        '<div class="dp-content-block dp-border-dir-all">'
        f'<div class="dp-banner-image"><img alt="" src="{CANVAS}/files/5/preview"></div>'
        f'<p><span><a class="btn btn-outline-primary dp-course-link" href="{CANVAS}/pages/biology-homepage">Biology Homepage</a></span></p>'
        "<p>Real intro.</p></div>"
        + panels(group("T", f'<p><a href="{CANVAS}/pages/cells">Cells</a> is linked inline.</p>'))
        + f'<p><a class="btn dp-course-link" href="{CANVAS}/pages/biology-homepage">Biology Homepage</a></p>'
    )
    r = page(body)
    assert "Real intro." in r.markdown
    assert "Homepage" not in r.markdown
    assert r.assets == []
    assert "Cells is linked inline." in r.markdown  # an ordinary Canvas page link keeps its text


def test_pasted_source_cards_dropped():
    junk = (
        '<div class="container"><div class="carousel-container"><div class="carousel-content">'
        '<div class="sources-carousel-source"><div class="source-card-container">'
        '<img class="source-card-icon" src="https://encrypted-tbn0.gstatic.com/favicon-tbn?q=x" alt="Source icon">'
        '<span class="source-card-attribution-text">www.example.com</span></div></div></div></div></div>'
    )
    r = page(panels(group("T", "<p>Real.</p>" + junk)))
    assert "Real." in r.markdown
    assert "example.com" not in r.markdown and "Source icon" not in r.markdown
    assert r.warnings == []


def test_html_comments_are_dropped_and_text_escapes_survive():
    content = "<!-- ===== TAB 1 ===== -->\n<p>5 &lt; 6 and Q&amp;A</p>\n<!-- another -->"
    r = page(panels(group("Tab", content)) + "<!-- between -->")
    assert "TAB 1" not in r.markdown and "another" not in r.markdown and "between" not in r.markdown
    assert "5 &lt; 6 and Q&A" in r.markdown


def test_missing_title_falls_back_with_warning():
    r = convert_page("<div><p>No header here.</p></div>", "biology", "no-header")
    assert r.markdown.startswith("# No Header\n")
    assert "No header here." in r.markdown
    assert any("title" in w.lower() for w in r.warnings)


def test_inline_svg_is_collected():
    svg = '<svg viewBox="0 0 10 10" aria-label="A dot"><circle r="1"/></svg>'
    r = page(panels(group("T", f"<p>{svg}</p>")))
    assert "![A dot](../images/biology/test/a-dot.svg)" in r.markdown
    assert 'viewBox="0 0 10 10"' in r.svgs["images/biology/test/a-dot.svg"]


# -- every real export -----------------------------------------------------


def _real_exports():
    if not CANVAS_IMPORTS.is_dir():
        return [None]
    return sorted(CANVAS_IMPORTS.glob("*/*-page.html")) or [None]


@pytest.mark.parametrize(
    "path", _real_exports(), ids=lambda p: "no-canvas-imports" if p is None else f"{p.parent.name}/{p.stem}"
)
def test_real_exports_smoke(path):
    if path is None:
        pytest.skip("Canvas Imports/ is not present")
    r = convert_page(path.read_text(encoding="utf-8"), "branch", path.stem.removesuffix("-page"))
    md = r.markdown
    assert md.startswith("# ") and md.split("\n", 1)[0].strip("# ").strip()
    assert_clean(md)
    assert len(TODO.findall(md)) == md.count("<!--")  # every comment is one of our TODOs, none broken
    assert "Check Yourself" not in md and "Show answers" not in md
    assert "\ue000" not in md and "\ue001" not in md
    assert re.search(r"^## ", md, re.M), "no sections found"
    assert not [w for w in r.warnings if "title" in w.lower()]
