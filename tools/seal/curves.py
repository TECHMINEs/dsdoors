"""Outlines from a smooth grey field, as clean cubic curves. trace(field, level) -> svg path data; fit(points) -> cubics."""
import cv2
import numpy as np


def _bez(c, t): t = t[:, None]; return (1 - t) ** 3 * c[0] + 3 * t * (1 - t) ** 2 * c[1] + 3 * t * t * (1 - t) * c[2] + t ** 3 * c[3]


def _one(p, u, a, b):
    B1, B2 = 3 * u * (1 - u) ** 2, 3 * u * u * (1 - u); B0, B3 = (1 - u) ** 3, u ** 3; A1, A2 = a * B1[:, None], b * B2[:, None]; r = p - (p[0] * (B0 + B1)[:, None] + p[-1] * (B2 + B3)[:, None])
    C = np.array([[(A1 * A1).sum(), (A1 * A2).sum()], [(A1 * A2).sum(), (A2 * A2).sum()]]); X = np.array([(A1 * r).sum(), (A2 * r).sum()]); d = np.linalg.norm(p[-1] - p[0]); det = np.linalg.det(C)
    k = np.linalg.solve(C, X) if abs(det) > 1e-9 else np.array([d / 3, d / 3])
    if min(k) < d * .05 or max(k) > d * 2.5: k = np.array([d / 3, d / 3])
    return np.array([p[0], p[0] + a * k[0], p[-1] + b * k[1], p[-1]])


def fit(p, err, a=None, b=None, depth=0):
    unit = lambda v: v / max(1e-9, np.linalg.norm(v)); n = len(p); w = max(1, min(6, n // 4))
    a = unit(p[w] - p[0]) if a is None else a; b = unit(p[-1 - w] - p[-1]) if b is None else b
    if n < 4: d = np.linalg.norm(p[-1] - p[0]) / 3; return [np.array([p[0], p[0] + a * d, p[-1] + b * d, p[-1]])]
    u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; u = u / u[-1]
    for _ in range(6):
        c = _one(p, u, a, b); q = _bez(c, u); e = np.linalg.norm(q - p, axis=1)
        if e.max() < err: return [c]
        if e.max() > err * 8: break
        d1 = 3 * ((1 - u) ** 2)[:, None] * (c[1] - c[0]) + 6 * (u * (1 - u))[:, None] * (c[2] - c[1]) + 3 * (u * u)[:, None] * (c[3] - c[2]); d2 = 6 * (1 - u)[:, None] * (c[2] - 2 * c[1] + c[0]) + 6 * u[:, None] * (c[3] - 2 * c[2] + c[1])
        den = (d1 * d1).sum(1) + ((q - p) * d2).sum(1); u = np.clip(u - np.where(np.abs(den) > 1e-9, ((q - p) * d1).sum(1) / np.where(np.abs(den) > 1e-9, den, 1), 0), 0, 1); u = np.maximum.accumulate(u)
    s = int(np.clip(np.argmax(e), 2, n - 3)); w = max(1, min(6, s, n - 1 - s)); t = unit(p[s - w] - p[s + w])
    return fit(p[:s + 1], err, a, t, depth + 1) + fit(p[s:], err, -t, b, depth + 1)


def corners(p, span, deg):
    n = len(p); i = np.arange(n); v1 = p[(i - span) % n] - p; v2 = p[(i + span) % n] - p; cs = (v1 * v2).sum(1) / (np.linalg.norm(v1, axis=1) * np.linalg.norm(v2, axis=1) + 1e-9); ang = np.degrees(np.arccos(np.clip(cs, -1, 1))); out = []
    for k in np.argsort(ang):
        if ang[k] > deg: break
        if all(min(abs(k - j), n - abs(k - j)) > span for j in out): out.append(int(k))
    return sorted(out)


def closed(p, err, span=9, deg=112):
    """A closed outline as svg path data."""
    c = corners(p, span, deg) if len(p) > 3 * span else []
    if not c: c = [0]
    q = np.roll(p, -c[0], 0); c = [k - c[0] for k in c] + [len(p)]; q = np.vstack([q, q[:1]]); cs = []
    for s, e in zip(c, c[1:]): 
        seg = q[s:e + 1]
        if len(c) == 2 and len(seg) > 20:       # no corners at all: keep it smooth where it joins
            t = seg[-4] - seg[3]; t = t / max(1e-9, np.linalg.norm(t)); cs += fit(seg, err, -t, t)
        else: cs += fit(seg, err)
    f = lambda v: f'{v:.1f}'.rstrip('0').rstrip('.'); return 'M' + ' '.join(map(f, cs[0][0])) + ''.join('C' + ' '.join(f(v) for pt in k[1:] for v in pt) for k in cs) + 'Z'


def outlines(m, level=.5, area=40):
    """Closed outlines of a grey field, with the edge found to a fraction of a pixel."""
    m = m.astype(np.float32); m = np.pad(m, 2); b = (m > level).astype(np.uint8); cs, _ = cv2.findContours(b, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE); gx, gy = cv2.Sobel(m, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(m, cv2.CV_32F, 0, 1, ksize=3) / 8; out = []
    for c in cs:
        p = c[:, 0].astype(np.float64)
        if abs(cv2.contourArea(c)) < area or len(p) < 8: continue
        for _ in range(3):
            x, y = p[:, 0].astype(np.float32)[None], p[:, 1].astype(np.float32)[None]; v = cv2.remap(m, x, y, cv2.INTER_LINEAR)[0]; a = cv2.remap(gx, x, y, cv2.INTER_LINEAR)[0]; d = cv2.remap(gy, x, y, cv2.INTER_LINEAR)[0]; g = a * a + d * d + 1e-4; k = np.clip((level - v) / g, -8, 8); p[:, 0] += np.clip(a * k, -1.2, 1.2); p[:, 1] += np.clip(d * k, -1.2, 1.2)
        for _ in range(2): p = (np.roll(p, 1, 0) + 2 * p + np.roll(p, -1, 0)) / 4
        out.append(p - 2)
    return out


def trace(m, err=1.2, level=.5, area=40, scale=1., off=(0, 0), **k): return ''.join(closed(p * scale + off, err, **k) for p in outlines(m, level, area))
