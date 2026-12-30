"""Write the closed "Syllabus mapping" box on each page, and the coverage table in specs/, from specs/syllabus-map.yaml.

    python tools/syllabus_boxes.py

The Stage 4 and Stage 5 sites use the same script, so copy any change to the other one.
"""
import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
DOCS, SPECS = ROOT / 'docs', ROOT / 'specs'
START, END = '<!-- syllabus-box: made by tools/syllabus_boxes.py -->', '<!-- /syllabus-box -->'
TABLE_START, TABLE_END = '<!-- table: made by tools/syllabus_boxes.py -->', '<!-- /table -->'


def load():
    return yaml.safe_load((SPECS / 'syllabus-map.yaml').read_text(encoding='utf-8'))


def tags(point):
    return ''.join([' *(practical)*' if point.get('practical') else '',
                    f" *(partly: {point['partly']})*" if point.get('partly') else ''])


def box(page, data):
    """The box for a page such as physics/forces, or None if the syllabus map doesn't mention it."""
    groups, practical = {}, False
    for area, points in data['points'].items():
        for p in points:
            where = next((a for a in p['at'] if a.partition('#')[0] == page), None)
            if where:
                anchor = where.partition('#')[2]
                text = f"[{p['text']}](#{anchor})" if anchor else p['text']
                groups.setdefault((area, p['outcome']), []).append(f'- {text}{tags(p)}')
                practical = practical or p.get('practical')
    beyond = data['beyond'].get(page)
    if not groups and not beyond:
        return None
    body = []
    for (area, outcome), lines in groups.items():
        body += [f'**{area}** ({outcome})', '', *lines, '']
    if beyond:
        body += [beyond, '']
    if practical:
        body += ['Points marked *practical* need a class activity too. This page has the background.', '']
    if groups:
        body += [f"These are short summaries, not the official wording. Check the [NESA syllabus]({data['syllabus']})"
                 '{ target="_blank" rel="noopener" } when you write a program.', '']
    inside = '\n'.join(f'    {line}' if line else '' for line in body).rstrip()
    # The wrapper keeps the box out of the site search, so students don't land on it.
    return (f'{START}\n<div data-search-exclude markdown>\n\n??? note "Syllabus mapping (Stage {data["stage"]}, for teachers)"\n\n'
            f'{inside}\n\n</div>\n{END}')


def without_box(text):
    return re.sub(re.escape(START) + '.*?' + re.escape(END) + r'\n\n?', '', text, flags=re.S)


def with_box(text, new):
    text = without_box(text)
    if not new:
        return text
    return re.sub(r'\A(.*?^# [^\n]+\n)\n*', lambda m: f'{m[1]}\n{new}\n\n', text, count=1, flags=re.S | re.M)


def pages():
    return [p for p in sorted(DOCS.rglob('*.md')) if not p.relative_to(DOCS).parts[0].startswith('_')]


def boxes(data):
    """{path: the page's text with an up-to-date box}, for every page of the site."""
    return {p: with_box(p.read_text(encoding='utf-8'), box(p.relative_to(DOCS).with_suffix('').as_posix(), data)) for p in pages()}


def site_url():
    return re.search(r'^site_url: *(\S+)', (ROOT / 'mkdocs.yml').read_text(encoding='utf-8'), re.M)[1].rstrip('/')


def link(at, url):
    page, _, anchor = at.partition('#')
    folder = re.sub(r'(^|/)index$', '', page)
    return f"[{page}]({url}/{folder}/{'#' + anchor if anchor else ''})"


def table(data):
    url = site_url()
    every = [p for points in data['points'].values() for p in points]
    partly = [p for p in every if p.get('partly')]
    missing = [p for p in every if not p['at']]
    out = [TABLE_START, f'{len(every)} points: {len(every) - len(partly) - len(missing)} covered, '
           f'{len(partly)} partly covered, {len(missing)} not on the site. '
           f"{sum(bool(p.get('practical')) for p in every)} are marked *(practical)*: the site has the background, "
           'and students do the activity in class. ⚠ marks a point that needs extra scaffolding.', '']
    for area, points in data['points'].items():
        out += [f'### {area}', '', '| Code | Content (our summary) | Outcome | Where on the site |', '| --- | --- | --- | --- |']
        out += [f"| {p['code']} | {'⚠ ' if p.get('hard') else ''}{p['text']}{tags(p)} | {p['outcome']} | "
                f"{', '.join(link(a, url) for a in p['at']) or '**Not on the site**'} |" for p in points]
        out += ['']
    return '\n'.join(out + [TABLE_END])


def table_file(data):
    return SPECS / f"stage-{data['stage']}-syllabus-map.md"


def with_table(text, data):
    return re.sub(re.escape(TABLE_START) + '.*?' + re.escape(TABLE_END), lambda _: table(data), text, flags=re.S)


def main():
    data = load()
    written = 0
    for path, text in {**boxes(data), table_file(data): with_table(table_file(data).read_text(encoding='utf-8'), data)}.items():
        if text != path.read_text(encoding='utf-8'):
            path.write_text(text, encoding='utf-8', newline='\n')
            written += 1
    print(f'{written} files updated')


if __name__ == '__main__':
    main()
