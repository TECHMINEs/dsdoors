"""The 1873 seal as flat shapes. python badge.py [name] [suffix] -> out/badge, stamp, wide, wide-dark (.svg), and paint and map for seal.py"""
import math
from pathlib import Path
import numpy as np
from lettering import place, words
from scene import FULL, scene
HERE = Path(__file__).parent; C = 1200; TOP, BOT = 1308, 1680
NAME, MADE, YEAR = 'पीढ़ीगत काष्ठकार', 'उद्योग स्थापना', '1873 से'
bend = lambda x: 118 * ((x - C) / 1060) ** 2; warp = lambda p: np.array([p[0], p[1] + bend(p[0])])
SPRIG = 'M-96-92C-60-20 0 40 84 70L88 62C10 30-46-26-88-96ZM-100-96C-110-60-92-28-62-14C-62-50-74-76-100-96ZM-52-40C-34-70-30-100-40-124C-66-100-70-66-52-40ZM-48-2C-58 30-40 56-6 62C-6 34-22 12-48-2ZM-2 18C14-12 12-44-4-66C-26-40-24-6-2 18ZM20 44C6 72 24 92 60 92C56 66 42 52 20 44Z'


def plank(x0, pad=0, r=34):
    """The banner, pulled in by pad."""
    x, t, b = x0 - pad, TOP + pad, BOT - pad; n = 48; q = [(C - x + r, t)] + [(C - x + r + (2 * x - 2 * r) * i / n, t) for i in range(1, n + 1)]
    arc = lambda cx, cy, a0: [(cx + r * math.cos(a0 + k * math.pi / 16), cy + r * math.sin(a0 + k * math.pi / 16)) for k in range(1, 9)]
    # a bite out of each end, as on an old shop board
    q += arc(C + x - r, t + r, -math.pi / 2); m = (t + b) / 2; h = (b - t) / 2 - r; q += [(C + x - 26 * math.cos(u * math.pi / 2) ** 2, m + u * h) for u in np.linspace(-1, 1, 15)[1:-1]]; q += arc(C + x - r, b - r, 0)
    q += [(C + x - r - (2 * x - 2 * r) * i / n, b) for i in range(1, n + 1)] + arc(C - x + r, b - r, math.pi / 2); q += [(C - x + 26 * math.cos(u * math.pi / 2) ** 2, m - u * h) for u in np.linspace(-1, 1, 15)[1:-1]] + arc(C - x + r, t + r, math.pi)
    return 'M' + 'L'.join(f'{a:.1f} {b:.1f}' for a, b in (warp(p) for p in q)) + 'Z'


def growth(r, k, n=240): return 'M' + 'L'.join(f'{C + (r + 5 * math.sin(5 * a + k) + 4 * math.sin(8 * a + 2.1 * k) + 2 * math.sin(17 * a + k)) * math.cos(a):.1f} {C + (r + 5 * math.sin(5 * a + k) + 4 * math.sin(8 * a + 2.1 * k) + 2 * math.sin(17 * a + k)) * math.sin(a):.1f}' for a in (i * 2 * math.pi / n for i in range(n))) + 'Z'


def lettering(name=NAME, font='ITF Devanagari', w=warp):
    n, m, y = words(name, font), words(MADE, font, 700), words(YEAR, font); k = min(2.46, 1660 / n[1]); base = (TOP + BOT) / 2 + 2 - ((n[2][0] + n[2][1]) / 2 - 234.9) * k
    return place(n, k, C, base, w, base=234.9), place(m, 1.26, C, 1870, base=234.9), place(y, 1.95, C, 2062, base=234.9)


def badge(c=FULL, name=NAME):
    G, GL, W, D, GR, CR = '#c99743', '#f3d797', '#4b2513', '#2b140a', '#143a2a', '#f6e6c2'; nm, md, yr = lettering(name); s = f'<defs><clipPath id="in"><circle cx="{C}" cy="{C}" r="985"/></clipPath></defs>'
    s += f'<circle cx="{C}" cy="{C}" r="1192" fill="{D}"/><circle cx="{C}" cy="{C}" r="1182" fill="{G}"/><circle cx="{C}" cy="{C}" r="1164" fill="{W}"/>' + ''.join(f'<path d="{growth(r, k)}" fill="none" stroke="{t}" stroke-width="{w}"/>' for r, k, w, t in ((1132, .4, 8, '#6d3c1f'), (1098, 1.9, 10, '#70401f'), (1066, 3.3, 8, '#6d3c1f')))
    s += f'<circle cx="{C}" cy="{C}" r="1030" fill="{D}"/><circle cx="{C}" cy="{C}" r="1018" fill="{G}"/><circle cx="{C}" cy="{C}" r="996" fill="{D}"/><g clip-path="url(#in)">{scene(c)}<path d="M100 1560Q1200 1420 2300 1560V2400H100Z" fill="{GR}"/></g>'
    s += f'<path d="{"M" + " L".join(f"{C + 958 * math.cos(a):.1f} {C + 958 * math.sin(a):.1f}" for a in np.linspace(math.radians(38), math.radians(142), 80))}" fill="none" stroke="{G}" stroke-width="5"/>'
    s += f'<clipPath id="rd"><circle cx="{C}" cy="{C}" r="1192"/></clipPath><g clip-path="url(#rd)"><path d="{plank(1096)}" transform="translate(0 18)" fill="#1a0b05" opacity=".45"/></g><path d="{plank(1096)}" fill="{D}"/><path d="{plank(1096, 9)}" fill="{W}"/><path d="{plank(1096, 30, 24)}" fill="none" stroke="{G}" stroke-width="7"/>'
    for x in (-1, 1): X = C + x * 1000; Y = 1493 + bend(X); s += f'<circle cx="{X}" cy="{Y:.0f}" r="19" fill="{D}"/><circle cx="{X}" cy="{Y:.0f}" r="15" fill="{G}"/>'
    s += f'<path d="{nm}" transform="translate(5 8)" fill="{D}"/><path d="{nm}" fill="{GL}"/><path d="{md}" fill="{CR}"/><path d="{yr}" fill="{GL}"/><path transform="translate(838 1968) rotate(6) scale(1.0)" d="{SPRIG}" fill="{G}"/><path transform="translate(1562 1968) rotate(-6) scale(-1.0 1.0)" d="{SPRIG}" fill="{G}"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 2400">{s}</svg>'


def ringed(w, scale, r, up=True, base=234.9):
    """A word set round a circle: along the top, or along the bottom the right way up."""
    def bendy(p):
        a = (p[0] - C) / r; d = p[1]
        return np.array([C + (r - d) * math.sin(a), C - (r - d) * math.cos(a)]) if up else np.array([C + (r + d) * math.sin(a), C + (r + d) * math.cos(a)])
    return place(w, scale, C, 0, bendy, base=base)


def wreath(r, a0, a1, n, c, k=1.):
    """Leaves in pairs along a stem, from a0 to a1 degrees (90 is the foot)."""
    P = lambda r, a: (C + r * math.cos(a), C + r * math.sin(a)); o = f'<path fill="none" stroke="{c}" stroke-width="{9 * k:.1f}" stroke-linecap="round" d="M' + 'L'.join('%.1f %.1f' % P(r, math.radians(a0 + (a1 - a0) * i / 60)) for i in range(61)) + '"/>'; turn = 1 if a1 > a0 else -1
    for i in range(n):
        t = a0 + (a1 - a0) * (i + .5) / n; x, y = P(r, math.radians(t)); q = k * (1 - .3 * i / n)
        for side in (-1, 1): o += f'<g transform="translate({x:.1f} {y:.1f}) rotate({t + 90 * turn:.2f}) scale({q:.3f} {q * side:.3f})"><path fill="{c}" d="M0 6C22 44 66 70 118 66C104 22 60 0 0 6Z"/></g>'
    x, y = P(r, math.radians(a1)); return o + f'<g transform="translate({x:.1f} {y:.1f}) rotate({a1 + 90 * turn:.2f}) scale({k * .7:.3f})"><path fill="{c}" d="M0 0C30-30 76-34 118 0C76 34 30 30 0 0Z"/></g>'


def stamp(name=NAME, ink='#2b140a', paper='#ffffff'):
    from scene import figures, pine
    c = {k: paper for k in FULL}; c.update(ink=ink, trunk=ink, leaf=ink, near=ink, halo=paper); cx, cy, R0 = C, 1180, 812
    ray = ''.join(f'<path fill="{ink}" d="M{cx + 500 * math.cos(a):.1f} {cy + 500 * math.sin(a):.1f}L{cx + 1200 * math.cos(a - .026):.1f} {cy + 1200 * math.sin(a - .026):.1f}L{cx + 1200 * math.cos(a + .026):.1f} {cy + 1200 * math.sin(a + .026):.1f}Z"/>' for a in (math.pi + i * math.pi / 22 for i in range(1, 22)))
    pict = f'{ray}<circle cx="{cx}" cy="{cy}" r="440" fill="none" stroke="{ink}" stroke-width="13"/>' + ''.join(pine(x, y, h, ink) for x, y, h in ((442, 1520, 330), (530, 1520, 250), (1880, 1520, 260), (1968, 1520, 350))) + f'<g transform="translate({C} 1480) scale(.82) translate(-{C} -1390)">{figures(c, 20)}</g><path fill="{paper}" d="M300 1476Q1200 1440 2100 1476V2100H300Z"/><path fill="{ink}" d="M300 1494Q1200 1458 2100 1494V2100H300Z"/>'
    n, m, y = words(name), words(MADE, weight=700), words(YEAR); s = f'<defs><clipPath id="si"><circle cx="{C}" cy="{C}" r="{R0}"/></clipPath></defs><circle cx="{C}" cy="{C}" r="1190" fill="{ink}"/><circle cx="{C}" cy="{C}" r="1166" fill="{paper}"/><circle cx="{C}" cy="{C}" r="1150" fill="{ink}"/><circle cx="{C}" cy="{C}" r="{R0 + 30}" fill="{paper}"/><circle cx="{C}" cy="{C}" r="{R0 + 14}" fill="{ink}"/><circle cx="{C}" cy="{C}" r="{R0}" fill="{paper}"/><g clip-path="url(#si)">{pict}</g>'
    s += f'<path fill="{paper}" d="{ringed(n, 2.36, 906)}"/><path fill="{paper}" d="{place(m, 1.16, C, 1668, base=234.9)}"/><path fill="{paper}" d="{place(y, 1.9, C, 1858, base=234.9)}"/>'
    s += wreath(996, 176, 99, 11, paper, 1.02) + wreath(996, 4, 81, 11, paper, 1.02) + f'<path transform="translate({C} {C + 996})" fill="{paper}" d="M0-44L12-12L44 0L12 12L0 44L-12 12L-44 0L-12-12Z"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 2400">{s}</svg>'


def wide(name=NAME, dark=False):
    D, G, CR = ('#f6e6c2', '#d9ae62', '#f6e6c2') if dark else ('#3a1c0f', '#b98536', '#143a2a'); W = 4300; n, m = words(name), words(MADE + ' ' + YEAR, weight=700); k = 2100 / n[1] * 1.06; tw = n[1] * k; x = 1420 + tw / 2
    s = f'<svg x="0" y="0" width="1200" height="1200" viewBox="0 0 2400 2400">{crest()}</svg><path fill="{D}" d="{place(n, k, x, 735, base=234.9)}"/>'; k2 = 1.5; hw = m[1] * k2 / 2; y = 1010
    s += f'<path fill="{G}" d="{place(m, k2, x, y, base=234.9)}"/><path fill="{G}" d="M{x - tw / 2:.0f} {y - 44}H{x - hw - 50:.0f}V{y - 35}H{x - tw / 2:.0f}ZM{x + hw + 50:.0f} {y - 44}H{x + tw / 2:.0f}V{y - 35}H{x + hw + 50:.0f}Z"/>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-20 -20 {1420 + tw + 60:.0f} 1240">{s}</svg>'


def crest(c=FULL):
    """The picture in its ring, with nothing written on it."""
    G, W, D = '#c99743', '#4b2513', '#2b140a'; s = f'<defs><clipPath id="cr"><circle cx="{C}" cy="{C}" r="1016"/></clipPath></defs><circle cx="{C}" cy="{C}" r="1192" fill="{D}"/><circle cx="{C}" cy="{C}" r="1178" fill="{G}"/><circle cx="{C}" cy="{C}" r="1156" fill="{W}"/>' + ''.join(f'<path d="{growth(r, k)}" fill="none" stroke="#70401f" stroke-width="9"/>' for r, k in ((1126, .4), (1092, 1.9)))
    return s + f'<circle cx="{C}" cy="{C}" r="1056" fill="{D}"/><circle cx="{C}" cy="{C}" r="1044" fill="{G}"/><circle cx="{C}" cy="{C}" r="1024" fill="{D}"/><g clip-path="url(#cr)"><g transform="translate(0 290) ">{scene(c).replace('<rect width="2400" height="2400"', '<rect y="-400" width="2400" height="2800"')}</g><path d="M100 1660Q1200 1590 2300 1660V2400H100Z" fill="{D}"/><path d="M100 1684Q1200 1614 2300 1684V1712Q1200 1642 100 1712Z" fill="{G}"/><path d="M100 1712Q1200 1642 2300 1712V2400H100Z" fill="#143a2a"/><path fill="#f3d797" d="{place(words('1873'), 3.3, C, 2010, base=234.9)}"/></g>'


def carving(name=NAME):
    """What seal.py carves from: the painted part, and a map (red: letters on the banner, green: brass let into the foot, blue: the men and their work, standing proud)."""
    from scene import figures
    nm, md, yr = lettering(name); white = {k: '#00f' for k in FULL}; W = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 2400" width="2400" height="2400">'
    arc = f'<path d="{"M" + " L".join(f"{C + 944 * math.cos(a):.1f} {C + 944 * math.sin(a):.1f}" for a in np.linspace(math.radians(38), math.radians(142), 80))}" fill="none" stroke="#0f0" stroke-width="9"/>'
    paint = f'{W}{scene()}<path d="M100 1560Q1200 1420 2300 1560V2400H100Z" fill="#143a2a"/><path d="{md}" fill="#f6e6c2"/></svg>'
    sprigs = f'<path transform="translate(838 1968) rotate(6)" d="{SPRIG}" fill="#0f0"/><path transform="translate(1562 1968) rotate(-6) scale(-1 1)" d="{SPRIG}" fill="#0f0"/>'
    return paint, f'{W}<rect width="2400" height="2400"/>{figures(white, 0)}<path d="M0 1480H2400V2400H0Z"/><path d="{nm}" fill="#f00"/><path d="{yr}" fill="#0f0"/>{sprigs}{arc}</svg>'


if __name__ == '__main__':
    import sys
    name = sys.argv[1] if len(sys.argv) > 1 else NAME; tag = sys.argv[2] if len(sys.argv) > 2 else ''; put = lambda n, t: (HERE / 'out' / f'{n}{tag}.svg').write_text(t)
    put('badge', badge(name=name)); put('stamp', stamp(name)); put('wide', wide(name)); put('wide-dark', wide(name, True)); a, b = carving(name); put('paint', a); put('map', b)
