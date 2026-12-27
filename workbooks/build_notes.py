"""Build the note booklets (PDF): one for each sub page of the site, for students to make their own notes in.

Usage (from the repo root):
    venv\\Scripts\\python.exe workbooks/build_notes.py              # every booklet
    venv\\Scripts\\python.exe workbooks/build_notes.py cells        # just one
    ... --out some/folder                                       # print them somewhere else

Each booklet is written in workbooks/notes/<name>.md (format: workbooks/README.md). The builder adds the word banks,
key words tables, the investigation and practice questions from the topic workbooks, the summary page, the self-check and the answers. A small script in the page
sets out the A4 pages: it turns empty space into bigger drawing boxes or lines for the student's own notes.

DRAFT: these PDFs go to workbooks/build/notes/, which is not part of the site.
"""
import html
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import build as wb
from notes_figures import FIGURES

SOURCE = wb.ROOT / 'workbooks' / 'notes'
OUT = wb.BUILD / 'notes'


def read(path):
    text = path.read_text(encoding='utf-8')
    m = re.match(r'---\n(.*?)\n---\n', text, re.S)
    book = {'name': path.stem}
    for line in m.group(1).split('\n'):
        key, _, value = line.partition(':')
        book[key.strip()] = value.strip()
    book['parts'] = wb.split_on(text[m.end():], '#')
    return book


def test_yourself(page):
    """[(level, question, answer)] from the page's Test yourself section."""
    text = (wb.DOCS / page).read_text(encoding='utf-8')
    body = text.split('\n## Test yourself')[1].split('\n## ')[0]
    out = []
    for q in re.split(r'^\d+\. ', body, flags=re.M)[1:]:
        ask, _, answer = q.partition('??? success')
        level, rest = re.match(r'\*\*(.+?)\.\*\* (.+)', ask.strip(), re.S).groups()
        answer = re.sub(r'^ {8}', '', answer.split('\n', 1)[1], flags=re.M).strip()
        out.append((level, re.sub(r'^ {4}', '', rest, flags=re.M).strip(), re.split(r'\n\n(?=\S)', answer)[0] if '!!!' in answer else answer))
    return out


class Booklet:
    def __init__(self, book):
        self.book, self.blocks, self.answers, self.parts, self.words_used = book, [], [], [], []

    # -------------------------------------------------------------- pieces
    def add(self, inner, kind='', part=None):
        """One block. The page script never splits a block over two pages."""
        self.blocks.append(f'<div class="block {kind}"' + (f' data-part="{html.escape(part)}"' if part else '') + f'>{inner}</div>')

    def figure(self, name, width, blanks):
        """A numbered picture, with a line for each label (unless its answers are asked for some other way)."""
        draw, labels = FIGURES[name]
        svg = re.sub(r'<svg ', f'<svg style="width:{width}mm;height:auto;display:block;margin:0 auto" ', draw().strip(), count=1)
        # ids must not clash when a booklet has several pictures
        svg = re.sub(r'\bid="', f'id="{name}-', svg)
        svg = re.sub(r'url\(#', f'url(#{name}-', svg)
        svg = re.sub(r'href="#', f'href="#{name}-', svg)
        # each picture's own class styles must stay inside that picture
        svg = re.sub(r'<style>(.*?)</style>', lambda m: '<style>' + re.sub(r'(^|\})\s*([^{}@]+)\{', lambda r: r.group(1) + ','.join(
            f'.fig-{name} {s.strip()}' for s in r.group(2).split(',')) + '{', m.group(1)) + '</style>', svg, flags=re.S)
        out = f'<div class="fig fig-{name}">{svg}</div>'
        if labels:
            self.answers.append((self.where + ': labels', ' &nbsp; '.join(f'<b>{i}</b> {w}' for i, w in enumerate(labels, 1))))
            out = ('<p class="bank"><b>Labels to use:</b> ' + ' &nbsp;·&nbsp; '.join(sorted(labels, key=str.lower)) + '</p>' + out
                   + '<div class="labels">' + ''.join(f'<div><b>{i}</b><span></span></div>' for i in range(1, len(labels) + 1)) + '</div>')
        return out

    def body(self, text, blanks):
        """Markdown, plus the directives in the README."""
        out, chunk = [], []

        def flush():
            if ''.join(chunk).strip():
                out.append(wb.body_html('\n'.join(chunk), blanks))
            chunk.clear()
        for line in text.split('\n'):
            s = line.strip()
            m = re.match(r'^\{(label|boxes|fix|own|picture) ?(.*)\}$', s)
            if not m:
                chunk.append(line)
                continue
            flush()
            kind, rest = m.groups()
            if kind == 'label':
                name, width = rest.split()
                out.append(self.figure(name, width, blanks))
            elif kind == 'picture':
                name, width = rest.split()
                out.append(f'<img src="{(wb.DOCS / "images" / name).as_uri()}" alt="" style="width:{width}mm;max-height:none">')
            elif kind == 'boxes':
                tall, caps = rest.split(':', 1)
                caps = [c.strip() for c in caps.split('|')]
                cols = len(caps) if len(caps) < 4 else 3 if len(caps) % 3 == 0 else 2
                out.append(f'<div class="boxes" style="grid-template-columns:repeat({cols},1fr)">' + ''.join(
                    f'<div class="box" style="height:{tall}mm"><span>{"✎ " if c else ""}{wb.md_line(c)}</span></div>' for c in caps) + '</div>')
            elif kind == 'fix':
                wrong, answer = rest.split('=>')
                self.answers.append((self.where + ': fix the mix-up', wb.md_line(answer.strip())))
                out.append(f'<div class="fix"><p><b>Fix the mix-up.</b> Someone wrote: “{wb.md_line(wrong.strip())}” Write it correctly.</p>{wb.ruled(2)}</div>')
            elif kind == 'own':
                n, _, cap = rest.partition(':')
                out.append(f'<p class="own"><b>In my own words:</b> {wb.md_line(cap.strip())}</p>{wb.ruled(int(n))}')
        flush()
        return '\n'.join(out)

    def key_words(self, words, table):
        rows = []
        for w in words:
            if w not in table:
                sys.exit(f'{self.book["name"]}: "{w}" is not in the Key words table of {self.book["page"]}')
            self.words_used.append(w)
            rows.append(f'<div class="wrow"><div><b>{wb.md_line(w)}</b></div><div></div><div></div></div>')
        head = ('<h2 class="plain">Key words</h2><p class="hint">Write what each word means in your own words. Add an example or a quick sketch. '
                'Then check the Key words table at the bottom of the website page.</p>'
                '<div class="wrow whead"><div>Word</div><div>In my own words</div><div>Example or sketch</div></div>')
        self.add(head + ''.join(rows[:3]), 'tight')
        for r in rows[3:]:
            self.add(r, 'tight')

    # -------------------------------------------------------------- the booklet
    def part(self, n, total, heading, body, table):
        book = self.book
        words = re.search(r'^\{words: (.+)\}\n?', body, re.M)
        if words:
            body = body.replace(words.group(0), '')
        intro, _, rest = ('\n' + body).partition('\n## ')
        goals = re.findall(r'^- (.+)$', intro, re.M)
        lead = re.sub(r'^- .+$', '', intro, flags=re.M).strip()
        extension = heading.startswith('Extension: ')
        name = heading.removeprefix('Extension: ')
        self.parts.append(heading)
        banner = wb.band(f'Part {n} of {total}' + (' · Extension (you can skip this)' if extension else ''), name, wb.md_line(lead) if lead else '')
        if goals:
            banner += ('<div class="goals"><b>When I finish this part, I can…</b>' + ''.join(f'<div>☐ {wb.md_line(g)}</div>' for g in goals) + '</div>')
        notes = wb.split_on('## ' + rest, '##')
        first = True
        checks = []
        for title, text in notes:
            if title == 'Quick check':
                checks = wb.questions(text)
                continue
            ext = title.startswith('Extension: ')
            title = title.removeprefix('Extension: ')
            self.where = f'Part {n}, {title}'
            blanks = []
            inner = self.body(text.strip(), blanks)
            box = (f'<div class="note{" ext" if ext or extension else ""}"><h2>{wb.md_line(title)}'
                   + ('<span class="tag">Extension: only if you want to</span>' if ext else '') + f'</h2>{wb.word_bank(blanks)}{inner}</div>')
            if blanks:
                self.answers.append((self.where, ' &nbsp; '.join(f'<b>{i}</b> {wb.md_line(b)}' for i, b in enumerate(blanks, 1))))
            self.add((banner if first else '') + box, 'newpage' if first else '', f'Part {n}: {name}' if first else None)
            first = False
        if words:
            self.key_words([w.strip() for w in words.group(1).split(',')], table)
        if checks:
            head = '<h2 class="plain">Quick check</h2><p class="hint">Try these without looking at your notes. The answers are at the back.</p>'
            for i, (ask, answer) in enumerate(checks, 1):
                self.add((head if i == 1 else '') + wb.question_html(i, ask, answer), 'tight')
                self.answers.append((f'Part {n}, Quick check {i}', wb.md_line(answer)))
        self.add('<div class="done"><b>How did that part go?</b><span>☐ I get it</span><span>☐ Nearly there</span><span>☐ I need to read it again</span></div>')

    def investigation(self, name):
        """The investigation from a topic workbook, or from this booklet's own '# Investigation: ...' part."""
        parts = self.own_parts if name == 'own' else dict(wb.read_workbook(wb.CONTENT / f'{name}.md')['parts'])
        heading = next(h for h in parts if h.startswith('Investigation: '))
        title = heading.partition(': ')[2]
        text, _, answer = parts[heading].partition('\nA: ')
        method, _, analysis = text.partition('### Thinking about the results')
        blanks = []
        self.parts.append(f'Investigation: {title}')
        self.add(wb.band('Investigation', title) + f'<div class="inv" style="margin-top:4mm">{wb.body_html(method, blanks)}</div>', 'newpage', f'Investigation: {title}')
        self.add(f'<div class="inv"><h3>Thinking about the results</h3>{wb.body_html(analysis, blanks)}</div>')
        if blanks:
            self.answers.append(('Investigation: gaps', ' &nbsp; '.join(f'<b>{i}</b> {wb.md_line(b)}' for i, b in enumerate(blanks, 1))))
        self.answers.append(('Investigation: thinking about the results', wb.md(answer)))

    def practice(self):
        """Questions picked from the topic workbooks (practice: name 1 2 3), and with test: yes the ones from the site page."""
        found = []
        name, *numbers = self.book['practice'].split()
        source = dict(wb.read_workbook(wb.CONTENT / f'{name}.md')['parts'])['Practice']
        k = 0
        for level, text in wb.split_on(source, '##'):
            for ask, answer in wb.questions(text):
                k += 1
                if numbers == ['all'] or str(k) in numbers:
                    found.append((level, ask, answer))
        if self.book.get('test') == 'yes':
            found += [(level, ask, answer) for level, ask, answer in test_yourself(self.book['page'])]
        found.sort(key=lambda q: wb.LEVELS.index(q[0]))
        self.parts.append('Practice questions')
        head = wb.band('Practice', 'Practice questions', 'They get harder as you go, and you don\'t have to do them all. Start where you feel comfortable, then try the next level.')
        last = None
        self.ranges = {}
        for i, (level, ask, answer) in enumerate(found, 1):
            q = wb.question_html(i, ask, answer)
            if level != last:
                q = f'<h2 class="level l{wb.LEVELS.index(level) + 1}">{level}</h2>' + q
            self.add((head if i == 1 else '') + q, 'newpage' if i == 1 else 'tight', 'Practice questions' if i == 1 else None)
            self.ranges[level] = (self.ranges.get(level, (i,))[0], i)
            self.answers.append((f'Practice {i}', wb.md(answer)))
            last = level

    def self_check(self):
        book = self.book
        if book.get('extension'):
            levels = wb.read_workbook(wb.CONTENT / f'{book["practice"].split()[0]}.md')['levels']
            source = 'This topic is extension, so these statements are only for you. They are not from a Stage 4 rubric.'
        else:
            levels = wb.rubric_levels(book['rubric'])
            source = 'These statements come from the topic rubric.' + (f' {book["rubricnote"]}' if book.get('rubricnote') else '')
        self.parts.append('Where am I now?')
        self.add(wb.band('Self-check', 'Where am I now?', 'Mark your practice questions first. Then tick the box that is true for you today.')
                 + f'<p style="margin:4mm 0 0">{source} The level where <b>most</b> of the statements are true for you is where you are now. The next level is your next step.</p>',
                 'newpage', 'Where am I now?')
        for level in wb.LEVELS:
            self.add(f'<table class="check"><tr class="l{wb.LEVELS.index(level) + 1}"><th>{level}</th><th>Not yet</th><th>Nearly</th><th>Yes</th></tr>'
                     + ''.join(f'<tr><td>{wb.md_line(t)}</td><td>☐</td><td>☐</td><td>☐</td></tr>' for t in levels[level]) + '</table>', 'tight')
        self.add('<div class="note"><h2>My next step</h2><p>One statement I want to tick next, and what I will do to get there:</p>' + wb.ruled(3) + '</div>')

    def render(self):
        book, page = self.book, self.book['page']
        table = wb.key_words(page)
        self.own_parts = {h: b for h, b in book['parts'] if h.startswith('Investigation: ')}
        book['parts'] = [(h, b) for h, b in book['parts'] if h not in self.own_parts]
        total = len(book['parts'])
        for n, (heading, body) in enumerate(book['parts'], 1):
            self.part(n, total, heading, body, table)

        self.parts.append('My summary')
        self.add(wb.band('Finish', 'My summary', 'Do this page last. It is the page to read before a test.')
                 + '<div class="note"><h2>The big idea</h2><p>If a friend asked what this topic is about, I would say…</p>' + wb.ruled(4)
                 + '</div>', 'newpage', 'My summary')
        self.add('<div class="note"><h2>Five things I need to remember</h2><div class="three">' + ''.join(
            f'<div><b>{i}</b>{wb.ruled(1)}</div>' for i in range(1, 6)) + '</div></div>')
        self.add('<div class="note"><h2>My mind map</h2><div class="box" style="height:70mm"><span>✎ Put the topic in the middle. '
                 'Add a branch for each part of this booklet, with a few key words and tiny sketches.</span></div></div>')
        self.add('<div class="note"><h2>Still not sure about…</h2><p>Ask your teacher, or read that part again.</p>' + wb.ruled(2) + '</div>')

        if book.get('investigation'):
            self.investigation(book['investigation'])
        self.practice()
        self.self_check()
        self.parts.append('Answers')

        self.add(wb.band('Back of the booklet', 'Answers', 'Your words can be different from these. Check that the main ideas match. '
                         'If there is no answer here, it was asking for your own idea.'), 'newpage nofill', 'Answers')
        for where, text in self.answers:
            self.add(f'<div class="ansline"><b>{html.escape(where)}</b><div>{text}</div></div>', 'tight')

        rows = ''.join(f'<tr><td>{html.escape(p)}</td><td class="pg" data-for="{i}"></td><td></td><td>☐</td></tr>' for i, p in enumerate(self.parts))
        extra = f'<div class="extra"><b>Extension booklet</b><br>{html.escape(book["extension"])}</div>' if book.get('extension') else ''
        cover = f'''<div class="block nofill cover"><div class="cover-band"><div>Stage 4 Science · Note booklet</div><h1>{html.escape(book["title"])}</h1>
<div>{html.escape(book["outcome"])}</div></div>
<div class="who"><div>Name<span></span></div><div>Class<span></span></div><div>Teacher<span></span></div></div>{extra}
<h2 class="plain">How to use this booklet</h2><ol class="howto">
<li><b>Read, then write.</b> Read one part of the website page. Then fill in that part here. Use the word banks if you get stuck.</li>
<li><b>Use your own words.</b> Short notes are fine. Notes you make yourself are easier to remember than notes you copy.</li>
<li><b>Draw it.</b> Use a pencil and make your drawings big. Label the parts that matter.</li>
<li><b>Jump around.</b> Each part starts on a new page, so you can do them in any order.</li>
<li><b>Skip the purple boxes if you like.</b> They are extension. Everyone else should finish the green ones first.</li></ol>
<table class="track"><tr><th>Part</th><th>Page</th><th>Date I did it</th><th>Done</th></tr>{rows}</table>
<p class="site">Website page: <b>{wb.SITE}/{page[:-3]}/</b></p></div>'''
        cover = cover.replace('Skip the purple boxes if you like.</b> They are extension. Everyone else should finish the green ones first.',
                              'Purple means extension.</b> Finish the green boxes first. Then try the purple ones if you want more.')
        if '"note ext"' not in ''.join(self.blocks):
            cover = re.sub(r'\n<li><b>Purple means.*?</li>', '', cover)
        if book.get('extension'):
            cover = re.sub(r'\n<li><b>Purple means.*?</li>', '', cover)
        css = re.search(r'<style>(.*?)</style>', wb.TEMPLATE, re.S).group(1)
        css = re.sub(r'@page \{.*?\} \}\n@page :first.*?\} \}\n', '', css, flags=re.S)
        return (PAGE.replace('%TITLE%', html.escape(book['title'])).replace('%CSS%', css).replace('%BLOCKS%', cover + '\n'.join(self.blocks)))


PAGE = r'''<!doctype html><html lang="en-AU"><head><meta charset="utf-8"><title>%TITLE% note booklet</title><style>
%CSS%
@page { size: A4; margin: 0; }
.page { width: 210mm; height: 296.8mm; position: relative; overflow: hidden; break-after: page; }
.page:last-child { break-after: auto; }
.inner { position: absolute; left: 14mm; right: 14mm; top: 13mm; height: 267mm; }
.foot { position: absolute; left: 14mm; right: 14mm; bottom: 7mm; display: flex; justify-content: space-between; font-size: 8.5pt; color: #555; }
.block { padding-bottom: 5mm; display: flow-root; } .block.tight { padding-bottom: 0; } #flow { width: 182mm; }
.block > .note, .block > .band, .block > .qa { margin-bottom: 0; } .block > .band + .note, .goals + .note { margin-top: 5mm; }
.note { break-inside: auto; } .note > *:last-child { margin-bottom: 1mm; }
.goals { font-size: 10.5pt; margin: 3.5mm 0 0; padding-left: 9mm; } .goals div { margin-top: .6mm; }
.ext { border-color: #6a4fa3; } .ext > h2 { background: #f3effa; border-color: #d3c7ea; }
.tag { float: right; font-size: 9pt; font-weight: bold; color: #6a4fa3; padding-top: .8mm; }
.fix { background: #fdf1ee; border-radius: 1.5mm; padding: 2mm 3mm 1mm; margin: 2mm 0; } .own { margin-top: 2mm; }
.boxes { display: grid; gap: 3mm; margin: 2mm 0 3mm; } .boxes .box { margin: 0; padding: 1.5mm 2mm; line-height: 1.3; }
.box { color: #333; }
.fig { margin: 2mm 0; } .labels { display: grid; grid-template-columns: 1fr 1fr; column-gap: 8mm; grid-auto-flow: row; margin-bottom: 2mm; }
.labels > div { display: flex; gap: 2mm; align-items: flex-end; height: 8.5mm; } .labels b { width: 6mm; } .labels span { flex: 1; border-bottom: .8px solid #777; }
.wrow { display: grid; grid-template-columns: 24% 46% 30%; font-size: 10.5pt; } .wrow > div { border: 1px solid #555; border-width: 0 1px 1px 0; padding: 1.8mm 2.2mm; min-height: 15mm; }
.wrow > div:first-child { border-left-width: 1px; } .whead > div { min-height: 0; background: #e0f2f1; font-weight: bold; border-top-width: 1px; }
.done { display: flex; gap: 7mm; align-items: center; border-top: 1.3px solid #00796b; padding-top: 2.5mm; margin-top: 3mm; font-size: 10.5pt; }
.fill { border: 1.3px dashed #9cc9c4; border-radius: 2.5mm; padding: 2mm 4mm 0; color: #00695c; font-size: 10pt; overflow: hidden; }
.level { margin: 0 0 2mm; } .ansline { display: grid; grid-template-columns: 48mm 1fr; gap: 3mm; font-size: 9.5pt; line-height: 1.4; padding: 1mm 0; border-bottom: .6px solid #ccc; }
.ansline p { margin: 0; } .ansline ul, .ansline ol { margin: 0; padding-left: 5mm; }
.track { font-size: 10pt; margin-top: 4mm; } .track td, .track th { padding: 1.1mm 2.2mm; } .track td:empty { height: 0; }
.track td:nth-child(2), .track th:nth-child(2) { width: 16mm; text-align: center; } .track td:nth-child(3), .track th:nth-child(3) { width: 40mm; }
.track td:nth-child(4), .track th:nth-child(4) { width: 16mm; text-align: center; } .cover-band { padding: 9mm 10mm 8mm; margin-bottom: 6mm; } .site { margin-top: 4mm; }
.extra { margin-top: 5mm; } .howto { margin: 0; } .howto li { margin-bottom: 1mm; } h2.plain { margin: 5mm 0 2mm; }
.block > h2.plain:first-child { margin-top: 2mm; }
td:empty { height: 12mm; } .check td:empty { height: auto; }
td .gap sup { position: relative; top: -1mm; }
table td { height: var(--row, auto); } .three > div { align-items: end; } .three b { padding-bottom: 3mm; }
</style></head><body><div id="flow">%BLOCKS%</div><script>
// Set out the A4 pages. A block is never split. Empty space goes to drawing boxes first, then to lines for the student's own notes.
window.addEventListener('load', () => document.fonts.ready.then(() => {
  const mm = (() => { const d = document.createElement('div'); d.style.height = '100mm'; document.body.append(d); const h = d.offsetHeight / 100; d.remove(); return h; })();
  const H = 267 * mm, flow = document.getElementById('flow'), pages = [], starts = [];
  let page = null, used = 0, part = '';
  const open = () => { const p = document.createElement('div'); p.className = 'page'; p.innerHTML = '<div class="inner"></div><div class="foot"><span></span><span></span></div>'; document.body.append(p); pages.push(p); page = p.firstChild; used = 0; };
  const close = nofill => {
    if (!page || nofill) return;
    let left = H - used; const boxes = [...page.querySelectorAll('.box')].filter(b => !b.closest('.boxes')), rows = [...page.querySelectorAll('.boxes')];
    const n = boxes.length + rows.length;
    if (n && left > 4 * mm) { const extra = Math.min(left - 2 * mm, 45 * mm * n) / n; boxes.concat(...rows.map(r => [...r.children])).forEach(b => { const g = b.closest('.boxes'); b.style.height = b.offsetHeight + (g ? extra / Math.ceil(g.children.length / getComputedStyle(g).gridTemplateColumns.split(' ').length) : extra) + 'px'; }); left -= extra * n; }
    if (left > 26 * mm) { const f = document.createElement('div'); f.className = 'fill'; f.style.height = left - 2 * mm + 'px'; f.innerHTML = 'Space for more of my own notes or sketches' + '<div class="ln"></div>'.repeat(Math.floor((left / mm - 11) / 9.6)); page.append(f); }
  };
  let nofill = true;
  [...flow.children].forEach(b => {
    const h = b.getBoundingClientRect().height, pad = b.classList.contains('tight') ? 0 : 5 * mm;
    if (!page || b.classList.contains('newpage') || used + h - pad > H + 1) { close(nofill); open(); }
    if (h - pad > H + 1) console.log('TOO TALL: ' + b.textContent.slice(0, 60) + ' ' + Math.round(h / mm) + 'mm');
    nofill = b.classList.contains('nofill') || (nofill && !b.classList.contains('newpage'));
    if (b.dataset.part) { part = b.dataset.part; starts.push(pages.length); }
    pages[pages.length - 1].querySelector('.foot span').textContent = '%TITLE% notes' + (part ? ' · ' + part : '');
    page.append(b); used += h;
  });
  close(nofill); flow.remove();
  pages.forEach((p, i) => { p.querySelector('.foot span:last-child').textContent = i ? 'Page ' + (i + 1) : ''; });
  document.querySelectorAll('.pg').forEach(t => { t.textContent = starts[+t.dataset.for]; });
}));
</script></body></html>'''


def build(path, out):
    book = read(path)
    page = OUT / f'{book["name"]}.html'
    page.write_text(Booklet(book).render(), encoding='utf-8')
    pdf = (out / f'{book["name"]}.pdf').resolve()
    log = subprocess.run([wb.find_browser(), '--headless=new', '--disable-gpu', '--no-pdf-header-footer', '--enable-logging=stderr', '--v=0',
                          f'--user-data-dir={OUT / ("profile-" + book["name"])}', '--virtual-time-budget=5000', f'--print-to-pdf={pdf}', page.as_uri()],
                         check=True, capture_output=True, timeout=180).stderr.decode(errors='replace')
    tall = re.findall(r'TOO TALL: [^"]+', log)
    if tall:
        sys.exit(f'{book["name"]}: this does not fit on one page, so split it: {tall}')
    print(f'{pdf}  ({pdf.stat().st_size // 1024} KB)')


def main(args):
    out = OUT
    if '--out' in args:
        i = args.index('--out')
        out = Path(args[i + 1])
        args = args[:i] + args[i + 2:]
    OUT.mkdir(parents=True, exist_ok=True)
    out.mkdir(parents=True, exist_ok=True)
    paths = [SOURCE / f'{n}.md' for n in args] or sorted(SOURCE.glob('*.md'))
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(lambda p: build(p, out), paths))


if __name__ == '__main__':
    main(sys.argv[1:])
