"""Makes the header's teak rail and brass star from our own door photographs.

  assets/images/ui/rail.webp   a length of teak moulding, cut from the stiles of DS-733, that repeats without a join
  assets/images/ui/star.webp   one cast brass star from DSW-735, averaged over all twenty-one on the door

Needs Pillow, numpy and opencv:  python3 tools/rail.py
"""
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

A = Path(__file__).resolve().parent.parent / 'Website' / 'assets'
load = lambda n: np.asarray(Image.open(A / 'images' / 'doors' / f'{n}-x.webp').convert('RGB')).astype(np.float32)


def rail(w=3600, h=30):
    im = load('ds-733'); H, W = im.shape[:2]
    over, runs = 260, []
    for a, b in ((.085, .155), (.845, .915)):
        s = im[int(H * .07):int(H * .955), int(W * a):int(W * b)]
        s = cv2.rotate(s, cv2.ROTATE_90_CLOCKWISE)
        s = s / np.maximum(cv2.GaussianBlur(s, (0, 0), 160), 1) * s.mean((0, 1))        # even out the light along the length
        runs.append(cv2.resize(s, (w // 2 + over, h), interpolation=cv2.INTER_AREA))
    f = np.linspace(0, 1, over)[None, :, None]
    j = lambda p, q: np.hstack([p[:, :-over], p[:, -over:] * (1 - f) + q[:, :over] * f, q[:, over:]])
    s = j(runs[0], runs[1])
    s = np.hstack([s[:, -over:] * (1 - f) + s[:, :over] * f, s[:, over:-over]])           # and join the two ends
    g = s.mean(2, keepdims=True); m = g.mean()
    s = np.array([124, 74, 38]) * ((g / m - 1) * 1.35 + 1).clip(.3, 1.7) * .62 + s * .38 * .8    # teak, oiled
    y = np.arange(h); k = np.ones(h)
    k[0] = 1.5; k[1] = 1.16; k[2:6] = [1.0, .96, .9, .8]
    k[6] = .42; k[7] = .62
    n = y[8:22]; t = (n - 8) / 13; k[8:22] = 1.26 - .62 * t ** 1.4
    k[22] = .5; k[23] = .4
    k[24:30] = [1.12, 1.02, .9, .76, .6, .42]
    spec = np.zeros(h); spec[0] = 26; spec[9:13] = [14, 26, 20, 8]; spec[24] = 12
    s = s * k[:, None, None] + spec[:, None, None] * np.array([1, .9, .74])
    Image.fromarray(s.clip(0, 255).astype(np.uint8)).save(A / 'images' / 'ui' / 'rail.webp', quality=88, method=6)


def star(px=132):
    im = load('dsw-735'); H, W = im.shape[:2]; R = 84; got = []
    for r in range(7):
        for c in range(3):
            x, y = int(W * (.2555 + .2435 * c)), int(H * (.134 + .1212 * r))
            p = im[y - 130:y + 130, x - 130:x + 130]
            b = ((p[..., 1] / (p[..., 0] + 1) > .78) & (p.mean(2) > 118)).astype(np.uint8)
            b = cv2.morphologyEx(b, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
            n, lab, st, ce = cv2.connectedComponentsWithStats(b)
            if n < 2: continue
            near = [i for i in range(1, n) if np.hypot(*(ce[i] - 130)) < 60]
            if not near: continue
            i = max(near, key=lambda q: st[q, 4])
            if st[i, 4] < 2500: continue
            l, t, ww, hh = st[i, :4]; cx, cy = x - 130 + l + ww / 2, y - 130 + t + hh / 2
            got.append(cv2.warpAffine(im, np.float32([[3, 0, R * 3 - cx * 3], [0, 3, R * 3 - cy * 3]]), (R * 6, R * 6), flags=cv2.INTER_CUBIC))
    ref = got[len(got) // 2]; G = lambda z: cv2.GaussianBlur(z.mean(2), (0, 0), 3).astype(np.float32); out = []
    for z in got:
        try:
            _, M = cv2.findTransformECC(G(ref), G(z), np.eye(2, 3, dtype=np.float32), cv2.MOTION_EUCLIDEAN, (3, 60, 1e-4))
            out.append(cv2.warpAffine(z, M, (R * 6, R * 6), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE))
        except cv2.error:
            pass
    s = np.median(np.stack(out), 0).astype(np.float32)
    print(len(got), 'stars,', len(out), 'matched')
    u = s.clip(0, 255).astype(np.uint8); n = u.shape[0]; yy, xx = np.mgrid[:n, :n]; d = np.hypot(yy - n / 2, xx - n / 2)
    gc = np.full((n, n), cv2.GC_PR_BGD, np.uint8); gc[d > R * 3 * .86] = cv2.GC_BGD
    gold = (s[..., 1] / (s[..., 0] + 1) > .76) & (s.mean(2) > 120); gc[gold & (d < R * 3 * .84)] = cv2.GC_PR_FGD; gc[d < 70] = cv2.GC_FGD
    cv2.grabCut(u, gc, None, np.zeros((1, 65)), np.zeros((1, 65)), 8, cv2.GC_INIT_WITH_MASK)
    m = np.isin(gc, (1, 3)).astype(np.uint8)
    cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
    m = cv2.drawContours(np.zeros_like(m), [c], -1, 1, -1).astype(np.float32)
    x, y, w, h = cv2.boundingRect(c); o = (x + w / 2, y + h / 2)
    m = (np.mean([cv2.warpAffine(m, cv2.getRotationMatrix2D(o, k * 45, 1), (n, n)) for k in range(8)], 0) > .45).astype(np.float32)   # the eight points are alike, so let them agree on the outline
    m = (cv2.GaussianBlur(m, (0, 0), 5) - .5) * 4 + .42
    s = s + (s - cv2.GaussianBlur(s, (0, 0), 5)) * 1.1
    g = s.mean(2, keepdims=True); t = ((g - 60) / 165).clip(0, 1)
    ramp = np.array([[58, 34, 12], [150, 104, 40], [222, 176, 84], [255, 242, 196]], np.float32)
    idx = (t * 3).clip(0, 2.999); i0 = idx.astype(int)[..., 0]; fr = idx - i0[..., None]
    s = s * .25 + (ramp[i0] * (1 - fr) + ramp[i0 + 1] * fr) * .75
    rgba = np.dstack([s.clip(0, 255), m.clip(0, 1) * 255]).astype(np.uint8)
    q = max(w, h) // 2 + 10; cx, cy = x + w // 2, y + h // 2
    Image.fromarray(rgba).crop((cx - q, cy - q, cx + q, cy + q)).resize((px, px), Image.LANCZOS).save(A / 'images' / 'ui' / 'star.webp', quality=92, method=6)


if __name__ == '__main__':
    rail(); star()
