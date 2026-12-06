import json
import re

from tools.canvas2md.assets import (
    AssetRef,
    ConvertResult,
    PageContext,
    classify_link,
    make_hooks,
    render_iframe,
    render_image,
    render_link,
    render_svg,
)
from tools.canvas2md.inline import html_to_md

CANVAS = "https://learn.sasc.nsw.edu.au/courses/55418"


def ctx(tmp_path=None, **kw):
    return PageContext(branch="biology", slug="cells", docs_dir=tmp_path, heading="Cell parts", **kw)


def todo_payload(text, kind):
    m = re.fullmatch(r".*<!-- " + kind + r" TODO (\{.*\}) -->", text, re.S)
    assert m, text
    return json.loads(m.group(1))


def test_classify_link():
    assert classify_link(f"{CANVAS}/pages/cells") == "canvas-page"
    assert classify_link(f"{CANVAS}/files/8256504?wrap=1") == "canvas-file"
    assert classify_link(f"{CANVAS}/files/folder/Classification") == "canvas-file"
    assert classify_link("https://phet.colorado.edu/en/simulations/build-an-atom") == "external"
    assert classify_link("https://docs.google.com/forms/d/e/abc/viewform") == "external"
    assert classify_link("https://youtu.be/aGDFNZApXXI") == "external"
    assert classify_link("/courses/55418/pages/cells") == "canvas-page"


def test_canvas_page_link_becomes_text():
    assert render_link(f"{CANVAS}/pages/cells", "Cells", ctx()) == "Cells"


def test_external_link_kept():
    url = "https://phet.colorado.edu/en/simulations/build-an-atom"
    assert render_link(url, "PhET Build an Atom", ctx()) == f"[PhET Build an Atom]({url})"


def test_external_link_url_is_made_markdown_safe():
    out = render_link("https://en.wikipedia.org/wiki/Cell_(biology)", "Cell", ctx())
    assert out == "[Cell](https://en.wikipedia.org/wiki/Cell_%28biology%29)"


def test_canvas_file_link_becomes_todo():
    c = ctx()
    url = f"{CANVAS}/files/8256504?wrap=1"
    out = render_link(url, "Interactive Mr Men Key", c)
    assert out == (
        "Interactive Mr Men Key"
        '<!-- FILE TODO {"stem": "files/8256504", "text": "Interactive Mr Men Key", '
        f'"source": "{url}"}} -->'
    )
    assert c.assets == [
        AssetRef(
            kind="file", source=url, path="files/8256504", alt="Interactive Mr Men Key",
            heading="Cell parts", page="biology/cells",
        )
    ]
    assert len(c.warnings) == 1 and url in c.warnings[0]


def test_canvas_file_todo_survives_dashes_in_text():
    c = ctx()
    out = render_link(f"{CANVAS}/files/9/download", "a -- b --> c", c)
    assert "--" not in out.split("<!--", 1)[1].rsplit("-->", 1)[0]
    assert todo_payload(out, "FILE")["text"] == "a -- b --> c"


def test_canvas_folder_link_is_text_plus_warning():
    c = ctx()
    out = render_link(f"{CANVAS}/files/folder/Classification", "Classification folder", c)
    assert out == "Classification folder"
    assert c.assets == []
    assert len(c.warnings) == 1 and "Canvas folder link" in c.warnings[0]


def test_image_placeholder_comment():
    c = ctx()
    src = f"{CANVAS}/files/8256450/preview"
    out = render_image(src, "A cell", c)
    assert out == (
        '<!-- IMAGE TODO {"stem": "images/biology/cells/8256450", "alt": "A cell", '
        '"heading": "Cell parts"} -->'
    )
    assert c.assets == [
        AssetRef(
            kind="image", source=src, path="images/biology/cells/8256450", alt="A cell",
            heading="Cell parts", page="biology/cells",
        )
    ]


def test_image_file_id_parsing():
    for src, fid in [
        (f"{CANVAS}/files/8854064/preview", "8854064"),
        (f"{CANVAS}/files/8256362/download?download_frd=1", "8256362"),
        (f"{CANVAS}/files/8256362/download", "8256362"),
    ]:
        out = render_image(src, "x", ctx())
        assert todo_payload(out, "IMAGE")["stem"] == f"images/biology/cells/{fid}"


def test_image_exists_becomes_markdown(tmp_path):
    folder = tmp_path / "images" / "biology" / "cells"
    folder.mkdir(parents=True)
    (folder / "8256450.jpg").write_bytes(b"x")
    out = render_image(f"{CANVAS}/files/8256450/preview", "A cell", ctx(tmp_path))
    assert out == "![A cell](../images/biology/cells/8256450.jpg)"


def test_image_exists_matches_suffixed_name_but_not_longer_id(tmp_path):
    folder = tmp_path / "images" / "biology" / "cells"
    folder.mkdir(parents=True)
    (folder / "82564509.png").write_bytes(b"x")
    (folder / "8256450 cell.png").write_bytes(b"x")
    out = render_image(f"{CANVAS}/files/8256450/preview", "A cell", ctx(tmp_path))
    assert out == "![A cell](../images/biology/cells/8256450%20cell.png)"


def test_image_without_file_id_is_reported():
    c = ctx()
    out = render_image(f"{CANVAS}/courses/1/equation_images/x", "", c)
    assert out == ""
    assert len(c.warnings) == 1 and "file id" in c.warnings[0]


def test_alt_text_is_safe(tmp_path):
    alt = 'a -- "b" | c\nd'
    out = render_image(f"{CANVAS}/files/8256450/preview", alt, ctx())
    body = out.split("<!--", 1)[1].rsplit("-->", 1)[0]
    assert "--" not in body
    payload = todo_payload(out, "IMAGE")
    assert payload["alt"] == 'a \u2013 "b" / c d'
    folder = tmp_path / "images" / "biology" / "cells"
    folder.mkdir(parents=True)
    (folder / "8256450.png").write_bytes(b"x")
    md = render_image(f"{CANVAS}/files/8256450/preview", alt, ctx(tmp_path))
    assert "|" not in md and "\n" not in md
    assert md == '![a \u2013 "b" / c d](../images/biology/cells/8256450.png)'


def test_heading_in_todo_is_safe():
    c = PageContext(branch="biology", slug="cells", heading="Parts -- and --> more")
    out = render_image(f"{CANVAS}/files/1/preview", "x", c)
    assert "--" not in out.split("<!--", 1)[1].rsplit("-->", 1)[0]
    todo_payload(out, "IMAGE")


def test_non_canvas_image_kept_with_warning():
    c = ctx()
    out = render_image("https://upload.example.org/x.png", "alt", c)
    assert out == "![alt](https://upload.example.org/x.png)"
    assert len(c.warnings) == 1 and "hotlinked image" in c.warnings[0]
    assert c.assets == []


def test_inline_svg_extracted():
    c = PageContext(branch="physics", slug="electrical-circuits", heading="Symbols")
    svg1 = '<svg aria-label="Wire symbol" viewBox="0 0 10 10"><path d="M0 0L10 10"/></svg>'
    svg2 = '<svg aria-label="Wire symbol" viewBox="0 0 10 10"><path d="M0 5L10 5"/></svg>'
    out1 = render_svg(svg1, c)
    out2 = render_svg(svg2, c)
    key1 = "images/physics/electrical-circuits/wire-symbol.svg"
    key2 = "images/physics/electrical-circuits/wire-symbol-2.svg"
    assert out1 == f"![Wire symbol](../{key1})"
    assert out2 == f"![Wire symbol](../{key2})"
    assert c.svgs[key1] == svg1 and c.svgs[key2] == svg2
    assert [a.kind for a in c.assets] == ["svg", "svg"]
    assert c.assets[0] == AssetRef(
        kind="svg", source="inline-svg", path=key1, alt="Wire symbol",
        heading="Symbols", page="physics/electrical-circuits",
    )


def test_inline_svg_without_label_gets_fallback_name():
    c = PageContext(branch="physics", slug="circuits")
    out = render_svg("<svg><circle r='1'/></svg>", c)
    assert out == "![Diagram](../images/physics/circuits/diagram.svg)"
    assert any("no aria-label" in w for w in c.warnings)


def test_youtube_iframe():
    out = render_iframe("https://www.youtube.com/embed/T91MS_2fhQ8?si=abc&t=3")
    assert out.startswith('<div class="video">') and out.endswith("</div>")
    assert '<iframe src="https://www.youtube.com/embed/T91MS_2fhQ8?si=abc&amp;t=3"' in out
    assert "allowfullscreen" in out and "\n" not in out


def test_non_video_iframe_is_not_embedded():
    assert render_iframe("https://learn.sasc.nsw.edu.au/courses/1/external_tools/2") == ""
    assert render_iframe("https://phet.colorado.edu/sims/x.html") == (
        "[Embedded content](https://phet.colorado.edu/sims/x.html)"
    )


def test_make_hooks_end_to_end(tmp_path):
    folder = tmp_path / "images" / "biology" / "cells"
    folder.mkdir(parents=True)
    (folder / "8256450.png").write_bytes(b"x")
    c = ctx(tmp_path)
    html = (
        f'<p>See <a href="{CANVAS}/pages/x">other page</a>, '
        '<a href="https://youtu.be/abc"><strong>video</strong></a> '
        f'<a href="{CANVAS}/files/77?wrap=1">the key</a></p>'
        f'<p><img src="{CANVAS}/files/8256450/preview" alt="Cell"></p>'
        '<p><iframe src="https://www.youtube.com/embed/zz"></iframe>'
        f'<iframe src="{CANVAS}/external_tools/1"></iframe></p>'
    )
    md = html_to_md(html, hooks=make_hooks(c))
    assert "See other page, [**video**](https://youtu.be/abc) the key<!-- FILE TODO" in md
    assert "![Cell](../images/biology/cells/8256450.png)" in md
    assert '<div class="video"><iframe src="https://www.youtube.com/embed/zz"' in md
    assert [a.kind for a in c.assets] == ["file", "image"]
    assert any("iframe" in w for w in c.warnings)


def test_convert_result_holds_parts():
    r = ConvertResult(markdown="m", assets=[], svgs={}, warnings=[])
    assert r.markdown == "m"


def test_filename_alt_text_is_emptied():
    for alt in ("image.png", "Wardrobe.png", "Brand_volumetric_flask_100ml.jpg", "x.JPEG",
                "Screenshot 2024-03-08 120601.png", "pic.svg", "a.webp", "b.gif"):
        c = ctx()
        out = render_image(f"{CANVAS}/files/1/preview", alt, c)
        assert todo_payload(out, "IMAGE")["alt"] == "", alt
        assert c.assets[0].alt == "", alt


def test_real_alt_text_is_kept():
    for alt in ("A digital balance", "Cell diagram (see image.png)", "The .png format", "Table data"):
        c = ctx()
        out = render_image(f"{CANVAS}/files/1/preview", alt, c)
        assert todo_payload(out, "IMAGE")["alt"] == alt


def test_filename_alt_emptied_for_staged_image_too(tmp_path):
    folder = tmp_path / "images" / "biology" / "cells"
    folder.mkdir(parents=True)
    (folder / "5.png").write_bytes(b"x")
    out = render_image(f"{CANVAS}/files/5/preview", "image.png", ctx(tmp_path))
    assert out == "![](../images/biology/cells/5.png)"


def test_inline_svg_keeps_camel_case_names_through_the_hook():
    c = PageContext(branch="physics", slug="circuits")
    html = (
        '<p><svg viewBox="0 0 10 10" aria-label="Lamp" preserveAspectRatio="xMidYMid">'
        '<defs><linearGradient id="g" gradientUnits="userSpaceOnUse"><stop offset="0"/></linearGradient></defs>'
        '<circle r="1"/></svg></p>'
    )
    html_to_md(html, hooks=make_hooks(c))
    (svg,) = c.svgs.values()
    for name in ("viewBox=", "preserveAspectRatio=", "<linearGradient ", "</linearGradient>", "gradientUnits="):
        assert name in svg, name
    assert "viewbox" not in svg
    assert 'xmlns="http://www.w3.org/2000/svg"' in svg


def test_inline_svg_keeps_existing_xmlns():
    c = PageContext(branch="physics", slug="circuits")
    html = '<p><svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1 1" aria-label="L"><g/></svg></p>'
    html_to_md(html, hooks=make_hooks(c))
    (svg,) = c.svgs.values()
    assert svg.count("xmlns=") == 1
