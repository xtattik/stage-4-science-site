"""The syllabus boxes match specs/syllabus-map.yaml, and every link in them goes to a real section."""
import re

import pytest
from markdown import Markdown

from tools import syllabus_boxes as sb

DATA = sb.load()
POINTS = [p for points in DATA['points'].values() for p in points]


def test_boxes_and_table_are_up_to_date():
    stale = [str(p.relative_to(sb.ROOT)) for p, text in sb.boxes(DATA).items() if text != p.read_text(encoding='utf-8')]
    spec = sb.table_file(DATA).read_text(encoding='utf-8')
    assert not stale, 'run python tools/syllabus_boxes.py'
    assert sb.with_table(spec, DATA) == spec, 'run python tools/syllabus_boxes.py'


def test_point_codes_are_unique():
    codes = [p['code'] for p in POINTS]
    assert len(codes) == len(set(codes))


def test_every_topic_page_has_a_box():
    branches = {'skills', 'biology', 'chemistry', 'physics', 'earth-and-space'}
    bare = [p.relative_to(sb.DOCS).as_posix() for p in sb.pages()
            if p.relative_to(sb.DOCS).parts[0] in branches and p.name != 'index.md' and sb.START not in p.read_text(encoding='utf-8')]
    assert not bare


@pytest.mark.parametrize('page', sorted({a.partition('#')[0] for p in POINTS for a in p['at']} | set(DATA['beyond'])))
def test_sections_exist(page):
    text = sb.without_box((sb.DOCS / f'{page}.md').read_text(encoding='utf-8'))
    md = Markdown(extensions=['toc', 'attr_list', 'md_in_html', 'pymdownx.superfences'])
    ids = set(re.findall(r'<h[2-6][^>]* id="([^"]+)"', md.convert(text)))
    wanted = {a.partition('#')[2] for p in POINTS for a in p['at'] if a.partition('#')[0] == page} - {''}
    assert wanted <= ids, sorted(wanted - ids)
