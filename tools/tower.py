"""The building, from the back of the catalogue: the old name off the roof, and a sky put behind it in place of the white of the page."""
import sys
from pathlib import Path
import cv2
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).parent))
import recat

im = Image.open(recat.SRC / 'l' / '20.png').convert('RGB'); recat.back(im)
a = np.asarray(im.crop((8, 62, 1102, 908))).astype(np.float32); H, W = a.shape[:2]
near = (a.min(2) > 222) & (a.max(2) - a.min(2) < 16); near[430:, :1004] = False; near[612:] = False
n, lab, st, mid = cv2.connectedComponentsWithStats(near.astype(np.uint8)); sky = np.zeros((H, W), np.float32)
for i in range(1, n):
    if st[i][1] < 6 or (st[i][0] > 990 and st[i][4] > 60) or (mid[i][0] > 400 and mid[i][1] < 132 + (mid[i][0] - 405) * .306): sky[lab == i] = 1
# the gaps between the letters, and the leaves at the edge of the trees, are part sky
part = np.clip((a.min(2) - 170) / 62, 0, 1) * cv2.dilate(sky, np.ones((13, 13))) * (np.clip(22 - (a.max(2) - a.min(2)), 0, 10) / 10); m = np.maximum(cv2.GaussianBlur(sky, (0, 0), .8), part)[..., None]
y, x = np.mgrid[0:H, 0:W].astype(np.float32); t = np.clip(y / 640, 0, 1)[..., None]; top, low = np.float32([160, 192, 222]), np.float32([226, 235, 243])
rng = np.random.default_rng(11); c = np.zeros((H, W), np.float32)
for k, w in ((7, .5), (14, .27), (28, .14), (56, .09)): c += w * cv2.resize(rng.random((k, max(2, k // 2))).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC)
c = np.clip((c - .42) / .3, 0, 1) ** 1.2 * .55; s = top * (1 - t) + low * t; s = s * (1 - c[..., None]) + np.float32([247, 249, 251]) * c[..., None]
out = a * (1 - m) + (s * np.clip(a / 252, .9, 1)) * m
Image.fromarray(np.uint8(np.clip(out, 0, 255))).save(recat.SRC.parent / 'extra' / 'tower-clean.png')
