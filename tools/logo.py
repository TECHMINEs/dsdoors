#!/usr/bin/env python3
"""The firm's own logo, traced from the 2025-26 catalogue and the visiting card so that it stays sharp at any size.

The emblem (a man carrying a log, in a gold oval, with five stars each side) and the D.S.DOORS lettering that goes with it. The printed one says
DSW GROUP, ESTD : 1977; the firm is now D.S. Doors alone, so this one says DS DOORS, ESTD : 1961, in the same letters.
Letters are drawn as outlines, so no font is shipped. Needs fontTools, and Arial Black and Century Schoolbook Bold.

    python3 tools/logo.py <Arial Black.ttf> <Century Schoolbook Bold.ttf>

Writes Website/assets/images/brand/logo.svg + logo-night.svg (emblem and lettering), emblem.svg + emblem-night.svg, word.svg (the lettering as on the visiting card),
mark.svg and favicon.svg (the oval alone)
"""
import math
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).resolve().parent.parent / 'Website' / 'assets' / 'images' / 'brand'
black, book = TTFont(sys.argv[1]), TTFont(sys.argv[2])
CX, CY = 699.5, 504.5                       # the catalogue's own proportions, at 1400 units wide
n2 = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.')


def spline(pts):
    """Smooth curve through the points; a point given with a third value is a corner."""
    d = f'M{n2(pts[0][0])} {n2(pts[0][1])}'
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(0, i - 1)], pts[i], pts[i + 1], pts[min(len(pts) - 1, i + 2)]
        a = p1 if len(p1) > 2 else p0; b = p2 if len(p2) > 2 else p3
        t1 = [(p2[k] - a[k]) / (6 if len(p1) < 3 else 3) for k in (0, 1)]; t2 = [(b[k] - p1[k]) / (6 if len(p2) < 3 else 3) for k in (0, 1)]
        if len(p1) > 2: t1 = [(p2[k] - p1[k]) / 3 for k in (0, 1)]
        if len(p2) > 2: t2 = [(p2[k] - p1[k]) / 3 for k in (0, 1)]
        d += 'C' + ' '.join(n2(v) for v in (p1[0] + t1[0], p1[1] + t1[1], p2[0] - t2[0], p2[1] - t2[1], p2[0], p2[1]))
    return d


BODY = [(530, 775, 1), (541.5, 740), (571, 645), (601, 556), (619, 515), (642, 476), (669, 444), (700, 420), (729, 403.5), (757, 394.5), (787, 391), (824, 394), (869, 407, 1), (866.5, 436.5, 1),
        (830, 432.5), (800, 435), (777, 443), (757, 457), (743.5, 480), (736.5, 507), (732, 546, 1), (750, 577), (763, 609), (780.5, 660), (804, 757), (811, 790, 1), (778, 790, 1), (770, 758), (757, 720), (740, 682), (717, 644), (699, 623), (670, 598, 1),
        (643, 617), (621, 643), (607, 673), (600.5, 705), (601, 757), (603, 790, 1), (530, 775, 1)]
HEAD = 'M688 396 725 334Q734 318 747 322.5L777 335Q790 341 784 356L752 404Z'


def along(font, text, size, rx, ry, a0, a1, up=True, only=None):
    """Letters standing on an ellipse between two angles (degrees, measured from three o'clock, clockwise on screen)."""
    gs, cmap, s = font.getGlyphSet(), font.getBestCmap(), size / font['head'].unitsPerEm
    N = 4000; th = [math.radians(a0 + (a1 - a0) * k / N) for k in range(N + 1)]
    P = [(CX + rx * math.cos(t), CY + ry * math.sin(t)) for t in th]; L = [0.]
    for k in range(N): L.append(L[-1] + math.dist(P[k], P[k + 1]))
    W = [gs[cmap[ord(c)]].width * s * (.62 if c == ' ' else 1) for c in text]; gap = (L[-1] - sum(W)) / (len(text) - 1)
    pen = SVGPathPen(gs, ntos=n2); x = 0.; k = 0
    for c, w in zip(text, W):
        m = x + w / 2
        while k < N - 1 and L[k + 1] < m: k += 1
        (ax, ay), (bx, by) = P[max(0, k - 2)], P[min(N, k + 3)]; r = math.atan2(by - ay, bx - ax); ca, sa = math.cos(r), math.sin(r); px, py = P[k]
        gs[cmap[ord(c)]].draw(TransformPen(pen, (s * ca, s * sa, s * sa, -s * ca, px - w / 2 * ca, py - w / 2 * sa)))
        x += w + gap
    return pen.getCommands()


def star(x, y, r, rot=0):
    return 'M' + 'L'.join(f'{n2(x + q * math.sin(a))} {n2(y - q * math.cos(a))}' for q, a in ((r if k % 2 == 0 else r * .4, math.radians(rot) + k * math.pi / 5) for k in range(10))) + 'Z'


def line(font, text, x, base, size, track=0.):
    gs, cmap, s = font.getGlyphSet(), font.getBestCmap(), size / font['head'].unitsPerEm
    pen = SVGPathPen(gs, ntos=n2)
    for c in text:
        gs[cmap[ord(c)]].draw(TransformPen(pen, (s, 0, 0, -s, x, base))); x += gs[cmap[ord(c)]].width * s + track
    return pen.getCommands(), x - track


GRAIN = [(40, -10, 24), (72, -4, 10), (84, -14, 22), (100, 4, 12), (60, 10, 26), (118, -8, 16), (132, 12, 30), (150, 0, 14), (30, 4, 18), (92, 16, 20), (158, -14, 26), (180, 6, 20), (196, -4, 24), (172, 16, 16), (214, 12, 14), (290, -12, 18), (300, 2, 22), (316, 12, 14), (330, -6, 12), (344, 8, 18), (356, -14, 20), (374, 14, 22), (384, -2, 16), (402, 6, 26), (410, -12, 14), (430, 14, 18), (440, -4, 22), (458, 8, 14), (472, -8, 12)]


def oval():
    log = 'M0-25H491A13 25 0 0 1 491 25H0A16 25 0 0 1 0-25Z'
    body = spline(BODY) + 'Z'
    lt = 'translate(513.5 339.5) rotate(21.2)'
    soft = lambda d, dx, dy, tr='': f'<g fill="none" stroke="#4d3a08" stroke-opacity=".06" stroke-linejoin="round" transform="translate({dx} {dy}){" " + tr if tr else ""}">' + ''.join(f'<path d="{d}" fill="#4d3a08" fill-opacity=".07" stroke-width="{w}"/>' for w in (2, 7, 12, 17, 22, 27)) + '</g>'
    ticks = ''.join(f'M{x} {y}h{w}' for x, y, w in GRAIN)
    return f'''<defs><linearGradient id="g" gradientUnits="userSpaceOnUse" x1="0" y1="258" x2="0" y2="278" spreadMethod="reflect"><stop stop-color="#deba5d"/><stop offset="1" stop-color="#d1ab66"/></linearGradient><linearGradient id="r" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#73303a"/><stop offset=".3" stop-color="#a5282e"/><stop offset=".7" stop-color="#a5282e"/><stop offset="1" stop-color="#73303a"/></linearGradient><clipPath id="c"><ellipse cx="700" cy="505" rx="360" ry="265"/></clipPath></defs>
<ellipse cx="{CX}" cy="{CY}" rx="449" ry="289.5" fill="#3d3d40"/><ellipse cx="{CX}" cy="{CY}" rx="421.5" ry="276.5" fill="url(#r)"/><ellipse cx="700" cy="505" rx="360" ry="265" fill="url(#g)"/>
<g clip-path="url(#c)">{soft(log, 8, 26, lt)}{soft(body, 12, 8)}
<g stroke="#15141c" stroke-width="8" stroke-linejoin="round"><path d="{HEAD}" fill="#fffbe0"/><path d="M657 424 690 424 650 466Z" fill="#4a4744"/><g transform="{lt}"><path d="{log}" fill="#e6b469"/><path d="{ticks}" stroke-width="3.6" stroke="#3a3430" stroke-dasharray="7 3" fill="none"/><ellipse rx="17" ry="25" fill="#f6dcb0"/></g><path d="{body}" fill="#fffbdc"/></g></g>'''


def ring(ink):
    st = ''.join(star(x, y, r, o) + star(2 * CX - x, y, r, -o) for x, y, r, o in ((178, 506, 51, 0), (225, 382, 38, 0), (295, 303, 25, 0), (225, 633, 38, 24), (295, 712, 25, 24)))
    top = along(black, 'DS DOORS', 113, 462, 302, 224.4, 315.6)
    low = along(black, 'ESTD : 1961', 101, 538, 380, 128.2, 51.8)
    return f'<path fill="{ink}" d="{top}{low}{st}"/>'


def svg(view, inner, label):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}" role="img" aria-label="{label}">{inner}</svg>\n'


BOX = (118, 108, 1163, 792)


def lockup(night):
    """The emblem, then D.S.DOORS over a rule with INDIA LTD. set into it. Solid letters: an outline turns to fuzz at this size."""
    ink, main_, sub_ = ('#f6efdf', '#e6c274', '#f6efdf') if night else ('#221f20', '#9b262b', '#221f20')
    x0 = 1356; word, x1 = line(book, 'D.S.DOORS', x0, 556, 384, 4); x1 -= 14
    _, sx = line(book, 'INDIA LTD.', 0, 0, 148, 38); mid = (x0 + x1) / 2; sub, se = line(book, 'INDIA LTD.', mid - sx / 2, 724, 148, 38)
    rule = f'M{n2(x0 + 10)} 671H{n2(mid - sx / 2 - 58)}M{n2(se + 52)} 671H{n2(x1)}'
    w = f'<path d="{word}" fill="{main_}"/><path d="{sub}" fill="{sub_}"/><path d="{rule}" stroke="{main_ if night else "#b98d3c"}" stroke-width="13"/>'
    return svg(f'{BOX[0]} {BOX[1]} {n2(x1 + 24 - BOX[0])} {BOX[3]}', oval() + ring(ink) + w, 'D.S. Doors India Ltd.'), (x1 + 24 - BOX[0]) / BOX[3]


def main():
    for night in (0, 1):
        t = '-night' if night else ''
        s, ar = lockup(night); (OUT / f'logo{t}.svg').write_text(s)
        (OUT / f'emblem{t}.svg').write_text(svg(' '.join(map(str, BOX)), oval() + ring('#f6efdf' if night else '#221f20'), 'D.S. Doors, established 1961'))
    word, x1 = line(book, 'D.S. DOORS INDIA LTD.', 10, 250, 300, 2); (OUT / 'word.svg').write_text(svg(f'0 0 {n2(x1 + 10)} 290', f'<path d="{word}" fill="#9b262b"/>', 'D.S. Doors India Ltd.'))
    (OUT / 'mark.svg').write_text(svg('246 211 907 587', oval(), 'D.S. Doors'))
    (OUT / 'favicon.svg').write_text(svg('246 51 907 907', oval(), 'D.S. Doors'))
    print('lockup is', round(ar, 4), 'to 1')


main()
