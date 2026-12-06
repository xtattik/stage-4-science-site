import random

from PIL import Image

from tools.optimise_images import main, optimise_file, optimise_paths


def _noise(size, seed=1):
    """Photo-like content that compresses poorly, so a resize clearly shrinks the file."""
    rng = random.Random(seed)
    img = Image.new("RGB", size)
    img.putdata([(rng.randrange(256), rng.randrange(256), rng.randrange(256)) for _ in range(size[0] * size[1])])
    return img


def _flat(size, colour=(200, 30, 30)):
    return Image.new("RGB", size, colour)


def test_wide_png_shrinks_to_max_width_keeping_aspect(tmp_path):
    p = tmp_path / "wide.png"
    _noise((1600, 800)).save(p)
    before = p.stat().st_size
    r = optimise_file(p)
    with Image.open(p) as im:
        assert im.size == (1000, 500)
        assert im.format == "PNG"
    assert r.changed and r.before == before and r.after == p.stat().st_size < before


def test_wide_jpeg_shrinks_and_stays_jpeg(tmp_path):
    p = tmp_path / "photo.jpg"
    _noise((1500, 1000)).save(p, quality=95)
    optimise_file(p)
    with Image.open(p) as im:
        assert im.size == (1000, 667)
        assert im.format == "JPEG"


def test_narrow_image_is_not_upscaled(tmp_path):
    p = tmp_path / "narrow.png"
    _noise((300, 200)).save(p)  # unoptimised default save
    optimise_file(p, max_width=1000)
    with Image.open(p) as im:
        assert im.size == (300, 200)


def test_custom_max_width(tmp_path):
    p = tmp_path / "a.png"
    _noise((800, 400)).save(p)
    optimise_file(p, max_width=400)
    with Image.open(p) as im:
        assert im.size == (400, 200)


def test_transparency_preserved_rgba(tmp_path):
    p = tmp_path / "t.png"
    img = Image.new("RGBA", (1400, 700), (0, 0, 0, 0))
    img.paste(_noise((700, 700)), (0, 0))  # opaque left half, transparent right half
    img.save(p)
    optimise_file(p)
    with Image.open(p) as im:
        assert im.size == (1000, 500)
        assert im.mode == "RGBA"
        assert im.getpixel((900, 250))[3] == 0
        assert im.getpixel((100, 250))[3] == 255


def test_transparent_palette_png_keeps_transparency(tmp_path):
    p = tmp_path / "pal.png"
    rng = random.Random(3)
    img = Image.new("P", (1200, 600), 0)  # palette index 0 = transparent, 1-200 = random colours
    img.putpalette([c for _ in range(256) for c in (rng.randrange(256), rng.randrange(256), rng.randrange(256))])
    left = Image.new("P", (600, 600))
    left.putdata([rng.randrange(1, 200) for _ in range(600 * 600)])
    img.paste(left, (0, 0))
    img.save(p, transparency=0)
    with Image.open(p) as im:
        assert "transparency" in im.info
    optimise_file(p)
    with Image.open(p) as im:
        assert im.size == (1000, 500)
        rgba = im.convert("RGBA")
        assert rgba.getpixel((900, 250))[3] == 0
        assert rgba.getpixel((100, 250))[3] >= 250  # palette quantising may nudge alpha by a step


def test_already_small_file_untouched(tmp_path):
    p = tmp_path / "small.png"
    _flat((200, 100)).save(p, optimize=True)
    before = p.read_bytes()
    r = optimise_file(p)
    assert p.read_bytes() == before
    assert not r.changed and r.before == r.after == len(before)


def test_discard_when_not_smaller(tmp_path, monkeypatch):
    # Force the re-save to come out bigger and check the original bytes survive.
    import tools.optimise_images as oi

    p = tmp_path / "x.png"
    _noise((1200, 600)).save(p, optimize=True)
    before = p.read_bytes()
    monkeypatch.setattr(oi, "_encode", lambda img, fmt, info: before + b"0" * 10)
    r = oi.optimise_file(p)
    assert p.read_bytes() == before
    assert not r.changed and r.status == "kept (not smaller)"


def test_dry_run_writes_nothing(tmp_path):
    p = tmp_path / "wide.png"
    _noise((1600, 800)).save(p)
    before = p.read_bytes()
    r = optimise_file(p, dry_run=True)
    assert p.read_bytes() == before
    assert r.changed and r.after < r.before  # reports what would happen


def test_svg_and_other_files_ignored(tmp_path):
    svg = tmp_path / "d.svg"
    svg.write_text("<svg xmlns='http://www.w3.org/2000/svg' width='3000' height='10'/>")
    txt = tmp_path / "n.txt"
    txt.write_text("hi")
    (tmp_path / "sub").mkdir()
    _noise((1600, 800)).save(tmp_path / "sub" / "w.png")
    results = optimise_paths([tmp_path])
    assert [r.path.name for r in results] == ["w.png"]
    assert svg.read_text().startswith("<svg") and txt.read_text() == "hi"


def test_animated_png_skipped(tmp_path):
    p = tmp_path / "anim.png"
    frames = [_noise((1200, 600), seed=s) for s in (1, 2)]
    frames[0].save(p, save_all=True, append_images=frames[1:], duration=100)
    before = p.read_bytes()
    r = optimise_file(p)
    assert p.read_bytes() == before
    assert r.status == "skipped (animated)"


def test_corrupt_image_reported_not_raised(tmp_path):
    p = tmp_path / "bad.png"
    p.write_bytes(b"not an image")
    r = optimise_file(p)
    assert not r.changed and r.status.startswith("skipped")
    assert p.read_bytes() == b"not an image"


def test_extension_case_and_jpeg_alias(tmp_path):
    p = tmp_path / "P.JPEG"
    _noise((1400, 700)).save(p, format="JPEG", quality=95)
    results = optimise_paths([tmp_path])
    assert len(results) == 1
    with Image.open(p) as im:
        assert im.format == "JPEG" and im.size == (1000, 500)


def test_cli_dry_run_prints_table_and_total(tmp_path, capsys):
    p = tmp_path / "wide.png"
    _noise((1600, 800)).save(p)
    before = p.read_bytes()
    assert main(["--dry-run", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "wide.png" in out and "Total" in out and "dry run" in out.lower()
    assert p.read_bytes() == before


def test_cli_max_width_and_real_run(tmp_path, capsys):
    p = tmp_path / "wide.png"
    _noise((1600, 800)).save(p)
    assert main(["--max-width", "800", str(tmp_path)]) == 0
    with Image.open(p) as im:
        assert im.size == (800, 400)


def test_cli_missing_path_is_an_error(tmp_path, capsys):
    assert main([str(tmp_path / "nope")]) == 2
