#!/usr/bin/env python3
"""Turn the scrape of dsdoors.net into the site's catalogue.

Reads   Source material/catalog.json     (every product block from the firm's 35 catalogue pages)
        Source material/urls.tsv          (raw image file -> original image URL)
        Source material/raw-images/       (the firm's product photographs, largest size served)
Writes  src/catalogue.json                (cleaned products, grouped into families)
        Website/assets/doors/*.webp       (door photographs cut out from their white backgrounds)
        Website/assets/rooms/*.jpg        (room and furniture photographs)

Wording follows the firm's own product notes, with typing errors fixed. Run: python3 tools/prepare.py
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter, OrderedDict
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent.parent
RAW = HERE / 'Source material'
OUT_JSON = HERE / 'src' / 'catalogue.json'
ASSETS = HERE / 'Website' / 'assets'

FAMILIES = OrderedDict([
    # doors
    ('designer', dict(kind='door', name='Designer solid doors', short='Designer',
                      line='Solid wood, finger-jointed, with the design cut by CNC on both faces.')),
    ('carved', dict(kind='door', name='Carved & inlay doors', short='Carved & inlay',
                    line='Hand-finished carving and contrasting woods set into the face.')),
    ('entrance', dict(kind='door', name='Main entrance doors', short='Entrance',
                      line='Double-leaf doors for the front of the house, 40 to 42 mm thick.')),
    ('panel', dict(kind='door', name='Panel doors', short='Panel',
                   line='Stiles, rails and raised panels: the classic way to build a door.')),
    ('glass', dict(kind='door', name='Glass, mesh & folding doors', short='Glass & folding',
                   line='Glazed lites, insect mesh and doors that slide or fold away.')),
    ('flush', dict(kind='door', name='Flush, veneer & membrane doors', short='Flush & membrane',
                   line='Calm, flat faces in veneer, laminate or pressed membrane.')),
    # interiors
    ('kitchens', dict(kind='room', name='Modular kitchens', short='Kitchens',
                      line='L-shaped, U-shaped and island kitchens, laid out to your plan.')),
    ('wardrobes', dict(kind='room', name='Wardrobes', short='Wardrobes',
                       line='Hinged and sliding wardrobes, with or without mirrors and lockers.')),
    ('beds', dict(kind='room', name='Beds & bedrooms', short='Bedrooms',
                  line='King and queen beds, carved or plain, and furniture for children\'s rooms.')),
    ('dining', dict(kind='room', name='Dining', short='Dining',
                    line='Tables and chairs from six to eight seats, in wood, glass or Corian.')),
    ('living', dict(kind='room', name='Living & dressing', short='Living',
                    line='Sofas, TV units and dressing tables made to match the room.')),
    ('stairs', dict(kind='room', name='Staircases', short='Staircases',
                    line='Straight, curved and spiral stairs in solid wood, sized to the house.')),
    ('office', dict(kind='room', name='Office furniture', short='Office',
                    line='Workstations, executive tables and storage for working floors.')),
    ('timber', dict(kind='room', name='Timber', short='Timber',
                    line='Seasoned logs and sawn timber from our own yard.')),
])

CATEGORY_FAMILY = {
    'kitchen-furniture': 'kitchens', 'wardrobe': 'wardrobes', 'designer-bed': 'beds', 'wooden-designer-bed': 'beds',
    'wooden-beds': 'beds', 'kids-room': 'beds', 'dining-table': 'dining', 'sofa-set': 'living', 'tv-unit': 'living',
    'dressing-table': 'living', 'stair-case': 'stairs', 'stairs-staircases': 'stairs', 'spiral-staircase': 'stairs',
    'office-furniture': 'office', 'new-items': 'timber',
}
# more specific pages first, so a product listed on several pages lands in its truest family
CATEGORY_ORDER = ['carved-doors', 'wood-inlay-doors', 'main-entrance-door-double', 'glass-and-wood-panel-doors',
                  'flush-doors', 'membrane-doors', 'ply-panel-doors', 'heavy-panel-doors', 'wooden-paneling-doors',
                  'wooden-panel-door', 'panel-doors', 'wire-mesh-doors', 'exterior-wood-doors', 'teak-wood-door',
                  'designer-solid-wooden-door', 'solid-wooden-doors', 'solid-wooden-door', 'wooden-door', 'wooden-doors',
                  'kitchen-furniture', 'wardrobe', 'designer-bed', 'wooden-designer-bed', 'wooden-beds', 'kids-room',
                  'dining-table', 'sofa-set', 'tv-unit', 'dressing-table', 'stair-case', 'stairs-staircases',
                  'spiral-staircase', 'office-furniture', 'timber-and-traders', 'new-items']

TYPOS = [
    (r'\bDinning\b', 'Dining'), (r'\bdinning\b', 'dining'), (r'\bInterrior\b', 'Interior'), (r'\bVeener\b', 'Veneer'),
    (r'\bSoild\b', 'Solid'), (r'\bsoild\b', 'solid'), (r'\bDeisign\b', 'Design'), (r'\bdeisign\b', 'design'),
    (r'\bfinis\b', 'finish'), (r'\bpatter\b', 'pattern'), (r'\brequirment\b', 'requirement'), (r'\bShpaed\b', 'shaped'),
    (r'\bcustmised\b', 'customised'), (r'\bMaintainence\b', 'Maintenance'), (r'\binhance\b', 'enhance'),
    (r'\bvaccum\b', 'vacuum'), (r'\bwid\b', 'wide'), (r'\bsurfacwe\b', 'surface'), (r'\bqulified\b', 'qualified'),
    (r'\bMeranty\b', 'Meranti'), (r'\bmeranty\b', 'meranti'), (r'\bshisham\b', 'sheesham'), (r'\bShisham\b', 'Sheesham'),
    (r'\bnagpur-teak\b', 'Nagpur teak'), (r'\bfinises\b', 'finishes'), (r'\bDresing\b', 'Dressing'),
    (r'\bdresing\b', 'dressing'), (r'\binlayed\b', 'inlaid'), (r'\bdrawings rooms\b', 'drawing rooms'), (r'\bExihibition\b', 'Exhibition'), (r'\s+,', ','), (r'\.\s*\.', '.'),
]

KEEP_SPECS = OrderedDict([
    # source key -> shown key (first match wins per shown key)
    ('Model', 'Model'),
    ('Door Thickness', 'Thickness'), ('Thickness', 'Thickness'),
    ('Type of Wood', 'Wood'), ('Wood Species', 'Wood'), ('Type Of Wood', 'Wood'), ('Teak Wood Type', 'Wood'),
    ('Door Material', 'Material'), ('Material', 'Material'), ('Primary Material', 'Material'), ('Cabinet Material', 'Carcass'),
    ('Carcass Material', 'Carcass'), ('Shutter Finish Material', 'Shutters'),
    ('Surface Finishing', 'Finish'), ('Surface Finish', 'Finish'), ('Finish Type', 'Finish'), ('Finish', 'Finish'),
    ('Coating', 'Finish'), ('Door Finishing', 'Finish'), ('Surface', 'Finish'),
    ('Door Position', 'Position'), ('Position', 'Position'),
    ('Open Style', 'Opens'), ('Door Open Style', 'Opens'), ('Door Opening Style', 'Opens'), ('Door Type', 'Opens'),
    ('Wardrobe Type', 'Opens'),
    ('Usage', 'Use'), ('Usage/Application', 'Use'),
    ('Door Size (H x W) ft', 'Size'), ('Size/Dimension', 'Size'), ('Size', 'Size'), ('Height', 'Size'),
    ('Design', 'Design'), ('Door Design', 'Design'), ('Design/Pattern', 'Design'), ('Design Type', 'Design'),
    ('Kitchen Shape', 'Layout'), ('Kitchen Layout', 'Layout'), ('Kitchen Design', 'Layout'),
    ('No. of Doors', 'Doors'), ('Number of Doors', 'Doors'), ('Locker Included', 'Locker'), ('Mirror Included', 'Mirror'),
    ('Number Of Seater', 'Seats'), ('Set Contains', 'Set'), ('Shape', 'Shape'),
    ('Stair Type', 'Stair'), ('Riser Type', 'Risers'),
    ('Warranty', 'Warranty'), ('Minimum Order Quantity', 'Minimum order'), ('Delivery', 'Delivery'),
])
MADE_TO_ORDER = re.compile(r'^(customi[sz]ed|custmised|customised|on demand|as per (?:requirement|demand)|all|any where|both|customized,? natural)$', re.I)


def fix(s: str) -> str:
    for a, b in TYPOS:
        s = re.sub(a, b, s)
    return re.sub(r'[ \t]+', ' ', s).strip()


def sentence(s: str) -> str:
    """Title Case -> Sentence case, keeping model numbers, TV, MDF, BWP and proper nouns."""
    keep = {'TV', 'MDF', 'BWP', 'CNC', 'DS', 'DSW', 'UK', 'USA', 'PVC', 'S.S.', 'L', 'U', 'Teak', 'Sheesham', 'Nagpur',
            'Corian', 'European', 'Ghana', 'Burma', 'Italian'}
    words = s.split()
    out = []
    for i, w in enumerate(words):
        bare = w.strip('(),')
        if i == 0 or bare in keep or re.match(r'^[A-Z]{1,4}[-\d]', bare) or re.search(r'\d', bare):
            out.append(w if i else w[:1].upper() + w[1:])
        else:
            out.append(w.lower())
    return ' '.join(out)


MODEL_RE = re.compile(r'\b(DSW|DS)[\s-]*(\d{2,4})\s?([A-Z])?\b')


def model_no(text: str) -> str:
    m = MODEL_RE.search(text)
    if m:
        return f'{m.group(1)}-{m.group(2)}{m.group(3) or ""}'
    m = re.search(r'Model No\s*:+\s*:?\s*([A-Za-z]+[-\s]?[A-Za-z]*[-\s]?\d{2,4})', text)
    if m:
        return re.sub(r'\s+', '-', m.group(1).strip()).upper()
    return ''


def clean_name(name: str, model: str) -> str:
    n = fix(name)
    n = re.sub(r'Model No\s*:.*$', '', n)
    n = MODEL_RE.sub('', n)
    n = re.sub(r'\(\s*\)', '', n)
    n = re.sub(r'\s{2,}', ' ', n).strip(' -:,')
    return sentence(n) if n else 'Wooden door'


def clean_desc(desc: str, name: str) -> tuple[str, str]:
    d = desc
    d = re.sub(r'^.*?">', '', d, count=1) if d.lstrip().startswith(('bx2', 'w1', '"')) or '">' in d[:40] else d
    delivery = ''
    m = re.search(r'Delivery Time:\s*([0-9][^\n]*?Days)', d)
    if m:
        delivery = m.group(1).strip()
    for pat in [r'Approx\. Price:.*?(?=\n|$)', r'Request\s*Callback.*$', r'Additional Information:.*$', r'Item Code:.*$',
                r'Delivery Time:.*$', r'Name\s*:[^\n]*', r'Model No\s*:+[^\n]*?(?=\n|Solid|$)', r'Product Brochure',
                r'Get Latest Price', r'\bX\b\s*Product Videos.*$', r'Product Videos.*$']:
        d = re.sub(pat, ' ', d, flags=re.S | re.I)
    d = fix(d.replace('\n', ' '))
    if name and d.lower().startswith(name.lower()):
        d = d[len(name):].strip()
    d = MODEL_RE.sub('', d, count=1).strip(' ,.-:') if d[:12].upper().startswith(('DS', 'DSW')) else d
    d = re.sub(r'\s{2,}', ' ', d).strip(' ,')
    if d and not d.endswith('.'):
        d += '.'
    # sentence-start capital
    d = d[:1].upper() + d[1:] if d else d
    if len(re.sub(r'[^a-z]', '', d.lower())) < 12:
        d = ''
    return d, delivery


def parse_price(p: str):
    m = re.match(r'Rs\s*([\d,]+)\s*/\s*(.+)$', p.strip())
    if not m:
        return None
    val = int(m.group(1).replace(',', ''))
    unit = m.group(2).strip().lower()
    unit = {'square feet': 'sq ft', 'sq. feet': 'sq ft', 'sq ft': 'sq ft', 'sq. ft': 'sq ft', 'feet': 'running ft',
            'cubic feet': 'cu ft', 'piece': 'piece', 'set': 'set', 'unit': 'set'}.get(unit, unit)
    return val, unit


def norm_url(u: str) -> str:
    return re.sub(r'-\d+x\d+(\.\w+)$', r'-SZ\1', u.strip())


def load_raw_index():
    idx = {}
    for line in (RAW / 'urls.tsv').read_text().splitlines():
        f, base = line.split('\t')
        idx[base] = RAW / 'raw-images' / f
    return idx


# ---------------------------------------------------------------------------
# images
# ---------------------------------------------------------------------------
def is_video_frame(im: Image.Image) -> bool:
    w, h = im.size
    if abs(w / h - 16 / 9) > .03:
        return False
    # the yellow "clear trap" badge sits top right on the firm's video stills
    px = im.convert('RGB').resize((64, 36)).crop((52, 0, 64, 10))
    yellow = sum(1 for r, g, b in px.get_flattened_data() if r > 200 and g > 180 and b < 90)
    return yellow > 3


def white_border_share(im: Image.Image) -> float:
    rgb = im.convert('RGB')
    w, h = rgb.size
    pts = [(x, 0) for x in range(0, w, 4)] + [(x, h - 1) for x in range(0, w, 4)] + \
          [(0, y) for y in range(0, h, 4)] + [(w - 1, y) for y in range(0, h, 4)]
    white = sum(1 for p in pts if min(rgb.getpixel(p)) > 232)
    return white / len(pts)


def cut_out(im: Image.Image) -> Image.Image | None:
    """Remove the white studio background: flood the near-white pixels that touch the border."""
    rgb = im.convert('RGB')
    w, h = rgb.size
    work = rgb.copy()
    key = (255, 0, 255)
    seeds = [(x, 0) for x in range(0, w, 6)] + [(x, h - 1) for x in range(0, w, 6)] + \
            [(0, y) for y in range(0, h, 6)] + [(w - 1, y) for y in range(0, h, 6)]
    for s in seeds:
        p = work.getpixel(s)
        if p != key and min(p) > 228:
            ImageDraw.floodfill(work, s, key, thresh=34)
    r, g, b = work.split()
    mask = Image.eval(ImageChops.multiply(Image.eval(r, lambda v: 255 if v == 255 else 0),
                                          ImageChops.multiply(Image.eval(g, lambda v: 255 if v == 0 else 0),
                                                              Image.eval(b, lambda v: 255 if v == 255 else 0))),
                      lambda v: 255 - v)  # 255 = keep
    # tidy the edge: close pinholes, shrink a hair, then feather
    mask = mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.GaussianBlur(.8))
    bbox = mask.point(lambda v: 255 if v > 40 else 0).getbbox()
    if not bbox:
        return None
    kept = sum(1 for v in mask.resize((80, 80)).get_flattened_data() if v > 128) / 6400
    if kept < .08 or kept > .97:
        return None
    out = rgb.copy()
    out.putalpha(mask)
    x0, y0, x1, y1 = bbox
    pad = 4
    return out.crop((max(0, x0 - pad), max(0, y0 - pad), min(w, x1 + pad), min(h, y1 + pad)))


def save_door(im: Image.Image, slug: str) -> dict:
    cut = cut_out(im) if white_border_share(im) > .18 else None
    d = ASSETS / 'doors'
    d.mkdir(parents=True, exist_ok=True)
    if cut is not None:
        big = cut.copy()
        big.thumbnail((1100, 1100), Image.LANCZOS)
        big.save(d / f'{slug}.webp', 'WEBP', quality=84, method=6)
        sm = cut.copy()
        sm.thumbnail((520, 520), Image.LANCZOS)
        sm.save(d / f'{slug}-sm.webp', 'WEBP', quality=80, method=6)
        return dict(src=f'assets/doors/{slug}.webp', sm=f'assets/doors/{slug}-sm.webp', w=big.width, h=big.height, cut=True)
    rgb = im.convert('RGB')
    big = rgb.copy()
    big.thumbnail((1100, 1100), Image.LANCZOS)
    big.save(d / f'{slug}.jpg', 'JPEG', quality=84, optimize=True, progressive=True)
    sm = rgb.copy()
    sm.thumbnail((560, 560), Image.LANCZOS)
    sm.save(d / f'{slug}-sm.jpg', 'JPEG', quality=80, optimize=True, progressive=True)
    return dict(src=f'assets/doors/{slug}.jpg', sm=f'assets/doors/{slug}-sm.jpg', w=big.width, h=big.height, cut=False)


def save_room(im: Image.Image, slug: str) -> dict:
    d = ASSETS / 'rooms'
    d.mkdir(parents=True, exist_ok=True)
    rgb = im.convert('RGB')
    # a product shot on white is shown on a pale card, a room photograph fills its frame
    studio = white_border_share(rgb) > .7
    big = rgb.copy()
    big.thumbnail((1200, 1200), Image.LANCZOS)
    big.save(d / f'{slug}.jpg', 'JPEG', quality=84, optimize=True, progressive=True)
    sm = rgb.copy()
    sm.thumbnail((620, 620), Image.LANCZOS)
    sm.save(d / f'{slug}-sm.jpg', 'JPEG', quality=80, optimize=True, progressive=True)
    return dict(src=f'assets/rooms/{slug}.jpg', sm=f'assets/rooms/{slug}-sm.jpg', w=big.width, h=big.height, cut=False, studio=studio)


def slugify(s: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


# ---------------------------------------------------------------------------
def family_of(cat: str, name: str) -> str:
    n = name.lower()
    if cat in CATEGORY_FAMILY:
        return CATEGORY_FAMILY[cat]
    if 'furniture' in n:
        return 'living'
    if cat == 'timber-and-traders' and 'door' not in n:
        return 'timber'
    if 'door' not in n and cat in ('timber-and-traders',):
        return 'timber'
    if re.search(r'carv|inlay', n):
        return 'carved'
    if re.search(r'entrance|double', n) or cat == 'main-entrance-door-double':
        return 'entrance'
    if re.search(r'glass|sliding|folding|mesh', n) or cat in ('glass-and-wood-panel-doors', 'wire-mesh-doors'):
        return 'glass'
    if re.search(r'flush|veneer|membrane|laminat|skin|engineered', n) or cat in ('flush-doors', 'membrane-doors'):
        return 'flush'
    if re.search(r'panel', n) or cat in ('panel-doors', 'wooden-panel-door', 'wooden-paneling-doors', 'heavy-panel-doors', 'ply-panel-doors'):
        return 'panel'
    return 'designer'


def main() -> int:
    cat = json.loads((RAW / 'catalog.json').read_text())
    raw_index = load_raw_index()
    seen_img: dict[str, dict] = {}
    products: list[dict] = []
    order = {c: i for i, c in enumerate(CATEGORY_ORDER)}
    rows = sorted(((c, i) for c, items in cat.items() for i in items), key=lambda r: order.get(r[0], 99))
    used_slugs = Counter()
    skipped = Counter()
    for c, it in rows:
        imgs = [norm_url(u) for u in it['imgs'] if 'imimg' in u]
        if not imgs:
            skipped['no image'] += 1
            continue
        if imgs[0] in seen_img:
            seen_img[imgs[0]]['pages'].append(c)
            continue
        desc, delivery = clean_desc(it['desc'], it['name'])
        raw_desc = re.split(r'Request\s*Callback|Product Videos|Explore More', it['desc'])[0]
        model = model_no(it['name'] + '\n' + raw_desc)
        name = clean_name(it['name'], model)
        fam = family_of(c, it['name'])
        specs = OrderedDict()
        if model:
            specs['Model'] = model
        src_specs = dict(it['specs'])
        if delivery:
            src_specs['Delivery'] = delivery
        for k, shown in KEEP_SPECS.items():
            if k in src_specs and shown not in specs:
                v = fix(src_specs[k])
                if MADE_TO_ORDER.match(v.strip()):
                    v = 'Made to order'
                v = re.sub(r'(\d)\s*mm', r'\1 mm', v)
                if shown in ('Material',) and v.lower() in ('wooden', 'wood'):
                    v = 'Solid wood'
                if v and v.lower() not in ('no', 'n/a', '-'):
                    specs[shown] = v[:1].upper() + v[1:]
        price = parse_price(it['price']) if it['price'] else None
        if price and FAMILIES[fam]['kind'] == 'door' and price[1] == 'piece' and price[0] < 5000:
            price = None
        # images
        files = []
        for u in imgs[:5]:
            f = raw_index.get(u)
            if not f or not f.exists():
                continue
            try:
                im = Image.open(f)
                im.load()
            except Exception:
                continue
            if max(im.size) < 420 or is_video_frame(im) or f.name.startswith('013ae1bb82'):
                continue
            files.append(im)
        if not files:
            skipped['no usable image'] += 1
            continue
        base = slugify(model or name) or 'item'
        used_slugs[base] += 1
        slug = base if used_slugs[base] == 1 else f'{base}-{used_slugs[base]}'
        pics = []
        for k, im in enumerate(files[:4]):
            s = slug if k == 0 else f'{slug}-{k + 1}'
            pics.append(save_door(im, s) if FAMILIES[fam]['kind'] == 'door' else save_room(im, s))
        p = OrderedDict(id=slug, family=fam, name=name, model=model, desc=desc, specs=specs,
                        price=dict(value=price[0], unit=price[1]) if price else None,
                        images=pics, pages=[c], yt=it.get('yt', [])[:1])
        seen_img[imgs[0]] = p
        products.append(p)
    for p in products:
        p['pages'] = sorted(set(p['pages']))
    OUT_JSON.write_text(json.dumps(dict(families=FAMILIES, products=products), indent=1, ensure_ascii=False))
    by = Counter(p['family'] for p in products)
    cut = sum(1 for p in products if p['images'][0].get('cut'))
    print(f'{len(products)} products ({cut} cut out) ->', dict(by), 'skipped', dict(skipped))
    return 0


if __name__ == '__main__':
    sys.exit(main())
