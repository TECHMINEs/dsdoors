#!/usr/bin/env python3
"""Crop and size the firm's company photographs (from its own website) for the site."""
from pathlib import Path
from PIL import Image, ImageEnhance

HERE = Path(__file__).resolve().parent.parent
RAW = HERE / 'Source material' / 'raw-images'
OUT = HERE / 'Website' / 'assets' / 'company'
OUT.mkdir(parents=True, exist_ok=True)

JOBS = {
    'directors': ('0643d62b3d.jpg', None),
    'team': ('1871fd2003.jpg', None),
    'team-wide': ('92321c444e.jpg', None),
    'new-plant': ('3dc24a03a2.jpg', (0, 78, 1000, 655)),
    'showroom': ('748a6f3eb2.jpg', None),
    'sign-dusk': ('adf0c42022.jpg', None),
    'cnc': ('c2cb65cb18.jpg', None),
    'award-2002': ('f05561ea67.jpg', (0, 0, 688, 488)),
    'timber-yard': ('80b3d781e6.png', None),
    'timber-logs': ('536b26bcda.jpg', None),
    'dsw-seal': ('7a01c9d56c.png', (0, 262, 500, 500)),
}
for name, (src, box) in JOBS.items():
    im = Image.open(RAW / src).convert('RGB')
    if box:
        im = im.crop(box)
    big = im.copy()
    big.thumbnail((1400, 1400), Image.LANCZOS)
    big.save(OUT / f'{name}.jpg', 'JPEG', quality=86, optimize=True, progressive=True)
    sm = im.copy()
    sm.thumbnail((640, 640), Image.LANCZOS)
    sm.save(OUT / f'{name}-sm.jpg', 'JPEG', quality=82, optimize=True, progressive=True)
    print(name, big.size)
