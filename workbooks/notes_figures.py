"""Unlabelled diagrams for the note booklets: the same pictures as the site, with numbers in place of the labels.

FIGURES maps a name to (function that returns the SVG, list of answers in number order).
Most take a picture from docs/images/ and swap its label text for numbers. The rest are drawn here.
"""
import html
import math
import re
from pathlib import Path

IMAGES = Path(__file__).resolve().parent.parent / 'docs' / 'images' / 'biology'
FONT = 'font-family="Arial, Helvetica, sans-serif"'


def marker(n, x, y, r):
    return (f'<circle cx="{x:g}" cy="{y:g}" r="{r}" fill="#fff" stroke="#1a1a1a" stroke-width="{r / 8:g}"/>'
            f'<text x="{x:g}" y="{y + r * .38:g}" text-anchor="middle" style="text-anchor:middle" {FONT} font-size="{r * 1.1:g}" '
            f'font-weight="700" fill="#1a1a1a">{n}</text>')


def swap(path, labels, r=15, drop=(), cut='', height=0):
    """The site's SVG with label text swapped for numbers.

    labels: {number: [(text, dx, dy), ...]}. The number is drawn at the text's own position, moved by dx, dy.
    drop: text to remove (a picture's title, hints that give the answer away). 'text@x' picks out one of several.
    cut: a pattern for a shape to remove. height: crop the bottom of the picture to this height.
    """
    def run():
        svg = (IMAGES / path).read_text(encoding='utf-8')
        svg = re.sub(r'<title.*?</title>|<desc.*?</desc>|<\?xml.*?\?>', '', svg, flags=re.S)
        find = {t[0]: (n, t[1], t[2]) for n, ts in labels.items() for t in ts}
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
        if cut:
            svg = re.sub(cut, '', svg)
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


def leaf():
    """A slice through a leaf, in the same order as the table on the site."""
    def cell(x, y, w, h, fill, edge, r):
        return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{edge}" stroke-width="2.5"/>'

    def dots(pts):
        return ''.join(f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="7" ry="4.5" fill="#4c9a3f"/>' for x, y in pts)
    out = '<rect x="100" y="40" width="500" height="12" rx="4" fill="#f5e6a8" stroke="#a89030" stroke-width="2"/>'
    for i in range(6):
        out += cell(100 + i * 83.3, 54, 81, 34, '#f1f8e9', '#7a9a5a', 7)
    for i in range(12):
        x = 101 + i * 41.6
        out += cell(x, 92, 38, 110, '#cfe8b8', '#4f7a34', 13)
        out += dots((x + (11 if k % 2 else 27), 108 + k * 15) for k in range(6))
    for x, y, a, b in ((135, 238, 34, 22), (215, 232, 36, 19), (292, 244, 30, 24), (372, 230, 38, 18), (456, 242, 32, 23), (550, 234, 38, 20),
                       (170, 292, 38, 20), (252, 298, 32, 20), (440, 298, 34, 19), (522, 290, 38, 22), (342, 284, 22, 16)):
        out += f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="#dff0cf" stroke="#4f7a34" stroke-width="2.5"/>' + dots(((x - 14, y - 5), (x + 13, y + 5), (x + 2, y - 9)))
    for x, w in ((100, 81), (183, 81), (266, 40), (394, 40), (436, 81), (519, 81)):
        out += cell(x, 324, w, 32, '#f1f8e9', '#7a9a5a', 7)
    out += shape('M310 326 Q336 322 340 356 Q318 364 308 350 Z', '#9ccc7a', '#4f7a34') + shape('M390 326 Q364 322 360 356 Q382 364 392 350 Z', '#9ccc7a', '#4f7a34')
    marks = [(1, 50, 30, 104, 46), (2, 650, 60, 590, 72), (3, 50, 145, 118, 145), (4, 650, 260, 560, 246), (5, 50, 345, 120, 342), (6, 350, 400, 350, 345), (7, 450, 400, 382, 348)]
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="25 5 650 420">{out}{pointers(marks, 16)}</svg>'


def bars(rows, tall=46, wide=700, note=None):
    """Light bars to write in, stacked. rows: (width as a share, printed text). Used for pyramids and funnels."""
    def run():
        out = ''
        for i, (share, text) in enumerate(rows):
            w = wide * share
            out += (f'<rect x="{(wide - w) / 2 + 2:.0f}" y="{i * tall + 2}" width="{w - 4:.0f}" height="{tall - 5}" rx="5" fill="#eff8f7" stroke="#00796b" stroke-width="2"/>'
                    f'<text x="{(wide - w) / 2 + 14:.0f}" y="{i * tall + tall * .6:.0f}" {FONT} font-size="15" fill="#444">{html.escape(text)}</text>')
        return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {wide} {len(rows) * tall}">{out}</svg>'
    return run


def four_cells():
    return swap('cells/mystery-cells.svg', {})()


FIGURES = {
    'microscope': (swap('cells/microscope.svg', {
        1: [('Eyepiece: look in here', 12, 0)], 2: [('Body tube', -12, 0)], 3: [('Arm: hold here to carry it', 12, 0)],
        4: [('Objective lenses (turn to', -12, 10)], 5: [('Clips', -12, 0)], 6: [('Stage: the slide sits here', -12, 0)],
        7: [('Coarse focus: big changes', 12, 0)], 8: [('Fine focus: small changes', 12, 0)], 9: [('Light', -12, 0)], 10: [('Base', 12, 0)]},
        r=18, drop=('Parts of a light microscope', 'change the magnification)')),
        ['eyepiece', 'body tube', 'arm', 'objective lenses', 'clips', 'stage', 'coarse focus', 'fine focus', 'light', 'base']),
    'cells': (swap('cells/plant-vs-animal-cell.svg', {
        1: [('Nucleus@300', 20, 0), ('Nucleus@770', 25, 0)], 2: [('Cell membrane', 14, 0), ('Cell@424', 25, 12)],
        3: [('Cytoplasm@30', 50, 0), ('Cytoplasm@615', 40, 0)], 4: [('Mitochondrion@150', 40, 0), ('Mitochondrion@440', 50, 0)],
        5: [('Chloroplast', 60, 0)], 6: [('Cell@790', 12, 6)], 7: [('Large vacuole', 0, 0)]},
        r=14, drop=('membrane', 'wall', 'Irregular, flexible shape', 'Green labels = plant cells only · boxy shape')),
        ['nucleus', 'cell membrane', 'cytoplasm', 'mitochondrion', 'chloroplast', 'cell wall', 'large vacuole']),
    'mystery-cells': (four_cells, []),
    'heart': (swap('body-systems/double-circulation-animated.svg', {
        1: [('Lungs', 0, 6)], 2: [('Right@364', 0, 10)] , 3: [('Left@436', 0, 10)], 4: [('Body cells', 0, 6)]},
        r=15, drop=('Blood makes two loops: heart → lungs → heart → body', 'atrium', 'ventricle', 'blood picks up oxygen', 'blood drops off oxygen',
                    'to the lungs', 'back from the lungs', 'out to the body', '(aorta)', 'back from the body', '(vena cava)',
                    'We are facing the person, so their right side is on our left. (Real blood is always red: blue is just a colour code.)')),
        ['lungs', 'right side of the heart', 'left side of the heart', 'body cells']),
    'digestive': (digestive, ['mouth', 'oesophagus', 'stomach', 'small intestine', 'large intestine', 'rectum', 'anus', 'liver', 'gall bladder', 'pancreas']),
    'respiratory': (respiratory, ['nose (nasal cavity)', 'mouth', 'trachea', 'bronchus', 'bronchioles', 'alveoli', 'lung', 'diaphragm']),
    'excretory': (swap('body-systems/excretory-system.svg', {
        1: [('Kidneys', 45, 8)], 2: [('Ureters', 45, 8)], 3: [('Bladder', 20, 6)], 4: [('Urethra', 20, 6)]},
        r=17, drop=('The excretory (urinary) system', 'filter the blood', 'tubes carry urine down', 'stores the urine', 'urine leaves the body',
                    'Kidneys remove waste (such as urea) and extra water and salt from the blood.', 'Together they make urine, which leaves the body.'), height=480),
        ['kidney', 'ureter', 'bladder', 'urethra']),
    'muscles': (swap('body-systems/muscle-pair-biceps-triceps.svg', {
        1: [('Biceps contracts', 12, 4)], 2: [('Triceps relaxes', 40, 0)], 3: [('Triceps contracts', 40, 0)], 4: [('Biceps', 14, 0)]},
        r=13, drop=('(shorter and fatter: pulls)', '(pulls)', 'relaxes', 'The biceps pulls the forearm UP', 'The triceps pulls the forearm DOWN')), []),
    'brain': (brain, ['cerebrum', 'cerebellum', 'brain stem', 'spinal cord']),
    'neuron': (swap('body-systems/neuron-animated.svg', {
        1: [('Dendrites (pick up messages)', 40, -4)], 2: [('Cell body', 12, 0)], 3: [('Nucleus', 14, 0)], 4: [('Axon (the long "wire")', 70, 0)],
        5: [('Axon endings', 60, 0)]}, r=13, drop=('A neuron: messages travel one way, as electrical signals', '(pass the message on)')),
        ['dendrites', 'cell body', 'nucleus', 'axon', 'axon endings']),
    'reflex': (swap('body-systems/reflex-arc-animated.svg', {}, drop=(
        'A reflex: the message takes a shortcut through the spinal cord', 'Sensory neuron carries the "HOT!" message in',
        'Relay neuron passes it straight across', 'Motor neuron carries the order out')), []),
    'plant': (swap('plant-systems/plant-parts.svg', {
        1: [('Flower', 60, 0)], 2: [('Leaf', 38, 4)], 3: [('Stem', 60, 4)], 4: [('Roots', 45, 4)], 5: [('Shoot system', 16, 0)], 6: [('Root system', 16, 0)]},
        r=17, drop=('above the ground', 'below the ground')),
        ['flower', 'leaf', 'stem', 'roots', 'shoot system', 'root system']),
    'stem': (swap('plant-systems/stem-cross-section.svg', {1: [('Phloem', 0, 0)], 2: [('Xylem', -80, -30)]},
        r=14, drop=('Inside a stem: bundles of transport tubes', 'food, up', 'and down', 'water,', 'up only')), ['phloem', 'xylem']),
    'photosynthesis': (swap('plant-systems/photosynthesis-animated.svg', {
        1: [('Light energy', 60, 4)], 2: [('Carbon dioxide', 60, -4)], 3: [('Water', 45, 0)], 4: [('Oxygen', 70, -8)], 5: [('Glucose (sugar)', 70, 0)]},
        r=17, drop=('from the Sun', 'from the air, in through the stomata', 'from the roots,', 'up the xylem', 'out into the air', 'carried away in the phloem',
                    'carbon dioxide + water → glucose + oxygen'), cut=r'<rect x="230" y="318"[^>]*/>'),
        ['light energy', 'carbon dioxide', 'water', 'oxygen', 'glucose']),
    'leaf': (leaf, ['waxy cuticle', 'upper epidermis', 'palisade layer', 'spongy layer', 'lower epidermis', 'stoma', 'guard cell']),
    'carbon': (swap('ecosystems/carbon-cycle.svg', {
        1: [('Photosynthesis', 14, 0)], 2: [('Respiration@98', -14, 0), ('Respiration@492', 14, 0), ('Respiration@616', 14, 0)],
        3: [('Eating', 0, 0)], 4: [('Waste and death', 14, 0), ('Death and decay', 150, 0)], 5: [('Burning', 14, 0)]},
        r=15, drop=('The carbon cycle', 'Carbon moves around in a cycle. Burning fossil fuels adds extra carbon dioxide to the air.')),
        ['photosynthesis', 'respiration', 'eating', 'death and decay', 'burning']),
    'virus': (swap('microbes-and-disease/virus-copying-steps.svg', {}, drop=(
        'A virus turns a cell into a virus factory', 'Attach', 'Inject', 'Take over', 'Assemble', 'Burst out', 'sticks to a host cell',
        'genetic material goes in', 'cell makes virus parts', 'new viruses are built', 'off to infect more cells')), []),
    'mitosis': (swap('cells/mitosis-stages.svg', {}, drop=(
        'Mitosis: one cell becomes two identical cells', 'Interphase', 'Prophase', 'Metaphase', 'Anaphase', 'Telophase', 'Two cells', 'DNA is copied',
        'chromosomes appear', 'line up in the middle', 'copies pulled apart', 'two new nuclei', 'identical twins!')), []),
    'seven-levels': (bars([(1 - i * .09, t) for i, t in enumerate(['1  K', '2  P', '3  C', '4  O', '5  F', '6  G', '7  S'])], tall=42), []),
    'five-levels': (bars([(1 - i * .12, t) for i, t in enumerate(['5 (biggest)', '4', '3', '2', '1 (smallest)'])], tall=46), []),
    'energy-pyramid': (bars([(.46, '4th'), (.64, '3rd'), (.82, '2nd'), (1, '1st level')], tall=58), []),
}
