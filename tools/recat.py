"""Brings the 2025-26 catalogue up to date: the firm is D.S. Doors and began in 1961, so the old group's name, emblem and dates come off every page.

Reads   Source material/catalogue-2025/l/NN.png       the pages as they were
        Source material/catalogue-2025/labels.jsonl   every line of type on them and where it is (tools/ocr.swift)
Writes  Website/assets/images/catalogue/NN-{s,m,l}.webp and the PDF
"""
import json, re, subprocess, sys, tempfile
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import pymupdf

HERE = Path(__file__).parents[1]; SRC = HERE / 'Source material' / 'catalogue-2025'; A = HERE / 'Website' / 'assets'
F = '/Applications/Microsoft Word.app/Contents/Resources/DFonts/'
SCHOOL, BOOK, CAL, CALB = F + 'Century Schoolbook Bold.ttf', F + 'Bookman Old Style.ttf', F + 'Calibri.ttf', F + 'Calibrib.ttf'
INK, BROWN = (35, 31, 32), (110, 75, 58)
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
SS = 4


def shot(html, w, h):
    """A bit of artwork on nothing, as a picture."""
    d = Path(tempfile.mkdtemp()); (d / 'a.html').write_text(f'<!doctype html><meta charset="utf-8"><style>*{{margin:0}}body{{width:{w}px;height:{h}px;overflow:hidden}}</style>{html}')
    subprocess.run([CHROME, '--headless=new', f'--user-data-dir={d}/p', '--no-first-run', '--hide-scrollbars', '--default-background-color=00000000', f'--window-size={w},{h}', '--force-device-scale-factor=2', f'--screenshot={d}/a.png', f'file://{d}/a.html'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    return Image.open(d / 'a.png').convert('RGBA')


def type_(im, text, x, y, size, font, fill, anchor='ls', blur=0.):
    """A line of type, drawn large and brought down. x, y are in the page's pixels."""
    f = ImageFont.truetype(font, int(round(size * SS))); l, t, r, b = f.getbbox(text, anchor=anchor); pad = 8 * SS
    m = Image.new('L', (r - l + 2 * pad, b - t + 2 * pad), 0); ImageDraw.Draw(m).text((pad - l, pad - t), text, font=f, fill=255, anchor=anchor)
    X, Y = x * SS + l - pad, y * SS + t - pad; ox, oy = int(X // SS), int(Y // SS); big = Image.new('L', ((m.width // SS + 2) * SS, (m.height // SS + 2) * SS), 0); big.paste(m, (int(round(X - ox * SS)), int(round(Y - oy * SS))))
    s = big.resize((big.width // SS, big.height // SS), Image.BOX)
    if blur: s = Image.fromarray(cv2.GaussianBlur(np.asarray(s), (0, 0), blur))
    im.paste(Image.new('RGB', s.size, fill), (ox, oy), s)


def para(im, x, y, w, pitch, size, runs):
    """Justified type. runs: [(text, bold)]"""
    f = [ImageFont.truetype(p, int(size * SS)) for p in (CAL, CALB)]; ws = [(t, b) for s, b in runs for t in s.split()]; W = w * SS; sp = f[0].getlength(' '); lines, cur, n = [], [], 0.
    for t, b in ws:
        k = f[b].getlength(t)
        if cur and n + sp + k > W: lines.append(cur); cur, n = [], 0.
        n += k + (sp if cur else 0); cur.append((t, b, k))
    lines.append(cur); m = Image.new('L', (W + 40, int(pitch * SS * (len(lines) + 1))), 0); d = ImageDraw.Draw(m)
    for i, ln in enumerate(lines):
        gap = (W - sum(k for *_, k in ln)) / max(1, len(ln) - 1) if i < len(lines) - 1 else sp; px = 0.
        for t, b, k in ln: d.text((px, (i + .8) * pitch * SS), t, font=f[b], fill=255, anchor='ls'); px += k + gap
    s = m.resize((m.width // SS, m.height // SS), Image.BOX); im.paste(Image.new('RGB', s.size, INK), (int(x), int(y)), s); return len(lines)


def fill(im, box, c=(255, 255, 255)): ImageDraw.Draw(im).rectangle(box, fill=c)


def wipe(im, box, dark=None, grow=3):
    """Takes the type out of a box and closes the picture over it. Gives back where it was, and whether it was dark."""
    x, y, w, h = (int(round(v)) for v in box); p = 14; l, t, r, b = max(0, x - p), max(0, y - p), min(im.width, x + w + p), min(im.height, y + h + p); a = np.asarray(im.crop((l, t, r, b)))[..., ::-1].copy()
    g = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY).astype(np.float32); core = g[p - 2:p + h + 2, p - 2:p + w + 2]; med = np.median(core)
    bg = cv2.medianBlur(a, 41) if min(a.shape[:2]) > 41 else cv2.medianBlur(a, 21); bg = cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY).astype(np.float32)
    if dark is None: dark = med > 190 or ((core < med - 70).mean() > (core > med + 45).mean() * 1.3)
    m = ((bg - g) > 42) if dark else ((g - np.minimum(bg, med + 25)) > 34) & (g > 150)
    k = np.zeros_like(m); k[p - 4:p + h + 4, p - 4:p + w + 4] = True; m &= k
    if not dark: m[(g > 226).mean(1) > .72] = False          # the white of the page under a picture is not type
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8)); keep = np.zeros_like(m)
    for i in range(1, n):
        X, Y, Wd, Ht, ar = st[i]
        if ar >= 5 and Wd < w * .6 and Ht <= h + 10: keep |= lab == i
    ys, xs = np.where(keep)
    if len(xs) < 20: return None
    col = keep.sum(0) > 0; row = keep.sum(1) > max(2, keep.sum(1).max() * .16); xs = np.where(col)[0]; ys = np.where(row)[0]
    im2 = cv2.inpaint(a, cv2.dilate(keep.astype(np.uint8) * 255, np.ones((2 * grow + 1,) * 2)), 4, cv2.INPAINT_TELEA); im.paste(Image.fromarray(im2[..., ::-1]), (l, t))
    return (l + xs[0], t + ys[0], l + xs[-1] + 1, t + ys[-1] + 1), dark


def measure(im, box, old, font=SCHOOL):
    """How big the type in a box is, from how long the line is."""
    r = wipe(im.copy(), box)
    if r is None: return None
    (x0, y0, x1, y1), _ = r; f = ImageFont.truetype(font, 400); size = (x1 - x0) / (f.getlength(old) / 400); byh = (y1 - y0) / (-f.getbbox('D', anchor='ls')[1] / 400); return size if .8 < size / byh < 1.25 else None


def relabel(im, box, old, new, font=SCHOOL, fillc=None, size=None):
    r = wipe(im, box)
    if r is None: print('   could not read', old, box); return
    (x0, y0, x1, y1), dark = r; f = ImageFont.truetype(font, 400); own = (x1 - x0) / (f.getlength(old) / 400); byh = (y1 - y0) / (-f.getbbox('D', anchor='ls')[1] / 400)
    if not size: size = own if .8 < own / byh < 1.25 else byh
    if abs(x1 - x0 - f.getlength(old) / 400 * size) > 40: x0 = x1 = box[0] + box[2] / 2      # half the word was missed: trust where the reader found it
    w = f.getlength(new) / 400 * size
    cap = -f.getbbox('D', anchor='ls')[1] / 400 * size; mid = box[1] + box[3] / 2 + cap / 2
    if y1 - y0 > cap * 1.18 or abs(y1 - mid) > 5: y1 = mid      # the edge of the picture was read as part of the word
    type_(im, new, (x0 + x1) / 2 - w / 2, y1 - .5, size, font, fillc or (INK if dark else (252, 251, 249)), blur=.35)


def header(im, box):
    """'DSW - VENEER DOORS' along the top of a page: the first word goes and the rest moves up to the margin."""
    x, y, w, h = (int(v) for v in box); a = np.asarray(im).copy(); t, b = y - 8, y + h + 10; s = a[t:b]; m = s.min(2) < 190; m[:, :x - 8] = False; m[:, x + w + 12:] = False
    col = m.any(0); seg = []; on = False
    for i, c in enumerate(col):
        if c and not on: st = i; on = True
        if not c and on: seg.append((st, i)); on = False
    cap = max(np.where(m[:, p:q].any(1))[0].ptp() if hasattr(np.ndarray, 'ptp') else np.ptp(np.where(m[:, p:q].any(1))[0]) for p, q in seg[:3]); k = 3
    while np.ptp(np.where(m[:, seg[k][0]:seg[k][1]].any(1))[0]) < cap * .4: k += 1
    x0, x1 = seg[0][0], seg[k][0]; end = seg[-1][1] + 4; run = s[:, x1 - 1:end].copy(); s[:, x0 - 3:end] = 255; s[:, x0 - 1:x0 - 1 + run.shape[1]] = run; a[t:b] = s; im.paste(Image.fromarray(a), (0, 0))


def put(im, art, x, y, w):
    a = art.resize((int(w), int(round(art.height * w / art.width))), Image.LANCZOS); im.paste(a, (int(x), int(y)), a)


def main():
    art = lambda n, w, h: shot(f'<img src="file://{A}/images/brand/{n}" style="display:block;width:{w}px;height:{h}px">', w, h)
    em, emn, dsd = art('emblem.svg', 586, 400), art('emblem-night.svg', 586, 400), Image.open(A / 'images' / 'brand' / 'dsd-front.webp').convert('RGBA')
    rows = [json.loads(l) for l in (SRC / 'labels.jsonl').read_text().splitlines()]; pages = {}
    old = cv2.cvtColor(np.asarray(Image.alpha_composite(Image.new('RGBA', em.size, (255, 255, 255, 255)), em).convert('RGB')), cv2.COLOR_RGB2GRAY)
    for n in range(1, 21):
        im = pages[n] = Image.open(SRC / 'l' / f'{n:02d}.png').convert('RGB')
        if n % 2 and 3 <= n <= 19:       # the emblem at the top of the right-hand pages: find its oval, which has not changed
            g = cv2.cvtColor(np.asarray(im.crop((1100, 20, 1650, 340))), cv2.COLOR_RGB2GRAY); best = max(((lambda r: (cv2.minMaxLoc(r)[1], cv2.minMaxLoc(r)[3], w))(cv2.matchTemplate(g, cv2.resize(old, (w, w * 400 // 586), interpolation=cv2.INTER_AREA), cv2.TM_CCOEFF_NORMED)) for w in range(240, 320, 2)), key=lambda v: v[0])
            sc, (ex, ey), ew = best; ex += 1100; ey += 20; eh = ew * 400 // 586; print(n, 'emblem', round(sc, 2), ex, ey, ew)
            if n == 3:
                a = np.asarray(im).copy(); reg = a[ey - 8:ey + eh + 8, ex - 8:ex + ew + 8]; k = (cv2.cvtColor(reg, cv2.COLOR_RGB2GRAY) < 150).astype(np.uint8) * 255; a[ey - 8:ey + eh + 8, ex - 8:ex + ew + 8] = cv2.inpaint(reg, cv2.dilate(k, np.ones((9, 9))), 6, cv2.INPAINT_TELEA); im.paste(Image.fromarray(a), (0, 0))
            else: fill(im, (ex - 8, ey - 8, ex + ew + 8, ey + eh + 8))
            put(im, em, ex, ey, ew)
        labels = []
        for d in rows:
            if d['f'] != f'{n:02d}.png' or n in (2, 20) or 'GROUP' in d['t'] or 'DSW' not in d['t'].upper(): continue
            t = d['t'].strip(' *.,'); b = d['b']
            if n == 1:
                if t == 'DSW': continue
                relabel(im, b, t, t.replace('DSW', 'DS'), CAL); continue
            if 'DSWCP' in t: fill(im, (90, int(b[1]) - 6, 1190, int(b[1] + b[3]) + 5)); type_(im, t.replace('DSWCP/', ''), 98, b[1] + b[3] - 6.5, 1074 / (ImageFont.truetype(CAL, 400).getlength(t) / 400), CAL, (60, 52, 50)); continue
            if b[1] < 260 and b[0] < 200 and b[3] > 26: header(im, b); continue
            if b[1] < 260 and b[0] > 1200: continue      # inside the emblem, which is put on whole
            t = re.sub(r'(DSW)[ _-]+(?=\d)', r'\1-', t).replace('DSW-S0', 'DSW-80'); labels.append((b, t))
        if labels:                       # every label on a page the same size, except where one was set small on purpose
            est = {i: measure(im, b, t) for i, (b, t) in enumerate(labels)}; ok = [v for v in est.values() if v]; med = float(np.median(ok)) if ok else None; print(n, len(labels), 'labels', med and round(med, 1))
            for i, (b, t) in enumerate(labels):
                if n == 13 and t in ('DSW-804', 'DSW-834'):      # these two sit too near an edge to read cleanly, so they are placed by hand
                    l, t0, r, b0, cx, base = (164, 1710, 314, 1744, 237, 1739) if t == 'DSW-804' else (476, 2114, 620, 2150, 548, 2142); a = np.asarray(im).copy().astype(np.float32); u = cv2.GaussianBlur(a[t0 - 4:t0 - 1, l:r].mean(0, keepdims=True), (9, 1), 0); v = u if t == 'DSW-804' else cv2.GaussianBlur(a[b0:b0 + 2, l:r].mean(0, keepdims=True), (9, 1), 0); k = np.linspace(0, 1, b0 - t0)[:, None, None]; a[t0:b0, l:r] = u * (1 - k) + v * k + np.random.default_rng(3).normal(0, 1.2, (b0 - t0, r - l, 1)); im.paste(Image.fromarray(np.uint8(a.clip(0, 255))), (0, 0)); type_(im, t.replace('DSW', 'DS'), cx, base, med, SCHOOL, (254, 252, 246), 'ms', .35); continue
                v = est[i]; relabel(im, b, t, t.replace('DSW', 'DS'), size=v if v and v < med * .72 else med)
    cover(pages[1], emn, dsd); message(pages[2]); back(pages[20])
    out = A / 'images' / 'catalogue'; doc = pymupdf.open(); only = [int(v) for v in sys.argv[1:]]
    for n, im in pages.items():
        for tag, w, h, q in (('l', 1650, 2350, 80), ('m', 900, 1282, 80), ('s', 200, 285, 80)): (im if tag == 'l' else im.resize((w, h), Image.LANCZOS)).save(out / f'{n:02d}-{tag}.webp', quality=q, method=6)
        j = Path(tempfile.mkdtemp()) / 'p.jpg'; im.save(j, quality=82, optimize=True, progressive=True); doc.new_page(width=594, height=846).insert_image(pymupdf.Rect(0, 0, 594, 846), filename=str(j))
    doc.set_metadata({'title': 'D.S. Doors India Ltd., catalogue 2025-26', 'author': 'D.S. Doors India Ltd.'}); doc.save(A / 'files' / 'ds-doors-catalogue-2025-26.pdf', deflate=True, garbage=4); print('pdf', (A / 'files' / 'ds-doors-catalogue-2025-26.pdf').stat().st_size // 1024, 'KB')


def cover(im, emn, dsd):
    a = np.asarray(im).copy()
    # the panel of flags: nothing but wall and pillar behind it, so the wall above runs down to the wall below
    x0, x1, y0, y1 = 182, 514, 962, 1172; top, bot = a[y0 - 10:y0].astype(np.float32), a[y1:y1 + 10].astype(np.float32); t = np.linspace(0, 1, y1 - y0)[:, None, None]
    col = top.mean(0)[None, x0:x1] * (1 - t) + bot.mean(0)[None, x0:x1] * t; col += cv2.GaussianBlur(np.random.default_rng(2).normal(0, 3, col.shape[:2]), (0, 0), 1.2)[..., None] * 1.6; e = np.ones((y1 - y0, x1 - x0), np.float32); e[:, :6] *= np.linspace(0, 1, 6); e[:, -6:] *= np.linspace(1, 0, 6); e = e[..., None]
    a[y0:y1, x0:x1] = np.clip(a[y0:y1, x0:x1] * (1 - e) + col * e, 0, 255)
    # the old emblem and the old name at the foot
    for l, tt, r, b in ((830, 2040, 1216, 2312), (1196, 2100, 1590, 2238)):
        s = a[tt:b, l:r]; h = cv2.cvtColor(s, cv2.COLOR_RGB2HSV); g = s.mean(2); k = ((g > 168) | ((h[..., 1] > 105) & (h[..., 0] > 168)) | ((h[..., 1] > 105) & (h[..., 0] < 4))).astype(np.uint8) * 255
        if l < 1000: cv2.ellipse(k, (1024 - l, 2177 - tt), (148, 100), 0, 0, 360, 255, -1)
        a[tt:b, l:r] = cv2.inpaint(s, cv2.dilate(k, np.ones((15, 15))), 9, cv2.INPAINT_TELEA)
    im.paste(Image.fromarray(a), (0, 0)); put(im, emn, 846, 2052, 360)
    sh = Image.new('RGBA', dsd.size, (0, 0, 0, 0)); sh.putalpha(dsd.getchannel('A').point(lambda v: v * 120 // 255)); sh = sh.resize((260, round(dsd.height * 260 / dsd.width)), Image.LANCZOS); sh.putalpha(Image.fromarray(cv2.GaussianBlur(np.asarray(sh.getchannel('A')), (0, 0), 5))); im.paste(sh, (1258, 2050), sh); put(im, dsd, 1254, 2044, 260)
    for (l, t, r, b), text, x, y, size, font in (((1240, 1772, 1572, 1836), 'Since 1961', 1556, 1827, 299 / (ImageFont.truetype(BOOK, 400).getlength('Since 1977') / 400), BOOK), ((1198, 2230, 1582, 2290), 'www.dsdoors.net', 1565, 2272, 355 / (ImageFont.truetype(CAL, 400).getlength('www.dsdoors.net') / 400), CAL)):
        a = np.asarray(im.crop((l, t, r, b))).copy(); g = a.min(2).astype(np.float32); k = ((g - cv2.medianBlur(np.uint8(g), 51)) > 30).astype(np.uint8) * 255; im.paste(Image.fromarray(cv2.inpaint(a, cv2.dilate(k, np.ones((7, 7))), 5, cv2.INPAINT_TELEA)), (l, t)); type_(im, text, x, y, size, font, (250, 250, 248), 'rs', .4)
    # a gold seal in place of the old one
    stars = ''.join(f'<path transform="rotate({k}) translate(0 -232) scale({s})" d="M0-10 2.9-3.1 9.5-3.1 4.2 1.2 6.2 8.1 0 4 -6.2 8.1-4.2 1.2-9.5-3.1-2.9-3.1z" fill="#8a5f17"/>' for k, s in ((74, 1), (82, 1.35), (90, 1.7), (98, 1.35), (106, 1), (-74, 1), (-82, 1.35), (-90, 1.7), (-98, 1.35), (-106, 1)))
    seal = shot(f'''<style>svg{{position:absolute;left:0;top:0}}.a,.b,.c{{position:absolute;border-radius:50%}}.a{{inset:6px;background:conic-gradient(from 20deg,#f8e08a,#b07a1c,#fff2b4,#c08a24,#8a5a12,#f4d878,#fff6c8,#b98524,#7d4f10,#f0d070,#fbe9a0,#b8801f,#f8e08a);box-shadow:0 8px 14px rgba(0,0,0,.35)}}.b{{inset:24px;background:radial-gradient(circle at 34% 24%,#fff3b8,#f1cf66 42%,#d09a2e 78%,#bd8522);box-shadow:inset 0 2px 5px rgba(255,255,255,.8),inset 0 -3px 7px rgba(90,50,0,.5),0 0 0 2px #8d5f14}}.c{{inset:124px;background:conic-gradient(from 10deg,#f7f3ea,#b9b2a4,#fffdf8,#c9c2b4,#f5f1e8,#aaa293,#fffdf6,#c2bbac,#f7f3ea);box-shadow:inset 0 3px 9px rgba(60,40,10,.6),0 0 0 4px #a8761d,0 0 0 8px #f7e196}}</style>
<div class="a"></div><div class="b"></div><div class="c"></div><svg width="600" height="600" viewBox="-300 -300 600 600"><defs><path id="t" d="M-210 0A210 210 0 0 1 210 0"/><path id="u" d="M-243 0A243 243 0 0 0 243 0"/><linearGradient id="g" x2="0" y2="1"><stop stop-color="#b98322"/><stop offset=".45" stop-color="#7d4e0e"/><stop offset=".55" stop-color="#a06c18"/><stop offset="1" stop-color="#5e380a"/></linearGradient></defs>
<g font-family="Futura" font-weight="700" fill="#4c300c" text-anchor="middle"><text font-size="50" letter-spacing="5"><textPath href="#t" startOffset="50%">D.S. DOORS</textPath></text><text font-size="42" letter-spacing="5"><textPath href="#u" startOffset="50%">INDIA LIMITED</textPath></text></g>{stars}
<g text-anchor="middle" font-family="Bookman Old Style, Georgia, serif" font-weight="700"><text y="-44" font-size="44" font-style="italic" fill="#6b4310">Since</text><text y="66" font-size="122" letter-spacing="-4" fill="url(#g)">1961</text></g><path d="M-92 92H92" stroke="#a5752a" stroke-width="3"/><path transform="translate(0 92) scale(1.5)" d="M0-10 2.9-3.1 9.5-3.1 4.2 1.2 6.2 8.1 0 4 -6.2 8.1-4.2 1.2-9.5-3.1-2.9-3.1z" fill="#8a5f17"/></svg>''', 600, 600)
    put(im, seal, 43, 176, 612)


def message(im):
    fill(im, (836, 322, 1570, 945))
    para(im, 847, 326, 708, 38, 27.5, [("My family has been in this business for centuries. In 1961 I laid the foundation stone of D.S. Doors, as D.S. Wood Work Industry, and with the skills I inherited as ‘VIRASAT’ it became D.S. Doors India Ltd. Since 2006 the company has been run by my elder son", 0), ('D.K. Jangid (Managing Director),', 1),
         ('who takes keen interest in designing and all CNC manufacturing processes. He is a Master in Architecture, has studied new technologies for intelligent buildings and interior designing, and has over 20 years of experience as a Wood Consultant. My younger son', 0), ('Kunal Jangid (Director),', 1), ('MBA, LLM, with a diploma in interior design, is also part of the company.', 0)])
    k = ImageFont.truetype(CALB, 400).getlength('(Founder Chairman & Managing Director)') / 400; fill(im, (1100, 1192, 1575, 1232)); type_(im, '(Founder and Chairman)', 1120, 1217, 437 / k, CALB, BROWN)
    l, t, r, b = 938, 1864, 1546, 1904; a = np.asarray(im.crop((l, t, r, b))).copy(); m = (a.min(2) > 118).astype(np.uint8) * 255; im.paste(Image.fromarray(cv2.inpaint(a, cv2.dilate(m, np.ones((7, 7))), 5, cv2.INPAINT_TELEA)), (l, t)); type_(im, 'WPCP Doors & Windows', 1241, 1898, 540 / (ImageFont.truetype(CAL, 400).getlength('DSWCP WPCP Doors & Windows') / 400), CAL, (246, 244, 240), 'ms', .3)


def back(im):
    k = 1650 / 1100; a = np.asarray(im).copy().astype(np.float32); S3 = a.copy()
    # the old name off the roof, and the frame that held it: sky again, except where there is a tree
    m = np.zeros(a.shape[:2], np.float32); cv2.fillPoly(m, [np.int32(q) for q in ([(0, 470), (0, 300), (180, 190), (470, 25), (530, 30), (532, 168), (500, 176), (472, 158), (464, 148), (424, 148), (410, 192), (356, 288), (262, 352), (246, 372), (236, 430), (196, 474), (188, 520), (150, 470)],)], 1)
    tree = (S3[..., 1] > S3[..., 0] + 4) & (S3[..., 1] > S3[..., 2] + 6) & (S3.mean(2) < 170); tree = cv2.morphologyEx(tree.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3))); tree = cv2.morphologyEx(tree, cv2.MORPH_CLOSE, np.ones((9, 9))); tree[:, 260:] = 0
    nn, lab, st, _ = cv2.connectedComponentsWithStats(tree); big = np.zeros_like(tree)
    for i in range(1, nn):
        if st[i][4] > 2500: big |= (lab == i).astype(np.uint8)
    m = np.where(big > 0, 0, m); m = cv2.GaussianBlur(m, (0, 0), 1.6)[..., None]; a = a * (1 - m) + np.float32([250, 250, 251]) * m
    q = np.zeros(a.shape[:2], np.float32); cv2.fillPoly(q, [np.int32(np.float32([(586, 612.5), (693, 627), (693, 655), (586, 643)]) * 16)], 1, cv2.LINE_AA, 4); q = cv2.GaussianBlur(q, (0, 0), .7)[..., None]; a = a * (1 - q) + np.float32([249, 246, 242]) * q      # the old name on the board over the door
    im.paste(Image.fromarray(np.uint8(np.clip(a, 0, 255))), (0, 0))
    fill(im, (1325, 868, 1620, 905)); type_(im, 'Our Showroom', 1464, 896, 26, CAL, INK, 'ms')
    f = ImageFont.truetype(SCHOOL, 400).getlength('D.S. DOORS INDIA LIMITED') / 400 * 41 / 2; fill(im, (0, 912, 1650, 968)); type_(im, 'D.S. DOORS INDIA LIMITED', 825, 957, 41, SCHOOL, (190, 128, 88), 'ms')
    for l, r in ((0, 825 - f - 26), (825 + f + 26, 1650)): fill(im, (int(l), 938, int(r), 946), (190, 128, 88))
    # the two works, in place of the old photograph of the staff
    fill(im, (60, 1185, 1580, 1712))
    for name, (l, t, w, h), (fx, fy) in (('kot-x', (74, 1197, 890, 507), (.5, .78)), ('workshop-l', (976, 1197, 586, 507), (.45, .6))):
        q = Image.open(A / 'images' / 'rooms' / f'{name}.webp').convert('RGB'); z = max(w / q.width, h / q.height); q = q.resize((round(q.width * z), round(q.height * z)), Image.LANCZOS); x, y = round((q.width - w) * fx), round((q.height - h) * fy); im.paste(q.crop((x, y, x + w, y + h)), (l, t))
    # the sister companies: two stay, a little lower
    row = im.crop((120, 968, 1500, 1078)); fill(im, (100, 968, 1560, 1188)); im.paste(row, (120, 1014))
    fill(im, (40, 1715, 1640, 2330)); y0, lh = 1749, 39.5; fs = 27.5
    L = [('Unit-I', ['Factory: 11/7 Mile Stone, Delhi - Mathura Road,', 'NH-19 (2)-(44), Opp. Metro Pillar No. 426 and Flyover', 'Pillar No. PL62, Badarpur Border,', 'Faridabad-121003 (Haryana) INDIA']), ('Unit-II', ['Godown: F-54, Adarsh Nagar, Malerna Road,', 'Ballabgarh, Faridabad-121004 (Haryana) INDIA']),
         ('Unit-III', ['Godown: 12/1, Mile Stone, Delhi - Mathura Road,', 'NH-44, Faridabad-121003 (Haryana) INDIA']), ('Unit-IV', ['Factory: Site - Village Kot, Tehsil - Hathin,', 'Near Vill. Mithaka, Distt. - Palwal-121103 (HR)', '+91-9312603880'])]
    Rr = [('PRI Lines', ['+91-129-4199 777, 4199 700', '*25 Lines: 4199 700 to 725']), ("Sales Managers'", ['+91-9350413101, 9350413102, 9350413103,']), ('Mob.', ['+91-9350413104, 9350413105, 9313748377,', '+91-9312608230']), ("Director's No.", ['+91-9811054957, 9899992808, 9717777019']), ('Email', ['~sales@dsdoors.net']), ('Website', ['~www.dsdoors.net', '~www.designsense.co.in'])]
    for x, xv, rows in ((70, 188, L), (828, 1036, Rr)):
        y = y0
        for lab, lines in rows:
            type_(im, lab, x, y, fs, CAL, BROWN)
            if lab != "Mob.": type_(im, ':', xv - 22, y, fs, CAL, INK)
            for s in lines: type_(im, s.lstrip('*~'), xv, y, fs, CALB if s[0] == '*' else CAL, (63, 94, 168) if s[0] == '~' else INK); y += lh
            y += 7 if lab != "Sales Managers'" else 0


if __name__ == '__main__': main()
