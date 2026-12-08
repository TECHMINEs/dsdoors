"""Draws the 28 foot door on the home page, the way the firm's drawings show a tall door: narrow, a 10 foot part that opens,
a fixed fluted part above it and a carved panel on top. The wood and the carving come from the photographs of two doors.

    python3 tools/tall_door.py
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

IMG = Path(__file__).resolve().parent.parent / 'Website' / 'assets' / 'images'
FT = 200                                  # pixels to a foot
W, H = 7 * FT, 28 * FT
F = 84                                    # the frame
LEAF = H - 10 * FT                        # top of the part that opens
PANEL = F + W - 2 * F                     # bottom of the carved panel, which is square
RAIL = PANEL + 90
rng = np.random.default_rng(28)

photo = lambda i: Image.open(IMG / 'doors' / f'{i}-x.webp').convert('RGB')
teak = np.asarray(photo('dsw-220').crop((520, 800, 1140, 2350)), np.float32)
teak = teak / np.asarray(Image.fromarray(teak.astype(np.uint8)).filter(ImageFilter.GaussianBlur(140)), np.float32) * teak.mean((0, 1))  # even light
teak = np.concatenate([teak, teak[::-1]])  # mirrored, so it repeats without a join
TONE, SPREAD = teak.mean((0, 1)), teak.std((0, 1))


def wood(w, h, across=False):
    if across: return wood(h, w).transpose(1, 0, 2)
    x, y = rng.integers(0, max(1, teak.shape[1] - w)), rng.integers(0, teak.shape[0])
    col = np.arange(x, x + w) % (2 * teak.shape[1]); col = np.where(col >= teak.shape[1], 2 * teak.shape[1] - 1 - col, col)
    return teak[np.arange(y, y + h) % teak.shape[0]][:, col] * rng.uniform(.95, 1.05)


door = np.zeros((H, W, 3), np.float32)


def put(x0, y0, x1, y1, across=False, edge=5, tone=1.0):
    """A flat piece of wood with its edges just eased: lit on the top and left, dark on the right and below."""
    p = wood(x1 - x0, y1 - y0, across) * tone
    for k in range(edge):
        a = (1 - k / edge) * .42
        p[k] *= 1 + a; p[:, k] *= 1 + a * .8; p[-1 - k] *= 1 - a; p[:, -1 - k] *= 1 - a
    door[y0:y1, x0:x1] = p


def reeds(x0, x1, y0, y1, n):
    """Half-round flutes, lit from the upper left."""
    at = np.linspace(x0, x1, n + 1).round().astype(int)
    for a, b in zip(at, at[1:]):
        t = (np.arange(b - a) + .5) / (b - a) * 2 - 1
        nz = np.sqrt(np.clip(1 - t * t, 0, 1))
        light = .30 + .78 * np.clip(-.50 * t + .86 * nz, 0, None) + .22 * np.clip(-.40 * t + .92 * nz, 0, None) ** 18
        door[y0:y1, a:b] = wood(b - a, y1 - y0) * rng.uniform(.95, 1.04) * light[None, :, None]


def shadow(x0, y0, x1, y1, depth, k=.6):
    """The shade a raised edge throws on whatever is set behind it, along the top and the left."""
    for d in range(depth):
        a = 1 - k * (1 - d / depth) ** 1.6
        door[y0 + d, x0:x1] *= a; door[y0:y1, x0 + d] *= a
        door[y0:y1, x1 - 1 - d] *= 1 - k * .5 * (1 - min(1, 2 * d / depth)) ** 1.6


# the frame
put(0, 0, W, F, across=True, tone=.84); put(0, 0, F, H, tone=.84); put(W - F, 0, W, H, tone=.8)
for x in (F - 26, W - F + 20): door[:, x:x + 6] *= .6; door[:, x + 6:x + 9] *= 1.22
door[F - 26:F - 20, F - 26:W - F + 26] *= .6

# the carved panel, in the same teak
c = photo('dsw-734').crop((160, 2296, 1400, 3536)).resize((W - 2 * F, PANEL - F), Image.LANCZOS)
c = np.asarray(c, np.float32); m, s = c.mean((0, 1)), c.std((0, 1))
g = ((c - m) / s).mean(2, keepdims=True)
door[F:PANEL, F:W - F] = np.clip(TONE * .97 + g * np.array([46, 38, 28], np.float32) + ((c - m) / s - g) * 4, 4, 255)
shadow(F, F, W - F, PANEL, 22)
put(F, PANEL, W - F, RAIL, across=True, edge=7)

# the flutes: one run from the rail to the floor, so the joint is all that shows where the door opens
side, mid = 112, 132
x0, x1, cx = F, W - F, W // 2
for y0, y1 in ((RAIL, LEAF), (LEAF, H)):
    put(x0, y0, x0 + side, y1); put(x1 - side, y0, x1, y1); put(cx - mid // 2, y0, cx + mid // 2, y1)
    reeds(x0 + side, cx - mid // 2, y0, y1, 14); reeds(cx + mid // 2, x1 - side, y0, y1, 14)
    shadow(x0, y0, x1, y1, 20 if y0 == RAIL else 10)
door[LEAF - 5:LEAF + 5, x0:x1] *= .16; door[LEAF:, x0:x0 + 5] *= .16; door[LEAF:, x1 - 5:x1] *= .16

# a long bronze pull
hx, hw, hy0, hy1 = x1 - side // 2 - 13, 26, H - 6 * FT, H - int(2.2 * FT)
for d in range(30): door[hy0 + 14:hy1 + 22, hx + hw + d] *= 1 - .5 * (1 - d / 30)
t = (np.arange(hw) + .5) / hw * 2 - 1
bar = np.array([58, 46, 34], np.float32)[None] * (.35 + 1.1 * np.clip(-.5 * t + .86 * np.sqrt(1 - t * t), 0, None) + .9 * np.clip(1 - np.abs(t + .45) * 4, 0, 1))[:, None]
door[hy0:hy1, hx:hx + hw] = bar[None]

# light falls from above
door *= np.linspace(1.04, .93, H, dtype=np.float32)[:, None, None]
out = Image.fromarray(np.clip(door, 0, 255).astype(np.uint8))
for tag, h in (('m', 1200), ('l', 2400)):
    out.resize((h * W // H, h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(.8, 60, 0)).save(IMG / 'ui' / f'tall-door-{tag}.webp', quality=86, method=6)
print(f'frame {F / W:.4%} of the width; the leaf starts {LEAF / H:.4%} down')
