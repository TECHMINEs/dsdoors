#!/usr/bin/env python3
"""Build the D.S. Doors India Limited website into Website/.

Sources
  tools/doors.tsv        the doors: model, kind, list price, a name and one line for each
  src/photos.json        what tools/photos.py measured from each 4K door photograph
  src/trim.json          how each photograph is cut down to the door itself; the site draws the frame
  src/leaves.json        where the opening sits in the arched doors, which keep the frame they were photographed in
  src/catalogue.json     the firm's trade listings, for specifications and model numbers on file
  src/catalogue-pages.json  where each picture sits on each page of the printed 2025-26 catalogue
  src/pages/*.html       page bodies, each with a small header comment (title, description, nav)

Writes the pages, one page per door in Website/door/, and assets/js/data.js; then checks every link.
Run:  python3 build.py
"""
from __future__ import annotations

import base64
import hashlib
import json
import math
import re
import sys
from html import escape
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE / 'src' / 'pages'
OUT = HERE / 'Website'

SITE = {
    'name': 'D.S. Doors India Ltd.', 'legal': 'D.S. Doors India Limited',
    'phone': '0129 419 9777', 'phone_href': 'tel:+911294199777',
    'email': 'sales@dsdoors.net',
    'address': ['D.S. Towers, 11/7 Mile Stone', 'Delhi–Mathura Road, Badarpur Border', 'Faridabad 121003, Haryana'],
    'map': 'https://www.google.com/maps/search/?api=1&query=D.S.+Doors+India+Ltd+11%2F7+Mile+Stone+Delhi+Mathura+Road+Faridabad',
    'sister': 'https://techmines.github.io/designsense/', 'url': 'https://techmines.github.io/dsdoors/',
    'pdf': 'assets/files/ds-doors-catalogue-2025-26.pdf',
}
NAV = [('doors', 'Doors', 'doors.html'), ('windows', 'Windows', 'windows.html'), ('interiors', 'Interiors', 'interiors.html'), ('studio', 'Try a door', 'studio.html'),
       ('catalogue', 'Catalogue', 'catalogue.html'), ('making', 'The works', 'making.html'), ('company', 'Company', 'company.html')]

# kind: name, short name, one line (from the catalogue's own notes)
KINDS = {
    'carved': ('Carved and inlaid', 'Carved', 'Gods, flowers and scrolls cut in deep relief, or brass and contrasting wood let into the face.'),
    'entrance': ('Main entrance', 'Entrance', 'Pairs of doors for the front of the house.'),
    'designer': ('Designer', 'Designer', 'Solid finger-jointed wood with the pattern cut on the CNC, usually the same on both faces.'),
    'panel': ('Panel', 'Panel', 'Stiles, rails and panels: the way doors have always been made. The moulding is cut from the wood itself, or laid over it.'),
    'veneer': ('Veneer and laminate', 'Veneer', 'Veneer over a core packed with wood so there are no gaps, with grooves cut on the CNC and sometimes a line of steel. Laminate is the economical choice for flats and offices.'),
    'glass': ('Glass and mesh', 'Glass and mesh', 'Doors that let in light or air. Mesh doors come with or without steel bars, to keep the house safe with the air coming through.'),
}
COVER = {'carved': 'ds-745', 'entrance': 'chakra', 'designer': 'dsw-2011a', 'panel': 'ds-431', 'veneer': 'dsw-061a', 'glass': 'sun-squares'}
# kinds that have since been folded into another
WAS = {'laminate': 'veneer', 'white': 'panel'}

WALLS = [('chuna', 'Chuna, lime white', '#dedcd3', 0), ('neel', 'Neel, indigo wash', '#3f5d73', 1), ('pista', 'Pista, pale green', '#a3b096', 0),
         ('geru', 'Geru, red ochre', '#96492f', 1), ('haldi', 'Haldi, turmeric', '#cb9a3f', 0), ('jamun', 'Jamun, plum', '#56354c', 1), ('kajal', 'Kajal, lamp black', '#2d3032', 1)]

# the three-fold does not swing
STILL = {'dsw-902'}
FRAME = {'dsw-902': '#7d3a22', 'teak-ash': '#6d4527', 'dsw-335': '#9a6331', 'mesh-18': '#8a5430'}  # glass and mesh throw the average off; the colour of the wood itself
PAIRS = {'chakra', 'dsw-1228', 'dsw-1221', 'dsw-791', 'haveli', 'ds-772'}
# doors photographed with the handle on the left: they hinge, and open, from the right
RIGHT = {'dsw-2011a', 'dsw-450', 'black-arch'}

STAINS = [('asmade', 'As made'), ('teak', 'Teak'), ('honey', 'Honey'), ('walnut', 'Walnut'), ('mahogany', 'Mahogany'), ('rosewood', 'Rosewood'), ('ebony', 'Ebony'), ('white', 'White')]

VIDEOS = [
    ('06ANa3_pRgE', 'The finger-joint machine', 'Short lengths of timber are cut, glued and pressed end to end', 'rooms/fingerjoint-m.webp'),
    ('ZWju-7xohKM', 'Cutting a door on the CNC', 'The router works across a door face at the Faridabad works', 'rooms/cnc-m.webp'),
    ('rtOGQPF4LtY', 'Sanding and polishing', 'Finishing by hand in the polishing shop', 'films/polish.webp'),
    ('xXDnKL-0_7c', 'The Chairman on ET Now', 'D.S. Sharma talks about the company on television', 'films/etnow.webp'),
    ('iM5AdSeMpd0', 'Carved doors on show', 'A walk past the carved doors in the showroom', 'rooms/sunpanel-m.webp'),
    ('-z0GxQNsAGI', 'Doors going in', 'Shisham veneer doors and frames being fitted in a house', 'films/fitting.webp'),
]

# interiors: picture id, title, model, price line. The second list of each room is printed in the 2025-26 catalogue.
ROOMS = [
    ('kitchens', 'Kitchens', 'Modular kitchens planned around your room, with shutters in wood, laminate or high gloss.', [
        ('kitchen-dark', 'Dark wood with a breakfast counter', '', '₹2,320 per sq ft*'), ('kitchen-island', 'Island with black gloss and zebrano', '', '₹2,320 per sq ft*'),
        ('kitchen-zebrano', 'Red zebrano to the ceiling', '', '₹2,320 per sq ft*'), ('kitchen-white', 'White gloss with a curved bar', '', '₹2,320 per sq ft*')], [
        ('kitchen-108', 'Cream gloss with a stone island', 'DSW-108'), ('kitchen-110', 'White over warm wood', 'DSW-110'), ('kitchen-109', 'Blue-grey panelled', 'DSW-109'), ('kitchen-111', 'Crimson gloss', 'DSW-111')]),
    ('dining', 'Dining', 'Dining sets in solid wood, with tops in wood, glass or Corian.', [
        ('dining-scallop', 'Shaped top with ladder chairs, six seats', 'DSW-030', '₹1,78,000 a set*'), ('dining-walnut', 'Open-arm chairs', 'DSW-051', '₹1,35,800 a set*'),
        ('dining-white', 'White top, high-backed chairs', '', '₹2,16,000 a set*'), ('dining-ladder', 'Corian top with eight chairs', 'DSW-032', '₹3,26,500 a set*'), ('dining-carved', 'Cabriole chairs, eight seats', 'DSW-033', '₹1,96,000 a set*'), ('table-slab', 'Solid wood dining table', '', '₹48,000*')], [
        ('dining-034', 'Solid table, pale blue seats', 'DSW-034'), ('dining-054', 'Oval glass, woven seats', 'DSW-054'), ('dining-035', 'Round-ended table, slatted chairs', 'DSW-035')]),
    ('beds', 'Beds', 'King and queen size beds, made to match the rest of your room.', [
        ('bed-rose', 'Low bed in dark gloss', 'DSW-039', '₹24,500*'), ('bed-float', 'Floating base in pale laminate', 'DSW-040', '₹58,000*')], [
        ('bed-061', 'Carved headboard, floating base', 'DSW-061'), ('bed-060', 'Bedroom set in dark red wood', 'DSW-060')]),
    ('wardrobes', 'Wardrobes', 'Full-height wardrobes with hinged or sliding doors, fitted inside the way you want.', [
        ('wardrobe-carved', 'Carved wardrobe with drawers', 'DSW-036', '₹2,500 per sq ft*'), ('wardrobe-flower', 'Three sliding doors in black gloss', 'DSW-030', '₹2,500 per sq ft*'), ('dresser', 'Carved dressing table', '', '₹1,34,000*')], [
        ('wardrobe-223', 'Striped wood and pale blue', 'DSW-223'), ('wardrobe-222', 'White sliders with a walnut band', 'DSW-222'), ('wardrobe-219', 'Grey slider, fitted inside', 'DSW-219'), ('wardrobe-221', 'Walnut and ivory', 'DSW-221'), ('wardrobe-208', 'Sliding panels in grey', 'DSW-208')]),
    ('living', 'Living', 'Sofa sets, armchairs and centre tables.', [
        ('sofa-teak', 'Two-seater in a wooden frame', '', '₹48,000 for two*'), ('sofa-set', 'Two armchairs and a sofa', 'DSW-041', '₹16,800 a piece*')], [
        ('sofa-058', 'The Doctor set: sofa, armchairs and table', 'DSW-058'), ('sofa-042', 'Grey corner sofa', 'DSW-042'), ('sofa-045', 'Blue set with looped arms', 'DSW-045')]),
    ('fitted', 'Television, bath and dressing', 'Television and display units, bathroom vanities and dressing tables.', [], [
        ('display-unit', 'Display and television unit', ''),
        ('tv-026', 'Long television wall', 'DSW-026'), ('tv-025', 'Floating television unit', 'DSW-025'), ('vanity-301', 'Bathroom vanity', 'DSW-301'), ('dressing-033', 'Dressing table with shelves', 'DSW-033')]),
    ('stairs', 'Stairs and walls', 'Wooden staircases, flooring and wall panelling.', [], [
        ('stairs-009', 'Staircase with turned posts', 'DSW-009'), ('stair-dark', 'Dark wood stair with glass', ''), ('cladding', 'Wall faced in cut wood, each piece a different grain', '')]),
]
# pictures from the catalogue that look better cropped: id, width over height
CROPS = {'kitchen-111': 2, 'cladding': 1.75}
# chairs and stools, cut out of the page so they can stand on our own floor: id, title, model, height in centimetres (for scale)
SEATS = [('chair-039', 'Tall-backed chair', 'DSW-039', 118), ('chair-solid', 'Cane-backed chair', '', 92), ('rocking-005', 'Rocking chair and footstool', 'DSW-005', 116), ('stool-log', 'Log-top stool', '', 48),
         ('chair-037', 'The Doctor armchair', 'DSW-037', 82), ('stool-solid', 'Solid stool', '', 68), ('console-016', 'Console and mirror', 'DSW-016', 176)]
WINDOWS = [('win-801g', 'Glass', 'DSW-801'), ('win-801j', 'Mesh', 'DSW-801'), ('win-826', 'Steel wire mesh', 'DSW-826'), ('win-804', 'Arched, barred', 'DSW-804'), ('win-820', 'Six panes', 'DSW-820'), ('win-834', 'Pointed and arced top', 'DSW-834')]
# the catalogue's list of everything the firm makes, and where to find it here
MAKE = [
    ('Doors', [('Wooden doors', 'doors.html'), ('Engineered veneer doors', 'doors.html#veneer'), ('Pre-laminated HDF skin doors', 'doors.html#veneer'), ('Wiremesh doors and windows', 'doors.html#glass'), ('Security doors and windows', 'doors.html#glass'),
               ('Fire-rated doors', ''), ('WPC doors and windows', 'doors.html'), ('Wooden frames, or chowkhats', 'making.html#parts')]),
    ('Windows', [('Wooden windows', 'windows.html'), ('European style windows', 'windows.html#tilt'), ('Sliding, tilting and folding windows', 'windows.html#tilt'), ('Aluminium doors and windows', 'windows.html#made'), ('uPVC doors and windows', 'windows.html#made')]),
    ('Furniture', [('Modular kitchens', 'interiors.html#kitchens'), ('Modular wardrobes', 'interiors.html#wardrobes'), ('Sofa sets and beds', 'interiors.html#beds'), ('Modern and classic furniture', 'interiors.html#seats'), ('TV units and cabinets', 'interiors.html#fitted'), ('Bathroom vanities', 'interiors.html#fitted'), ('Office furniture', '')]),
    ('Buildings', [('Wooden stairs', 'interiors.html#stairs'), ('Wooden flooring', 'interiors.html#stairs'), ('Wall cladding and panelling', 'interiors.html#stairs'), ('Hotel interiors', 'interiors.html#houses'), ('Wooden pergolas', ''), ('Soundproofing and insulation', ''), ('Densified multilayer wood and HDHMR', '')]),
]
# the printed catalogue: page, what is on it
CATP = {1: 'Cover', 2: 'From the Chairman', 3: 'Veneer', 4: 'Veneer', 5: 'Veneer', 6: 'Pre-laminated', 7: 'Wire mesh', 8: 'Solid wood', 9: 'Solid wood', 10: 'Solid wood', 11: 'Panel', 12: 'Designer', 13: 'Windows', 14: 'Kitchens', 15: 'Wardrobes', 16: 'Sofas', 17: 'Beds', 18: 'Dining', 19: 'Furniture', 20: 'Find us'}
HOT = json.loads((HERE / 'src' / 'catalogue-pages.json').read_text())
HOTX = {'directors': 'company.html', 'building': 'contact.html#visit', 'team': 'making.html', '175': 'doors.html#veneer', 'wclosed': 'windows.html#tilt', 'wopen': 'windows.html#tilt', 'wtilt': 'windows.html#tilt', 'samples': 'windows.html#made', '837': 'windows.html#win-837',
        's041': 'interiors.html#sofa-set', 'chair': 'interiors.html#chair-solid', 'stool': 'interiors.html#stool-solid', 'rock5': 'interiors.html#rocking-005', 'stool2': 'interiors.html#stool-log', 'd032': 'interiors.html#dining-ladder', 'd033': 'interiors.html#dining-carved', 'd051': 'interiors.html#dining-walnut',
        'cm016': 'interiors.html#console-016', 'stall': 'company.html#stall'}
HOTP = {'k': 'kitchen-', 'w': 'wardrobe-', 's': 'sofa-', 'b': 'bed-', 'c': 'chair-', 'd': 'dining-', 'v': 'vanity-', 'dr': 'dressing-', 'tv': 'tv-0', 'st': 'stairs-'}
WOODS = ['Nagpur teak', 'Ghana teak', 'Ivory Coast teak', 'Mango teak', 'Shisham', 'Rosewood', 'Sal', 'Champ', 'Hollock', 'Cedar',
         'European oak', 'European ash', 'European beech', 'European maple', 'Meranti', 'Rubber wood']


def e(t) -> str:
    return escape(str(t), quote=True)


def inr(v) -> str:
    s = str(int(v))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:]); head = head[:-2]
    if head:
        parts.insert(0, head)
    return ','.join(parts + [tail])


# --------------------------------------------------------------------------- data
PHOTOS = json.loads((HERE / 'src' / 'photos.json').read_text())
PICS = json.loads((HERE / 'src' / 'pictures.json').read_text())
LEAVES = json.loads((HERE / 'src' / 'leaves.json').read_text())
CAT = json.loads((HERE / 'src' / 'catalogue.json').read_text())
TRIM = json.loads((HERE / 'src' / 'trim.json').read_text())
RETIRED = {}                                 # doors whose photograph was not good enough to keep: id -> kind
_num = lambda m: re.sub(r'^DSW?-?', '', m or '').upper()


def load_doors():
    out = []
    for line in (HERE / 'tools' / 'doors.tsv').read_text().splitlines():
        if line.startswith('#') or not line.strip():
            continue
        c = (line.split('\t') + [''] * 10)[:10]
        i = c[0]
        if i not in PHOTOS:
            continue
        if i not in TRIM and len(LEAVES.get(i, ())) < 4:
            RETIRED[i] = WAS.get(c[3], c[3]); continue
        m = PHOTOS[i]; top = 'x' if 'sizes' not in m else list(m['sizes'])[-1]
        same = [p for p in CAT['products'] if c[2] and _num(p['model']) == _num(c[2]) and CAT['families'][p['family']]['kind'] == 'door']
        specs = {}
        for p in same:
            for k, v in p['specs'].items():
                v = v[:1] + v[1:].lower() if k in ('Opens', 'Position', 'Finish') and not v.isupper() else v
                if k == 'Thickness': v = '40 to 80 mm, as you require'
                if k in ('Thickness', 'Opens', 'Position', 'Delivery', 'Finish') and k not in specs and v.lower() not in ('made to order', 'all', 'both', 'custom'):
                    specs[k] = v
        out.append(dict(id=i, model=c[2], kind=WAS.get(c[3], c[3]), price=int(c[4]) if c[4] else 0, name=c[5], line=c[6], ar=m['ar'], hex=FRAME.get(i, m['hex']), L=m['L'], arch=m['arch'],
                        leaf=LEAVES.get(i) if i not in TRIM else None, pair=i in PAIRS, right=i in RIGHT, small=top == 'm', still=i in STILL, top=top, specs=specs, side=c[3]))
    order = list(KINDS)
    out.sort(key=lambda d: (order.index(d['kind']), d['small']))
    return out


DOORS = load_doors()
D = {d['id']: d for d in DOORS}
GONE = {re.sub(r'^WPC-', 'W', re.sub(r'^HDHMR-', 'H', re.sub(r'^DSW?-', '', m))): k for m, k in ((l.split('\t')[2], RETIRED.get(l.split('\t')[0])) for l in (HERE / 'tools' / 'doors.tsv').read_text().splitlines() if l.count('\t') > 3) if k and m}
_bynum = {re.sub(r'^DSW?-', '', d['model']): d['id'] for d in reversed(DOORS) if d['model']}


def hot_target(name):
    """What a picture in the printed catalogue leads to: (link, label)."""
    if name in HOTX:
        return HOTX[name], 'More about this'
    i = {'061': 'dsw-061', '2011A': 'dsw-2011a'}.get(name) or _bynum.get(name)
    if i:
        return f'door/{i}.html', f'{D[i]["name"]}, {D[i]["model"]}'
    if name in GONE or re.match(r'^(?:[HW]?\d|2011Ac)', name) and not name.startswith('8'):
        k = GONE.get(name, 'designer')
        return f'doors.html#{k}', f'More {KINDS[k][1].lower()} doors'
    if re.match(r'^8\d\d', name):
        return f'windows.html#win-{name}', f'Window DSW-{name[:3]}'
    m = re.match(r'^(dr|tv|st|[a-z])(\d+)$', name)
    return f'interiors.html#{HOTP[m[1]]}{m[2]}', f'DSW-{m[2].zfill(3)}'


INCAT = {}                                   # door id -> page of the printed catalogue
for _p, _items in HOT.items():
    for _n, _b in _items:
        _m = re.match(r'door/(.+)\.html', hot_target(_n)[0])
        if _m: INCAT[_m[1]] = int(_p)


# --------------------------------------------------------------------------- pieces
ARROW = '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M2.5 8h11M9 3.5 13.5 8 9 12.5"/></svg>'
OUTL = '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M5 11 11 5M6 5h5v5"/></svg>'
X = '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="m3.5 3.5 9 9M12.5 3.5l-9 9"/></svg>'
PLUS = '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M8 3v10M3 8h10"/></svg>'
PLAY = '<svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path class="f" d="M5 3.2v9.6L12.8 8z"/></svg>'


def door_sizes(d):
    return PHOTOS[d['id']].get('sizes') or {'s': 560, 'm': 1180, 'l': 2240, 'x': 3840}


def door_img(d, tag='m', sizes='200px', cls='', eager=False, alt=None, part=''):
    ar, sz, i = d['ar'], door_sizes(d), d['id'] + part
    ok = lambda t: t != 'x' and (not part or (OUT / 'assets' / 'images' / 'doors' / f'{i}-{t}.webp').exists())
    alt = alt if alt is not None else f'{d["name"]}{"" if d["name"].endswith("door") else " door"}{", model " + d["model"] if d["model"] else ""}: {d["line"][0].lower() + d["line"][1:]}'
    ss = ', '.join(f'assets/images/doors/{i}-{t}.webp {round(h * ar)}w' for t, h in sz.items() if ok(t))
    if tag not in sz: tag = 'm'
    h = sz[tag]
    load = {1: 'fetchpriority="high"', 2: 'decoding="async"'}.get(int(eager), 'loading="lazy" decoding="async"')
    return f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="assets/images/doors/{i}-{tag}.webp" srcset="{ss}" sizes="{sizes}" width="{round(h * ar)}" height="{h}" alt="{e(alt)}" {load}>'


def hung(d, tag='m', sizes='200px', eager=False, alt=None, lazy=False):
    """A door hung in its frame, ready to open. Every door on the site is this one piece (site.js makes the same thing for the pages that need it later)."""
    img = door_img(d, tag, sizes, eager=eager, alt=alt)
    if lazy: img = f'<img data-src="assets/images/doors/{d["id"]}-s.webp" alt="">'
    twin = re.sub(r'alt="[^"]*"', 'alt=""', img); pc = lambda v: f'{v:.2f}%'
    cls, st = 'dr', f'--ar:{d["ar"]}' + ('' if d['arch'] else f';--c:{d["hex"]}')
    if d['still']:
        return f'<span class="{cls} still" style="{st}"><span class="dr-o"><span class="dr-l">{img}</span></span></span>'
    if d['leaf']:  # two pictures, cut by tools/arches.py: the leaf, and the frame it was photographed in laid over it
        x0, y0, x1, sp, y1, _k = d['leaf']; at = f'left:{pc(x0)};top:{pc(y0)};width:{pc(x1 - x0)};height:{pc(y1 - y0)}'; rise = (sp - y0) / (y1 - y0) * 100
        part = lambda p, c, a: f'<img{c} data-src="assets/images/doors/{d["id"]}{p}-s.webp" alt="">' if lazy else door_img(d, tag, sizes, c[8:-1], eager, a, p)
        v, frame, r = part('-v', '', ''), part('-f', ' class="dr-b"', alt), f';border-radius:50% 50% 0 0 / {pc(rise)} {pc(rise)} 0 0' if rise > 1 else ''
        leaves = f'<span class="dr-l">{v}</span><span class="dr-l r">{v}</span>' if d['pair'] else f'<span class="dr-l{" r" if d["right"] else ""}">{v}</span>'
        return f'<span class="{cls} own{" two" if d["pair"] else ""}" style="{st}"><span class="dr-v" style="{at}{r}"></span><span class="dr-o" style="{at};--rise:{pc(rise)}">{leaves}</span>{frame}</span>'
    if d['pair']:
        return f'<span class="{cls} two" style="{st}"><span class="dr-o"><span class="dr-l">{img}</span><span class="dr-l r">{twin}</span></span></span>'
    return f'<span class="{cls}" style="{st}"><span class="dr-o"><span class="dr-l{" r" if d["right"] else ""}">{img}</span></span></span>'


def pic(i, alt='', sizes='100vw', eager=False, cls=''):
    p = PICS[i]
    ss = ', '.join(f'assets/images/rooms/{i}-{t}.webp {w}w' for t, w in p['sizes'].items())
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    return f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="assets/images/rooms/{i}-m.webp" srcset="{ss}" sizes="{sizes}" width="{p["w"]}" height="{p["h"]}" alt="{e(alt)}" {load}>'


def plate(d):
    return f'<span class="plate">{e(d["model"])}</span>' if d['model'] else ''


def price(d, unit=True, star='*'):  # every price on the site carries the star: they are old list prices, and approximate
    return f'₹{inr(d["price"])}{" per sq ft" if unit else ""}{star}' if d['price'] else 'Price on request'


def block_rack(_):
    pick = ['dsw-735', 'dsw-625', 'ds-431', 'ds-1014', 'ds-745', 'dsw-780', 'plank', 'dsw-775', 'ds-154', 'dsw-734', 'ds-2002', 'dsw-1104', 'ds-777', 'ds-1082', 'sun-squares', 'ds-1083b', 'dsw-611', 'ds-1071b', 'ds-733', 'dsw-061', 'ds-455', 'dsw-347']
    out = ''.join(f'<a class="slat" href="door/{i}.html" style="--ar:{D[i]["ar"]};--c:{D[i]["hex"]}">{door_img(D[i], "m", "(max-width: 760px) 235px, 200px")}<span class="slat-cap"><b>{e(D[i]["name"])}</b>{plate(D[i])}</span></a>' for i in pick)
    return f'<div class="rack" data-rack>{out}</div>'


def block_kinds(_):
    out = []
    for k, (name, _short, _line) in KINDS.items():
        d = D[COVER[k]]
        out.append(f'<li class="dc{" pr" if d["ar"] > .6 else ""}" style="--ar:{d["ar"]}"><a class="dc-a" href="doors.html#{k}"><span class="dc-door">{hung(d, "m", "(max-width: 760px) 46vw, 300px", alt="")}</span><span class="dc-cap"><b>{e(name)}</b></span></a></li>')
    return f'<ul class="showroom kinds wallpaint">{"".join(out)}</ul>'


def block_tones(_):
    ds = sorted((d for d in DOORS if d['kind'] != 'glass'), key=lambda d: -d['L'])
    return '<div class="tones" role="group" aria-label="Doors, light to dark">' + ''.join(
        f'<a href="door/{d["id"]}.html" style="background:{d["hex"]}" data-tone="{d["id"]}"><span class="vh">{e(d["name"])} {e(d["model"])}</span></a>' for d in ds) + '</div>'


def block_doorgrid(_):
    chips = f'<button type="button" class="chip" data-kind="all" aria-pressed="true">All</button>' + ''.join(
        f'<button type="button" class="chip" data-kind="{k}" id="{k}" aria-pressed="false" title="{e(n)}" data-line="{e(l)}">{e(s)}</button>' for k, (n, s, l) in KINDS.items())
    cards = []
    for n, d in enumerate(DOORS):
        search = f'{d["name"]} {d["model"]} {_num(d["model"])} {KINDS[d["kind"]][0]} {d["line"]}{" laminate" if d["side"] == "laminate" else " white" if d["side"] == "white" else ""}'.lower()
        cards.append(f'''<li class="dc{" pr" if d["ar"] > .6 else ""}" data-id="{d["id"]}" data-kind="{d["kind"]}" data-l="{d["L"]}" data-p="{d["price"] or 99999}" data-n="{n}" data-s="{e(search)}" style="--ar:{d["ar"]}">
<a href="door/{d["id"]}.html" class="dc-a"><span class="dc-door">{hung(d, "m", "(max-width: 700px) 46vw, 240px", eager=1 if n < 2 else 2 if n < 5 else 0)}</span><span class="dc-cap"><b>{e(d["name"])}</b><span class="dc-p">{price(d) if d["price"] else "On request"}</span>{plate(d)}</span></a>
<label class="dc-cmp"><input type="checkbox" data-cmp="{d["id"]}"><span>Compare</span></label></li>''')
    return f'''<div class="tools" data-tools>
  <div class="chips" role="group" aria-label="Kind of door">{chips}</div>
  <div class="tools-r">
    <label class="find"><span class="vh">Find a door</span><svg class="i" viewBox="0 0 16 16" aria-hidden="true"><circle cx="7" cy="7" r="4.2"/><path d="m10.2 10.2 3.3 3.3"/></svg><input type="search" placeholder="Name or model" data-find autocomplete="off"></label>
    <label class="sel"><span class="vh">Sort</span><select data-sort><option value="n">By kind</option><option value="l">Light to dark</option><option value="p">Lowest price</option></select></label>
    <div class="paint" role="group" aria-label="Paint the wall" data-paint></div>
  </div>
</div>
<p class="vh" role="status" data-count></p>
<p class="kind-l wrap" data-kind-l hidden></p>
<ul class="showroom wallpaint" data-grid>{"".join(cards)}</ul>
<p class="none" data-none hidden>No door matches that. Clear the search, or <a href="contact.html">send us a photo of the door you want</a>.</p>
<section class="sec order wrap"><h2>Your own design, in your own size</h2><div><p>These are doors we have already made. Most of what we make is new: send us a photograph, a drawing or a page from a magazine, with the size of your doorway, and we will design it and make it.</p><div class="acts"><a class="btn" href="contact.html">Send us your design</a><a class="btn btn2" href="{SITE["phone_href"]}">Call {SITE["phone"]}</a></div></div></section>'''


def add_btn(i, title, model, pr='', mini=False):
    return f'<button type="button" class="addr" data-room="{i}" data-t="{e(title)}" data-m="{e(model)}" data-pr="{e(pr)}" aria-label="Add to my list: {e(title)}">{PLUS}<span{" class=vh" if mini else ""}>Add to my list</span></button>'


def block_rooms(_):
    out = []
    for slug, title, line, items, extra in ROOMS:
        figs = ''.join(f'<figure class="rm rm-{n}" id="{i}">{pic(i, t, "(max-width: 760px) 100vw, 60vw")}<figcaption><b>{e(t)}</b><span>{e(" · ".join(x for x in (m, p) if x))}</span>{add_btn(i, t, m, p)}</figcaption></figure>' for n, (i, t, m, p) in enumerate(items))
        mini = ''.join(f'<figure class="mi" id="{i}" style="--a:{CROPS.get(i, PICS[i]["w"] / PICS[i]["h"]):.3f}"><button type="button" class="mi-b" data-look="assets/images/rooms/{i}-{list(PICS[i]["sizes"])[-1]}.webp" data-look-t="{e(t)} {e(m)}" aria-label="Look closer at {e(t)}">{pic(i, t, "(max-width: 760px) 100vw, 40vw")}</button><figcaption><b>{e(t)}</b>{f"<span class=plate>{e(m)}</span>" if m else ""}{add_btn(i, t, m, mini=True)}</figcaption></figure>' for i, t, m in extra)
        out.append(f'<section class="sec room" id="{slug}"><div class="wrap"><div class="sec-h"><h2>{e(title)}</h2><p>{e(line)}</p></div>{f"<div class={chr(34)}rms rms-{len(items)} rms-{slug}{chr(34)}>{figs}</div>" if items else ""}{f"<div class={chr(34)}mis{chr(34)}>{mini}</div>" if mini else ""}</div></section>')
        if slug == 'living':
            out.append(block_seats(''))
    return ''.join(out)


def block_seats(_):
    li = []
    for i, t, m, cm in SEATS:
        w, h = Image.open(OUT / 'assets' / 'images' / 'rooms' / f'{i}-c.webp').size
        li.append(f'<figure class="seat" id="{i}" style="--h:{cm};--a:{w / h:.3f}"><img src="assets/images/rooms/{i}-c.webp" width="{w}" height="{h}" alt="{e(t)}" loading="lazy" decoding="async"><figcaption><b>{e(t)}</b>{f"<span class=plate>{e(m)}</span>" if m else ""}{add_btn(i, t, m, mini=True)}</figcaption></figure>')
    return f'<section class="sec seats-s" id="seats"><div class="wrap sec-h"><h2>Chairs and stools</h2></div><div class="seats wallpaint"><div class="seats-r">{"".join(li)}</div></div></section>'


def block_windows(_):
    # the frame stays, the sash swings inside it, and all six look out on the one valley, which runs on from each to the next
    right = {'win-804', 'win-820', 'win-834'}  # handle on the left
    def one(n, i, t, m):
        layer = lambda x: f'<img class="wd-{x}" src="assets/images/windows/{i}-{x}.webp" alt="" width="700" height="1000" loading="lazy" decoding="async">'
        return f'<figure id="{i}" style="--x:{n * 20}%"><div class="wd{" r" if i in right else ""}" role="img" aria-label="{e(t)} window, {e(m)}"><span class="wd-v"></span>{layer("f")}{layer("s")}</div><figcaption><b>{e(t)}</b><span class="plate">{e(m)}</span>{add_btn(i, t + " window", m, mini=True)}</figcaption></figure>'
    return '<div class="wins">' + ''.join(one(n, *w) for n, w in enumerate(WINDOWS)) + '</div>'


def block_windowscene(_):
    ic = {'shut': '', 'open': '<path d="M18 3.5 6 12l12 8.5"/>', 'tilt': '<path d="M6 20.5 12 3.5l6 17"/>'}
    ways = [('shut', 'Shut', 'Handle down. The window is locked.'), ('open', 'Open', 'Handle across. It swings in like a door.'), ('tilt', 'Tilted', 'Handle up. It leans in at the top, so air comes in and the window stays put.')]
    btns = ''.join(f'<button type="button" data-way="{k}" data-say="{s}" aria-pressed="{"true" if k == "shut" else "false"}"><svg class="i" viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="3.5" width="12" height="17"/>{ic[k]}</svg>{l}</button>' for k, l, s in ways)
    return f'''<section class="ws" id="tilt" data-ws>
<div class="ws-v"><div class="ws-p" data-ws-p><img src="assets/images/windows/room-l.webp" srcset="assets/images/windows/room-m.webp 1400w, assets/images/windows/room-l.webp 2400w" sizes="(max-width: 760px) 220vw, max(100vw, 1400px)" alt="A teak window in an indigo wall, looking out at the D.S. Doors sign at sunset" width="2400" height="1200" fetchpriority="high"><canvas data-ws-c hidden></canvas></div></div>
<div class="ws-c wrap"><h1>Windows</h1><p>They slide, tilt or fold, with glass, with mesh, or with steel bars behind the mesh. The frame can be cut from the same wood as your doors.</p>
<div class="ws-b"><div class="ws-w" role="group" aria-label="Move the window">{btns}</div><p class="ws-n" data-ws-n aria-live="polite">{ways[0][2]}</p></div></div>
</section>'''


def block_make(_):
    cols = ''.join(f'<div><h3>{e(k)}</h3><ul>' + ''.join(f'<li><a href="{u}">{e(x)}</a></li>' if u else f'<li>{e(x)}</li>' for x, u in v) + '</ul></div>' for k, v in MAKE)
    return f'<div class="make">{cols}</div>'


def block_card(_):
    tel = '<a href="tel:+919899992808"><i>Mobile</i>98999 92808</a><span><i>Office</i><a href="tel:+911294199702">0129 419 9702</a>, <a href="tel:+911294199777">9777</a></span>'
    return f'''<div class="vcw"><article class="vc" aria-label="D.K. Jangid's visiting card"><div class="vc-p"></div><span class="vc-e"><img src="assets/images/brand/emblem.svg" alt="The company's emblem, established 1961" width="146" height="100"></span>
<svg class="vc-tri" viewBox="0 0 56 146" aria-hidden="true"><path d="M36 0 18 30h36zM18 31 0 61h36zM56 92 38 62h18zM36 93 18 123h36zM18 124 0 146h36zM56 124l-14 22h14z"/></svg>
<div class="vc-t"><p class="vc-1"><b>D.K. Jangid</b>(M.Arch, AIIA)<br>Managing Director</p><p class="vc-2"><img src="assets/images/brand/word.svg" alt="D.S. Doors India Ltd." width="300" height="22"></p><p class="vc-3">Leader in high quality<br>wooden products</p><p class="vc-n">{tel}<a href="mailto:sales@dsdoors.net"><i>Email</i>sales@dsdoors.net</a></p></div></article>
<div class="acts"><a class="btn" href="assets/files/dk-jangid.vcf" download="D.K. Jangid, D.S. Doors.vcf">Save the contact</a><a class="btn btn2" href="tel:+919899992808">Call</a></div></div>'''


def page_name(n):
    return {1: 'Cover', 20: 'Back cover'}.get(n, f'Page {n - 1}')


def block_book(_):
    pp = []
    for n in range(1, 21):
        spots = ''.join(f'<a href="{u}" style="left:{b[0]}%;top:{b[1]}%;width:{b[2]}%;height:{b[3]}%" aria-label="{e(lab)}"><span>{e(lab)}</span></a>' for (u, lab), b in ((hot_target(x), bb) for x, bb in HOT.get(str(n), [])))
        src = f'src="assets/images/catalogue/{n:02d}-m.webp" srcset="assets/images/catalogue/{n:02d}-m.webp 900w, assets/images/catalogue/{n:02d}-l.webp 1650w"' if n == 1 else f'data-src="assets/images/catalogue/{n:02d}-m.webp" data-set="assets/images/catalogue/{n:02d}-m.webp 900w, assets/images/catalogue/{n:02d}-l.webp 1650w"'
        pp.append(f'<div class="bk-p" id="page-{n}" data-p="{n}" data-name="{page_name(n)}" data-sec="{e(CATP[n])}"><img {src} sizes="(max-width: 760px) 92vw, 44vw" width="1650" height="2350" alt="{page_name(n)} of the catalogue: {e(CATP[n])}" {'fetchpriority="high" decoding="sync"' if n == 1 else 'decoding="async"'}>{spots}</div>')
    th = ''.join(f'<button type="button" data-go="{n}" aria-label="{page_name(n)}, {e(CATP[n])}"><img src="assets/images/catalogue/{n:02d}-s.webp" width="200" height="285" alt="" loading="lazy" decoding="async"><span>{e(CATP[n]) if n == 1 or CATP[n] != CATP[n - 1] else ""}</span></button>' for n in range(1, 21))
    return f'''<div class="bk" data-book><div class="bk-st" data-bk-st><div class="bk-l" data-bk-l>{"".join(pp)}</div></div>
<div class="bk-bar wrap"><button type="button" class="ic" data-bk-prev aria-label="Previous page"><svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M13.5 8h-11M7 3.5 2.5 8 7 12.5"/></svg></button><p data-bk-n aria-live="polite">Cover</p><button type="button" class="ic" data-bk-next aria-label="Next page">{ARROW}</button><span class="bk-sp"></span><button type="button" class="btn btn2" data-bk-zoom>Look closer</button><a class="btn" href="{SITE["pdf"]}" download>Download the PDF<small>6.5 MB</small></a></div>
<div class="bk-th" data-bk-th>{th}</div></div>'''


def block_videos(arg):
    n = [int(x) for x in arg.split()] if arg else range(len(VIDEOS))
    return '<div class="vids">' + ''.join(
        f'<button type="button" class="vid" data-yt="{VIDEOS[k][0]}"><span class="vid-i"><img src="assets/images/{VIDEOS[k][3]}" alt="" loading="lazy" decoding="async"><span class="vid-p">{PLAY}</span></span><b>{e(VIDEOS[k][1])}</b><span>{e(VIDEOS[k][2])}</span></button>' for k in n) + '</div>'


def block_woods(_):
    return '<ul class="woods">' + ''.join(f'<li>{e(w)}</li>' for w in WOODS) + '</ul>'


def block_img(arg):
    i, _, rest = arg.partition(' ')
    alt, sizes, first = (rest.split('|') + ['', ''])[:3]
    return pic(i, alt.strip(), sizes.strip() or '100vw', eager=first == 'first')


def block_door(arg):
    i, _, sizes = arg.partition(' ')
    return door_img(D[i], 'l', sizes or '400px')


def block_card2(i):
    d = D[i]
    return f'<li class="dc" style="--ar:{d["ar"]}"><a href="door/{i}.html" class="dc-a"><span class="dc-door">{hung(d, "m", "(max-width: 760px) 46vw, 300px")}</span><span class="dc-cap"><b>{e(d["name"])}</b></span></a></li>'


def block_hung(arg):
    i, _, sizes = arg.partition(' ')
    return hung(D[i], 'l', sizes or '400px')


BLOCKS = {'rack': block_rack, 'kinds': block_kinds, 'tones': block_tones, 'doorgrid': block_doorgrid, 'rooms': block_rooms, 'videos': block_videos,
          'woods': block_woods, 'windows': block_windows, 'windowscene': block_windowscene, 'make': block_make, 'book': block_book, 'card': block_card, 'card2': block_card2, 'img': block_img, 'door': block_door, 'hung': block_hung, 'arrow': lambda _: ARROW, 'out': lambda _: OUTL, 'plus': lambda _: PLUS}


def expand(html):
    def run(m):
        name, _, arg = m.group(1).strip().partition(' ')
        if name == 'site':
            return '<br>'.join(e(x) for x in SITE['address']) if arg == 'address' else e(SITE[arg])
        return BLOCKS[name](arg.strip())
    return re.sub(r'\{\{\s*([^}]+?)\s*\}\}', run, html)


# --------------------------------------------------------------------------- chrome
THEME = '<div class="theme" role="group" aria-label="Day or night"><button type="button" data-theme-set="light" aria-label="Day" title="Day"><svg class="i" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="2.6"/><path d="M8 1.8v1.4M8 12.8v1.4M1.8 8h1.4M12.8 8h1.4M3.6 3.6l1 1M11.4 11.4l1 1M3.6 12.4l1-1M11.4 4.6l1-1"/></svg></button><button type="button" data-theme-set="system" aria-label="Match my device" title="Match my device"><svg class="i" viewBox="0 0 16 16" aria-hidden="true"><circle cx="8" cy="8" r="5"/><path class="f" d="M8 3a5 5 0 0 1 0 10Z"/></svg></button><button type="button" data-theme-set="dark" aria-label="Night" title="Night"><svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M13 9.6A5.2 5.2 0 0 1 6.4 3 5.2 5.2 0 1 0 13 9.6Z"/></svg></button></div>'


RULES = '{"prerender":[{"where":{"and":[{"href_matches":"/*"},{"not":{"selector_matches":"[download],[target=_blank],[data-sister]"}}]},"eagerness":"moderate"}]}'
# runs before the first paint: day or night, the wall colour, and the loading screen on the first page of a visit
START = 'try{var d=document.documentElement,p=localStorage.getItem("ds-theme")||"system";d.dataset.themePref=p;if(p==="dark"||(p==="system"&&matchMedia("(prefers-color-scheme: dark)").matches))d.dataset.theme="dark";d.dataset.wall=localStorage.getItem("dsd-wall")||"neel";if(!sessionStorage.getItem("dsd-in")&&!matchMedia("(prefers-reduced-motion: reduce)").matches){d.classList.add("ld-on");sessionStorage.setItem("dsd-in","1")}}catch(e){document.documentElement.dataset.wall="neel"}'
# the loading screen. If the scripts never arrive, ld-x clears it
LOADER_CSS = '.ld{display:none}.ld-on .ld{position:fixed;inset:0;z-index:9999;display:grid;place-content:center;justify-items:center;gap:26px;background:#f2f2ed;opacity:1;transition:opacity .3s;animation:ld-x 0s 15s forwards}.ld-on[data-theme=dark] .ld{background:#121415}.ld img{display:block;width:min(64vw,330px);height:auto}.ld-n,[data-theme=dark] .ld-d{display:none!important}[data-theme=dark] .ld-n{display:block!important}.ld i{position:relative;display:block;width:min(64vw,330px);height:2px;background:rgba(127,120,105,.28);overflow:hidden}.ld i::after{content:"";position:absolute;inset:0;background:#9b262b;transform:translateX(-100%);animation:ld-r 1.5s cubic-bezier(.4,0,.2,1) infinite}[data-theme=dark] .ld i::after{background:#e2ba62}.ld-on .ld.off{opacity:0;pointer-events:none}@keyframes ld-r{to{transform:translateX(100%)}}@keyframes ld-x{to{visibility:hidden;opacity:0}}@media (prefers-reduced-motion:reduce){.ld-on .ld{display:none}}'
# the first door on the home page, asked for before the scripts that hang it (home.js picks the size the same way)
HERO = ''.join(f'<link rel="preload" as="image" href="assets/images/doors/chakra-{p}-{t}.webp" media="{q}" fetchpriority="high">' for t, q in (('p', '(max-width: 760px)'), ('m', '(min-width: 760.02px) and (max-resolution: 1.4dppx)'), ('l', '(min-width: 760.02px) and (min-resolution: 1.41dppx)')) for p in 'vf') + '\n'
_sha = lambda s: "'sha256-" + base64.b64encode(hashlib.sha256(s.encode()).digest()).decode() + "'"
# only this site's own files, the two inline scripts above, pictures the visitor opens from their own device (blob:), and YouTube's player
CSP = f"default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; script-src 'self' {_sha(START)} {_sha(RULES)}; frame-src https://www.youtube-nocookie.com; object-src 'none'; base-uri 'self'; form-action 'self'"
ORG = {'@type': 'Organization', 'name': SITE['name'], 'url': SITE['url']}
FIRM = {'@context': 'https://schema.org', '@type': ['Organization', 'LocalBusiness'], 'name': SITE['name'], 'legalName': SITE['legal'], 'url': SITE['url'], 'logo': SITE['url'] + 'assets/images/brand/icon-512.png', 'image': SITE['url'] + 'assets/images/brand/og.jpg',
        'foundingDate': '1961', 'founder': {'@type': 'Person', 'name': 'D.S. Sharma'}, 'telephone': '+91-129-4199777', 'email': SITE['email'],
        'address': {'@type': 'PostalAddress', 'streetAddress': ', '.join(SITE['address'][:2]), 'addressLocality': 'Faridabad', 'addressRegion': 'Haryana', 'postalCode': '121003', 'addressCountry': 'IN'}}


def head(title, desc, base, rel='index.html', ld=None, img='assets/images/brand/og.jpg'):
    full = f'{SITE["name"]} Doors, windows and furniture in wood' if title == 'Home' else f'{title} | {SITE["name"]}'
    url = SITE['url'] + ('' if rel == 'index.html' else rel)
    return f'''<!doctype html>
<html lang="en-IN" data-base="{base}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#f2f2ed" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#121415" media="(prefers-color-scheme: dark)">
<meta property="og:title" content="{e(full)}"><meta property="og:description" content="{e(desc)}"><meta property="og:type" content="website">
<meta property="og:url" content="{url}"><meta property="og:site_name" content="{SITE["name"]}"><meta property="og:image" content="{SITE["url"]}{img}"><meta name="twitter:card" content="summary_large_image">
<link rel="canonical" href="{url}">
<link rel="icon" href="assets/images/brand/favicon.svg" type="image/svg+xml"><link rel="icon" href="assets/images/brand/favicon.png" type="image/png" sizes="96x96"><link rel="apple-touch-icon" href="assets/images/brand/apple-touch-icon.png"><link rel="manifest" href="site.webmanifest">
<link rel="preload" href="assets/fonts/anek-latin.woff2" as="font" type="font/woff2" crossorigin>
{HERO if rel == "index.html" else ""}<style>{LOADER_CSS}</style>
<link rel="stylesheet" href="assets/css/site.css"><script>{START}</script>
<script type="speculationrules">{RULES}</script>{f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ''}
</head>'''


TEL = '<svg class="i" viewBox="0 0 24 24" style="stroke-width:2.2" aria-hidden="true"><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>'
# the pictures that drop below the rail: a picture, its name, where it leads
MENU_ROOMS = [('kitchen-dark', 'Kitchens', 'kitchens'), ('dining-scallop', 'Dining', 'dining'), ('bed-rose', 'Beds', 'beds'), ('wardrobe-carved', 'Wardrobes', 'wardrobes'),
              ('sofa-teak', 'Living', 'living'), ('tv-026', 'Television units', 'fitted'), ('stair-dark', 'Stairs', 'stairs')]
MENU_WINDOWS = [(k, n) for k, n, _ in WINDOWS]


def panels():
    def panel(key, label, items, more):
        li = ''.join(f'<li style="--i:{n}{x}"><a href="{h}">{p}<span class="pan-c"><b>{e(t)}</b>{f"<span>{s}</span>" if s else ""}</span></a></li>' for n, (h, p, t, s, x) in enumerate(items))
        return f'<div class="pan wallpaint" id="pan-{key}" data-pan="{key}" role="group" aria-label="{label}" inert><div class="wrap pan-in"><ul class="pan-l pan-{key}">{li}</ul><div class="pan-m">{"".join(f"<a href={chr(34)}{h}{chr(34)}>{e(t)}{ARROW}</a>" for t, h in more)}</div></div></div>'
    img = lambda i: f'<span class="pan-p"><span class="pan-f"><img data-src="assets/images/rooms/{i}-s.webp" alt="" width="{PICS[i]["w"]}" height="{PICS[i]["h"]}"></span></span>'
    doors = [(f'doors.html#{k}', f'<span class="pan-p">{hung(D[COVER[k]], lazy=True)}</span>', s, '', f';--ar:{D[COVER[k]]["ar"]}') for k, (_n, s, _l) in KINDS.items()]
    wins = [(f'windows.html#{i}', img(i), t, f'DSW-{i[4:7]}', '') for i, t in MENU_WINDOWS]
    rooms = [(f'interiors.html#{s}', img(i), t, '', '') for i, t, s in MENU_ROOMS]
    return (panel('doors', 'Kinds of door', doors, [('All doors', 'doors.html'), ('Try one on your wall', 'studio.html'), ('The catalogue', 'catalogue.html')])
            + panel('windows', 'Kinds of window', wins, [('All windows', 'windows.html'), ('How they open', 'windows.html#tilt')])
            + panel('interiors', 'Rooms', rooms, [('All interiors', 'interiors.html'), ('Chairs and stools', 'interiors.html#seats'), ('Houses we have done', 'interiors.html#houses')]))


def header(cur):
    """One header. The masthead carries the logo, the theme switch and the design studio; the links sit in the same piece below it and stay when you scroll."""
    stud = '<i class="stud" aria-hidden="true"></i>'
    has = {'doors', 'windows', 'interiors'}
    home = cur not in {k for k, _l, _h in NAV} | {'contact'}
    def item(k, l, h):
        menu = f' data-m="{k}" aria-haspopup="true" aria-expanded="false" aria-controls="pan-{k}"' if k in has else ''
        on = k == cur or k == 'home' and home
        return f'<li><a href="{h}"{" aria-current=page" if on else ""}{menu}>{l}</a>{stud if on else ""}</li>'
    links = ''.join(f'<li><a href="{h}"{" aria-current=page" if k == cur else ""}>{l}</a></li>' for k, l, h in NAV)
    logo = '<img class="lg-d" src="assets/images/brand/logo.svg" alt="" width="454" height="100"><img class="lg-n" src="assets/images/brand/logo-night.svg" alt="" width="454" height="100">'
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="top" data-top>
<div class="mast"><div class="wrap mast-in">
  <div class="mast-l">{THEME}<a class="mast-tel" href="{SITE["phone_href"]}">{TEL}{SITE["phone"]}</a></div>
  <a class="brand" href="index.html" aria-label="D.S. Doors India Ltd.: home">{logo}</a>
  <div class="mast-r"><a class="sis" href="{SITE["sister"]}" target="_blank" rel="noopener noreferrer" data-sister><img class="lg-d" src="assets/images/brand/design-sense/ds-logo.svg" alt="" width="344" height="262"><img class="lg-n" src="assets/images/brand/design-sense/ds-logo-night.svg" alt="" width="344" height="262"><span><small>Our design studio</small>D.S. Design Sense</span>{OUTL}</a></div>
</div></div>
<div class="bar"><nav class="wrap nav" aria-label="Main">
  <a class="brand-s" href="index.html" aria-label="D.S. Doors India Ltd.: home">{logo}</a>
  <ul class="nav-l">{"".join(item(*n) for n in [("home", "Home", "index.html"), *NAV])}<li class="nav-my"><a class="mylist" href="contact.html"{" aria-current=page" if cur == "contact" else ""}>My list <b data-list-n hidden>0</b></a>{stud if cur == "contact" else ""}</li></ul>
  <div class="nav-e">{THEME}</div>
  <div class="bar-m"><a class="ic" href="{SITE["phone_href"]}" aria-label="Call {SITE["phone"]}">{TEL}</a><button class="burger" type="button" data-menu aria-label="Menu"><i></i></button></div>
</nav></div>
<div class="rail" aria-hidden="true"><i></i></div>
{panels()}
</header>
<dialog class="menu" id="menu" aria-label="Menu"><div class="menu-t"><img class="lg-d" src="assets/images/brand/logo.svg" alt="" width="454" height="100"><img class="lg-n" src="assets/images/brand/logo-night.svg" alt="" width="454" height="100"><button type="button" class="ic" data-close aria-label="Close">{X}</button></div><div class="rail" aria-hidden="true"></div>
<ul><li><a href="index.html"{" aria-current=page" if home else ""}>Home</a></li>{links}<li><a href="contact.html"{" aria-current=page" if cur == "contact" else ""}>My list and contact</a></li></ul>
<div class="menu-b"><a class="btn" href="{SITE["phone_href"]}">{TEL}Call {SITE["phone"]}</a><div>{THEME}<a href="{SITE["sister"]}" target="_blank" rel="noopener noreferrer" data-sister>D.S. Design Sense {OUTL}</a></div></div></dialog>"""


def footer():
    return f'''<footer class="foot"><div class="wrap">
  <div class="foot-g">
    <div class="foot-a"><img src="assets/images/brand/logo-night.svg" alt="{SITE["name"]}" width="454" height="100" loading="lazy"><p>Leaders in high quality wooden work since 1961. Made in India.</p><a class="foot-c" href="catalogue.html"><img src="assets/images/catalogue/01-s.webp" alt="" width="200" height="285" loading="lazy"><span>The 2025–26 catalogue<small>Read it here, or as a PDF</small></span></a></div>
    <div><h2>Visit</h2><p>{"<br>".join(SITE["address"])}</p><a href="{SITE["map"]}" target="_blank" rel="noopener noreferrer">Directions {OUTL}</a></div>
    <div><h2>Ask</h2><a href="{SITE["phone_href"]}">{SITE["phone"]}</a><a href="mailto:{SITE["email"]}">{SITE["email"]}</a><a href="contact.html#visit">All our numbers</a><a href="contact.html">My list</a></div>
    <div><h2>See</h2>{"".join(f'<a href="{h}">{l}</a>' for _k, l, h in NAV)}</div>
    <div><h2>Our design studio</h2><a class="foot-s" href="{SITE["sister"]}" target="_blank" rel="noopener noreferrer" data-sister><img src="assets/images/brand/design-sense/ds-logo-night.svg" alt="" width="344" height="262" loading="lazy"><span>D.S. Design Sense<small>Architects and interior designers</small></span>{OUTL}</a></div>
  </div>
</div>
  <div class="foot-r"><div class="wrap"><img src="assets/images/brand/dsd-front.webp" alt="D S D India Ltd" width="1000" height="717" loading="lazy"></div><div class="rail"></div></div>
  <div class="wrap"><p class="foot-l"><span>© <span data-year>2026</span> {SITE["legal"]}</span><span>CIN U20299HR1996PLC033006</span><span>GSTIN 06AAACD5805B1ZA</span><span>* Prices are approximate and subject to change</span></p>
</div></footer>
<dialog class="zoom" aria-label="A closer look" data-zoom><div class="zoom-st" data-zoom-st></div><div class="zoom-ui"><span data-zoom-t></span><div><button type="button" class="ic" data-zoom-out aria-label="Zoom out"><svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M3 8h10"/></svg></button><button type="button" class="ic" data-zoom-in aria-label="Zoom in">{PLUS}</button><button type="button" class="ic" data-close aria-label="Close">{X}</button></div></div></dialog>
<dialog class="film" aria-label="Video" data-film><button type="button" class="ic" data-close aria-label="Close">{X}</button><div data-film-st></div></dialog>
<div class="toast" role="status" aria-live="polite" data-toast></div>'''


def render(meta, body, depth=0, rel='index.html'):
    cur = meta.get('nav', '')
    base = '../' * depth
    scripts = ''.join(f'<script src="assets/js/{s}.js" defer></script>' for s in ['data', 'site', *meta.get('js', '').split()])
    page = f'''{head(meta["title"], expand(meta.get("description", "")), base, rel, meta.get("ld") or (FIRM if rel in ("index.html", "contact.html") else None), meta.get("img", "assets/images/brand/og.jpg"))}
<body class="pg-{cur or "index"}">
<div class="ld" aria-hidden="true" data-ld><img class="ld-d" src="assets/images/brand/logo.svg" alt="" width="454" height="100"><img class="ld-n" src="assets/images/brand/logo-night.svg" alt="" width="454" height="100"><i></i></div>
{header(cur)}
<main id="main" tabindex="-1">
{expand(body).strip()}
</main>
{footer()}
{scripts}
</body>
</html>
'''
    page = re.sub(r'\b(href|src)="(assets/(?:css|js)/[^"?#]+\.(?:css|js))"', lambda m: f'{m[1]}="{m[2]}?v={hashlib.sha1((OUT / m[2]).read_bytes()).hexdigest()[:8]}"' if (OUT / m[2]).exists() else m[0], page)
    if depth:
        loc = lambda u: not re.match(r'^(?:[a-z]+:|#|/|\.\./)', u)
        page = re.sub(r'\b(href|src|data-full)="([^"]*)"', lambda m: f'{m[1]}="{base + m[2] if loc(m[2]) and m[2] else m[2]}"', page)
        page = re.sub(r'\bsrcset="([^"]*)"', lambda m: 'srcset="' + ', '.join(base + x.strip() for x in m[1].split(',')) + '"', page)
    return page


def door_page(n, d):
    kind = KINDS[d['kind']][0]
    prev, nxt = DOORS[n - 1], DOORS[(n + 1) % len(DOORS)]
    rel, room = [], 8  # doors like it: one full row, a pair taking two places
    for x in sorted((x for x in DOORS if x['id'] != d['id']), key=lambda x: (x['kind'] != d['kind'], (x['ar'] > .6) != (d['ar'] > .6), abs(x['L'] - d['L']))):
        n = 2 if x['ar'] > .6 else 1
        if n <= room:
            rel.append(x); room -= n
    sp = ''.join(f'<div><dt>{e(k)}</dt><dd>{e(v)}</dd></div>' for k, v in d['specs'].items())
    face = {'veneer': ('Face', 'Wood veneer'), 'laminate': ('Face', 'Laminate'), 'white': ('Face', 'Painted white')}.get(d['side'], ('Wood', 'Your choice'))
    sp += f'<div><dt>Size</dt><dd>Made to your opening</dd></div><div><dt>{face[0]}</dt><dd>{face[1]}</dd></div>'
    if d['id'] in INCAT:
        sp += f'<div><dt>In the catalogue</dt><dd><a href="catalogue.html#page-{INCAT[d["id"]]}">{page_name(INCAT[d["id"]])}</a></dd></div>'
    wide = d['ar'] > .6
    dw, dh = (60, 96) if wide else (36, 96)
    hand = ''.join(f'<label class="hand"><input type="radio" name="hand" value="{v}"{" checked" if v == ("Right, in" if d["right"] else "Left, in") else ""}>{svg}<span>{v}</span></label>' for v, svg in HANDS) if not wide else ''
    body = f'''<article class="dp" data-door="{d["id"]}">
<div class="dp-scene wallpaint">
  <div class="dp-hang" data-hang style="--ar:{d["ar"]}">{hung(d, "l", "(max-width: 900px) 70vw, 640px", eager=True)}</div>
  <div class="dp-floor" aria-hidden="true"></div>
  <div class="dp-tl"><a class="back" href="doors.html#{d["kind"]}"><svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M13.5 8h-11M7 3.5 2.5 8 7 12.5"/></svg>{e(kind)}</a></div>
  <div class="dp-ui"><div class="paint" role="group" aria-label="Paint the wall" data-paint></div><div>{"" if d["still"] else '<button type="button" class="pill" data-open aria-pressed="false"><span>Open it</span><span>Close it</span></button>'}<button type="button" class="pill" data-look="assets/images/doors/{d["id"]}-x.webp" data-low="assets/images/doors/{d["id"]}-l.webp" data-look-t="{e(d["name"])} {e(d["model"])}">Look closer</button></div></div>
</div>
<div class="dp-info">
  <p class="dp-m">{plate(d)}</p>
  <h1>{e(d["name"])}</h1>
  <p class="dp-l">{e(d["line"])}</p>
  <form class="calc" data-calc data-price="{d["price"]}">
    <fieldset class="dims"><legend>Your opening</legend>
      <div class="dim"><span>Wide</span><label><input type="number" name="wf" min="1" max="12" value="{dw // 12}" inputmode="numeric"><i>ft</i></label><label><input type="number" name="wi" min="0" max="11" value="{dw % 12}" inputmode="numeric"><i>in</i></label></div>
      <div class="dim"><span>High</span><label><input type="number" name="hf" min="4" max="28" value="{dh // 12}" inputmode="numeric"><i>ft</i></label><label><input type="number" name="hi" min="0" max="11" value="{dh % 12}" inputmode="numeric"><i>in</i></label></div>
      <div class="dim"><span>How many</span><div class="qty"><button type="button" data-q="-1" aria-label="One fewer">−</button><input type="number" name="q" min="1" max="500" value="1" inputmode="numeric" aria-label="How many"><button type="button" data-q="1" aria-label="One more">+</button></div></div>
    </fieldset>
    {f'<fieldset class="hands"><legend>Which way it opens, seen from outside the room</legend><div>{hand}</div></fieldset>' if hand else ''}
    <output class="est" data-est></output>
    <div class="acts"><button type="submit" class="btn">Add to my list</button><a class="btn btn2" href="studio.html?door={d["id"]}">Try it on your wall</a></div>
  </form>
  <dl class="spec">{sp}</dl>
</div>
</article>
<nav class="pn wrap" aria-label="Next and previous door"><a href="door/{prev["id"]}.html" rel="prev"><svg class="i" viewBox="0 0 16 16" aria-hidden="true"><path d="M13.5 8h-11M7 3.5 2.5 8 7 12.5"/></svg>{e(prev["name"])}</a><a href="door/{nxt["id"]}.html" rel="next">{e(nxt["name"])}{ARROW}</a></nav>
{f'<section class="sec rel"><div class="wrap"><div class="sec-h"><h2>Doors like it</h2></div></div><ul class="showroom sr-s wallpaint">' + "".join(f'<li class="dc{" pr" if x["ar"] > .6 else ""}" style="--ar:{x["ar"]}"><a href="door/{x["id"]}.html" class="dc-a"><span class="dc-door">{hung(x, "m", "200px")}</span><span class="dc-cap"><b>{e(x["name"])}</b><span class="dc-p">{price(x) if x["price"] else "On request"}</span>{plate(x)}</span></a></li>' for x in rel) + '</ul></section>' if rel else ''}'''
    title = f'{d["name"]}{" " + d["model"] if d["model"] else ""}'
    return dict(title=title, description=f'{d["line"]}. {kind} door by D.S. Doors, Faridabad{", model " + d["model"] if d["model"] else ""}, {price(d, star="")}, made to your size.', nav='doors', js='door', img=f'assets/images/doors/{d["id"]}-m.webp', ld=product(d)), body


def product(d):
    o = {'@context': 'https://schema.org', '@type': 'Product', 'name': d['name'] if d['name'].endswith('door') else f'{d["name"]} door', 'description': d['line'], 'category': KINDS[d['kind']][0], 'image': f'{SITE["url"]}assets/images/doors/{d["id"]}-m.webp', 'brand': {'@type': 'Brand', 'name': 'D.S. Doors'}, 'manufacturer': ORG}
    if d['model']: o['model'] = o['sku'] = d['model']
    if d['price']: o['offers'] = {'@type': 'Offer', 'priceCurrency': 'INR', 'price': d['price'], 'priceSpecification': {'@type': 'UnitPriceSpecification', 'priceCurrency': 'INR', 'price': d['price'], 'unitCode': 'FTK', 'unitText': 'square foot'}, 'url': f'{SITE["url"]}door/{d["id"]}.html'}
    return o


def _hand(hinge, out):
    hx, fx = (8, 32) if hinge == 'L' else (32, 8)
    y = 22; ty = 4 if not out else 40
    sw = 1 if (hinge == 'L') != out else 0
    return f'<svg viewBox="0 0 40 44" aria-hidden="true"><path class="w" d="M0 {y}h8M32 {y}h8"/><path class="l" d="M{hx} {y}V{ty if not out else 46 - 4}"/><path class="a" d="M{fx} {y}A24 {18 if not out else 20} 0 0 {1 - sw if not out else 1 - sw} {hx} {ty if not out else 42}"/></svg>'


HANDS = [('Left, in', _hand('L', False)), ('Right, in', _hand('R', False)), ('Left, out', _hand('L', True)), ('Right, out', _hand('R', True))]


def check(pages):
    bad = set()
    ids = {r: set(re.findall(r'\bid="([^"]+)"', h)) for r, h in pages.items()}
    for rel, html in pages.items():
        base = (OUT / rel).parent
        urls = re.findall(r'\b(?:href|src)="([^"]+)"', html) + [x.strip().split(' ')[0] for s in re.findall(r'srcset="([^"]+)"', html) for x in s.split(',')]
        for u in urls:
            if re.match(r'^(?:[a-z]+:|//)', u):
                continue
            path, _, frag = u.partition('#'); path = path.partition('?')[0]
            t = (base / path).resolve() if path else OUT / rel
            if not t.exists():
                bad.add(f'{rel}: missing {u}')
            elif frag and t.suffix == '.html' and (r := str(t.relative_to(OUT))) in ids and frag not in ids[r]:
                bad.add(f'{rel}: no anchor {u}')
    return sorted(bad)


def main():
    (OUT / 'door').mkdir(exist_ok=True); (OUT / 'assets' / 'js').mkdir(parents=True, exist_ok=True)
    data = dict(doors=[{k: d[k] for k in ('id', 'model', 'kind', 'price', 'name', 'line', 'ar', 'hex', 'L', 'leaf', 'pair', 'right', 'still', 'arch', 'top')} for d in DOORS],
                kinds={k: v[0] for k, v in KINDS.items()}, short={k: v[1] for k, v in KINDS.items()}, walls=WALLS, stains=STAINS, email=SITE['email'], phone=SITE['phone'])
    plain = lambda s: s.replace('DSW-', 'DS-')          # the models are shown as DS, whatever the old list calls them
    (OUT / 'assets' / 'js' / 'data.js').write_text('window.DSD=' + plain(json.dumps(data, ensure_ascii=False, separators=(',', ':'))) + ';\n')
    pages = {}
    for f in sorted(SRC.glob('*.html')):
        t = f.read_text(); m = re.match(r'\s*<!--(.*?)-->', t, re.S)
        meta = {k.strip(): v.strip() for k, _, v in (l.partition(':') for l in m[1].strip().splitlines())}
        pages[f.name] = render(meta, t[m.end():], rel=f.name)
    for n, d in enumerate(DOORS):
        meta, body = door_page(n, d); pages[f'door/{d["id"]}.html'] = render(meta, body, 1, f'door/{d["id"]}.html')
    for rel, html in pages.items():
        html = pages[rel] = plain(html); (OUT / rel).write_text(html)
    for i, k in RETIRED.items():             # old links still lead somewhere
        (OUT / 'door' / f'{i}.html').write_text(f'<!doctype html><html lang="en-IN"><meta charset="utf-8"><title>Doors | {SITE["name"]}</title><link rel="canonical" href="{SITE["url"]}doors.html"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0; url=../doors.html#{k}"><a href="../doors.html#{k}">See our doors</a></html>\n')
    # the page for a bad address is served from any depth, so its links are relative to the top of the site
    top = re.sub(r'^https?://[^/]+', '', SITE['url'])
    pages['404.html'] = pages['404.html'].replace('<meta charset="utf-8">', f'<meta charset="utf-8">\n<base href="{top}">\n<meta name="robots" content="noindex">', 1).replace('href="#main"', 'href="404.html#main"'); (OUT / '404.html').write_text(pages['404.html'])
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + ''.join(f'<url><loc>{SITE["url"]}{"" if r == "index.html" else r}</loc></url>\n' for r in pages if r != '404.html') + '</urlset>\n')
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\n\nSitemap: {SITE["url"]}sitemap.xml\n')
    (OUT / 'site.webmanifest').write_text(json.dumps(dict(name=SITE['name'], short_name='D.S. Doors', start_url='./', display='browser', background_color='#f2f2ed', theme_color='#9b262b', icons=[dict(src=f'assets/images/brand/icon-{n}.png', sizes=f'{n}x{n}', type='image/png') for n in (192, 512)]), indent=1) + '\n')
    keep = {f'{i}.html' for i in [*D, *RETIRED]}
    stale = [f.name for f in (OUT / 'door').glob('*.html') if f.name not in keep]
    bad = check({r: h for r, h in pages.items() if r != '404.html'})
    print(f'Built {len(pages)} pages ({len(DOORS)} doors)', *(['stale door pages:', *stale] if stale else []))
    for b in bad[:40]:
        print('  !', b)
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
