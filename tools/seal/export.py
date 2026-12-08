"""The 1873 logo's files.  python export.py  (after badge.py) -> ../../Logos/1873 Kashtkar logo, and the one on the site"""
import subprocess, tempfile
from pathlib import Path
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
HERE = Path(__file__).parent; OUT = HERE / 'out'; ROOT = HERE.parents[1]; TO = ROOT / 'Logos' / '1873 Kashtkar logo'
CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'


def chrome(*a):
    with tempfile.TemporaryDirectory() as d: subprocess.run([CHROME, '--headless=new', f'--user-data-dir={d}/p', '--no-first-run', '--hide-scrollbars', '--force-device-scale-factor=1', '--no-pdf-header-footer', *a], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=90)


def page(svg, w, h, bg='transparent'):
    f = OUT / '_page.html'; f.write_text(f'<!doctype html><meta charset="utf-8"><style>@page{{size:{w}px {h}px;margin:0}}html,body{{margin:0;background:{bg}}}svg{{display:block;width:{w}px;height:{h}px}}</style>{svg}'); return f'file://{f}'


def vector(src, name, w, h, dark=False):
    svg = (OUT / src).read_text(); (TO / f'{name}.svg').write_text(svg); png = TO / f'{name}, no background.png'
    chrome('--default-background-color=00000000', f'--window-size={w},{h}', f'--screenshot={png}', page(svg, w, h)); chrome(f'--print-to-pdf={TO / (name + ", for print.pdf")}', page(svg, w // 3, h // 3))
    im = Image.open(png).convert('RGBA'); g = Image.new('RGBA', im.size, '#1c1a18' if dark else '#ffffff'); g.alpha_composite(im); g.convert('RGB').save(TO / f'{name}, {"dark" if dark else "white"} background.jpg', quality=94); return im


TO.mkdir(parents=True, exist_ok=True)
im = vector('badge.svg', 'Kashtkar logo, flat colour', 3000, 3000)      # the one that was chosen
for k, n, q in (('l', 1000, 92), ('s', 420, 92)): im.resize((n, n), Image.LANCZOS).save(ROOT / 'Website' / 'assets' / 'images' / 'brand' / f'seal-{k}.webp', quality=q, method=6, alpha_quality=95)
