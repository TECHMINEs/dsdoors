#!/usr/bin/env python3
"""Cut the pictures out of the 2025-26 catalogue and take the printed model numbers off them.

Reads   Source material/catalogue-2025/pages/cat-NN.jpeg   (the page images, lifted out of the PDF)
        tools/catalogue.tsv                                (id, page, box, label, trim)
Writes  Source material/catalogue-2025/cut/<id>.png        (ready for tools/photos.py)
"""
from __future__ import annotations
import sys
from pathlib import Path
import cv2
import numpy as np

HERE = Path(__file__).resolve().parent.parent
CAT = HERE / 'Source material' / 'catalogue-2025'


def rows():
    for line in (HERE / 'tools' / 'catalogue.tsv').read_text().splitlines():
        if line.startswith('#') or not line.strip():
            continue
        c = (line.split('\t') + [''] * 8)[:8]
        yield dict(id=c[0], page=int(c[1]), box=[int(v) for v in c[2].split(',')], label=c[3], trim=[int(v) for v in c[4].split(',')] if c[4] else [0, 0, 0, 0])


def strokes(im, spec):
    """Pixels of the printed label. spec: w or k (white or black letters), then optional x0,y0,x1,y1."""
    H, W = im.shape[:2]
    ink, _, box = spec.partition(':')
    if box:
        x0, y0, x1, y1 = (int(v) for v in box.split(','))
    else:
        x0, x1 = max(2, W // 2 - 62), min(W - 2, W // 2 + 62); y0, y1 = H - 26, H
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
    med = cv2.medianBlur(g.astype(np.uint8), 31).astype(np.float32)
    sat = (im.max(2).astype(int) - im.min(2))
    d = (g - med) if ink == 'w' else (med - g)
    core = (d > (20 if ink == 'w' else 26)) & ((sat < 70) | (ink == 'k') | (g > 190))
    m = np.zeros((H, W), np.uint8); m[y0:y1, x0:x1] = core[y0:y1, x0:x1]
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    k = np.zeros_like(m)
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if a >= 4 and h <= 18 and w <= 95: k[lab == i] = 1
    if not k.any(): return k
    rowsum = k.sum(1); c = np.convolve(rowsum, np.ones(13), 'same'); mid = int(np.argmax(c))
    k[:max(0, mid - 9)] = 0; k[mid + 10:] = 0                 # one line of type
    k = cv2.morphologyEx(k, cv2.MORPH_CLOSE, np.ones((3, 3)))
    return cv2.dilate(k, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9, 9)))


def fill(im, m):
    """Cover only the letters' strokes: colour flows in from either side, fine grain comes from just above."""
    pad = cv2.copyMakeBorder(im, 0, 14, 0, 0, cv2.BORDER_REFLECT_101); pm = cv2.copyMakeBorder(m, 0, 14, 0, 0, cv2.BORDER_CONSTANT, value=0)
    soft = cv2.inpaint(pad, pm, 4, cv2.INPAINT_TELEA)[:im.shape[0]].astype(np.float32)
    hp = im.astype(np.float32) - cv2.GaussianBlur(im, (0, 0), 1.6).astype(np.float32)
    hp[m > 0] = 0
    grain = np.clip(np.roll(hp, 22, 0), -5, 5)
    al = np.maximum(cv2.GaussianBlur((m > 0).astype(np.float32), (0, 0), .8), (m > 0) * .95)[..., None]
    return np.clip((soft + grain) * al + im * (1 - al), 0, 255).astype(np.uint8)


def main(only):
    (CAT / 'cut').mkdir(parents=True, exist_ok=True)
    for r in rows():
        if only and r['id'] not in only: continue
        pg = cv2.imread(str(CAT / 'pages' / f'cat-{r["page"]:02d}.jpeg'))
        x, y, w, h = r['box']; im = pg[y + 2:y + h - 1, x + 2:x + w - 2].copy()
        if r['label'].startswith('x'):              # a plain face: lose the strip with the number, keep the height
            n = int(r['label'][1:] or 24); H = im.shape[0]; im = im[:H - n]
            if H < 400: im = cv2.resize(im, (im.shape[1], H), interpolation=cv2.INTER_CUBIC)
        elif r['label']:
            for spec in r['label'].split(' '):
                if spec[0] == 'p':                  # p:x0,y0,x1,y1>x0,y0,x1,y1  lay one part of the picture over another
                    a, b = ([int(v) for v in q.split(',')] for q in spec[2:].split('>'))
                    im[b[1]:b[3], b[0]:b[2]] = cv2.resize(im[a[1]:a[3], a[0]:a[2]], (b[2] - b[0], b[3] - b[1]), interpolation=cv2.INTER_CUBIC)
                    continue
                m = strokes(im, spec)
                if m.any(): im = fill(im, m)
                else: print('  no label found on', r['id'])
        l, t, rr, b = r['trim']; H, W = im.shape[:2]
        cv2.imwrite(str(CAT / 'cut' / (r['id'] + '.png')), im[t:H - b - (6 if r['label'] else 0), l:W - rr])


if __name__ == '__main__':
    main(set(sys.argv[1:]))
