"""Unlabelled diagrams for the workbooks: the same pictures as the site, with numbers in place of the labels.

FIGURES maps a name to (function that returns the SVG, list of answers in number order).
Most take a picture from docs/images/ and swap its label text for numbers. The rest are drawn here.
"""
import html
import math
import re
from pathlib import Path

IMAGES = Path(__file__).resolve().parent.parent / 'docs' / 'images'
FONT = 'font-family="Arial, Helvetica, sans-serif"'

DARKER = {'#eceff1': '#1a1a1a', '#b0bec5': '#455a64', '#ffe082': '#8a5a00', '#ffcc80': '#8a5a00', '#90caf9': '#1565c0'}  # light text, for a pale background


def marker(n, x, y, r):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="#fff" stroke="#1a1a1a" stroke-width="{r / 8:g}"/>'
            f'<text x="{x:g}" y="{y + r * .38:g}" text-anchor="middle" style="text-anchor:middle" {FONT} font-size="{r * 1.1:g}" '
            f'font-weight="700" fill="#1a1a1a">{n}</text>')


def swap(path, labels=None, r=15, drop=(), height=0, light=False):
    """The site's SVG with label text swapped for numbers.

    labels: {number: [(text, dx, dy), ...]}. The number is drawn at the text's own position, moved by dx, dy.
    drop: text to remove (a picture's title, hints that give the answer away). 'text@x' picks out one of several.
    height: crop the bottom of the picture to this height. light: swap a night-sky background for a pale one, to save ink.
    """
    def run():
        svg = (IMAGES / path).read_text(encoding='utf-8')
        svg = re.sub(r'<title.*?</title>|<desc.*?</desc>|<\?xml.*?\?>', '', svg, flags=re.S)
        find = {t[0]: (n, t[1], t[2]) for n, ts in (labels or {}).items() for t in ts}
        used = set()

        def one(m):
            tag, inner = m.group(1), html.unescape(re.sub(r'<[^>]+>', '', m.group(2))).strip()
            x, y = (float(re.search(rf'\b{a}="([-\d.]+)"', tag).group(1)) for a in 'xy')
            for key in (inner, f'{inner}@{x:g}'):
                if key in find:
                    used.add(key)
                    n, dx, dy = find[key]
                    return marker(n, x + dx, y - r * .4 + dy, r)
                if key in drop:
                    used.add(key)
                    return ''
            return m.group(0)
        svg = re.sub(r'(<text[^>]*>)(.*?)</text>', one, svg, flags=re.S)
        missing = (set(find) | set(drop)) - used
        if missing:
            raise SystemExit(f'{path}: label text not found: {sorted(missing)}')
        if light:
            svg = re.sub(r'<path d="M\d+ 70V310"[^>]*/>', '', svg.replace('#0d1b2a', '#eef2f6'))  # thin guide lines hidden by the dark sky
            svg = re.sub(r'<text .*?</text>', lambda m: re.sub('|'.join(DARKER), lambda c: DARKER[c.group()], m.group()), svg, flags=re.S)
            svg = re.sub(r'(r="[58]" fill="#fff")', r'\1 stroke="#455a64" stroke-width="2"', svg)
        if height:
            svg = re.sub(r'viewBox="0 0 (\d+) \d+" width="\d+" height="\d+"', rf'viewBox="0 0 \1 {height}"', svg, count=1)
        return svg
    return run


# ------------------------------------------------------------------ drawn here
def smooth(p, n=8):
    out = []
    for i in range(len(p) - 1):
        a, b, d, e = p[max(0, i - 1)], p[i], p[i + 1], p[min(len(p) - 1, i + 2)]
        for k in range(n):
            t = k / n
            out.append(tuple(.5 * (2 * b[j] + (d[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * d[j] - e[j]) * t * t
                                   + (3 * b[j] - a[j] - 3 * d[j] + e[j]) * t ** 3) for j in (0, 1)))
    return out + [p[-1]]


def line(pts, col, w, cap='round'):
    d = 'M' + ' L'.join(f'{x:.1f} {y:.1f}' for x, y in pts)
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="{cap}" stroke-linejoin="round"/>'


def tube(pts, w, col, edge):
    return line(pts, edge, w + 5) + line(pts, col, w)


def shape(d, fill, edge, w=3):
    return f'<path d="{d}" fill="{fill}" stroke="{edge}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>'


def pointers(marks, r=15):
    return ''.join(line([(x, y), (u, v)], '#1a1a1a', 1.6) + f'<circle cx="{u}" cy="{v}" r="3.5" fill="#1a1a1a"/>' + marker(n, x, y, r)
                   for n, x, y, u, v in marks)


def digestive():
    """The same simplified body as the Digestion Lab."""
    body = ('M168 60 Q172 14 226 12 Q286 14 288 72 Q288 108 270 128 L270 156 Q276 172 318 182 Q376 196 384 246 L392 420 Q394 452 376 452 '
            'L366 452 L352 300 L350 420 Q356 520 366 640 L84 640 Q94 520 98 420 L96 300 L82 452 L72 452 Q54 452 56 420 L64 246 Q72 196 130 182 '
            'Q190 172 196 158 L196 150 Q178 154 172 146 Q168 138 172 130 L166 126 L172 118 L166 112 Q168 106 168 102 L154 96 Q152 92 168 72 Z')
    oeso = smooth([(226, 116), (240, 136), (240, 180), (241, 236), (252, 272)])
    duo = smooth([(216, 346), (190, 352), (184, 380), (200, 400), (236, 396), (262, 408)])
    small = smooth([(262, 408), (276, 424), (220, 430), (178, 432), (172, 450), (222, 455), (276, 454), (284, 472), (230, 478), (178, 477),
                    (172, 495), (222, 500), (274, 499), (280, 516), (226, 524), (184, 522), (152, 520)])
    large = smooth([(150, 528), (142, 512), (138, 460), (138, 408), (158, 394), (220, 404), (288, 394), (312, 390), (320, 416), (318, 470),
                    (314, 520), (286, 550), (248, 548), (226, 562)])
    rectum = smooth([(226, 562), (220, 578), (222, 596)])
    out = shape(body, '#eef3f6', '#90a4ae', 2.5)
    out += '<ellipse cx="206" cy="74" rx="6" ry="5" fill="#546e7a"/>'
    out += shape('M174 116 Q198 98 228 110 Q234 122 224 130 Q196 134 176 122 Z', '#e58a90', '#a8434f')
    out += tube(oeso, 13, '#f0b3a2', '#9c4a3d')
    out += shape('M116 262 Q122 240 180 240 Q250 240 276 258 Q250 276 226 292 Q200 312 178 322 Q146 338 126 334 Q110 308 116 262 Z', '#c98a73', '#7c3626')
    out += shape('M206 374 Q220 356 250 362 Q284 366 306 348 Q316 350 308 362 Q286 382 250 380 Q222 390 206 374 Z', '#f6d588', '#a87a26')
    out += shape('M246 266 Q262 246 290 254 Q318 268 312 306 Q304 346 256 362 Q226 366 208 358 L208 338 Q232 340 246 328 Q262 312 254 288 Z', '#f3aca0', '#a4473c')
    out += shape('M166 318 Q182 314 188 332 Q190 350 176 352 Q162 346 162 330 Z', '#7cc98a', '#24693a')
    out += tube(duo, 15, '#f9cdbb', '#a5543c') + tube(small, 15, '#f9cdbb', '#a5543c') + tube(large, 26, '#b9d3a8', '#41663a')
    out += tube(rectum, 23, '#9fc4b3', '#355c4c') + line([(222, 596), (222, 612)], '#355c4c', 14)
    marks = [(1, 30, 118, 190, 118), (2, 420, 190, 241, 190), (3, 420, 290, 288, 300), (4, 420, 476, 262, 476), (5, 30, 450, 138, 450),
             (6, 30, 580, 220, 580), (7, 420, 610, 224, 608), (8, 30, 270, 150, 280), (9, 30, 340, 174, 336), (10, 420, 370, 280, 366)]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="5 0 440 645">{out}{pointers(marks, 16)}</svg>'


def respiratory():
    """The same simplified airways as the Breathing Lab."""
    tree = []

    def branch(x, y, ang, length, depth):
        x2, y2 = x + math.cos(ang) * length, y + math.sin(ang) * length
        tree.append((x, y, x2, y2, depth))
        if depth < 4:
            for side in (-1, 1):
                branch(x2, y2, ang + side * (.55, .5, .45, .42)[depth], length * .7, depth + 1)
    branch(300, 334, math.pi * .72, 74, 0)
    branch(300, 334, math.pi * .28, 74, 0)
    out = shape('M300 236 L300 205 C250 205 235 150 245 100 C255 40 330 18 380 28 C430 40 440 80 440 96 L462 122 L446 128 L448 150 L444 172 '
                'L440 186 C430 205 380 210 352 210 L336 236', '#eef3f6', '#90a4ae', 2.5)
    for f in (lambda x: x, lambda x: 600 - x):
        out += shape(f'M{f(214)} 292 C{f(160)} 292 {f(100)} 350 {f(92)} 430 C{f(84)} 500 {f(80)} 565 {f(98)} 588 C{f(160)} 606 {f(240)} 594 {f(284)} 574 '
                     f'C{f(292)} 470 {f(282)} 330 {f(214)} 292 Z', '#fbdfe5', '#c0808f')
    out += line(smooth([(70, 622), (190, 604), (300, 612), (410, 604), (530, 622)]), '#c45a6e', 12)
    for pts, w in (([(452, 120), (420, 112), (380, 104), (340, 104), (312, 118)], 14), ([(440, 168), (400, 166), (350, 164), (316, 162), (302, 170)], 12),
                   ([(312, 118), (302, 140), (300, 170), (300, 226)], 18)):
        out += tube(pts, w, '#fff', '#c0808f')
    out += tube([(300, 226), (300, 334)], 26, '#fff', '#c0808f')
    out += ''.join(line([(286, y), (314, y)], '#90a4ae', 3) for y in range(238, 330, 12))
    for col, extra in (('#c0808f', 5), ('#fff', 0)):
        out += ''.join(line([(a, b), (c, d)], col, (16, 11, 8, 6, 4.5)[k] + extra) for a, b, c, d, k in tree)
    out += ''.join(f'<circle cx="{c:.1f}" cy="{d:.1f}" r="6.5" fill="#f3a5b5" stroke="#a8434f" stroke-width="1.5"/>' for a, b, c, d, k in tree if k == 4)
    tip = max((t for t in tree if t[4] == 4), key=lambda t: t[2])
    twig = max((t for t in tree if t[4] == 2), key=lambda t: t[2])
    left = tree[0]
    marks = [(1, 540, 90, 400, 108), (2, 540, 172, 410, 167), (3, 540, 262, 306, 262), (4, 40, 320, (left[0] + left[2]) / 2, (left[1] + left[3]) / 2),
             (5, 560, 350, (twig[0] + twig[2]) / 2, (twig[1] + twig[3]) / 2), (6, 575, 430, tip[2], tip[3]), (7, 40, 460, 120, 500), (8, 40, 640, 110, 614)]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="15 15 585 650">{out}{pointers(marks, 16)}</svg>'


def brain():
    out = shape('M120 230 C95 150 150 70 250 50 C340 32 440 60 480 130 C505 175 500 225 470 250 C440 268 410 262 380 268 C340 280 300 262 262 282 '
                'C225 300 190 285 185 262 C150 268 128 255 120 230 Z', '#f6cfd6', '#a8434f')
    for d in ('M150 150 q30 -25 52 0 t48 -8', 'M205 90 q25 22 0 48', 'M260 62 q-14 40 18 62 t0 62', 'M330 56 q-22 34 8 60 t-8 66', 'M400 74 q-28 26 0 58 t-10 62',
              'M455 118 q-34 14 -14 50 t-20 58', 'M188 258 q30 -44 82 -36 t84 -20', 'M150 205 q26 -18 46 4'):
        out += line_d(d)
    out += shape('M300 285 C318 262 350 272 356 300 C362 350 350 400 348 470 L306 470 C306 400 316 350 296 318 Z', '#f9e3b4', '#a87a26')
    out += shape('M356 282 C400 262 470 262 478 292 C478 330 430 352 390 342 C362 336 350 306 356 282 Z', '#cfdff2', '#3f6ea3')
    out += ''.join(line_d(d, '#3f6ea3') for d in ('M372 290 q50 -14 98 4', 'M368 304 q54 -10 104 6', 'M374 320 q42 -4 80 6'))
    out += line([(296, 400), (358, 400)], '#a87a26', 2)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="40 30 530 445">' + out
            + pointers([(1, 70, 90, 190, 150), (2, 540, 340, 440, 312), (3, 200, 350, 322, 340), (4, 200, 440, 326, 440)], 16) + '</svg>')


def line_d(d, col='#a8434f', w=2.5):
    return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round"/>'


def reflex():
    svg = swap('biology/body-systems/reflex-arc-animated.svg', drop=(
        'A reflex: the message takes a shortcut through the spinal cord', 'Sensory neuron carries the "HOT!" message in',
        'Relay neuron passes it straight across', 'Motor neuron carries the order out'))()
    # The site puts number 1 below its nerve. Without the words beside it, it has to sit on the line.
    return svg.replace('cx="282" cy="334"', 'cx="282" cy="296"').replace('x="282" y="339"', 'x="282" y="301"')


# ------------------------------------------------------------------ scales to read and graphs to use
def text(x, y, t, size=14, anchor='middle', weight=400, col='#1a1a1a', extra=''):
    return f'<text x="{x:g}" y="{y:g}" {FONT} font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" fill="{col}"{extra}>{html.escape(str(t))}</text>'


def rule(x1, y1, x2, y2, w=1.6, col='#1a1a1a', dash=''):
    return f'<line x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}" stroke="{col}" stroke-width="{w}"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}/>'


def canvas(w, h, parts):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}">' + ''.join(parts) + '</svg>'


def scale_marks(x, low, high, small, big, y_of, side, unit=1):
    """Marks up a vertical scale: every `small`, longer and numbered every `big`."""
    out = []
    # Numbers go beside a cylinder (marks inside the glass), but past the end of a thermometer's marks (outside it).
    number_x = x - 8 if side > 0 else x - 28
    for i in range(round((high - low) / small) + 1):
        v = low + i * small
        numbered = abs(v / big - round(v / big)) < 1e-6
        out.append(rule(x, y_of(v), x + side * (22 if numbered else 12), y_of(v)))
        if numbered:
            out.append(text(number_x, y_of(v) + 5, f'{v:g}', 15, 'end'))
    return ''.join(out)


def cylinders(items):
    """Close-up measuring cylinders side by side. items: (letter, low, high, small, big, reading) in mL."""
    def run():
        out = []
        for i, (letter, low, high, small, big, reading) in enumerate(items):
            x, top, foot = 80 + i * 230, 60, 330
            def y_of(v, low=low, high=high):
                return foot - 15 - (v - low) / (high - low) * (foot - top - 45)
            y = y_of(reading)
            out += [f'<path d="M{x} {y - 9:g} Q{x + 45} {y + 9:g} {x + 90} {y - 9:g} V{foot} H{x} Z" fill="#cfe8f7"/>',
                    f'<path d="M{x} {y - 9:g} Q{x + 45} {y + 9:g} {x + 90} {y - 9:g}" fill="none" stroke="#1565c0" stroke-width="2"/>',
                    rule(x, top, x, foot, 2.5), rule(x + 90, top, x + 90, foot, 2.5),
                    scale_marks(x, low, high, small, big, y_of, 1), text(x + 45, 34, letter, 20, weight=700), text(x - 8, 52, 'mL', 13, 'end')]
        return canvas(230 * len(items), 345, out)
    return run


def thermometers(items):
    """Close-up thermometers side by side, in degrees Celsius. items as for cylinders()."""
    def run():
        out = []
        for i, (letter, low, high, small, big, reading) in enumerate(items):
            x, top, foot = 95 + i * 230, 60, 320
            def y_of(v, low=low, high=high):
                return foot - 12 - (v - low) / (high - low) * (foot - top - 30)
            out += [f'<rect x="{x + 28}" y="{top}" width="22" height="{foot - top}" fill="#fff" stroke="#1a1a1a" stroke-width="2"/>',
                    f'<rect x="{x + 34}" y="{y_of(reading):g}" width="10" height="{foot - y_of(reading):g}" fill="#d32f2f"/>',
                    scale_marks(x + 28, low, high, small, big, y_of, -1),
                    text(x + 39, 34, letter, 20, weight=700), text(x + 62, 52, '°C', 13, 'start')]
        return canvas(230 * len(items), 335, out)
    return run


def rulers(items):
    """Bars on rulers. items: (letter, start, end) in cm."""
    def run():
        out, cm = [], 72
        for i, (letter, start, end) in enumerate(items):
            y = 40 + i * 115
            out += [text(18, y + 24, letter, 20, weight=700),
                    f'<rect x="{60 + start * cm:g}" y="{y}" width="{(end - start) * cm:g}" height="26" rx="4" fill="#ffcc80" stroke="#1a1a1a" stroke-width="1.5"/>',
                    f'<rect x="42" y="{y + 28}" width="{10 * cm + 36}" height="54" fill="#fffdf0" stroke="#1a1a1a" stroke-width="1.5"/>']
            for k in range(101):
                x = 60 + k * cm / 10
                out.append(rule(x, y + 28, x, y + 28 + (22 if k % 10 == 0 else 16 if k % 5 == 0 else 10), 1.2))
                if k % 10 == 0:
                    out.append(text(x, y + 70, k // 10, 14))
            out.append(text(44 + 10 * cm + 30, y + 98, 'cm', 13, 'end'))
        return canvas(820, 40 + 115 * len(items), out)
    return run


def dials(items):
    """Needle meters side by side. items: (letter, top of the scale, small, big, reading, unit)."""
    def run():
        out = []
        for i, (letter, high, small, big, reading, unit) in enumerate(items):
            cx, cy, r = 160 + i * 320, 190, 125
            def at(v, radius, high=high, cx=cx):
                a = math.radians(160 - 140 * v / high)
                return cx + radius * math.cos(a), cy - radius * math.sin(a)
            out.append(f'<rect x="{cx - 148}" y="34" width="296" height="196" rx="10" fill="#fff" stroke="#1a1a1a" stroke-width="2"/>')
            for k in range(round(high / small) + 1):
                v = k * small
                numbered = abs(v / big - round(v / big)) < 1e-6
                out.append(rule(*at(v, r - (16 if numbered else 9)), *at(v, r)))
                if numbered:
                    x, y = at(v, r - 30)
                    out.append(text(x, y + 5, f'{v:g}', 14))
            out += [rule(cx, cy, *at(reading, r - 6), 2.5, '#c62828'), f'<circle cx="{cx}" cy="{cy}" r="6" fill="#1a1a1a"/>',
                    text(cx, cy + 28, unit, 18, weight=700), text(cx, 22, letter, 20, weight=700)]
        return canvas(320 * len(items), 236, out)
    return run


def axes(title, x_label, y_label, y_low, y_high, y_step, w=640, h=360):
    """The frame of a graph. Returns (svg parts, function from a y value to its height on the page)."""
    left, foot, top = 75, h - 62, 48
    def y_of(v):
        return foot - (v - y_low) / (y_high - y_low) * (foot - top)
    out = [text((left + w) / 2, 24, title, 16, weight=700), text((left + w) / 2, h - 10, x_label, 14, weight=700),
           text(20, (top + foot) / 2, y_label, 14, weight=700, extra=f' transform="rotate(-90 20 {(top + foot) / 2:g})"')]
    for k in range(round((y_high - y_low) / y_step) + 1):
        v = y_low + k * y_step
        out += [rule(left, y_of(v), w - 15, y_of(v), 1, '#d5d5d5'), text(left - 8, y_of(v) + 5, f'{v:g}', 13, 'end')]
    return out + [rule(left, top, left, foot, 2), rule(left, foot, w - 15, foot, 2)], y_of


def points(title, x_label, y_label, data, x_high, x_step, y_high, y_step, joined=False, fit=None):
    """A scatter or line graph from zero. fit: (x1, y1, x2, y2) of a line of best fit."""
    def run():
        out, y_of = axes(title, x_label, y_label, 0, y_high, y_step)
        def x_of(v):
            return 75 + v / x_high * 530
        for k in range(round(x_high / x_step) + 1):
            out += [rule(x_of(k * x_step), 48, x_of(k * x_step), 298, 1, '#d5d5d5'), text(x_of(k * x_step), 318, f'{k * x_step:g}', 13)]
        if joined:
            out.append(line([(x_of(x), y_of(y)) for x, y in data], '#00796b', 2.5))
        if fit:
            out.append(rule(x_of(fit[0]), y_of(fit[1]), x_of(fit[2]), y_of(fit[3]), 2.5, '#c62828'))
        for x, y in data:
            a, b = x_of(x), y_of(y)
            out.append(f'<path d="M{a - 5:g} {b - 5:g}l10 10m0 -10l-10 10" stroke="#1a1a1a" stroke-width="2.4"/>')
        return canvas(640, 360, out)
    return run


def columns(title, x_label, y_label, data, y_low, y_high, y_step):
    def run():
        out, y_of = axes(title, x_label, y_label, y_low, y_high, y_step)
        gap = 530 / len(data)
        for i, (name, v) in enumerate(data):
            x = 75 + gap * (i + .5)
            out += [f'<rect x="{x - gap * .28:g}" y="{y_of(v):g}" width="{gap * .56:g}" height="{298 - y_of(v):g}" fill="#80cbc4" stroke="#1a1a1a" stroke-width="1.5"/>',
                    text(x, 318, name, 13)]
        return canvas(640, 360, out)
    return run


def lab_setup():
    """The bottom half of the site's equipment picture: one set-up, numbered."""
    svg = swap('skills/planning/lab-equipment-symbols.svg', {
        1: [('Thermometer', 10, 0)], 2: [('Water', 10, 0)], 3: [('Beaker', 10, 0)], 4: [('Gauze mat', 10, 0)], 5: [('Tripod', 10, 0)], 6: [('Bunsen burner@596', 10, 0)]},
        r=11, drop=('A labelled set-up: heating water in a beaker', 'Label lines are ruled, touch the item, never cross, and have no arrowheads.'))()
    return re.sub(r'viewBox="[^"]*"( width="\d+" height="\d+")?', 'viewBox="250 400 400 265"', svg, count=1)


FIGURES = {
    'heart': (swap('biology/body-systems/double-circulation-animated.svg', {
        1: [('Lungs', 0, 6)], 2: [('Right@364', 0, 10)] , 3: [('Left@436', 0, 10)], 4: [('Body cells', 0, 6)]},
        r=15, drop=('Blood makes two loops: heart → lungs → heart → body', 'atrium', 'ventricle', 'blood picks up oxygen', 'blood drops off oxygen',
                    'to the lungs', 'back from the lungs', 'out to the body', '(aorta)', 'back from the body', '(vena cava)',
                    'We are facing the person, so their right side is on our left. (Real blood is always red: blue is just a colour code.)')),
        ['lungs', 'right side of the heart', 'left side of the heart', 'body cells']),
    'digestive': (digestive, ['mouth', 'oesophagus', 'stomach', 'small intestine', 'large intestine', 'rectum', 'anus', 'liver', 'gall bladder', 'pancreas']),
    'respiratory': (respiratory, ['nose (nasal cavity)', 'mouth', 'trachea', 'bronchus', 'bronchioles', 'alveoli', 'lung', 'diaphragm']),
    'excretory': (swap('biology/body-systems/excretory-system.svg', {
        1: [('Kidneys', 45, 8)], 2: [('Ureters', 45, 8)], 3: [('Bladder', 20, 6)], 4: [('Urethra', 20, 6)]},
        r=17, drop=('The excretory (urinary) system', 'filter the blood', 'tubes carry urine down', 'stores the urine', 'urine leaves the body',
                    'Kidneys remove waste (such as urea) and extra water and salt from the blood.', 'Together they make urine, which leaves the body.'), height=480),
        ['kidney', 'ureter', 'bladder', 'urethra']),
    'muscles': (swap('biology/body-systems/muscle-pair-biceps-triceps.svg', {
        1: [('Biceps contracts', 12, 4)], 2: [('Triceps relaxes', 40, 0)], 3: [('Triceps contracts', 40, 0)], 4: [('Biceps', 14, 0)]},
        r=13, drop=('(shorter and fatter: pulls)', '(pulls)', 'relaxes', 'The biceps pulls the forearm UP', 'The triceps pulls the forearm DOWN')), []),
    'brain': (brain, ['cerebrum', 'cerebellum', 'brain stem', 'spinal cord']),
    'neuron': (swap('biology/body-systems/neuron-animated.svg', {
        1: [('Dendrites (pick up messages)', 40, -4)], 2: [('Cell body', 12, 0)], 3: [('Nucleus', 14, 0)], 4: [('Axon (the long "wire")', 70, 0)],
        5: [('Axon endings', 60, 0)]}, r=13, drop=('A neuron: messages travel one way, as electrical signals', '(pass the message on)')),
        ['dendrites', 'cell body', 'nucleus', 'axon', 'axon endings']),
    'reflex': (reflex, []),
    'planets': (swap('earth-and-space/solar-system/solar-system.svg', {
        i: [(name, 0, 4)] for i, name in enumerate(('Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'Asteroid Belt'), 1)},
        r=13, drop=('The Solar System (sizes roughly to scale, distances NOT to scale)',), light=True),
        ['Mercury', 'Venus', 'Earth', 'Mars', 'Jupiter', 'Saturn', 'Uranus', 'Neptune', 'Asteroid Belt']),
    'star-life': (swap('earth-and-space/stars/star-life-cycle.svg', {
        1: [('Nebula', 0, 6)], 2: [('Red giant', 0, 8)], 3: [('White dwarf', 0, 8)], 4: [('Red supergiant', 0, 4)], 5: [('Supernova!', 0, 4)],
        6: [('Neutron star', 0, 6)], 7: [('Black hole', 0, 0)]}, r=14, drop=('The life cycle of a star depends on its mass', '(star nursery)'), light=True),
        ['nebula', 'red giant', 'white dwarf', 'red supergiant', 'supernova', 'neutron star', 'black hole']),
    'bunsen': (swap('skills/using-equipment/bunsen-burner.svg', {
        1: [('Flame', 12, 0)], 2: [('Barrel (chimney)', -12, 0)], 3: [('Air hole', 12, 0)], 4: [('Collar', 12, 4)], 5: [('Base', -12, 0)], 6: [('Gas hose', 12, 0)]},
        r=15, drop=('Parts of a Bunsen burner', 'open it for a blue flame', 'turn it to open or close the hole', 'hold it here',
                    'yellow SAFETY flame', 'easy to see; use it when not heating', 'blue', 'hot, for heating')),
        ['flame', 'barrel', 'air hole', 'collar', 'base', 'gas hose']),
    'symbols': (swap('skills/planning/lab-equipment-symbols.svg', {
        i: [(name + ('@590' if name == 'Bunsen burner' else '@760' if name == 'Thermometer' else ''), 0, 2)] for i, name in enumerate((
            'Beaker@80', 'Conical flask', 'Test tube', 'Measuring cylinder', 'Filter funnel', 'Evaporating basin', 'Tripod@250', 'Gauze mat@420', 'Bunsen burner', 'Thermometer'), 1)},
        r=14, drop=('Scientific diagrams: standard 2D symbols (pencil, ruler, no shading)',), height=370),
        ['beaker', 'conical flask', 'test tube', 'measuring cylinder', 'filter funnel', 'evaporating basin', 'tripod', 'gauze mat', 'Bunsen burner', 'thermometer']),
    'lab-setup': (lab_setup, ['thermometer', 'water', 'beaker', 'gauze mat', 'tripod', 'Bunsen burner']),
    'darts': (swap('skills/processing/accuracy-reliability-darts.svg', {
        1: [('Accurate AND reliable', 0, 0)], 2: [('Reliable, NOT accurate', 0, 0)], 3: [('Accurate, NOT reliable', 0, 0)], 4: [('Neither', 0, 0)]},
        drop=('Accuracy and reliability: think darts',), height=305),
        ['accurate and reliable', 'reliable, not accurate', 'accurate, not reliable', 'neither']),
    # Scales to read. The answers are in the workbooks that use them.
    'cylinders': (cylinders([('A', 38, 52, 1, 10, 46), ('B', 16, 44, 2, 10, 26), ('C', 5.8, 8.2, .2, 1, 7.4)]), []),
    'thermometers': (thermometers([('A', 18, 32, 1, 5, 23), ('B', 16, 44, 2, 10, 34), ('C', -7, 7, 1, 5, -4)]), []),
    'rulers': (rulers([('A', 0, 5.3), ('B', 2, 6.5)]), []),
    'dials': (dials([('A', 5, .5, 1, 3.5, 'V'), ('B', 1, .1, .5, .7, 'A')]), []),
    'one-cylinder': (cylinders([('', 48, 62, 1, 10, 58)]), []),
    # Graphs. The data is made up for practice, and the workbooks say so on the cover.
    'graph-bounce': (points('How high does a ball bounce?', 'Drop height (cm)', 'Bounce height (cm)',
                            [(20, 12), (40, 25), (60, 36), (80, 28), (100, 61)], 120, 20, 80, 20, fit=(0, 0, 120, 73)), []),
    'graph-bounce-dots': (points('How high does a ball bounce?', 'Drop height (cm)', 'Bounce height (cm)',
                                 [(20, 11), (40, 25), (60, 35), (80, 49), (100, 60)], 120, 20, 80, 20), []),
    'graph-tea': (points('Cooling a cup of tea', 'Time (min)', 'Temperature (°C)',
                         [(0, 80), (5, 62), (10, 50), (15, 42), (20, 36), (25, 32), (30, 29)], 30, 5, 100, 20, joined=True), []),
    'graph-ice': (columns('Time for an ice cube to melt', 'Wrapping', 'Time (min)',
                          [('None', 25), ('Foil', 30), ('Paper', 40), ('Wool', 55)], 0, 60, 10), []),
    'graph-misleading': (columns('SuperGrip shoes are miles ahead!', 'Shoe', 'Score', [('SuperGrip', 52), ('Brand B', 50), ('Brand C', 49)], 48, 53, 1), []),
}
