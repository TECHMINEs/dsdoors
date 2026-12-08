"""Words as outlines. Chrome sets them (it knows how Devanagari joins up) and the shapes come back off the page."""
import re, subprocess, tempfile
import xml.etree.ElementTree as ET
from functools import lru_cache
from pathlib import Path
import numpy as np
import pymupdf
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'


def _path(d):
    t = re.findall(r'[MLHVCQZmlhvcqz]|-?\d*\.?\d+(?:e-?\d+)?', d); i, cur, out = 0, np.zeros(2), []; cmd = None
    while i < len(t):
        if t[i].isalpha(): cmd = t[i]; i += 1
        if cmd in 'Zz': out.append(('Z',)); continue
        g = lambda n: np.array([float(v) for v in t[i:i + n]])
        if cmd == 'M': cur = g(2); i += 2; out.append(('M', cur)); cmd = 'L'
        elif cmd == 'L': cur = g(2); i += 2; out.append(('L', cur))
        elif cmd == 'H': cur = np.array([float(t[i]), cur[1]]); i += 1; out.append(('L', cur))
        elif cmd == 'V': cur = np.array([cur[0], float(t[i])]); i += 1; out.append(('L', cur))
        elif cmd == 'C': a = g(6).reshape(3, 2); i += 6; out.append(('C', *a)); cur = a[2]
        elif cmd == 'Q': a = g(4).reshape(2, 2); i += 4; out.append(('C', cur + (a[0] - cur) * 2 / 3, a[1] + (a[0] - a[1]) * 2 / 3, a[1])); cur = a[1]
        else: raise ValueError(cmd)
    return out


@lru_cache(None)
def words(text, font='ITF Devanagari', weight=800, track=0):
    """[(command, points…)], 100 units to the em, the baseline at 0 and the middle of the word at 0; and how wide it is."""
    with tempfile.TemporaryDirectory() as d:
        d = Path(d); (d / 'a.html').write_text(f'<!doctype html><meta charset="utf-8"><style>@page{{size:4000px 400px;margin:0}}body{{margin:0}}</style><div style="position:absolute;left:100px;top:100px;font:{weight} 100px/200px \'{font}\';letter-spacing:{track}px;white-space:nowrap">{text}</div>')
        subprocess.run([CHROME, '--headless=new', f'--user-data-dir={d}/p', '--no-first-run', '--no-pdf-header-footer', f'--print-to-pdf={d}/a.pdf', f'file://{d}/a.html'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60); svg = pymupdf.open(d / 'a.pdf')[0].get_svg_image(text_as_path=True)
    I = (np.eye(2), np.zeros(2)); mat = lambda t: I if not t else (lambda v: (np.array([[v[0], v[2]], [v[1], v[3]]]), np.array(v[4:])))([float(x) for x in re.findall(r'-?[\d.]+(?:e-?\d+)?', t)]); on = lambda m, n: (m[0] @ n[0], m[0] @ n[1] + m[1]); root = ET.fromstring(svg); ids = {x.get('id'): x for x in root.iter() if x.get('id')}; out = []
    def walk(x, m):
        tag = x.tag.split('}')[-1]
        if tag in ('defs', 'clipPath'): return
        m = on(m, mat(x.get('transform')))
        if tag == 'path' and x.get('fill') != 'none': out.extend((k[0], *[m[0] @ p + m[1] for p in k[1:]]) for k in _path(x.get('d')))
        if tag == 'use':
            g = ids[x.get('{http://www.w3.org/1999/xlink}href')[1:]]; walk(g, on(m, (np.eye(2), np.array([float(x.get('x') or 0), float(x.get('y') or 0)]))))
        for y in x: walk(y, m)
    walk(root, I)
    P = np.array([p for k in out for p in k[1:]]); k = 96 / 72; lo, hi = P.min(0) * k, P.max(0) * k; mid = (lo[0] + hi[0]) / 2
    return [(q[0], *[p * k - (mid, 0) for p in q[1:]]) for q in out], hi[0] - lo[0], (lo[1], hi[1])


def place(w, scale, x, y, warp=None, sx=1., base=None):
    """Path data for a word, its baseline's middle at x, y."""
    cmds, _, (top, bot) = w; base = base if base is not None else 0; o = ''; cur = None; f = lambda p: f'{p[0]:.1f} {p[1]:.1f}'; T = lambda p: np.array([p[0] * scale * sx + x, (p[1] - base) * scale + y]); Wp = warp or (lambda p: p)
    for k in cmds:
        if k[0] == 'M': cur = T(k[1]); o += 'M' + f(Wp(cur))
        elif k[0] == 'L':       # a straight edge bends with everything else
            e = T(k[1]); n = max(1, int(np.linalg.norm(e - cur) / 24)) if warp else 1
            for i in range(1, n + 1): o += 'L' + f(Wp(cur + (e - cur) * i / n))
            cur = e
        elif k[0] == 'C': a = [T(p) for p in k[1:]]; o += 'C' + ' '.join(f(Wp(p)) for p in a); cur = a[2]
        else: o += 'Z'
    return o


if __name__ == '__main__':
    a = words('पीढ़ीगत काष्ठकार'); b = words('पीढ़ीगत काष्ठकार', 'Jaini', 400); c = words('1873 से'); print([round(w[1]) for w in (a, b, c)], a[2], b[2], len(a[0]))
    Path(__file__).with_name('out').joinpath('w.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 700"><rect width="1400" height="700" fill="#fff"/><path d="{place(a, 2.6, 700, 160, base=a[2][1])}"/><path d="{place(b, 3, 700, 380, base=b[2][1])}"/><path d="{place(c, 2.4, 700, 620, base=c[2][1])}"/></svg>')
