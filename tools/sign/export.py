"""The rendered sign, cut to size for the website and for the Logos folder."""
from pathlib import Path
import numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).parent; SITE = HERE.parents[1]; A = SITE / 'Website' / 'assets' / 'images' / 'brand'


def cut(f, m=0):
    a = Image.open(HERE / 'out' / f).convert('RGBA'); l, t, r, b = a.getbbox(); return a.crop((l - m, t - m, r + m, b + m))


def small(a, w): return a.resize((w, round(a.height * w / a.width)), Image.LANCZOS)


a = cut('front.png'); small(a, 1000).save(A / 'dsd-front.webp', quality=84, alpha_quality=92, method=6); print('front', a.size)
def floor(f, low=10):
    """On a floor: its shadow dies away before the edge of the picture. Also where the sign itself is, in parts of the picture."""
    a = np.asarray(Image.open(HERE / 'out' / f'{f}.png').convert('RGBA')).astype(np.float32); h, w = a.shape[:2]; solid = np.asarray(Image.open(HERE / 'out' / f'{f}-solid.png').convert('RGBA'))[..., 3:].astype(np.float32) / 255
    y, x = np.mgrid[:h, :w]; e = np.clip(np.minimum(np.minimum(x, w - 1 - x) / (w * .16), np.minimum(y, h - 1 - y) / (h * .10)), 0, 1)[..., None]; e = e * e * (3 - 2 * e)
    a[..., 3:] = np.maximum(solid * 255, np.clip(a[..., 3:] - low * (1 - solid), 0, 255) * e + solid * 0); a = Image.fromarray(np.uint8(np.clip(a, 0, 255)), 'RGBA'); b = a.getbbox(); sb = Image.fromarray(np.uint8(solid[..., 0] * 255)).getbbox(); W, H = b[2] - b[0], b[3] - b[1]
    print(f, a.size, 'sign at', [round((sb[0] - b[0]) / W, 4), round((sb[1] - b[1]) / H, 4), round((sb[2] - b[0]) / W, 4), round((sb[3] - b[1]) / H, 4)]); return a.crop(b)


small(floor('floor'), 1800).save(A / 'dsd-floor.webp', quality=72, alpha_quality=80, method=6)
small(floor('home'), 640).save(A / 'dsd-home.webp', quality=86, alpha_quality=92, method=6)      # in the room on the home page
for f in ('dsd-front', 'dsd-floor', 'dsd-home'): print(f, Image.open(A / f'{f}.webp').size, (A / f'{f}.webp').stat().st_size // 1024, 'KB')
