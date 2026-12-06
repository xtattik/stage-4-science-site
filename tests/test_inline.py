from tools.canvas2md.inline import Hooks, html_to_md, md_escape_cell

BS = chr(92)  # a single backslash


def test_emphasis():
    assert html_to_md("<p>Hi <strong>big</strong> <em>world</em>.</p>") == "Hi **big** *world*."


def test_emphasis_whitespace_moves_outside_markers():
    assert html_to_md("<p>a<strong> b </strong>c</p>") == "a **b** c"


def test_nbsp_paragraphs_dropped():
    assert html_to_md("<p>a</p><p>&nbsp;</p><p>b</p>") == "a\n\nb"


def test_entities_decoded():
    assert html_to_md("<p>10 cm&sup3; &ndash; 5&nbsp;g</p>") == "10 cm\u00b3 \u2013 5 g"


def test_lists():
    assert html_to_md("<ul><li>one</li><li>two</li></ul>") == "- one\n- two"
    assert html_to_md("<ol><li>one</li><li>two</li></ol>") == "1. one\n2. two"
    nested = "<ul><li>one<ul><li>inner</li></ul></li><li>two</li></ul>"
    assert html_to_md(nested) == "- one\n    - inner\n- two"


def test_list_item_with_two_paragraphs_is_indented():
    assert html_to_md("<ul><li><p>a</p><p>b</p></li></ul>") == "- a\n\n    b"


def test_table_pipe_in_cell():
    html = "<table><tr><th>A</th><th>B</th></tr><tr><td>1</td><td>2 | 3</td></tr></table>"
    assert html_to_md(html) == "| A | B |\n| --- | --- |\n| 1 | 2 " + BS + "| 3 |"


def test_table_without_th_promotes_first_row_and_pads():
    html = "<table><tbody><tr><td>A</td><td>B</td></tr><tr><td>1</td></tr></tbody></table>"
    assert html_to_md(html) == "| A | B |\n| --- | --- |\n| 1 |  |"


def test_br_in_cell_becomes_html_br():
    html = "<table><tr><th>H</th></tr><tr><td>x<br />y</td></tr></table>"
    assert html_to_md(html) == "| H |\n| --- |\n| x<br>y |"


def test_nbsp_paragraph_in_cell_does_not_break_table():
    html = "<table><tr><th>H</th></tr><tr><td><p>a</p><p>&nbsp;</p><p>b</p></td></tr></table>"
    assert html_to_md(html) == "| H |\n| --- |\n| a<br>b |"


def test_br_in_paragraph():
    assert html_to_md("<p>x<br />y</p>") == "x  \ny"


def test_styled_span_stripped():
    assert html_to_md('<p><span style="color:red">hot</span></p>') == "hot"


def test_sub_sup_kept():
    assert html_to_md("<p>H<sub>2</sub>O</p>") == "H<sub>2</sub>O"
    assert html_to_md("<p>m<sup>3</sup></p>") == "m<sup>3</sup>"


def test_monospace_paragraph_is_code_block():
    html = '<p style="font-family: monospace">\u25cf\u25cf<br />\u25cf\u25cf</p>'
    assert html_to_md(html) == "```text\n\u25cf\u25cf\n\u25cf\u25cf\n```"


def test_monospace_paragraph_in_cell_uses_code_spans():
    html = (
        '<table><tr><th>H</th></tr><tr><td>'
        '<p style="font-family: monospace">\u25cf\u25cf<br />\u25cf\u25cf</p>'
        "</td></tr></table>"
    )
    assert html_to_md(html) == "| H |\n| --- |\n| `\u25cf\u25cf`<br>`\u25cf\u25cf` |"


def test_heading_offset():
    assert html_to_md("<h4>T</h4>", heading_offset=-1) == "### T"
    assert html_to_md("<h4>T</h4>", heading_offset=0) == "#### T"


def test_heading_offset_clamps_to_3_and_6():
    assert html_to_md("<h2>T</h2>") == "### T"
    assert html_to_md("<h6>T</h6>", heading_offset=2) == "###### T"


def test_cell_alt_pipe():
    assert md_escape_cell("a|b\nc") == "a" + BS + "|b<br>c"


def test_text_markdown_syntax_is_escaped():
    assert html_to_md("<p>2 * 3 = 6 and a_b</p>") == "2 " + BS + "* 3 = 6 and a" + BS + "_b"
    assert html_to_md("<p>- not a list</p>") == BS + "- not a list"
    assert html_to_md("<p>1. not a list</p>") == "1" + BS + ". not a list"


def test_comments_and_scripts_dropped():
    assert html_to_md("<p>a<!-- hi --></p><script>x()</script>") == "a"


def test_unknown_container_tags_recurse():
    assert html_to_md("<section><div><p>a</p></div><p>b</p></section>") == "a\n\nb"


def test_default_hooks_link_text_only_and_media_dropped():
    html = '<p>See <a href="http://x">the page</a>.<img src="a.png" alt="A"></p><svg><path/></svg>'
    assert html_to_md(html) == "See the page."


def test_custom_hooks_receive_tag_and_children_renderer():
    seen = []

    def link(tag, render):
        seen.append(tag["href"])
        return f"[{render(tag)}]({tag['href']})"

    hooks = Hooks(a=link, img=lambda tag, render: f"<!-- {tag['alt']} -->")
    html = '<p><a href="u"><strong>go</strong></a> <img src="i.png" alt="pic"></p>'
    assert html_to_md(html, hooks=hooks) == "[**go**](u) <!-- pic -->"
    assert seen == ["u"]


def test_backslash_in_text_is_escaped():
    assert html_to_md("<p>a" + BS + "(x" + BS + ")</p>") == "a" + BS * 2 + "(x" + BS * 2 + ")"


def test_entity_lookalike_ampersand_is_escaped_but_bare_ampersand_is_not():
    assert html_to_md("<p>&amp;copy; &amp;#169; &amp;#xA9; Q&amp;A AT&amp;T; x &amp; y</p>") == (
        "&amp;copy; &amp;#169; &amp;#xA9; Q&A AT&amp;T; x & y"
    )
    assert html_to_md("<p>&lt;b&gt;</p>") == "&lt;b>"


def test_double_br_is_a_paragraph_break():
    assert html_to_md("<p>one.<br /><br />two.<br> <br>three</p>") == "one.\n\ntwo.\n\nthree"
    assert html_to_md("<p>one<br>two</p>") == "one  \ntwo"  # a single <br> is still a line break


def test_double_br_in_cell_stays_in_the_row():
    html = "<table><tr><th>H</th></tr><tr><td>a<br><br>b</td></tr></table>"
    assert html_to_md(html) == "| H |\n| --- |\n| a<br>b |"


def test_video_embed_gets_its_own_block():
    video = '<div class="video"><iframe src="https://www.youtube.com/embed/x"></iframe></div>'
    hooks = Hooks(iframe=lambda tag, render: video)
    assert html_to_md("<p>Watch: <iframe></iframe></p>", hooks=hooks) == f"Watch:\n\n{video}"
    assert html_to_md("<p>a <iframe></iframe> b</p>", hooks=hooks) == f"a\n\n{video}\n\nb"
    assert html_to_md("<p><iframe></iframe></p>", hooks=hooks) == video
    assert html_to_md("<ul><li>Item <iframe></iframe></li></ul>", hooks=hooks) == (
        f"- Item\n\n    {video}"
    )


def test_video_embed_inside_heading_or_emphasis_leaves_no_debris():
    video = '<div class="video"><iframe src="https://www.youtube.com/embed/x"></iframe></div>'
    hooks = Hooks(iframe=lambda tag, render: video)
    out = html_to_md("<h4>Title <iframe></iframe></h4><p><strong><iframe></iframe></strong></p>", hooks=hooks)
    assert out == f"#### Title\n\n{video}\n\n{video}"
    assert "\ue000" not in out and "\ue001" not in out


def test_non_block_iframe_output_stays_inline():
    hooks = Hooks(iframe=lambda tag, render: "[Embedded content](https://x.example/)")
    assert html_to_md("<p>See <iframe></iframe></p>", hooks=hooks) == "See [Embedded content](https://x.example/)"


def test_list_item_that_only_wraps_a_list_is_flattened():
    html = '<ol><li style="list-style-type: none;"><ol><li>a</li><li>b</li></ol></li></ol>'
    assert html_to_md(html) == "1. a\n2. b"


def test_list_wrapper_item_after_an_item_nests_under_it():
    html = '<ul><li>one</li><li style="list-style-type: none"><ul><li>sub</li></ul></li><li>two</li></ul>'
    assert html_to_md(html) == "- one\n    - sub\n- two"
    ordered = "<ol><li>a</li><li><ul><li>x</li></ul></li><li>b</li></ol>"
    assert html_to_md(ordered) == "1. a\n    - x\n2. b"
