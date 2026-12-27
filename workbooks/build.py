"""Build the printable student workbooks (PDF) for the site: one per rubric topic,
plus extension topics that have no Stage 4 rubric.

Usage (from the repo root):
    venv\\Scripts\\python.exe workbooks/build.py                 # every workbook
    venv\\Scripts\\python.exe workbooks/build.py states-of-matter    # just one

Each workbook is written in workbooks/content/<name>.md (format: workbooks/README.md). The builder
adds a word bank to each part of the notes, the key words tables (from the site pages), the self-check (from docs/resources/rubrics.md)
and the answers, prints the PDF to docs/files/workbooks/<name>.pdf with headless Chrome or Edge,
and updates the workbook links on the site pages and docs/resources/workbooks.md.
"""
import html
import os
import re
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import markdown

from diagrams import FIGURES

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / 'docs'
CONTENT = ROOT / 'workbooks' / 'content'
BUILD = ROOT / 'workbooks' / 'build'
OUT = DOCS / 'files' / 'workbooks'
SITE = 'stage-4-science-help.xtattik.workers.dev'
LEVELS = ['Emerging', 'Developing', 'Competent', 'Proficient', 'Mastery']
BRANCHES = ['biology', 'chemistry', 'physics', 'earth-and-space', 'skills']
START, END = '<!-- workbook-link: managed by workbooks/build.py -->', '<!-- /workbook-link -->'


# ------------------------------------------------------------------ reading the source files
def split_on(text, mark):
    """[(heading, body)] for each line that starts with `mark` and a space."""
    parts = re.split(rf'^{mark} (.+)$', text, flags=re.M)
    return [(parts[i].strip(), parts[i + 1]) for i in range(1, len(parts), 2)]


def read_workbook(path):
    text = path.read_text(encoding='utf-8')
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    if not m:
        sys.exit(f'{path.name}: needs front matter (title, outcome, rubric, pages)')
    wb = {'name': path.stem, 'pages': []}
    for line in m.group(1).split('\n'):
        if line.startswith('  - '):
            wb['pages'].append(line[4:].strip())
        elif not line.startswith('pages:'):
            key, _, value = line.partition(':')
            wb[key.strip()] = value.strip()
    wb['parts'] = split_on(text[m.end():], '#')
    wb['own_check'] = 'rubric' not in wb
    if wb['own_check']:
        # No Stage 4 rubric covers this topic, so the workbook brings its own self-check.
        body = dict(wb['parts']).get('Self-check', '')
        wb['levels'] = {level: re.findall(r'^- (.+)$', text, re.M) for level, text in split_on(body, '##')}
        if list(wb['levels']) != LEVELS:
            sys.exit(f'{path.name}: a workbook with no rubric needs a "# Self-check" part with all five levels')
    return wb


def page_title(page):
    return re.search(r'^# (.+)$', (DOCS / page).read_text(encoding='utf-8'), re.M).group(1).strip()


def key_words(page):
    """The terms in a page's Key words table."""
    text = (DOCS / page).read_text(encoding='utf-8')
    m = re.search(r'^## Key words\n+((?:\|.*\n?)+)', text, re.M)
    rows = m.group(1).strip().split('\n')[2:] if m else []
    # Symbols on the site are LaTeX. The workbook prints them as plain text.
    return [re.sub(r'\\\((.+?)\\\)', lambda s: s.group(1).replace(r'\lambda', 'λ'), r.strip('|').split('|')[0].strip())
            for r in rows]


def rubric_levels(title):
    """{level: ['I can ...']} for one topic, from the site's rubrics page."""
    text = (DOCS / 'resources' / 'rubrics.md').read_text(encoding='utf-8')
    m = re.search(rf'^\?\?\? abstract "{re.escape(title)} \(.+?\)"\n((?:    .*\n|\n)+)', text, re.M)
    if not m:
        sys.exit(f'No rubric called "{title}" in docs/resources/rubrics.md')
    parts = re.split(r'^    === "(.+)"$', m.group(1), flags=re.M)
    return {parts[i]: re.findall(r'^\s+- (.+)$', parts[i + 1], re.M) for i in range(1, len(parts), 2)}


# ------------------------------------------------------------------ rendering
def md(text):
    return markdown.markdown(text, extensions=['tables', 'attr_list', 'md_in_html', 'sane_lists'])


def md_line(text):
    return re.sub(r'^<p>|</p>$', '', md(text).strip())


def ruled(n):
    return '<div class="lines">' + '<div class="ln"></div>' * n + '</div>'


def directive(line):
    """{3} = ruled lines, {box 60: caption} = drawing space, {grid 70: caption} = graph paper,
    {boxes 40: one | two} = drawing spaces side by side,
    {tall} = more room to write in the table that comes next, {wide} = a wide first column in it."""
    m = re.match(r'^\{(\d+)\}$', line.strip())
    if m:
        return ruled(int(m.group(1)))
    m = re.match(r'^\{(box|grid) (\d+)(?:: (.*))?\}$', line.strip())
    if m:
        cap = f'<span>✎ {md_line(m.group(3))}</span>' if m.group(3) else ''
        return f'<div class="{m.group(1)}" style="height:{m.group(2)}mm">{cap}</div>'
    if line.strip() in ('{tall}', '{wide}'):
        return f'<div class="{line.strip()[1:-1]}"></div>'
    m = re.match(r'^\{boxes (\d+): (.*)\}$', line.strip())
    if m:
        caps = [c.strip() for c in m.group(2).split('|')]
        cols = len(caps) if len(caps) < 4 else 3 if len(caps) % 3 == 0 else 2
        return f'<div class="boxes" style="grid-template-columns:repeat({cols},1fr)">' + ''.join(
            f'<div class="box" style="height:{m.group(1)}mm"><span>✎ {md_line(c)}</span></div>' for c in caps) + '</div>'
    return None


def figure(name, width, labels_out):
    """A picture from diagrams.py with numbers for labels, the labels to choose from, and a line for each one."""
    draw, labels = FIGURES[name]
    svg = re.sub(r'<svg ', f'<svg style="width:{width}mm;height:auto;display:block;margin:0 auto" ', draw().strip(), count=1)
    # Two pictures on one page must not share ids or class styles.
    svg = re.sub(r'\bid="', f'id="{name}-', svg)
    svg = re.sub(r'url\(#', f'url(#{name}-', svg)
    svg = re.sub(r'href="#', f'href="#{name}-', svg)
    svg = re.sub(r'<style>(.*?)</style>', lambda m: '<style>' + re.sub(r'(^|\})\s*([^{}@]+)\{', lambda r: r.group(1) + ','.join(
        f'.fig-{name} {s.strip()}' for s in r.group(2).split(',')) + '{', m.group(1)) + '</style>', svg, flags=re.S)
    out = f'<div class="fig fig-{name}">{svg}</div>'
    if labels:
        labels_out.append((name, labels))
        out = ('<p class="bank"><b>Labels to use:</b> ' + ' &nbsp;·&nbsp; '.join(sorted(labels, key=str.lower)) + '</p>' + out
               + '<div class="labels">' + ''.join(f'<div><b>{i}</b><span></span></div>' for i in range(1, len(labels) + 1)) + '</div>')
    return out


def gap(lines, width, first, size=None):
    """The start of a blank with one or more lines to write on. The last line is its bottom border."""
    data = '' if size is None else f' data-size="{size}"'
    return (f'<span class="gap"{data} style="width:{width}mm;height:{first + 10 * (lines - 1)}mm">'
            + ''.join(f'<i style="top:{first + 10 * k}mm"></i>' for k in range(lines - 1)))


def table_room(page):
    """Give each blank in a table enough lines for a handwritten answer in a column of that width."""
    def table(m):
        cols = len(re.findall(r'<th\b', m.group(0)))
        blank_first = re.search(r'<tr[^>]*>\s*<td[^>]*>(?:[^<]*<span class="gap"|</td>)', m.group(0))
        share = 1 / max(1, cols) if blank_first and not m.group(1) else {'wide': .5, 'tall': .2}.get(m.group(1), .17 if cols > 5 else .22)

        def cell(c):
            first = c.start() == 0 or '<tr' in m.group(0)[max(0, c.start() - 8):c.start()]
            room = 173 * (share if first else (1 - share) / max(1, cols - 1)) - 5

            def resize(g):
                size = int(g.group(1))
                # a short answer, such as a reading with its unit, always fits on one line
                lines = 1 if size < 7 else max(2 if size > 13 else 1, min(4, -(-size * 4 // int(room))))
                return gap(lines, 100, 11)
            return re.sub(r'<span class="gap" data-size="(\d+)" style="[^"]*">(?:<i [^>]*></i>)*', resize, c.group(0))
        return re.sub(r'<td\b.*?</td>', cell, m.group(0), flags=re.S)
    return re.sub(r'(?:<div class="(tall|wide)"></div>\s*)?<table>.*?</table>', table, page, flags=re.S)


def fill(text, blanks):
    """[[word]] becomes a numbered blank, and the word goes into the answers. [[ ]] is a plain blank."""
    def blank(m):
        word = m.group(1).strip()
        if not word:
            return '<span class="gap"></span>'
        blanks.append(word)
        size = len(re.sub(r'<[^>]+>', '', word))
        # Handwriting takes about twice the room of print. A blank wider than the page gets a second line.
        # In a table, table_room() sets the lines to suit the column.
        need = int(size * 4.2) + 10
        lines = min(3, -(-need // 160))
        return f'{gap(lines, max(26, min(160, need)), 8, size)}<sup>{len(blanks)}</sup></span>'
    return re.sub(r'\[\[(.*?)\]\]', blank, text)


def word_bank(words):
    """The answers to a part of the notes, in alphabetical order. Only for short answers."""
    short = sorted({w for w in words if len(re.sub(r'<[^>]+>', '', w)) <= 24}, key=str.lower)
    if len(short) < 3 or all(w.isdigit() for w in short):  # numbers are for putting steps in order
        return ''
    return '<p class="bank"><b>Word bank:</b> ' + ' &nbsp;·&nbsp; '.join(md_line(w) for w in short) + '</p>'


def body_html(text, blanks, labels_out=None):
    """Markdown with directives. Image paths are relative to docs/."""
    out, chunk = [], []

    def flush():
        if ''.join(chunk).strip():
            out.append(md('\n'.join(chunk)))
        chunk.clear()

    for line in fill(text, blanks).split('\n'):
        d = directive(line)
        m = re.match(r'^\{label (\S+) (\d+)\}$', line.strip())
        if m:
            d = figure(m.group(1), m.group(2), labels_out)
        if d is None:
            chunk.append(line)
        else:
            flush()
            out.append(d)
    flush()
    return re.sub(r'src="(images/[^"]+)"', lambda m: f'src="{(DOCS / m.group(1)).as_uri()}"', table_room('\n'.join(out)))


def questions(text):
    """[(question, answer)]: a question is '1. ...', its answer starts at a line beginning 'A: '."""
    out = []
    for q in re.split(r'^\d+\. ', text, flags=re.M)[1:]:
        ask, _, answer = q.partition('\nA: ')
        if not answer:
            sys.exit(f'A question has no answer: {ask[:70]}')
        out.append((re.sub(r'^ {4}', '', ask, flags=re.M).strip(), answer.strip()))
    return out


def question_html(n, ask, answer):
    """A question with only ruled lines gets at least enough of them to handwrite the sample answer."""
    need = min(12, -(-len(answer) // 45))
    if not re.search(r'^\{', ask, re.M) and '[[' not in ask and '☐' not in ask:
        ask += f'\n\n{{{max(2, need)}}}'
    elif len(re.findall(r'^\s*\{', ask, re.M)) == 1:
        ask = re.sub(r'^\s*\{(\d+)\}\s*$', lambda m: f'{{{max(int(m.group(1)), need)}}}', ask, flags=re.M)
    return f'<div class="qa"><div class="qnum">{n}</div><div class="qbody">{body_html(ask, [])}</div></div>'


def band(kicker, title, note=''):
    return (f'<div class="band"><span class="kicker">{html.escape(kicker)}</span><h1>{html.escape(title)}</h1>'
            + (f'<p>{note}</p>' if note else '') + '</div>')


def notes_part(page, body, answers, only=''):
    """`only`: the key words to include, separated by commas, when a page serves two workbooks."""
    title = page_title(page)
    blanks, labels, worked = [], [], []
    out = ['<section>', band('Notes', title,
           f'Read each part on the website first: <b>{SITE}/{page[:-3]}/</b>')]
    for heading, text in split_on(body, '##'):
        first, drawn = len(blanks), len(labels)
        text, _, answer = text.partition('\nA: ')
        if answer:
            worked.append((heading.removeprefix('Extension: '), answer.strip()))
        inner = body_html(text, blanks, labels)
        extension = heading.startswith('Extension: ')
        heading = heading.removeprefix('Extension: ')
        labels[drawn:] = [(heading, words) for _, words in labels[drawn:]]
        tag = '<span class="tag">Extension: only if you want to</span>' if extension else ''
        bank = '' if heading.startswith('Try it: ') else word_bank(blanks[first:])  # the answers would give a skill practice away
        out.append(f'<div class="note{" ext" if extension else ""}"><h2>{tag}{md_line(heading)}</h2>{bank}{inner}</div>')
    if blanks:
        answers.append((f'Notes: {title}', '<ol class="blanks">' + ''.join(f'<li>{md_line(b)}</li>' for b in blanks) + '</ol>'))
    if worked:
        answers.append((f'Longer answers: {title}', ''.join(f'<p><b>{md_line(h)}:</b> {md_line(a)}</p>' for h, a in worked)))
    if labels:
        answers.append((f'Labels: {title}', ''.join(
            f'<p><b>{md_line(h)}:</b> ' + ', '.join(f'{i} {w}' for i, w in enumerate(words, 1)) + '</p>' for h, words in labels)))
    words = key_words(page)
    if only:
        words = [w for w in words if w in [o.strip() for o in only.split(',')]]
    if words:
        out.append('<h2 class="plain">Key words</h2><p class="hint">Write what each word means in your own words. '
                   'Then check the Key words table at the bottom of the website page.</p>'
                   '<table class="words"><tr><th>Word</th><th>In my own words</th><th>Example or quick sketch</th></tr>'
                   + ''.join(f'<tr><td><b>{md_line(w)}</b></td><td></td><td></td></tr>' for w in words) + '</table>')
    out.append('<div class="note keep"><h2>My summary</h2>'
               '<p><b>The big idea of this topic, in one or two sentences:</b></p>' + ruled(3)
               + '<p><b>Three things I need to remember:</b></p><div class="three">' + ''.join(
                   f'<div><b>{i}</b>{ruled(2)}</div>' for i in (1, 2, 3)) + '</div>'
               '<p><b>One thing I am still not sure about</b> (ask about it, or read that part again):</p>' + ruled(1) + '</div></section>')
    return '\n'.join(out)


def investigation_part(title, body, answers):
    blanks = []
    text, _, answer = body.partition('\nA: ')
    out = f'<section>{band("Investigation", title)}<div class="inv">{body_html(text, blanks)}</div></section>'
    if blanks:
        answers.append((f'Investigation: {title} (numbered gaps)', '<ol class="blanks">' + ''.join(f'<li>{md_line(b)}</li>' for b in blanks) + '</ol>'))
    if answer:
        answers.append((f'Investigation: {title} (analysis)', md(answer)))
    return out


def practice_part(wb, body, answers):
    groups = ('There are five levels, from Emerging to Mastery. ' if wb['own_check']
              else 'Each group matches one level of the topic rubric. ')
    out = ['<section>', band('Practice questions', wb['title'],
           f'The questions get harder as you go. {groups}'
           'You don\'t have to do them all. Start where you feel comfortable, then try the next level.'
           '')]
    n = 0
    found = []
    for level, text in split_on(body, '##'):
        if level not in LEVELS:
            sys.exit(f'{wb["name"]}: "{level}" is not a rubric level')
        found.append(level)
        first = n + 1
        block = []
        for ask, answer in questions(text):
            n += 1
            block.append(question_html(n, ask, answer))
            wb['answers'].append((n, answer))
        wb['ranges'][level] = (first, n)
        out.append(f'<h2 class="level l{LEVELS.index(level) + 1}">{level}</h2>' + '\n'.join(block))
    if found != LEVELS:
        sys.exit(f'{wb["name"]}: practice needs all five levels in order, found {found}')
    out.append('</section>')
    answers.append(('Practice questions', ''.join(
        f'<div class="ans"><b>{k}.</b><div>{md(a)}</div></div>' for k, a in wb['answers'])))
    return '\n'.join(out)


def self_check(wb):
    if wb['own_check']:
        levels = wb['levels']
        source = (('This is an extension workbook, so these' if wb.get('extension') else 'These')
                  + ' statements are only for you to check your own learning. They are not from a Stage 4 rubric.')
    else:
        levels = rubric_levels(wb['rubric'])
        source = 'These statements come from the topic rubric.'
    out = ['<section>', band('Self-check', 'Where am I now?',
           'Mark your practice questions first. Then tick the box that is true for you today.'),
           f'<p>{source} The level where <b>most</b> of the statements are true for you is where you are now. '
           'The next level is your next step.</p>']
    for level in LEVELS:
        a, b = wb['ranges'][level]
        out.append(f'<table class="check"><tr class="l{LEVELS.index(level) + 1}"><th>{level} <span>(questions {a} to {b})</span></th>'
                   '<th>Not yet</th><th>Nearly</th><th>Yes</th></tr>'
                   + ''.join(f'<tr><td>{md_line(s)}</td><td>☐</td><td>☐</td><td>☐</td></tr>' for s in levels[level]) + '</table>')
    out.append('<div class="note keep"><h2>My next step</h2><p>The level I am working at now: <span class="gap" style="width:50mm"></span></p>'
               '<p>One statement I want to be able to tick next, and what I will do to get there:</p>' + ruled(3) + '</div></section>')
    return '\n'.join(out)


def render(wb):
    wb['answers'], wb['ranges'] = [], {}
    answers, sections, contents = [], [], []
    for heading, body in wb['parts']:
        kind, _, rest = heading.partition(':')
        rest = rest.strip()
        if kind == 'Notes':
            sections.append(notes_part(rest, body, answers, wb.get('words', '')))
            contents.append(f'Notes: {page_title(rest)}')
        elif kind == 'Investigation':
            sections.append(investigation_part(rest, body, answers))
            contents.append(f'Investigation: {rest}')
        elif kind == 'Self-check':
            continue
        elif kind == 'Practice':
            sections.append(practice_part(wb, body, answers))
            sections.append(self_check(wb))
            contents += ['Practice questions, from Emerging to Mastery', 'Where am I now? Self-check' + ('' if wb['own_check'] else ' against the rubric')]
        else:
            sys.exit(f'{wb["name"]}: unknown part "{heading}"')
    contents.append('Answers')
    extra = f'<div class="extra"><b>Extension workbook</b><br>{html.escape(wb["extension"])}</div>' if wb.get('extension') else ''
    cover = f'''<section class="cover"><div class="cover-band"><div>Stage 4 Science · Student workbook</div>
<h1>{html.escape(wb["title"])}</h1><div>{html.escape(wb["outcome"])}</div></div>
<div class="who"><div>Name<span></span></div><div>Class<span></span></div><div>Teacher<span></span></div></div>{extra}
<h2 class="plain">How to use this workbook</h2>
<ol class="howto">
<li><b>Read, then write.</b> Read one part of the website page. Then fill in that part of your notes. If you get stuck, use the word bank.</li>
<li><b>Use your own words.</b> Notes you wrote yourself are easier to remember than notes you copied.</li>
<li><b>Try the practice questions.</b> Try each one without your notes first. If you get stuck, that shows you what to read again.</li>
<li><b>Mark your work.</b> The answers are at the back. Fix mistakes in a different colour.</li>
<li><b>Do the self-check.</b> It shows you which level you are at and what to do next.</li>
</ol>
<h2 class="plain">What is inside</h2><ul class="contents">{"".join(f"<li>{html.escape(c)}</li>" for c in contents)}</ul>
<p class="site">Website: <b>{SITE}</b></p><p class="hint">Some of the data in this workbook is made up for practice, so don't use it as evidence in a report.</p></section>'''
    back = '<section class="answers">' + band('Back of the book', 'Answers',
        'Your words can be different from these. Check that the main ideas match.') + ''.join(
        f'<h2 class="plain">{html.escape(t)}</h2>{b}' for t, b in answers) + '</section>'
    return (TEMPLATE.replace('%TITLE%', html.escape(wb['title'] + ' workbook'))
            .replace('%BODY%', '\n'.join([cover, *sections, back])))


TEMPLATE = r'''<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><title>%TITLE%</title><style>
@page { size: A4; margin: 14mm 14mm 16mm;
  @bottom-left { content: "%TITLE%"; font: 8pt Arial, sans-serif; color: #666; }
  @bottom-right { content: "Page " counter(page); font: 8pt Arial, sans-serif; color: #666; } }
@page :first { @bottom-left { content: none; } @bottom-right { content: none; } }
* { box-sizing: border-box; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
body { font: 11.5pt/1.5 Arial, Helvetica, sans-serif; color: #1a1a1a; margin: 0; }
section { break-before: page; } section.cover { break-before: auto; }
h1 { font-size: 21pt; line-height: 1.2; margin: 0; } h2 { font-size: 13pt; margin: 0 0 2mm; } h3 { font-size: 11pt; margin: 3mm 0 1mm; }
h2, h3 { break-after: avoid; } p { margin: 0 0 2mm; } p, li { orphans: 2; widows: 2; }
h2.plain { margin: 6mm 0 2mm; border-bottom: 1.5px solid #00796b; padding-bottom: 1mm; color: #004d40; }
.cover-band { background: #00796b; color: #fff; padding: 13mm 10mm 10mm; border-radius: 4mm; margin-bottom: 9mm; }
.cover-band h1 { font-size: 29pt; margin: 3mm 0; }
.who { display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 8mm; font-weight: bold; }
.who span { display: block; border-bottom: 1px solid #1a1a1a; height: 9mm; }
.extra { border: 1.5px solid #6a4fa3; background: #f3effa; border-radius: 2.5mm; padding: 3mm 5mm; margin-top: 7mm; }
.howto li { margin-bottom: 2mm; } .contents li { margin-bottom: 1mm; } .site { margin-top: 8mm; color: #444; }
.band { background: #e0f2f1; border-left: 3mm solid #00796b; border-radius: 2mm; padding: 4mm 6mm; margin-bottom: 5mm; }
.band p { margin: 1.5mm 0 0; } .kicker { font-size: 9.5pt; font-weight: bold; color: #00796b; }
p:has(+ .lines), ol:has(+ .lines), p:has(+ .box), p:has(+ .grid), p:has(+ table) { break-after: avoid; }
.bank { background: #fff8e1; border-radius: 1.5mm; padding: 1.5mm 3mm; font-size: 10.5pt; }
.hint { color: #444; font-size: 10pt; }
.note { border: 1.3px solid #00796b; border-radius: 2.5mm; padding: 0 4mm 3mm; margin-bottom: 5mm; break-inside: avoid; box-decoration-break: clone; -webkit-box-decoration-break: clone; }
.note > h2 { background: #eff8f7; margin: 0 -4mm 3mm; padding: 2mm 4mm; border-bottom: 1px solid #b2dfdb; border-radius: 2.5mm 2.5mm 0 0; }
.keep { break-inside: avoid; } .band + .note { break-inside: auto; }  .words tr:last-child { break-before: avoid; }
.ext { border-color: #6a4fa3; } .ext > h2 { background: #f3effa; border-color: #d3c7ea; } .tag { float: right; font-size: 9pt; color: #6a4fa3; padding-top: .8mm; }
.boxes { display: grid; gap: 3mm; margin: 2mm 0 3mm; break-inside: avoid; } .boxes .box { margin: 0; padding: 1.5mm 2mm; line-height: 1.3; }
.fig { margin: 2mm 0; break-inside: avoid; } .labels { display: grid; grid-template-columns: 1fr 1fr; column-gap: 8mm; margin-bottom: 2mm; break-inside: avoid; }
.labels > div { display: flex; gap: 2mm; align-items: flex-end; height: 11mm; } .labels b { width: 6mm; } .labels span { flex: 1; border-bottom: .8px solid #777; }
.ln { height: 10.5mm; border-bottom: .8px solid #9a9a9a; } .lines { margin-bottom: 3mm; break-inside: avoid; }
.gap i { position: absolute; left: 0; right: 0; border-top: 1px solid #1a1a1a; }
.gap { position: relative; display: inline-block; min-width: 30mm; border-bottom: 1px solid #1a1a1a; height: 8mm; vertical-align: baseline; }
.gap sup { font-size: 7pt; color: #666; line-height: 1; } td .gap { display: block; width: 100% !important; min-width: 0; min-height: 11mm; }
td .gap:not(:first-child) { margin-top: 1mm; }
table:has(.gap), table:has(td:empty) { table-layout: fixed; } table:has(.gap) th:first-child, table:has(td:empty) th:first-child { width: 22%; }
table:has(td:first-child > .gap):not(.wide + *) th:first-child, table:has(td:first-child:empty):not(.wide + *) th:first-child { width: auto !important; }
table:has(th:nth-child(6)):not(.wide + *) th:first-child { width: 17%; } p > .gap:not([style]), li > .gap:not([style]) { min-width: 45mm; }
.box, .grid { border: 1.3px dashed #777; border-radius: 2mm; margin: 2mm 0 3mm; padding: 2mm 3mm; font-size: 9.5pt; color: #444; break-inside: avoid; }
.grid { border: 1px solid #999; border-radius: 0; background: linear-gradient(#dcdcdc 1px, transparent 1px) 0 0/5mm 5mm, linear-gradient(90deg, #dcdcdc 1px, transparent 1px) 0 0/5mm 5mm; }
.grid span { background: #fff; padding: 0 1mm; }
table { border-collapse: collapse; width: 100%; overflow-wrap: break-word; margin: 2mm 0 4mm; font-size: 10.5pt; }
th, td { border: 1px solid #555; padding: 1.8mm 2.2mm; text-align: left; vertical-align: top; } th { background: #e0f2f1; }
tr { break-inside: avoid; } thead { display: table-header-group; } td:empty { height: 18mm; }
.tall + table { table-layout: fixed; } .tall + table td:empty { height: 24mm; } .tall + table th:first-child { width: 20%; }
.wide + table { table-layout: fixed; } .wide + table th:first-child { width: 50% !important; }
.words tr:first-child { break-after: avoid; } .words td, .words td:empty { height: 23mm; } .words td:first-child { width: 21%; } .words td:last-child { width: 29%; }
img { display: block; max-width: 100%; max-height: 82mm; margin: 2mm auto; break-inside: avoid; }
.three { display: grid; gap: 1mm; margin-bottom: 2mm; } .three > div { display: grid; grid-template-columns: 7mm 1fr; }
.qa { display: flex; gap: 2mm; margin-bottom: 4mm; break-inside: avoid; } .qnum { font-weight: bold; min-width: 8mm; } .qbody { flex: 1; min-width: 0; }
.qbody ul { list-style: none; padding-left: 3mm; } .qbody li { margin-bottom: 1mm; }
p:has(.gap), li:has(.gap) { line-height: 2.35; }
.level { padding: 1.8mm 4mm; border-radius: 1.5mm; margin: 6mm 0 3mm; }
.l1, .l1 th { background: #fdf3d7; } .l2, .l2 th { background: #fbe3cf; } .l3, .l3 th { background: #dcefe4; } .l4, .l4 th { background: #d8e8f6; } .l5, .l5 th { background: #e8dff3; }
.check { break-inside: avoid; margin: 0 0 2.5mm; font-size: 9.5pt; line-height: 1.3; } .check th span { font-weight: normal; }
.check td, .check th { padding: .9mm 2mm; } .check td:not(:first-child), .check th:not(:first-child) { width: 17mm; text-align: center; white-space: nowrap; }
.answers { font-size: 10pt; } .answers table { font-size: 9.5pt; } .blanks { columns: 3; column-gap: 8mm; } .blanks li { break-inside: avoid; }
.ans { display: flex; gap: 2mm; margin-bottom: 2mm; break-inside: avoid; } .ans > b { min-width: 7mm; } .ans > div { flex: 1; } .ans p { margin: 0 0 1mm; }
</style></head><body>
%BODY%
</body></html>'''


# ------------------------------------------------------------------ printing and linking
def find_browser():
    for p in (r'C:\Program Files\Google\Chrome\Application\chrome.exe',
              r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
              shutil.which('chrome') or '', shutil.which('msedge') or ''):
        if p and os.path.exists(p):
            return p
    sys.exit('No Chrome or Edge found')


def build(path):
    wb = read_workbook(path)
    page = BUILD / f'{wb["name"]}.html'
    page.write_text(render(wb), encoding='utf-8')
    pdf = OUT / f'{wb["name"]}.pdf'
    subprocess.run([find_browser(), '--headless=new', '--disable-gpu', '--no-pdf-header-footer',
                    f'--user-data-dir={BUILD / ("profile-" + wb["name"])}', f'--print-to-pdf={pdf}', page.as_uri()],
                   check=True, capture_output=True, timeout=180)
    print(f'{pdf.relative_to(ROOT)}  ({pdf.stat().st_size // 1024} KB, {len(wb["answers"])} practice questions)')
    return wb


def link_pages(wb):
    """The 'Workbook' box under 'Before you start' on each site page the workbook covers."""
    books = [read_workbook(p) for p in sorted(CONTENT.glob('*.md'))]
    for page in wb['pages']:
        path = DOCS / page
        text = path.read_text(encoding='utf-8')
        up = '../' * page.count('/')
        # A page can have more than one workbook, when it covers more than one rubric topic.
        mine = [b for b in books if page in b['pages']]
        rubric = f'practice questions at every level of the [rubric]({up}resources/rubrics.md), a self-check and answers.'
        if len(mine) == 1 and mine[0]['own_check']:
            title = f'{"Extension workbook" if mine[0].get("extension") else "Workbook"}: {mine[0]["title"]}'
            body = (f'    Make your own notes as you read. The [printable workbook (PDF)]({up}files/workbooks/{mine[0]["name"]}.pdf) '
                    'has note scaffolds, practice questions at five levels, a self-check and answers.')
        elif len(mine) == 1:
            title = f'Workbook: {mine[0]["title"]}'
            body = (f'    Make your own notes as you read. The [printable workbook (PDF)]({up}files/workbooks/{mine[0]["name"]}.pdf) '
                    f'has note scaffolds, {rubric}')
        else:
            title = 'Workbooks: ' + ' and '.join(b['title'] for b in mine)
            body = (f'    Make your own notes as you read. Each printable workbook has note scaffolds, {rubric}\n\n'
                    + '\n'.join(f'    - [{b["title"]} (PDF)]({up}files/workbooks/{b["name"]}.pdf)' for b in mine))
        block = f'{START}\n!!! abstract "{title}"\n{body}\n{END}'
        if START in text:
            text = re.sub(re.escape(START) + '.*?' + re.escape(END), lambda _: block, text, count=1, flags=re.S)
        else:
            m = re.search(r'^!!! info "Before you start"\n(?:    .*\n|\n(?=    ))+', text, re.M)
            # Pages with no "Before you start" box get the link above their first heading.
            at = m.end() if m else text.index('\n## ') + 1
            text = text[:at] + ('\n' if m else '') + block + '\n' + ('' if m else '\n') + text[at:]
        path.write_text(text, encoding='utf-8', newline='\n')


def write_list():
    """docs/resources/workbooks.md: every workbook, by branch."""
    books = [read_workbook(p) for p in sorted(CONTENT.glob('*.md'))]
    out = ['# Workbooks', '',
           '<!-- Written by workbooks/build.py. Edit the builder, not this page. -->', '',
           'Print a workbook, or download it and write on it on your device. Each one has:', '',
           '- **notes to finish**: sentences to complete, tables to fill in, diagrams to draw, and space for your own summary',
           '- **practice questions** at every level of the topic [rubric](rubrics.md), from Emerging to Mastery',
           '- **a self-check**, so you can see where you are now and what to do next',
           '- **answers** at the back.', '']
    for branch in BRANCHES:
        here = [(b, next((p for p in b['pages'] if p.startswith(branch + '/')), None)) for b in books]
        mine = [(b, p) for b, p in here if p and not b.get('extension')]
        if not mine:
            continue
        order = re.findall(r'\]\(([a-z0-9-]+\.md)\)', (DOCS / branch / 'index.md').read_text(encoding='utf-8'))
        mine.sort(key=lambda m: order.index(m[1].split('/')[1]))
        out += [f'## {branch.replace("-", " ").capitalize()}', '', '| Workbook | Goes with |', '| --- | --- |']
        for b, _ in mine:
            pages = ', '.join(f'[{page_title(p)}](../{p})' for p in b['pages'])
            out.append(f'| [{b["title"]} (PDF)](../files/workbooks/{b["name"]}.pdf) | {pages} |')
        out.append('')
    out += ['## Extension', '',
            'These topics go beyond Stage 4, so they have no Stage 4 rubric of their own. You don\'t have to do them for Year 7 or 8 Science, '
            'but they will help you get ready for Stage 5 (Years 9 and 10).', '',
            '| Workbook | Goes with | How it fits |', '| --- | --- | --- |']
    for b in books:
        if b.get('extension'):
            pages = ', '.join(f'[{page_title(p)}](../{p})' for p in b['pages'])
            out.append(f'| [{b["title"]} (PDF)](../files/workbooks/{b["name"]}.pdf) | {pages} | {b["extension"]} |')
    out.append('')
    (DOCS / 'resources' / 'workbooks.md').write_text('\n'.join(out), encoding='utf-8', newline='\n')


def main(names):
    paths = [CONTENT / f'{n}.md' for n in names] or sorted(CONTENT.glob('*.md'))
    BUILD.mkdir(parents=True, exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(3) as pool:
        for wb in pool.map(build, paths):
            link_pages(wb)
    write_list()


if __name__ == '__main__':
    main(sys.argv[1:])
