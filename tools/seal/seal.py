"""The 1873 seal carved in teak and brass and lit.  python seal.py <map.png> <paint.png> <out.png>  (badge.py draws the first two)"""
import sys
from pathlib import Path
import cv2
import numpy as np
HERE = Path(__file__).parent; N = 2400; C = 1200; F = np.float32
yy, xx = np.mgrid[0:N, 0:N].astype(F); dx, dy = xx - C + .5, yy - C + .5; R = np.hypot(dx, dy); TH = np.arctan2(dy, dx)
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1)); blur = lambda m, s: cv2.GaussianBlur(m, (0, 0), s); rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], F) / 255
lin = lambda c: np.power(np.maximum(c, 0), 2.2); rng = np.random.default_rng(7)
disc = lambda r, w=1.2: np.clip((r - R) / w + .5, 0, 1)
letters = cv2.imread(sys.argv[1])[..., ::-1].astype(F) / 255; assert letters.shape[0] == N, letters.shape
brass_t, inlay, men = letters[..., 0], letters[..., 1], letters[..., 2]
bend = 118 * (dx / 1060) ** 2; by = yy - bend; TOP, BOT = 1308, 1680; MID = (TOP + BOT) / 2      # the banner's arch, as badge.py bends it
end = 1096 - 26 * np.cos(np.clip((by - MID) / ((BOT - TOP) / 2 - 34), -1, 1) * np.pi / 2) ** 2
def box(x0, pad): q = np.stack([np.abs(dx) - (x0 - pad) + 34, np.abs(by - MID) - (BOT - TOP) / 2 + pad + 34]); return np.hypot(*np.maximum(q, 0)) + np.minimum(np.maximum(q[0], q[1]), 0) - 34
bd = box(end, 0); banner = np.clip(.5 - bd, 0, 1)
scene = cv2.imread(sys.argv[2])[..., ::-1].astype(F) / 255; assert scene.shape[0] == N
scene = np.where((dy > 320)[..., None], scene * (1 - .35 * ss(1860, 2185, yy))[..., None], scene)
alb = lin(scene).astype(F); mat = np.zeros((N, N), np.uint8); h = np.zeros((N, N), F)  # 0 enamel, 1 wood, 2 brass
# ---- wood: grain runs out from the middle in the ring, along the banner in the banner
tk = cv2.imread(str(HERE.parent / 'windows' / 'teak.jpg'))[..., ::-1].astype(F) / 255; th, tw = tk.shape[:2]
def wood(u, w): return lin(cv2.remap(tk, (np.mod(u, 2 * tw - 2)).astype(F) - (2 * np.maximum(np.mod(u, 2 * tw - 2) - tw + 1, 0)).astype(F), (np.mod(w, 2 * th - 2)).astype(F) - (2 * np.maximum(np.mod(w, 2 * th - 2) - th + 1, 0)).astype(F), cv2.INTER_LINEAR))
ring = disc(1190) * (1 - disc(1008)); n = 72; seg = np.floor((TH / (2 * np.pi) + .5) * n); fr = (TH / (2 * np.pi) + .5) * n - seg; ofs = rng.uniform(0, 4000, n + 1)[seg.astype(int)].astype(F)
wr = wood((fr - .5) * 260 + ofs, (R - 1000) * 1.6 + ofs * .7) * np.array([.50, .42, .38], F)
tt = np.clip((R - 1008) / (1190 - 1008), 0, 1); prof = np.sqrt(np.clip(1 - (2 * tt - 1) ** 2, 0, 1)) * 34
leafy = 1 - (2 * fr - 1) ** 2; inside = ss(.10, .24, tt) * (1 - ss(.78, .92, tt)); prof = prof + inside * (np.sqrt(np.clip(leafy, 0, 1)) * 20 - 14) - inside * 6 * np.exp(-((fr - .5) / .06) ** 2)
h = np.where(ring > .5, prof, h); alb = np.where((ring > .5)[..., None], wr, alb); mat[ring > .5] = 1
for r0, w, up in ((1182, 15, 24), (1004, 17, 24)):
    d = np.abs(R - r0); q = d < w; h = np.where(q, up * np.sqrt(np.clip(1 - (d / w) ** 2, 0, 1)) + 14, h); mat[q] = 2
bead = 88; bf = ((TH / (2 * np.pi)) * bead) % 1 - .5; bdist = np.hypot(bf * 2 * np.pi * 1022 / bead, R - 1036); q = bdist < 12; h = np.where(q, 12 + 1.6 * np.sqrt(np.clip(144 - bdist ** 2, 0, None)), h); mat[q] = 2
fm = (men > .5) & (R < 985); fd = cv2.distanceTransform(fm.astype(np.uint8), cv2.DIST_L2, 5); h = np.where(fm & (mat == 0), 12 * np.sqrt(np.clip(1 - (1 - np.clip(fd / 11, 0, 1)) ** 2, 0, 1)), h)
im = (inlay > .5) & (R < 980); idt = cv2.distanceTransform(im.astype(np.uint8), cv2.DIST_L2, 5); h = np.where(im, 18 * np.sqrt(np.clip(1 - (1 - np.clip(idt / 11, 0, 1)) ** 2, 0, 1)), h); mat[im] = 2
base = h.copy()
# ---- the banner
q = bd < 0; edge = np.clip(-bd / 16, 0, 1); bh = 62 + 20 * np.sqrt(1 - (1 - edge) ** 2) + 2.2 * (blur(rng.normal(0, 1, (N, N)).astype(F), 2.) * 4) * 0
grain = wood(by * .9 + 700, (xx + 400) * .8); wb = grain * np.array([.30, .215, .175], F); bh = bh + (grain.mean(2) - blur(grain.mean(2), 8)) * 12
alb = np.where(q[..., None], wb, alb); h = np.where(q, bh, h); mat[q] = 1
d2 = np.abs(box(end, 26)); q2 = (d2 < 5); h = np.where(q2, 82 + 6 * np.sqrt(np.clip(1 - (d2 / 5) ** 2, 0, 1)), h); mat[q2] = 2
for sx in (-1, 1):
    for yo in (0,): d3 = np.hypot(dx - sx * 1000, by - MID); q3 = d3 < 19; h = np.where(q3, 80 + 1.2 * np.sqrt(np.clip(361 - d3 ** 2, 0, None)), h); mat[q3] = 2
hard = (brass_t > .5).astype(np.uint8); dt = cv2.distanceTransform(hard, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) + (brass_t - .5) * hard; b = 12; lh = 80 + 30 * np.sqrt(np.clip(1 - (1 - np.clip(dt / b, 0, 1)) ** 2, 0, 1)); h = np.where(hard > 0, blur(lh, 1.1), h); mat[hard > 0] = 2
# ---- light
hs = blur(h, .9); gx, gy = cv2.Sobel(hs, cv2.CV_32F, 1, 0, ksize=3) / 8, cv2.Sobel(hs, cv2.CV_32F, 0, 1, ksize=3) / 8; nz = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); nx, ny = -gx * nz, -gy * nz
Lv = np.array([-.42, -.62, .66]); Lv = Lv / np.linalg.norm(Lv); dif = np.clip(nx * Lv[0] + ny * Lv[1] + nz * Lv[2], 0, 1)
ao = np.clip(1 - (blur(h, 14) - h).clip(0, None) / 60 - (blur(h, 40) - h).clip(0, None) / 110, .25, 1)
def shadow(m, ox, oy, s, a): return 1 - a * blur(cv2.warpAffine(m.astype(F), F([[1, 0, ox], [0, 1, oy]]), (N, N)), s)
sh = np.ones((N, N), F); sh *= np.where(bd > 0, shadow(banner, 14, 26, 20, .62), 1); sh *= np.where((bd < 0) & (hard == 0), shadow(hard, 8, 12, 6, .55), 1)
side = (dx * Lv[0] + dy * Lv[1]) / np.maximum(R, 1); fld = (R < 986) & (bd > 0); sh *= np.where(fld, 1 - .55 * np.exp(-(987 - R) / (18 + 26 * np.clip(side, 0, 1))) * (.35 + .65 * np.clip(side, 0, 1)), 1)
out = alb * ((.42 + .78 * dif) * ao * sh)[..., None]
rx, ry, rz = 2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1; spec = np.clip(rx * Lv[0] + ry * Lv[1] + rz * Lv[2], 0, 1)
e = mat == 0; fs = np.where(fm, 1, shadow(fm, 7, 12, 9, .34)) * np.where(im, 1, shadow(im, 5, 8, 5, .5)); out[e] = (alb * (.99 * sh * fs * (.90 + .10 * ao) * (1 + .55 * (dif - Lv[2])))[..., None])[e] + ((spec ** 30 * .05) * (h > 1))[e][:, None]
w = mat == 1; out[w] += ((spec ** 14 * .055) * ao * sh)[w][:, None] * np.array([1, .93, .82], F)
env = .14 + .70 * ss(-.95, .75, -ry - .3 * rx) + .30 * np.exp(-((ry + .55) / .16) ** 2) - .10 * np.exp(-((ry - .12) / .12) ** 2); env = env + .30 * (nz > .985) * ((hard > 0) | im); m2 = mat == 2; br = lin(rgb('#e2b65c')) * 1.0
sat = np.array([1, .88, .62], F); bc = (br[None, None] * env[..., None] ** (np.array([1., 1.12, 1.45], F))) * 1.5 * ao[..., None] * (.55 + .45 * sh)[..., None] + (spec ** 40 * .85 * sh)[..., None] * np.array([1, .92, .72], F); out[m2] = bc[m2]
out = np.power(np.clip(out, 0, 1), 1 / 2.2); out = np.clip(out + rng.normal(0, .004, (N, N, 1)), 0, 1); a = np.clip(1197.5 - R, 0, 1) ; a = np.where(bd < 0, np.maximum(a, banner), a)
png = (np.dstack([out[..., ::-1], a]) * 255).round().astype(np.uint8); cv2.imwrite(sys.argv[3] if len(sys.argv) > 3 else str(HERE / 'out' / 'seal.png'), png)
