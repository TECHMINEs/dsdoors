#!/usr/bin/env python3
"""Draw the D.S. Doors mark as SVG paths: the firm's own logo (Om, three timber blocks
lettered D S D standing on a log that reads INDIA LTD.), redrawn cleanly.

Needs fontTools and two OFL fonts (Alfa Slab One, Tiro Devanagari Sanskrit):
    python3 tools/logo.py <font dir>
Writes Website/assets/logo.svg, logo-night.svg, mark.svg, favicon.png, apple-touch-icon.png
"""
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

HERE = Path(__file__).resolve().parent.parent
OUT = HERE / 'Website' / 'assets'
FONTS = Path(sys.argv[1])

slab = TTFont(FONTS / 'AlfaSlabOne-Regular.ttf')
deva = TTFont(FONTS / 'TiroDevanagariSanskrit-Regular.ttf')


def glyph_path(font, ch, x, y, size, *, center=None, track=0.0):
    """SVG path for a string, baseline at y, left at x (or centred on `center`)."""
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    upm = font['head'].unitsPerEm
    s = size / upm
    names = [cmap[ord(c)] for c in ch]
    adv = sum(gs[n].width for n in names) * s + track * (len(names) - 1)
    if center is not None:
        x = center - adv / 2
    pen = SVGPathPen(gs)
    cx = x
    for n in names:
        tp = TransformPen(pen, (s, 0, 0, -s, cx, y))
        gs[n].draw(tp)
        cx += gs[n].width * s + track
    return pen.getCommands(), adv


def bbox_width(font, ch, size):
    gs = font.getGlyphSet()
    cmap = font.getBestCmap()
    return sum(gs[cmap[ord(c)]].width for c in ch) * size / font['head'].unitsPerEm


def logo(night=False):
    om_col = '#d9b77f' if night else '#2a170d'
    ring = '#6b3a1c'
    # Om
    om, _ = glyph_path(deva, 'ॐ', 0, 118, 112)
    tiles = []
    letters = 'DSD'
    x0, y0, t, gap = 108, 16, 96, 10
    for i, ch in enumerate(letters):
        x = x0 + i * (t + gap)
        tilt = (-2.2, 1.4, -1.2)[i]
        cx = x + t / 2
        p, _ = glyph_path(slab, ch, 0, y0 + t * .79, t * .78, center=cx)
        tiles.append(f'''<g transform="rotate({tilt} {cx:.1f} {y0 + t:.1f})">
    <rect x="{x}" y="{y0}" width="{t}" height="{t}" rx="5" fill="url(#tile)"/>
    <rect x="{x + 1}" y="{y0 + 1}" width="{t - 2}" height="{t - 2}" rx="4.5" fill="none" stroke="#fff5e6" stroke-opacity=".35"/>
    <rect x="{x + 7}" y="{y0 + 7}" width="{t - 14}" height="{t - 14}" rx="2" fill="none" stroke="#7a3f18" stroke-opacity=".55" stroke-width="1.6"/>
    <path d="{p}" fill="#fbf4e8" stroke="#2a170d" stroke-width="3.2" stroke-linejoin="round" paint-order="stroke"/>
  </g>''')
    # the log: a long beam, end grain on the left
    lx, ly, lw, lh = 76, 116, 342, 46
    india, _ = glyph_path(slab, 'INDIA LTD.', 0, ly + lh * .74, 27, center=lx + 44 + (lw - 44) / 2, track=3.2)
    rings = ''.join(f'<ellipse cx="{lx + 4}" cy="{ly + lh / 2}" rx="{r * .44:.1f}" ry="{r:.1f}" fill="none" stroke="{ring}" stroke-opacity="{.75 - k * .1:.2f}" stroke-width="1.3"/>'
                    for k, r in enumerate([20, 15.5, 11, 6.5, 2.5]))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="-2 0 424 168" role="img" aria-label="D.S. Doors India Ltd.">
  <defs>
    <linearGradient id="tile" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e3a866"/><stop offset=".55" stop-color="#c98443"/><stop offset="1" stop-color="#a8642c"/></linearGradient>
    <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9a466"/><stop offset=".5" stop-color="#b9783c"/><stop offset="1" stop-color="#8e5427"/></linearGradient>
    <radialGradient id="end" cx=".5" cy=".5" r=".6"><stop offset="0" stop-color="#f0c98e"/><stop offset="1" stop-color="#c58a4a"/></radialGradient>
  </defs>
  <path d="{om}" fill="{om_col}"/>
  <path d="M{lx + 4} {ly} H{lx + lw - 10} l10 {lh / 2} -10 {lh / 2} H{lx + 4} Z" fill="url(#beam)"/>
  <path d="M{lx + 30} {ly + 12} q90 -5 180 2 t140 -1 M{lx + 34} {ly + 36} q100 4 200 -1 t110 2" fill="none" stroke="#7a4219" stroke-opacity=".35" stroke-width="1.2"/>
  <ellipse cx="{lx + 4}" cy="{ly + lh / 2}" rx="{lh * .22:.1f}" ry="{lh / 2}" fill="url(#end)" stroke="#7a4219" stroke-width="1.2"/>
  {rings}
  <path d="{india}" fill="#fbf4e8" stroke="#2a170d" stroke-width="2.4" stroke-linejoin="round" paint-order="stroke"/>
  {"".join(tiles)}
</svg>
'''


def mark():
    """One block with the D S D initials, for small places (favicon, footer stamp)."""
    p1, _ = glyph_path(slab, 'DSD', 0, 63, 33, center=50, track=-.5)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img" aria-label="D.S. Doors">
  <defs><linearGradient id="tile" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e3a866"/><stop offset=".55" stop-color="#c98443"/><stop offset="1" stop-color="#a8642c"/></linearGradient></defs>
  <rect x="2" y="2" width="96" height="96" rx="12" fill="url(#tile)"/>
  <rect x="9" y="9" width="82" height="82" rx="5" fill="none" stroke="#7a3f18" stroke-opacity=".55" stroke-width="2"/>
  <path d="{p1}" fill="#fbf4e8" stroke="#2a170d" stroke-width="3.4" stroke-linejoin="round" paint-order="stroke"/>
</svg>
'''


def raster(size, path):
    from PIL import Image, ImageDraw, ImageFont
    sc = 4
    S = size * sc
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # diagonal gradient tile
    grad = Image.new('RGBA', (S, S))
    gp = grad.load()
    a, b, c = (0xe3, 0xa8, 0x66), (0xc9, 0x84, 0x43), (0xa8, 0x64, 0x2c)
    for yy in range(S):
        for xx in range(0, S, 1):
            t = (xx + yy) / (2 * S)
            if t < .55:
                k = t / .55
                col = tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))
            else:
                k = (t - .55) / .45
                col = tuple(int(b[i] + (c[i] - b[i]) * k) for i in range(3))
            gp[xx, yy] = col + (255,)
    mask = Image.new('L', (S, S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, S - 1, S - 1), radius=int(S * .16), fill=255)
    im.paste(grad, (0, 0), mask)
    font = ImageFont.truetype(str(FONTS / 'AlfaSlabOne-Regular.ttf'), int(S * .44))
    txt = 'DS'
    bb = d.textbbox((0, 0), txt, font=font, stroke_width=int(S * .025))
    w, h = bb[2] - bb[0], bb[3] - bb[1]
    d.text(((S - w) / 2 - bb[0], (S - h) / 2 - bb[1]), txt, font=font, fill=(251, 244, 232, 255),
           stroke_width=int(S * .025), stroke_fill=(42, 23, 13, 255))
    im.resize((size, size), Image.LANCZOS).save(path)


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / 'logo.svg').write_text(logo())
    (OUT / 'logo-night.svg').write_text(logo(night=True))
    (OUT / 'mark.svg').write_text(mark())
    raster(64, OUT / 'favicon.png')
    raster(180, OUT / 'apple-touch-icon.png')
    print('logo written')
