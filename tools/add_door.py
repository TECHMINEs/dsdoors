#!/usr/bin/env python3
"""Add a door to the site from one photograph, already straight and cropped to the door itself.

  python3 tools/add_door.py photo.jpg teak-carved-door --kind carved --name "Garland" --line "Flowers in deep relief" --price 2358 --model DS-123

Saves the photograph in up to four sizes, lists the door in tools/doors.tsv and records its measurements. Then run build.py.
"""
import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image, ImageOps

HERE = Path(__file__).resolve().parent.parent
SIZES = [('s', 560, 82), ('m', 1180, 82), ('l', 2240, 80), ('x', 3840, 78)]
KINDS = ['carved', 'entrance', 'designer', 'panel', 'veneer', 'glass']


def lab(rgb):
    r, g, b = ((v / 255 / 12.92 if v / 255 <= .04045 else ((v / 255 + .055) / 1.055) ** 2.4) for v in rgb)
    x, y, z = (.4124 * r + .3576 * g + .1805 * b) / .9505, .2126 * r + .7152 * g + .0722 * b, (.0193 * r + .1192 * g + .9505 * b) / 1.089
    x, y, z = (v ** (1 / 3) if v > .008856 else 7.787 * v + 16 / 116 for v in (x, y, z))
    return 116 * y - 16, 500 * (x - y), 200 * (y - z)


p = argparse.ArgumentParser()
p.add_argument('photo')
p.add_argument('id', help='small letters and hyphens: material-style-door')
p.add_argument('--kind', required=True, choices=KINDS)
p.add_argument('--name', required=True)
p.add_argument('--line', required=True)
p.add_argument('--price', type=int, default=0, help='rupees per square foot; leave out for no price')
p.add_argument('--model', default='')
a = p.parse_args()

tsv, photos, trim = HERE / 'tools' / 'doors.tsv', HERE / 'src' / 'photos.json', HERE / 'src' / 'trim.json'
meta = json.loads(photos.read_text())
if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', a.id): sys.exit('The id must be small letters, numbers and hyphens.')
if a.id in meta or re.search(rf'^{a.id}\t', tsv.read_text(), re.M): sys.exit(f'There is already a door called {a.id}.')
if '\t' in a.name + a.line + a.model: sys.exit('Please take the tabs out of the wording.')

im = ImageOps.exif_transpose(Image.open(a.photo)).convert('RGB')
W, H = im.size
if H < W: print('Note: this picture is wider than it is tall. Is it cropped to the door?')
if H < 1180: print(f'Note: {H} pixels tall is small. 2240 or more looks best.')
top = min(H, 3840)
sizes = [z for z in SIZES if z[1] < top * .98]
if len(sizes) < len(SIZES): sizes.append((SIZES[len(sizes)][0], top, 80))
out = HERE / 'Website' / 'assets' / 'images' / 'doors'
for tag, h, q in sizes:
    im.resize((round(W * h / H), h), Image.LANCZOS).save(out / f'{a.id}-{tag}.webp', quality=q, method=6)

px = im.resize((48, 96), Image.LANCZOS).crop((8, 12, 40, 84))
rgb = tuple(sorted(px.getchannel(c).tobytes())[32 * 72 // 2] for c in 'RGB')
L, A, B = lab(rgb)
meta[a.id] = dict(ar=round(W / H, 4), L=round(L, 1), a=round(A, 1), b=round(B, 1), hex='#%02x%02x%02x' % rgb, arch=False, src=[W, H], sizes={t: h for t, h, _ in sizes})
photos.write_text(json.dumps(meta, indent=1))
t = trim.read_text()
trim.write_text(t.replace('{\n', '{\n "%s": {"crop": [0, 0, 0, 0]},\n' % a.id, 1))
json.loads(trim.read_text())
t = tsv.read_text()
row = [a.id, Path(a.photo).name, a.model, a.kind, str(a.price or ''), a.name, a.line]
tsv.write_text(t.rstrip('\n') + '\n' + '\t'.join(row) + '\n')
print(f'Added {a.id}. Now run: python3 build.py')
