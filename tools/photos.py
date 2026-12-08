#!/usr/bin/env python3
"""Photographs: from the firm's full-size originals to clean 4K pictures.

  1. prep    find the door's four edges, square it up, crop it, take off the printed model
             label, even out the light and correct the colour cast
  2. upscale 4x with Apple's super-resolution scaler (tools/upscale.swift, runs on this Mac)
  3. export  put some of the photograph's own grain back, then save four sizes as WebP

Needs numpy and opencv-contrib-python-headless.   python3 tools/photos.py prep|export [id ...]
"""
from __future__ import annotations
import json, os, re, subprocess, sys
from pathlib import Path
import cv2
import numpy as np

HERE = Path(__file__).resolve().parent.parent
ORIG = HERE / 'Source material' / 'originals'
WORK = HERE / 'Source material' / 'work'
OUT = HERE / 'Website' / 'assets' / 'images' / 'doors'
TONES = {'teak': (13, 33), 'mahogany': (18.5, 21.5), 'walnut': (10.5, 16), 'charcoal': (1.2, 2.4), 'ash': (6, 24)}


def doors():
    rows = []
    for line in (HERE / 'tools' / 'doors.tsv').read_text().splitlines():
        if line.startswith('#') or not line.strip():
            continue
        c = (line.split('\t') + [''] * 10)[:10]
        rows.append(dict(zip(('id', 'src', 'model', 'family', 'price', 'name', 'line', 'tone', 'flat', 'opts'), c)))
    return rows


def source(h):
    if '/' in h: return HERE / 'Source material' / h
    return next(p for p in ORIG.iterdir() if p.name.startswith(h))


def side_line(bg, side):
    """For one side of the picture, fit a line to where the background stops."""
    H, W = bg.shape
    if side in 'lr':
        n, m = H, W
        rows = bg if side == 'l' else bg[:, ::-1]
    else:
        n, m = W, H
        rows = bg.T if side == 't' else bg.T[:, ::-1]
    lim = int(m * .46)
    first = np.argmax(~rows[:, :lim], axis=1).astype(float)
    first[rows[:, :lim].all(axis=1)] = np.nan
    t = np.arange(n)
    lo, hi = int(n * .06), int(n * .94)
    ok = ~np.isnan(first); ok[:lo] = False; ok[hi:] = False
    x, y = t[ok], first[ok]
    if len(x) < 30:
        return 0., 0.
    a, b = 0., np.median(y)
    for _ in range(8):                      # trimmed least squares
        r = np.abs(y - (a * x + b)); keep = r <= max(2.0, np.percentile(r, 72))
        a, b = np.polyfit(x[keep], y[keep], 1)
    if abs(a) > .05:
        a, b = 0., np.median(y)
    return a, b


def square_up(im):
    bg = im.min(axis=2) > 226
    bg = cv2.morphologyEx(bg.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))).astype(bool)
    H, W = bg.shape
    # only background that touches the border counts
    lab = np.zeros((H + 2, W + 2), np.uint8); f = np.where(bg, 255, 0).astype(np.uint8)
    for x in range(0, W, 5):
        for y in (0, H - 1):
            if f[y, x] == 255: cv2.floodFill(f, lab, (x, y), 128)
    for y in range(0, H, 5):
        for x in (0, W - 1):
            if f[y, x] == 255: cv2.floodFill(f, lab, (x, y), 128)
    bg = f == 128
    la, lb = side_line(bg, 'l'); ra, rb = side_line(bg, 'r'); ta, tb = side_line(bg, 't'); ba, bb = side_line(bg, 'b')
    # lines: left x = la*y+lb ; right x = W-1-(ra*y+rb) ; top y = ta*x+tb ; bottom y = H-1-(ba*x+bb)
    def meet(vx, hy):
        (a, b), (c, d) = vx, hy   # x = a*y+b, y = c*x+d
        x = (a * d + b) / (1 - a * c); return x, c * x + d
    L, R, T, B = (la, lb), (-ra, W - 1 - rb), (ta, tb), (-ba, H - 1 - bb)
    q = np.float32([meet(L, T), meet(R, T), meet(R, B), meet(L, B)])
    inset = max(2., .0025 * max(H, W))
    c = q.mean(0); q = q + np.sign(c - q) * inset
    w = int(round((np.linalg.norm(q[1] - q[0]) + np.linalg.norm(q[2] - q[3])) / 2)); h = int(round((np.linalg.norm(q[3] - q[0]) + np.linalg.norm(q[2] - q[1])) / 2))
    M = cv2.getPerspectiveTransform(q, np.float32([[0, 0], [w, 0], [w, h], [0, h]]))
    return cv2.warpPerspective(im, M, (w, h), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE), M


def label_mask(im):
    """The printed model number: bright, colourless strokes low on the door."""
    H, W = im.shape[:2]
    y0 = int(H * .885)
    band = im[y0:]
    mx, mn = band.max(2).astype(int), band.min(2).astype(int)
    white = ((mn > 186) & (mx - mn < 46)).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(white, 8)
    keep = np.zeros_like(white); boxes = []
    for i in range(1, n):
        x, y, w, h, a = st[i]
        if .006 * H < h < .05 * H and 2 < w < .16 * W and a > 12 and x > 2 and x + w < W - 2 and y + h < band.shape[0] - 1:
            boxes.append((x, y, w, h, i))
    if len(boxes) < 3:
        return None
    hs = np.median([b[3] for b in boxes]); ys = np.median([b[1] + b[3] / 2 for b in boxes])
    boxes = [b for b in boxes if abs(b[1] + b[3] / 2 - ys) < hs * .7]
    if len(boxes) < 3:
        return None
    x0, x1 = min(b[0] for b in boxes), max(b[0] + b[2] for b in boxes)
    ya, yb = min(b[1] for b in boxes), max(b[1] + b[3] for b in boxes)
    if not .08 * W < x1 - x0 < .75 * W:
        return None
    p = int(hs * .22) + 3
    m = np.zeros((H, W), np.uint8)
    m[max(0, y0 + ya - p):min(H, y0 + yb + p), max(0, x0 - p):min(W, x1 + p)] = 255
    return m


def heal(im, m, how=''):
    """Repair only the letters' strokes, so the true wood between them stays."""
    H, W = im.shape[:2]
    ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    u = max(1, H // 500)                                   # about a stroke's fringe
    lab = cv2.cvtColor(im[y0:y1, x0:x1].astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    L, C = lab[..., 0], np.hypot(lab[..., 1], lab[..., 2])
    Lm = np.median(L); Cm = np.median(C)
    white = ((L > Lm + 13) & (C < Cm * .8 + 2) | (L > 82)).astype(np.uint8)
    n, cc, st, _ = cv2.connectedComponentsWithStats(white, 8)
    strokes = np.zeros_like(white)
    for i in range(1, n):
        if st[i][4] > 10: strokes[cc == i] = 1
    near = cv2.dilate(strokes, np.ones((3, 3)), iterations=3 * u)
    dark = ((L < Lm - 9) & (near > 0)).astype(np.uint8)      # the letters' drop shadow
    mask = cv2.dilate(strokes | dark, np.ones((3, 3)), iterations=u + 2)
    # fill from the same rail, mirrored down from above and up from below: the grain runs across,
    # so a mirror of it meets the edge of the repair without a seam
    h, w = y1 - y0, x1 - x0
    g = cv2.GaussianBlur(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)[:, x0:x1], (0, 0), 1.5)
    row = g.mean(1); step = np.abs(np.diff(row)); ex = np.abs(np.diff(g, axis=0)).mean(1)
    def clean(start, d):
        n = 0; y = start
        base = np.median(ex[max(0, y0 - 8):y0] if d < 0 else ex[y1:min(H - 1, y1 + 8)]) if (y1 < H - 3 or d < 0) else 9
        while 1 < y < H - 2 and n < h and step[y] < 2.2 and ex[y] < base * 2.2 + 2.5:
            n += 1; y += d
        return max(0, n - 2)
    up, dn = clean(y0 - 1, -1), clean(y1, 1)
    if ',' in how: up, dn = (int(v) for v in how.split(','))
    if how.startswith('side'):
        # wood from either side of the label, in the same rail, mirrored in
        lo, hi = (float(v) for v in (how[5:].split('-') if ':' in how else ('.2', '.8')))
        A = im[y0:y1, int(W * lo):x0 - 3].astype(np.float32)[:, ::-1]; B = im[y0:y1, x1 + 3:int(W * hi)].astype(np.float32)[:, ::-1]
        def lay(seg, flip):
            o = np.zeros((h, w, 3), np.float32); x = 0; f = False
            while x < w:
                q = seg[:, ::-1] if f else seg; k = min(q.shape[1], w - x); o[:, x:x + k] = q[:, :k]; x += k; f = not f
            return o[:, ::-1] if flip else o
        fa = lay(A, False) if A.shape[1] > 18 else None; fb = lay(B[:, ::-1][:, ::-1][:, ::-1], True) if B.shape[1] > 18 else None
        k = np.linspace(0, 1, w)[None, :, None]; k = np.clip((k - .35) / .3, 0, 1)
        fill = fa if fb is None else fb if fa is None else fa * (1 - k) + fb * k
        want = cv2.GaussianBlur(cv2.inpaint(im[max(0, y0 - 30):min(H, y1 + 30), x0:x1], np.pad(mask, ((y0 - max(0, y0 - 30), min(H, y1 + 30) - y1), (0, 0))), 5, cv2.INPAINT_TELEA)[y0 - max(0, y0 - 30):][:h].astype(np.float32), (0, 0), 14)
        fill = fill - cv2.GaussianBlur(fill, (0, 0), 14) + want
        soft = np.maximum(np.clip(cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 2) * 1.4, 0, 1), mask)[..., None]
        out = im.copy(); out[y0:y1, x0:x1] = np.clip(fill * soft + im[y0:y1, x0:x1] * (1 - soft), 0, 255).astype(np.uint8)
        return out
    if how in ('fsr', 'rot'):
        out = im.copy(); pad = 30
        Y0, Y1, X0, X1 = max(0, y0 - pad), min(H, y1 + pad), max(0, x0 - pad), min(W, x1 + pad)
        cm = np.zeros((Y1 - Y0, X1 - X0), np.uint8); cm[y0 - Y0:y0 - Y0 + mask.shape[0], x0 - X0:x0 - X0 + mask.shape[1]] = mask
        crop = im[Y0:Y1, X0:X1]
        if how == 'rot':
            r = im[::-1, ::-1].copy(); g1 = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)[Y0 - 160:Y1, X0:X1].astype(np.float32); g2 = cv2.cvtColor(r, cv2.COLOR_BGR2GRAY)[Y0 - 160:Y1, X0:X1].astype(np.float32)
            (dx, dy), _ = cv2.phaseCorrelate(g1, g2); r = cv2.warpAffine(r, np.float32([[1, 0, -dx], [0, 1, -dy]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
            fillc = r[Y0:Y1, X0:X1].astype(np.float32); ok = cm == 0
            fillc += (crop[ok].astype(np.float32).mean(0) - fillc[ok].mean(0)) * .6
        else:
            fsr = np.zeros_like(crop); cv2.xphoto.inpaint(crop, (1 - cm) * 255, fsr, cv2.xphoto.INPAINT_FSR_BEST); fillc = fsr.astype(np.float32)
            hp = crop.astype(np.float32) - cv2.GaussianBlur(crop.astype(np.float32), (0, 0), 2); k = int((y1 - y0) * 1.1); sh = np.roll(hp, -k, 0); sh[np.roll(cm, -k, 0) > 0] = 0; fillc += np.clip(sh, -10, 10) * .7
        ww = np.maximum(np.clip(cv2.GaussianBlur(cm.astype(np.float32), (0, 0), 2), 0, 1), cm)[..., None]
        out[Y0:Y1, X0:X1] = np.clip(fillc * ww + crop * (1 - ww), 0, 255).astype(np.uint8)
        return out
    if max(up, dn) < 8:
        return cv2.inpaint(im, np.pad(mask, ((y0, H - y1), (x0, W - x1))), 5, cv2.INPAINT_TELEA)
    def fold(i, n):
        i = i % (2 * n); return i if i < n else 2 * n - 1 - i
    fill = np.zeros((h, w, 3), np.float32)
    for t in range(h):
        wt = 1 - t / max(1, h - 1); wt = wt * wt * (3 - 2 * wt)
        if up < 8: wt = 0
        if dn < 8: wt = 1
        r = 0
        if wt > 0: r = r + wt * im[y0 - 1 - fold(t, up), x0:x1].astype(np.float32)
        if wt < 1: r = r + (1 - wt) * im[min(H - 1, y1 + fold(h - 1 - t, dn)), x0:x1].astype(np.float32)
        fill[t] = r
    soft = np.clip(cv2.GaussianBlur(mask.astype(np.float32), (0, 0), 1.2 + u * .6) * 1.5, 0, 1)
    soft = np.maximum(soft, mask.astype(np.float32))[..., None]
    out = im.copy(); out[y0:y1, x0:x1] = np.clip(fill * soft + im[y0:y1, x0:x1] * (1 - soft), 0, 255).astype(np.uint8)
    return out


def even_light(lab, amount):
    """Take out the broad glare and fall-off, keep every carved shadow."""
    if amount <= 0: return lab
    L = lab[..., 0]; h, w = L.shape
    small = cv2.resize(L, (64, max(64, int(64 * h / w))), interpolation=cv2.INTER_AREA)
    med = cv2.medianBlur(small.astype(np.float32), 5)
    lo = cv2.GaussianBlur(med, (0, 0), 13)
    lo = cv2.resize(lo, (w, h), interpolation=cv2.INTER_CUBIC)
    out = lab.copy()
    out[..., 0] = np.clip(L * (1 - amount) + amount * (L * (lo.mean() / np.maximum(lo, 6))), 0, 100)
    for c in (1, 2):
        s = cv2.GaussianBlur(cv2.resize(lab[..., c], (64, max(64, int(64 * h / w))), interpolation=cv2.INTER_AREA), (0, 0), 11)
        s = cv2.resize(s, (w, h), interpolation=cv2.INTER_CUBIC)
        out[..., c] = lab[..., c] + amount * .8 * (s.mean() - s)
    return out


def colour(im, tone, flat, stretch=1.):
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    lab = even_light(lab, flat)
    if tone:
        ta, tb = TONES[tone]
        w = np.clip(1 - np.abs(lab[..., 0] - 45) / 45, .1, 1)
        ma, mb = (lab[..., 1] * w).sum() / w.sum(), (lab[..., 2] * w).sum() / w.sum()
        k = np.clip(lab[..., 0] / 16, 0, 1) * np.clip((101 - lab[..., 0]) / 22, 0, 1)     # leave black and white alone
        if tone == 'charcoal':
            lab[..., 1] = lab[..., 1] * .12 + ta * .88; lab[..., 2] = lab[..., 2] * .12 + tb * .88
        else:
            lab[..., 1] += (ta - ma) * .9 * k; lab[..., 2] += (tb - mb) * .9 * k
    lo, hi = np.percentile(lab[..., 0], (.6, 99.6))
    lo2, hi2 = lo + (min(lo, 5) - lo) * stretch, hi + (max(hi, min(93, hi + 5)) - hi) * stretch
    lab[..., 0] = np.clip((lab[..., 0] - lo) / max(1, hi - lo) * (hi2 - lo2) + lo2, 0, 100)
    return np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)


def arch_cut(im, spec):
    """Cut an arched frame out along a true curve. spec: centre, half-width, spring line, crown (all as a share of the photo's width), squareness."""
    cx, a, yb, top, p = (float(v) for v in spec.split(',')); H, W = im.shape[:2]; k = 4
    t = np.linspace(0, np.pi, 800); c, s = np.cos(t), np.sin(t)
    x = (cx + a * np.sign(c) * np.abs(c) ** (2 / p)) * W * k; y = (yb - (yb - top) * np.abs(s) ** (2 / p)) * W * k
    pts = np.vstack([np.stack([x, y], 1), [[(cx - a) * W * k, H * k], [(cx + a) * W * k, H * k]]]).round().astype(np.int32)
    m = np.zeros((H * k, W * k), np.uint8); cv2.fillPoly(m, [pts], 255); m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA)
    l, r, u = int((cx - a) * W), int(np.ceil((cx + a) * W)), int(top * W)
    return im[u:, l:r], m[u:, l:r]


def own_frame(im, spec):
    """A door photographed in a carved frame of its own: cut the two out of the wall together, and put a threshold where the floor was.
    spec: 'x,y x,y ...' round the frame, then '|left,top,right,bottom' of the threshold, then '|left,top,right,bottom' of the plain upright its wood comes from."""
    pts, sill, wood = spec.split('|'); P = np.float32([[float(v) for v in p.split(',')] for p in pts.split()])
    L, T, R_, B = (int(v) for v in sill.split(',')); l, t, r, b = (int(v) for v in wood.split(','))
    im = im.copy(); w = R_ - L; h = B - T
    plank = cv2.resize(cv2.rotate(im[t:b, l:r], cv2.ROTATE_90_CLOCKWISE), (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    plank = plank / plank.mean(axis=(0, 1)) * np.median(im[t:b, l:r].reshape(-1, 3), axis=0) * np.float32([.96, .96, .96])
    y = np.linspace(0, 1, h)[:, None, None]; shade = np.where(y < .34, .50 + 1.1 * y, 1.02 - .34 * (y - .34)); shade = np.where((y > .34) & (y < .40), 1.16, shade)
    x = np.linspace(-1, 1, w)[None, :, None]; shade = shade * (1 - .34 * np.clip(np.abs(x) - .93, 0, 1) / .07)
    im[T:B, L:R_] = np.clip(plank * shade, 0, 255).astype(np.uint8)
    a = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(a, [np.int32(P * 16)], 255, cv2.LINE_AA, 4)
    x0, y0 = np.floor(P.min(0)).astype(int); x1, y1 = np.ceil(P.max(0)).astype(int); im, a = im[y0:y1, x0:x1], a[y0:y1, x0:x1]
    # what is outside takes the colour of the wood next to it, so no grey shows along the edge
    return np.where((a < 250)[..., None], cv2.inpaint(im, (a < 250).astype(np.uint8), 5, cv2.INPAINT_TELEA) if (a < 250).mean() < .2 else im, im), a


def prep(only):
    (WORK / 'prep').mkdir(parents=True, exist_ok=True); (WORK / 'alpha').mkdir(exist_ok=True)
    for d in doors():
        if only and d['id'] not in only: continue
        im = cv2.imread(str(source(d['src'])), cv2.IMREAD_COLOR)
        own = re.search(r'own=(.+)', d['opts'])
        if own:
            im, a = own_frame(im, own[1]); lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); lab[..., 1:] *= np.float32([.94, .80]); lab[..., 0] = lab[..., 0] * .95 + 1
            cv2.imwrite(str(WORK / 'prep' / f'{d["id"]}.png'), np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)); cv2.imwrite(str(WORK / 'alpha' / f'{d["id"]}.png'), a); print(d['id'], im.shape[1::-1]); continue
        if d['id'] == 'ds-772':          # the label is printed under the door
            im = im[:int(im.shape[0] * .934)]
        arch = re.search(r'arch=([\d.,]+)', d['opts']); alpha = None
        quad = re.search(r'quad=([\d.,;]+)@([\d.]+)', d['opts'])
        if quad:                         # a photograph taken at an angle: four corners of the leaf, and how wide a door it is
            q = np.float32([[float(v) for v in p.split(',')] for p in quad.group(1).split(';')]) * np.float32([im.shape[1], im.shape[0]])
            H = int(min(3000, np.linalg.norm(q[3] - q[0]))); Wd = int(H * float(quad.group(2)))
            sq = cv2.warpPerspective(im, cv2.getPerspectiveTransform(q, np.float32([[0, 0], [Wd, 0], [Wd, H], [0, H]])), (Wd, H), flags=cv2.INTER_AREA if H > 2000 else cv2.INTER_LANCZOS4)
        elif 'cut' in d['opts']: sq = im
        elif arch: sq, alpha = arch_cut(im, arch.group(1))
        else: sq, _ = square_up(im)
        crop = re.search(r'crop=([\d.,]+)', d['opts'])
        if crop:
            l, t, r, b = (float(x) / 100 for x in crop.group(1).split(',')); h, w = sq.shape[:2]
            sq = sq[int(h * t):int(h * (1 - b)), int(w * l):int(w * (1 - r))]
        m = None if 'nolabel' in d['opts'] or 'cut' in d['opts'] or quad or arch else label_mask(sq)
        note = 'label' if m is not None else ''
        if m is not None: sq = heal(sq, m, (re.search(r'heal=(\S+)', d['opts']) or [0, ''])[1])
        if 'smooth' in d['opts']: sq = cv2.fastNlMeansDenoisingColored(sq, None, 2, 8, 3, 11)
        sq = colour(sq, d['tone'], float(d['flat'] or 0), 0 if d['family'] == 'white' else .5 if 'cut' in d['opts'] else 1)
        if alpha is not None:
            cv2.imwrite(str(WORK / 'alpha' / f'{d["id"]}.png'), alpha)
        cv2.imwrite(str(WORK / 'prep' / f'{d["id"]}.png'), sq)
        print(d['id'], im.shape[1::-1], '->', sq.shape[1::-1], note, flush=True)


def finish(low, up, height, texture=.42):
    """The upscaled picture, with the photograph's own fine grain laid back over it."""
    H = height; W = int(round(up.shape[1] * H / up.shape[0]))
    big = cv2.resize(up, (W, H), interpolation=cv2.INTER_AREA)
    base = cv2.resize(low, (W, H), interpolation=cv2.INTER_CUBIC)
    k = H / low.shape[0]
    lab = cv2.cvtColor(big.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); lb = cv2.cvtColor(base.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)[..., 0]
    hp = lb - cv2.GaussianBlur(lb, (0, 0), 1.7 * k)
    hu = lab[..., 0] - cv2.GaussianBlur(lab[..., 0], (0, 0), 1.7 * k)
    lab[..., 0] += np.clip(hp - hu * .6, -7, 7) * texture
    rng = np.random.default_rng(7); lab[..., 0] += cv2.GaussianBlur(rng.normal(0, 1, (H, W)).astype(np.float32), (0, 0), .8) * .9
    lab[..., 0] = np.clip(lab[..., 0], 0, 100)
    out = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)
    b = cv2.GaussianBlur(out, (0, 0), 1.1); return cv2.addWeighted(out, 1.22, b, -.22, 0)


TRIM_F = HERE / 'src' / 'trim.json'
TRIM = json.loads(TRIM_F.read_text()) if TRIM_F.exists() else {}
SLIM = .392                                  # no door is narrower than this, width over height


def widen(im, left, right):
    """Doors are made to size. One photographed narrow is drawn out to a usual width: a little everywhere, the rest in its plain margins."""
    H, W = im.shape[:2]; want = int(round(H * SLIM))
    if want <= W: return im
    W1 = min(want, int(round(W * 1.12))); im = cv2.resize(im, (W1, H), interpolation=cv2.INTER_CUBIC)
    if W1 == want: return im
    rate = np.ones(W1, np.float32); x = np.arange(W1) / W1; extra = want / W1 - 1
    if left >= .5: rate += extra
    else:
        soft = lambda d, m: np.clip(d / (m * .35), 0, 1)          # ease in and out, so no line shows where the stretch begins
        w = np.where(x < left, np.minimum(soft(left - x, left), 1), 0) + np.where(x > 1 - right, np.minimum(soft(x - (1 - right), right), 1), 0)
        rate += w * extra * W1 / w.sum()
    pos = np.concatenate([[0], np.cumsum(rate)]); pos *= want / pos[-1]
    src = np.interp(np.arange(want) + .5, pos, np.arange(W1 + 1)) - .5
    mx = np.tile(src.astype(np.float32), (H, 1)); my = np.tile(np.arange(H, dtype=np.float32)[:, None], (1, want))
    return cv2.remap(im, mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)


def clear_haze(im):
    """A reflection lying over half a door: bring that half's colour and contrast back to the other's."""
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); h, w = lab.shape[:2]; k = 96
    sm = cv2.resize(lab, (k, int(k * h / w)), interpolation=cv2.INTER_AREA); n = sm.shape[0]; s = k * .22
    lo = cv2.GaussianBlur(cv2.medianBlur(sm, 5), (0, 0), s); var = np.sqrt(cv2.GaussianBlur((sm - lo) ** 2, (0, 0), s)); ref = slice(int(n * .62), int(n * .94))
    for c in range(3):
        big = lambda a: cv2.resize(a, (w, h), interpolation=cv2.INTER_CUBIC)
        m, v = np.median(lo[ref, :, c]), np.median(var[ref, :, c]); g = np.clip(v / np.maximum(var[..., c], .3), .8, 1.5) if c == 0 else 1
        lab[..., c] = (lab[..., c] - big(lo[..., c])) * (big(g.astype(np.float32)) if c == 0 else 1) + m + (big(lo[..., c]) - m) * (.12 if c else .2)
    return np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)


def panes(im, kind):
    """Glass and mesh photographed against blue plastic, or against nothing: give them something quiet to look through to."""
    lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L, b = lab[..., 0], lab[..., 2]; y = np.linspace(0, 1, im.shape[0])[:, None]
    if kind == 'frost':                      # blue glass: most of the blue out
        k = cv2.GaussianBlur((b < -1).astype(np.float32), (0, 0), 3)[..., None]; lab[..., 1:] *= 1 - .78 * k; lab[..., 0] -= 3 * k[..., 0]
        return np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)
    m = (b < -3) if kind == 'mesh' else (L > 84) & (np.hypot(lab[..., 1], b) < 12)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_OPEN, np.ones((9, 9))); m = cv2.GaussianBlur(cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((25, 25))).astype(np.float32), (0, 0), 2.5)
    new = lab.copy()
    if kind == 'mesh': new[..., 0] = L * .34 + 8 + 8 * (1 - y); new[..., 1] = .5; new[..., 2] = 4
    else: new[..., 0] = np.minimum(L, 86 - 16 * y) + (L - 97).clip(-6, 3); new[..., 1] = -2; new[..., 2] = 3
    lab = lab * (1 - m[..., None]) + new * m[..., None]
    return np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)


def trim(im, t):
    """The leaf alone, without the frame it was photographed in: the site hangs every door in the same one."""
    h, w = im.shape[:2]; l, u, r, b = (v / 100 for v in t['crop'])
    im = im[int(h * u):int(round(h * (1 - b))), int(w * l):int(round(w * (1 - r)))]
    if t.get('even'): im = clear_haze(im)
    if t.get('glass'): im = panes(im, t['glass'])
    if t.get('warm'):
        lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); lab[..., 2] += t['warm']; lab[..., 1] += t['warm'] * .25; im = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)
    return widen(im, *t['wide']) if t.get('wide') else im


SIZES = [('s', 560, 78), ('m', 1180, 78), ('l', 2240, 76), ('x', 3840, 66)]


def webp(im, path, q):
    from PIL import Image
    Image.fromarray(cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA if im.shape[2] == 4 else cv2.COLOR_BGR2RGB)).save(path, 'WEBP', quality=q, method=5)


def export(only):
    OUT.mkdir(parents=True, exist_ok=True)
    meta_f = HERE / 'src' / 'photos.json'
    meta = json.loads(meta_f.read_text()) if meta_f.exists() else {}
    for d in doors():
        i = d['id']
        if only and i not in only: continue
        low = cv2.imread(str(WORK / 'prep' / f'{i}.png')); up = cv2.imread(str(WORK / 'up' / f'{i}.jpg'))
        top = min(3840, low.shape[0] * 4); t = TRIM.get(i)
        full = finish(low, up, int(round(top / (1 - (t['crop'][1] + t['crop'][3]) / 100))) if t else top)
        if t: full = trim(full, t); full = full if full.shape[0] == top else cv2.resize(full, (int(round(full.shape[1] * top / full.shape[0])), top), interpolation=cv2.INTER_AREA)
        sizes = [z for z in SIZES if z[1] < top * .98]; sizes += [(SIZES[len(sizes)][0], top, 80)] if len(sizes) < len(SIZES) else []
        al = WORK / 'alpha' / f'{i}.png'
        if al.exists():
            a = cv2.resize(cv2.imread(str(al), 0), full.shape[1::-1], interpolation=cv2.INTER_CUBIC)
            a = cv2.GaussianBlur(a, (0, 0), 3); a = np.clip((a.astype(np.float32) - 128) * 5 + 64, 0, 255).astype(np.uint8)
            full = np.dstack([full, a])
        for tag, h, q in sizes:
            w = int(round(full.shape[1] * h / full.shape[0]))
            im = full if h == full.shape[0] else cv2.resize(full, (w, h), interpolation=cv2.INTER_AREA)
            webp(im, OUT / f'{i}-{tag}.webp', q)
        mid = cv2.resize(full[..., :3], (48, 96), interpolation=cv2.INTER_AREA)[12:84, 8:40]
        lab = cv2.cvtColor(mid.astype(np.float32) / 255, cv2.COLOR_BGR2LAB).reshape(-1, 3); m = np.median(lab, axis=0)
        rgb = (cv2.cvtColor(np.float32([[m]]), cv2.COLOR_LAB2BGR)[0, 0][::-1] * 255).round().astype(int).clip(0, 255)
        meta[i] = dict(ar=round(full.shape[1] / full.shape[0], 4), L=round(float(m[0]), 1), a=round(float(m[1]), 1), b=round(float(m[2]), 1), hex='#%02x%02x%02x' % tuple(rgb), arch=al.exists(), src=list(low.shape[1::-1]), sizes={t: h for t, h, _ in sizes})
        print(i, full.shape[1::-1], [round((OUT / f'{i}-{t}.webp').stat().st_size / 1024) for t, _, _ in sizes], meta[i]['hex'], flush=True)
        meta_f.write_text(json.dumps(meta, indent=1))


def pictures():
    rows = []
    for line in (HERE / 'tools' / 'pictures.tsv').read_text().splitlines():
        if line.startswith('#') or not line.strip(): continue
        c = (line.split('\t') + [''] * 6)[:6]; rows.append(dict(zip(('id', 'src', 'crop', 'lift', 'warm', 'sat'), c)))
    return rows


def picprep(only):
    (WORK / 'prep').mkdir(parents=True, exist_ok=True)
    for d in pictures():
        if only and d['id'] not in only: continue
        f = HERE / 'Source material' / d['src'] if '/' in d['src'] else source(d['src'])
        im = cv2.imread(str(f), cv2.IMREAD_COLOR)
        if d['crop']:
            l, t, r, b = (int(v) for v in d['crop'].split(',')); im = im[t:b, l:r]
        lab = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L = lab[..., 0]
        lift = float(d['lift'] or 0)
        if lift:
            n = L / 100; L2 = n ** (1 - lift * .9); soft = cv2.GaussianBlur(n, (0, 0), max(im.shape) / 40)
            k = np.clip(1 - soft * 1.15, 0, 1); L = 100 * (n * (1 - k) + L2 * k)
        lo, hi = np.percentile(L, (.3, 99.7)); L = np.clip((L - lo) / (hi - lo) * (min(98, hi + 3) - max(1, lo * .5)) + max(1, lo * .5), 0, 100); lab[..., 0] = L
        w = float(d['warm'] or 0)
        if w < 0:                                     # take some of the yellow or magenta cast out
            m = (L > 55) & (np.hypot(lab[..., 1], lab[..., 2]) < 22)
            if m.mean() > .02:
                lab[..., 1] += w * np.median(lab[..., 1][m]) * np.clip(L / 40, .2, 1); lab[..., 2] += w * np.median(lab[..., 2][m]) * np.clip(L / 40, .2, 1)
        if w > 0:                                     # or warm a cold shed up, most in the middle tones
            mid = np.exp(-((lab[..., 0] - 52) / 30) ** 2); lab[..., 1] += w * .28 * mid; lab[..., 2] += w * mid
            lab[..., 0] += .22 * (lab[..., 0] - cv2.GaussianBlur(lab[..., 0], (0, 0), max(im.shape) / 45)); lab[..., 0] = np.clip(lab[..., 0], 0, 100)
        if d['sat']: lab[..., 1:] *= float(d['sat'])
        out = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR) * 255, 0, 255).astype(np.uint8)
        cv2.imwrite(str(WORK / 'prep' / f'p-{d["id"]}.png'), out); print(d['id'], out.shape[1::-1])


def picexport(only):
    dest = HERE / 'Website' / 'assets' / 'images' / 'rooms'; dest.mkdir(parents=True, exist_ok=True)
    meta_f = HERE / 'src' / 'pictures.json'; meta = json.loads(meta_f.read_text()) if meta_f.exists() else {}
    for d in pictures():
        i = d['id']
        if only and i not in only: continue
        low = cv2.imread(str(WORK / 'prep' / f'p-{i}.png')); up = cv2.imread(str(WORK / 'up' / f'p-{i}.jpg'))
        face = i in ('directors', 'team', 'award', 'polishing')
        long = min(3840 if max(low.shape) >= 1400 else 2880, max(low.shape) * 4)
        H = int(round(long * low.shape[0] / max(low.shape)))
        full = finish(low, up, H, .5 if face else .34)
        W = full.shape[1]; out = []
        for tag, w in (('s', 720), ('m', 1440), ('l', 2560), ('x', W)):
            if tag in 'lx' and out[-1][1] >= W: break
            w = min(w, W)
            im = full if w == W else cv2.resize(full, (w, int(round(H * w / W))), interpolation=cv2.INTER_AREA)
            webp(im, dest / f'{i}-{tag}.webp', 66 if tag == 'x' else 76); out.append([tag, im.shape[1], im.shape[0], round((dest / f'{i}-{tag}.webp').stat().st_size / 1024)])
        meta[i] = dict(w=W, h=H, sizes={t: w for t, w, h, kb in out}); print(i, out, flush=True)
        meta_f.write_text(json.dumps(meta, indent=1))


if __name__ == '__main__':
    {'prep': prep, 'export': export, 'picprep': picprep, 'picexport': picexport}[sys.argv[1]](set(sys.argv[2:]))
