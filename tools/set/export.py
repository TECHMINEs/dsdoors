"""Puts the two pictures made on the set where the pages look for them."""
import json
from pathlib import Path
from PIL import Image
HERE = Path(__file__).parent; P = HERE.parents[1] / 'Website' / 'assets' / 'images' / 'rooms'; M = HERE.parents[1] / 'src' / 'pictures.json'
meta = json.loads(M.read_text())
def put(i, im, sizes):
    out = {}
    for t, w in sizes: im.resize((w, round(im.height * w / im.width)), Image.LANCZOS).save(P / f'{i}-{t}.webp', quality=84, method=6); out[t] = w
    meta[i] = dict(w=im.width, h=im.height, sizes=out)
u = Image.open(HERE / 'out' / 'unit.png').convert('RGB'); put('display-unit', u.crop((200, 66, 2300, 1791)), (('s', 720), ('m', 1440), ('l', 2100)))
h = Image.open(HERE / 'out' / 'handle.png').convert('RGB'); put('handle', h, (('s', 480), ('m', 870), ('l', 1740)))
M.write_text(json.dumps(meta, indent=1))
