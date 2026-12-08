"""The view from the six windows: one valley in the hills, right across the wall.

  python3 valley.py render     works it out, into out/valley.png
  python3 valley.py save       grades it and puts it behind all six (needs Pillow, NumPy and OpenCV)
"""
import sys
from pathlib import Path
HERE = Path(__file__).parent; ORDER = ('801g', '801j', '826', '804', '820', '834')      # as WINDOWS in build.py


def render():
    from windows import run
    run(dict(frag='valley.frag', tex={}, base=dict(w=4860, h=900, n=14, e=.70, u=dict(uSpan=2.3, uTilt=.066, uYaw=.0)), jobs=[dict(out='out/valley.png')]))


def save():
    import cv2
    import numpy as np
    from PIL import Image
    a = cv2.imread(str(HERE / 'out' / 'valley.png'))[..., :3].astype(np.float32) / 255; k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)).astype(np.float32); a = cv2.filter2D(a ** 2.2, -1, k / k.sum()) ** (1 / 2.2) + cv2.GaussianBlur(np.maximum(a - .7, 0), (0, 0), 30) * .12
    c = cv2.cvtColor(np.clip(a, 0, 1), cv2.COLOR_BGR2LAB); l = c[..., 0] / 100; l = np.clip(l + .42 * (l - .52) * (1 - np.abs(2 * l - 1) ** 1.5) + .14 * (l - cv2.GaussianBlur(l, (0, 0), 70)), 0, 1); w = np.clip((l - .55) / .4, 0, 1); c[..., 0] = l * 100; c[..., 1:] *= 1.34; c[..., 1] += w * 2.2; c[..., 2] += w * 4
    v = Image.fromarray(np.uint8(np.clip(cv2.cvtColor(c, cv2.COLOR_LAB2RGB), 0, 1) * 255)); web = HERE.parent.parent / 'Website' / 'assets'; win, p = web / 'images' / 'windows', web / 'images' / 'rooms'
    v.resize((3240, 600), Image.LANCZOS).save(win / 'valley.webp', quality=84, method=6); V = v.resize((int(4860 * 915 / 900), 915), Image.LANCZOS)
    for n, i in enumerate(ORDER):
        x = int((V.width - 588) * n / 5); o = Image.new('RGB', (700, 1000), '#b98a55'); o.paste(V.crop((x, 17, x + 588, 897)), (56, 60))
        for l in 'fs': z = Image.open(win / f'win-{i}-{l}.webp').convert('RGBA'); o.paste(z, (0, 0), z)
        o.save(p / f'win-{i}-m.webp', quality=86, method=6); o.resize((352, 503), Image.LANCZOS).save(p / f'win-{i}-s.webp', quality=84, method=6)


if __name__ == '__main__': {'render': render, 'save': save}[sys.argv[1]]()
