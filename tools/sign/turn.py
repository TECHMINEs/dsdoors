"""The home page's sign, whose letters turn like doors. Writes dsd-turn.webp (every angle in turn.json, in a grid) and dsd-log.webp (the log with nothing on it).
  python3 sign.py 1120 320 'out/turn#.png' home turn
  python3 sign.py 1800 320 out/bare.png home floor bare
  python3 sign.py 1800 64 out/bare-solid.png home floor solid bare
  python3 turn.py"""
import json
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).parent; A = HERE.parents[1] / 'Website' / 'assets' / 'images' / 'brand'
OUTW, COLS = 480, 8                                   # how wide the whole picture would be at this size
PART = (84, 0, 548, 324)                              # the doors' share of the 640-wide picture


def room(f):                                          # the same edges and the same crop as export.py gives dsd-home.webp
    a = np.asarray(Image.open(HERE / 'out' / f'{f}.png').convert('RGBA')).astype(np.float32); h, w = a.shape[:2]; s = np.asarray(Image.open(HERE / 'out' / f'{f}-solid.png').convert('RGBA'))[..., 3:].astype(np.float32) / 255
    y, x = np.mgrid[:h, :w]; e = np.clip(np.minimum(np.minimum(x, w - 1 - x) / (w * .16), np.minimum(y, h - 1 - y) / (h * .10)), 0, 1)[..., None]; e = e * e * (3 - 2 * e)
    a[..., 3:] = np.maximum(s * 255, np.clip(a[..., 3:] - 10 * (1 - s), 0, 255) * e); return Image.fromarray(np.uint8(np.clip(a, 0, 255)), 'RGBA')


box = room('home').getbbox(); k = 1120 / 1800; crop = tuple(round(v * k) for v in box); W = crop[2] - crop[0]; H = round(OUTW * (box[3] - box[1]) / (box[2] - box[0]))
log = room('bare').crop(box).resize((OUTW, H), Image.LANCZOS); log.save(A / 'dsd-log.webp', quality=84, alpha_quality=90, method=6)
ang = json.loads((HERE / 'turn.json').read_text()); p = [round(v * OUTW / 640) for v in PART]; cw, ch = p[2] - p[0], p[3] - p[1]; sheet = Image.new('RGBA', (cw * COLS, ch * -(-len(ang) // COLS)))
for n in range(len(ang)):
    a = Image.open(HERE / 'out' / f'turn{n}.png').convert('RGBA'); q = np.asarray(a).astype(np.float32); q = np.dstack([q[..., :3] * q[..., 3:] / 255, q[..., 3]])          # shrunk with the colour already weighed by how solid it is, so no dark rim
    a = Image.merge('RGBA', [Image.fromarray(q[..., c]).crop(crop).resize((OUTW, H), Image.LANCZOS).convert('L') for c in range(4)]); q = np.asarray(a).astype(np.float32); al = q[..., 3:]; q[..., :3] = np.where(al > 0, q[..., :3] * 255 / np.maximum(al, 1), 0)
    f = np.clip((p[3] - 1 - np.arange(H)) / 9, 0, 1)[:, None]; q[..., 3] *= f; sheet.paste(Image.fromarray(np.uint8(np.clip(q, 0, 255)), 'RGBA').crop(p), (n % COLS * cw, n // COLS * ch))
sheet.save(A / 'dsd-turn.webp', quality=62, alpha_quality=70, method=6)
print('cell', cw, ch, 'at', p, 'of', OUTW, H, 'sheet', sheet.size, (A / 'dsd-turn.webp').stat().st_size // 1024, 'KB', 'log', (A / 'dsd-log.webp').stat().st_size // 1024, 'KB', 'columns', [round(v * OUTW / 640) for v in (244, 394)])
