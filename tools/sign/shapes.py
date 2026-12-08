"""The sign's letters, drawn once here and used by both the rendered sign and the flat one. Units: a door is .88 wide and 1.32 high."""
import sys
from pathlib import Path
import cv2
import numpy as np
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTCollection, TTFont

HERE = Path(__file__).parent
ROCK = ('/Applications/Microsoft Word.app/Contents/Resources/DFonts/Rockwell Bold.ttf', 0)
DEVA = ('/System/Library/Fonts/Supplemental/DevanagariMT.ttc', 1)
K = .012  # how far a chamfer is eased

# the letters off the old sign: slab-sided, chamfered, made to be cut with a saw. Closed outlines, then the holes.
D = [[(0, 0), (.40, 0), (.50, .10), (.50, .80), (.40, .90), (0, .90), (0, .76), (.07, .76), (.07, .14), (0, .14)],
     [(.21, .14), (.21, .76), (.335, .76), (.36, .735), (.36, .165), (.335, .14)]]
S = [[(0, .80), (.10, .90), (.38, .90), (.48, .80), (.48, .60), (.34, .60), (.34, .735), (.315, .76), (.165, .76), (.14, .735), (.14, .60), (.165, .565), (.48, .355), (.48, .10), (.38, 0),
      (.10, 0), (0, .10), (0, .30), (.14, .30), (.14, .165), (.165, .14), (.315, .14), (.34, .165), (.34, .285), (.315, .32), (0, .53)]]


def font(f):
    p, i = f
    return TTCollection(p).fonts[i] if p.endswith('ttc') else TTFont(p)


def outline(f, ch, n=14):
    """A glyph as closed outlines of plain points, in ems."""
    F = font(f); g = F.getGlyphSet(); name = F.getBestCmap()[ord(ch)]; pen = DecomposingRecordingPen(g); g[name].draw(pen); u = F['head'].unitsPerEm; out, cur = [], []
    for op, a in pen.value:
        if op == 'moveTo': cur = [a[0]]
        elif op == 'lineTo': cur.append(a[0])
        elif op == 'qCurveTo':
            pts = list(a)
            if pts[-1] is None: pts[-1] = cur[0]
            q = []
            for k in range(len(pts) - 1):
                end = pts[k + 1] if k == len(pts) - 2 else ((pts[k][0] + pts[k + 1][0]) / 2, (pts[k][1] + pts[k + 1][1]) / 2); q.append((pts[k], end))
            for c, e in q:
                p0 = cur[-1]
                for t in np.linspace(0, 1, n + 1)[1:]: cur.append(((1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * c[0] + t * t * e[0], (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * c[1] + t * t * e[1]))
        elif op == 'curveTo':
            p0, (c1, c2, e) = cur[-1], a
            for t in np.linspace(0, 1, n + 1)[1:]: cur.append(tuple((1 - t) ** 3 * p0[k] + 3 * t * (1 - t) ** 2 * c1[k] + 3 * t * t * (1 - t) * c2[k] + t ** 3 * e[k] for k in (0, 1)))
        elif op in ('closePath', 'endPath') and cur: out.append(np.array(cur) / u); cur = []
    return out, g[name].width / u


def centre(polys, w=None, h=None):
    """Moved so the middle is at 0,0, and scaled to a width or a height."""
    P = [np.array(p, float) for p in polys]; a = np.concatenate(P); lo, hi = a.min(0), a.max(0); s = w / (hi - lo)[0] if w else h / (hi - lo)[1] if h else 1
    return [(p - (lo + hi) / 2) * s for p in P]


def words(text, w, track):
    x, out = 0, []
    for ch in text:
        if ch == ' ': x += .34 + track; continue
        o, adv = outline(ROCK, ch); out += [p + (x, 0) for p in o]; x += adv + track
    return centre(out, w=w)


SHAPES = {'d': centre(D), 's': centre(S), 'om': centre(outline(DEVA, 'ॐ')[0], h=.40), 'tx': words('INDIA LTD', 2.78, .30)}


def field(polys, hx, hy, px=1000, ss=4):
    """Signed distance to the outline, in units, over a box hx by hy either side of the middle."""
    W, H = int(round(hx * 2 * px)), int(round(hy * 2 * px)); m = np.zeros((H * ss, W * ss), np.uint8)
    cv2.fillPoly(m, [np.int32(np.round(((p * (1, -1) + (hx, hy)) * px * ss - .5) * 16)) for p in polys], 255, cv2.LINE_8, 4)
    d = cv2.distanceTransform(255 - m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE) - cv2.distanceTransform(m, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    return cv2.resize(d, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / (px * ss)


BOX = {'d': (.32, .52), 's': (.32, .52), 'om': (.26, .26), 'tx': (1.50, .16)}
if __name__ == '__main__':
    for k, (hx, hy) in BOX.items():
        f = field(SHAPES[k], hx, hy, 700 if k == 'tx' else 1000); (HERE / 'out').mkdir(exist_ok=True)
        f[::-1].tofile(HERE / 'out' / f'{k}.f32'); a = np.concatenate(SHAPES[k]); print(k, f.shape[1], f.shape[0], a.min(0).round(3), a.max(0).round(3))
        cv2.imwrite(str(HERE / 'out' / f'{k}.png'), np.uint8(np.clip(128 - f * 2000, 0, 255)))
