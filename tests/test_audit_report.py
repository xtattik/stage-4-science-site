"""Checks that audit/syllabus-gaps.md is consistent with the site and with
audit/syllabus-content.md."""
import re
from pathlib import Path

from markdown.extensions.toc import slugify

ROOT = Path(__file__).resolve().parent.parent
GAPS = ROOT / "audit" / "syllabus-gaps.md"
CONTENT = ROOT / "audit" / "syllabus-content.md"
STATUSES = {"covered", "thin", "missing", "practical"}


def gap_rows():
    rows = []
    for line in GAPS.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or line.startswith("| Code") or line.startswith("| ---"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split(" | ")]
        assert len(cells) == 5, f"row should have 5 cells: {line}"
        rows.append(cells)
    return rows


def content_codes():
    return re.findall(r"^- \*\*([A-Z]+-\d+)\*\*", CONTENT.read_text(encoding="utf-8"), re.M)


def heading_slugs(page):
    path = ROOT / "docs" / (page + ".md")
    assert path.exists(), f"page not found: {page}"
    slugs = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^#{1,6} (.+?)\s*$", line)
        if m:
            slugs.add(slugify(m.group(1), "-"))
    return slugs


def test_every_row_has_a_valid_status():
    for code, _point, status, _at, _note in gap_rows():
        assert status in STATUSES, f"{code}: bad status {status!r}"


def test_row_count_matches_content_points():
    assert [r[0] for r in gap_rows()] == content_codes()


def test_covered_and_thin_rows_cite_a_page_and_heading():
    for code, _point, status, at, _note in gap_rows():
        if status in ("covered", "thin"):
            assert at, f"{code}: {status} row needs a Covered at"
        if status == "missing":
            assert not at, f"{code}: missing row should have no Covered at"


def test_cited_headings_exist():
    for code, _point, _status, at, _note in gap_rows():
        if not at:
            continue
        page, _, anchor = at.partition("#")
        assert anchor, f"{code}: Covered at needs a #heading-anchor"
        assert anchor in heading_slugs(page), f"{code}: no heading '{anchor}' in {page}"


def test_thin_rows_say_what_is_missing():
    for code, _point, status, _at, note in gap_rows():
        if status == "thin":
            assert note, f"{code}: thin row needs a Note saying what is missing"
