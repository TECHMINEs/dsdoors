"""Doors that keep the frame they were photographed in are two pictures: the frame with a hole in it, and the leaf that hangs in the hole. This cuts them.
Nothing on the page then has to be clipped to a curve, so the curve is the same in every browser.  python tools/arches.py [id ...]"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageChops, ImageDraw
HERE = Path(__file__).resolve().parent.parent; A = HERE / 'Website' / 'assets' / 'images' / 'doors'
LEAVES = json.loads((HERE / 'src' / 'leaves.json').read_text()); SIZES = json.loads((HERE / 'src' / 'photos.json').read_text()); TRIM = json.loads((HERE / 'src' / 'trim.json').read_text())


def hole(leaf, w, h, grow=0., k=4):
    """The opening, as a mask: straight sides, and a round or a flat arch over them."""
    x0, y0, x1, sp, y1, kind = leaf; x0, y0, x1, y1 = x0 - grow, y0 - grow * .6, x1 + grow, y1 + grow; m, r = (x0 + x1) / 2, (x1 - x0) / 2; t = np.linspace(-1, 1, 400)
    rise = (1 - t ** 2) ** (.5 if kind == 'round' else 1); pts = [(x0, y1)] + [(m + r * a, sp - (sp - y0) * b) for a, b in zip(t, rise)] + [(x1, y1)]
    im = Image.new('L', (w * k, h * k), 0); ImageDraw.Draw(im).polygon([(x / 100 * w * k, y / 100 * h * k) for x, y in pts], fill=255); return im.resize((w, h), Image.BOX)


for i, leaf in LEAVES.items():
    if len(leaf) < 6 or i in TRIM or i not in SIZES or (sys.argv[1:] and i not in sys.argv[1:]): continue
    for tag in SIZES[i].get('sizes') or {'s': 0, 'm': 0, 'l': 0}:
        if tag == 'x': continue
        im = Image.open(A / f'{i}-{tag}.webp').convert('RGBA'); w, h = im.size; al = im.getchannel('A'); q = dict(s=76, m=82).get(tag, 80)
        f = im.copy(); f.putalpha(ImageChops.multiply(al, ImageChops.invert(hole(leaf, w, h)))); f.save(A / f'{i}-f-{tag}.webp', quality=q, method=6)
        x0, y0, x1, _, y1, _ = leaf; v = im.copy(); v.putalpha(ImageChops.multiply(al, hole(leaf, w, h, .35)))
        v.crop((round(x0 * w / 100), round(y0 * h / 100), round(x1 * w / 100), round(min(y1, 100) * h / 100))).save(A / f'{i}-v-{tag}.webp', quality=q, method=6)
    print(i, (w, h))
