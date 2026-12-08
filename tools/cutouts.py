#!/usr/bin/env python3
"""Chairs and stools that the catalogue prints on white: lift them off the page.

    python3 tools/cutouts.py low        writes Source material/work/prep/c-<id>.png (then upscale 4x to work/up/c-<id>.jpg)
    python3 tools/cutouts.py out        writes Website/assets/images/rooms/<id>-c.webp with the white taken away
"""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent.parent; S = HERE / 'Source material'
# id: page, box on the page, parts of the box to blank (captions and neighbours)
ITEMS = {
    'chair-solid': (16, (484, 888, 632, 1104), [(0, 198, 86, 216)]), 'stool-solid': (16, (644, 878, 800, 1080), []),
    'rocking-005': (17, (62, 836, 400, 1140), [(232, 0, 338, 128), (0, 262, 208, 304)]), 'stool-log': (17, (306, 814, 420, 946), []),
    'chair-037': (17, (446, 896, 604, 1112), []), 'chair-039': (17, (650, 814, 800, 1104), []), 'console-016': (19, (274, 181, 486, 513), []),
}


def low(i):
    pg, (x0, y0, x1, y1), blank = ITEMS[i]
    im = cv2.imread(str(S / 'catalogue-2025' / 'pages' / f'cat-{pg:02d}.jpeg'))[y0:y1, x0:x1].copy()
    for a, b, c, d in blank: im[b:d, a:c] = 255
    return im


def mask(im, solid=False):
    w = (im.min(2) > 236).astype(np.uint8); H, W = w.shape
    n, lab, st, _ = cv2.connectedComponentsWithStats(w, 4)
    bg = np.zeros((H, W), np.uint8)
    for k in range(1, n):
        x, y, ww, h, a = st[k]
        if x == 0 or y == 0 or x + ww == W or y + h == H or (a > 90 and not solid): bg[lab == k] = 1
    fg = 1 - bg
    if solid:
        fg = cv2.morphologyEx(fg, cv2.MORPH_CLOSE, np.ones((7, 7))); cs, _ = cv2.findContours(fg, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); cv2.drawContours(fg, cs, -1, 1, -1)
    n, lab, st, _ = cv2.connectedComponentsWithStats(fg, 8)
    keep = np.zeros_like(fg)
    for k in range(1, n):
        if st[k][4] > 60: keep[lab == k] = 1
    return keep


def out(i):
    im = low(i); up = cv2.imread(str(S / 'work' / 'up' / f'c-{i}.jpg')); m = mask(im, i == 'console-016')
    a = cv2.resize(m.astype(np.float32), up.shape[1::-1], interpolation=cv2.INTER_CUBIC)
    a = cv2.GaussianBlur(a, (0, 0), 5); a = np.clip((a - .66) / .16, 0, 1)
    inner = cv2.erode((a > .99).astype(np.uint8), np.ones((9, 9)))
    edge = cv2.inpaint(up, (1 - inner) * (cv2.dilate((a > 0).astype(np.uint8), np.ones((5, 5)))), 3, cv2.INPAINT_TELEA)   # colour flows outwards, so no white fringe
    ys, xs = np.where(a > .02); box = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    rgba = np.dstack([edge[..., ::-1], (a * 255).astype(np.uint8)])[box[1]:box[3], box[0]:box[2]]
    p = HERE / 'Website' / 'assets' / 'images' / 'rooms' / f'{i}-c.webp'; Image.fromarray(rgba).save(p, 'WEBP', quality=84, method=5); print(i, rgba.shape[1::-1], p.stat().st_size // 1024, 'KB')


for i in ITEMS:
    if sys.argv[1] == 'low': cv2.imwrite(str(S / 'work' / 'prep' / f'c-{i}.png'), low(i))
    else: out(i)
