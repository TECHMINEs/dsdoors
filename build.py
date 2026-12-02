#!/usr/bin/env python3
"""Build the D.S. Doors India Limited website.

Page bodies live in src/pages/*.html. Each starts with a small header comment:

    <!--
    title: Doors
    description: One sentence for search results.
    nav: doors
    -->

This script wraps every body in the shared chrome (banner, menus, quote list, footer and
scripts), expands the {{ ... }} blocks below from src/catalogue.json, adds image sizes and
srcsets, writes the result to Website/, and then checks links, anchors and banned words.

    {{families}}            the six door families, one door standing for each
    {{doorgrid}}            every door, filterable by family
    {{doorwall}}            a corridor of chosen doors (Home)
    {{rooms <family>}}      the products of one interiors family
    {{roomindex}}           the interiors families as image cards
    {{woods}}               the sixteen woods on the firm's list
    {{catalogue}}           the product data the side panel reads

Run:  python3 build.py
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import re
import sys
import time
from html import escape
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
SRC = HERE / 'src' / 'pages'
OUT = HERE / 'Website'
CAT = json.loads((HERE / 'src' / 'catalogue.json').read_text())
FAMILIES = CAT['families']
PRODUCTS = CAT['products']
BY_ID = {p['id']: p for p in PRODUCTS}

SITE = {
    'name': 'D.S. Doors India Ltd.',
    'legal': 'D.S. Doors India Limited',
    'tagline': 'Wooden Doors | Window Frames | Kitchens | Furniture',
    'phone': '080 4388 4729',
    'phone_href': 'tel:+918043884729',
    # the firm publishes no email address; set one here and the quote list offers "Email the list"
    'email': '',
    'enquiry': 'https://www.dsdoors.net/enquiry.html',
    'address': ['11/7 Mile Stone, Delhi–Mathura Road', 'Badarpur Border, Sector 37', 'Faridabad 121003, Haryana, India'],
    'map': 'https://www.google.com/maps/search/?api=1&query=D.S.+Doors+India+Ltd+11%2F7+Mile+Stone+Delhi+Mathura+Road+Faridabad',
    'sister': 'https://techmines.github.io/designsense/',
}

NAV = [
    ('index', 'Home', 'index.html'),
    ('doors', 'Doors', 'doors.html'),
    ('interiors', 'Interiors', 'interiors.html'),
    ('making', 'How we make', 'making.html'),
    ('studio', 'Door studio', 'studio.html'),
    ('company', 'Company', 'company.html'),
    ('contact', 'Contact', 'contact.html'),
]
NEXT = {
    'index': ('doors', 'Every door we make', 'Six families, one workshop'),
    'doors': ('interiors', 'Interiors', 'Kitchens, wardrobes, beds and stairs'),
    'interiors': ('making', 'How we make', 'From the log to the polish'),
    'making': ('studio', 'Door studio', 'Choose a design, a wood and a finish'),
    'studio': ('company', 'Company', 'A family craft, a company since 1977'),
    'company': ('contact', 'Contact', 'Send your list, visit the works'),
    'contact': ('index', 'Home', 'Back to the front door'),
}

# The sixteen woods on the firm's list, as it names them, with where each comes from.
WOODS = [
    ('nagpur-teak', 'Nagpur teak', 'Central India'), ('ghana-teak', 'Ghana teak', 'West Africa'),
    ('ivory-coast-teak', 'Ivory Coast teak', 'West Africa'), ('mango-teak', 'Mango teak', 'India'),
    ('sheesham', 'Sheesham', 'North India'), ('rosewood', 'Rosewood', 'India'), ('sal', 'Sal', 'India'),
    ('champ', 'Champ', 'North-east India'), ('hollock', 'Hollock', 'North-east India'), ('cedar', 'Cedar', 'Himalaya and abroad'),
    ('european-oak', 'European oak', 'Europe'), ('european-ash', 'European ash', 'Europe'),
    ('european-beech', 'European beech', 'Europe'), ('european-maple', 'European maple', 'Europe'),
    ('meranti', 'Meranti', 'South-east Asia'), ('rubber-wood', 'Rubber wood', 'South India and South-east Asia'),
]

# Doors chosen for the corridor on Home and for each family's cover (cut-out photographs only).
WALL = ['dsw-739', 'ds-1054', 'dsw-763', 'dsw-459b', 'dsw-775', 'dsw-1070', 'dsw-1022', 'ds-441', 'ds-2002',
        'dsw-051', 'fancy-glass', 'dsw-772', 'ds-1011', 'main-entrance-door-2', 'dsw-430', 'ds-1066']
COVER = {'designer': 'ds-1054', 'carved': 'dsw-739', 'entrance': 'dsw-763', 'panel': 'dsw-459b',
         'glass': 'fancy-glass', 'flush': 'dsw-051'}
ROOM_COVER = {'kitchens': 'modern-kitchen-furniture', 'wardrobes': 'dsw-041', 'beds': 'dsw-designer-010', 'dining': 'dsw-034',
              'living': 'sofa-set', 'stairs': 'staircase-sets', 'office': 'executive-office-furniture', 'timber': 'fine-timber-logs'}

_BANNED_FILE = HERE / 'src' / 'banned.txt'
BANNED = [w.strip().lower() for w in _BANNED_FILE.read_text().splitlines() if w.strip()] if _BANNED_FILE.exists() else []

ARROW = '<svg class="arr" viewBox="0 0 18 10" aria-hidden="true"><path d="M0 5h16M12 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'
OUTLINK = '<svg class="out" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 9 9 3M4 3h5v5" fill="none" stroke="currentColor" stroke-width="1.3"/></svg>'


def e(text) -> str:
    return escape(str(text), quote=True)


def image_size(path: Path):
    try:
        with Image.open(path) as im:
            return im.size
    except Exception:
        return None


def by_id(i: str):
    return BY_ID.get(i)


def first(ids, fam=None):
    for i in ids:
        p = by_id(i)
        if p and (fam is None or p['family'] == fam):
            return p
    return next((p for p in PRODUCTS if p['family'] == fam and p['images'][0].get('cut')), None) or \
        next((p for p in PRODUCTS if p['family'] == fam), None)


def door_products():
    return [p for p in PRODUCTS if FAMILIES[p['family']]['kind'] == 'door']


def price_text(p) -> str:
    pr = p.get('price')
    if not pr:
        return ''
    v = pr['value']
    if v >= 100000:
        s = f'{v / 100000:.2f}'.rstrip('0').rstrip('.') + ' lakh'
    else:
        s = f'{v:,}'
        # Indian grouping for five-figure numbers
        if v >= 10000:
            s = f'{v // 1000:,}'.replace(',', ',') + ',' + f'{v % 1000:03d}'
    unit = pr['unit']
    per = {'sq ft': 'per sq ft', 'piece': 'a piece', 'set': 'a set', 'cu ft': 'per cu ft', 'running ft': 'per running ft'}.get(unit, f'per {unit}')
    return f'₹{s} {per}'


def pic(img: dict, alt: str, cls: str = '', sizes: str = '', eager=False) -> str:
    a = f' class="{cls}"' if cls else ''
    s = f' data-sizes="{sizes}"' if sizes else ''
    ea = ' data-eager' if eager else ''
    return f'<img{a} src="{img["src"]}" alt="{e(alt)}"{s}{ea}>'


def door_card(p: dict, cls='door') -> str:
    img = p['images'][0]
    fam = FAMILIES[p['family']]
    model = f'<span class="d-model">{e(p["model"])}</span>' if p['model'] else ''
    cut = ' is-cut' if img.get('cut') else ''
    return (f'<button type="button" class="{cls}{cut}" data-product="{p["id"]}" data-family="{p["family"]}" '
            f'data-search="{e((p["name"] + " " + p["model"] + " " + fam["short"]).lower())}">'
            f'<span class="d-img">{pic(img, p["name"] + (" " + p["model"] if p["model"] else ""), sizes="(max-width: 767px) 45vw, 18vw")}</span>'
            f'<span class="d-cap"><span class="d-name">{e(p["name"])}</span>{model}</span></button>')


def block_families(_arg='') -> str:
    out = []
    counts = {}
    for p in door_products():
        counts[p['family']] = counts.get(p['family'], 0) + 1
    for slug, f in FAMILIES.items():
        if f['kind'] != 'door':
            continue
        p = first([COVER.get(slug, '')], slug)
        out.append(f'<a class="fam" href="doors.html#{slug}" data-fam="{slug}">'
                   f'<span class="fam-door">{pic(p["images"][0], "", sizes="(max-width: 767px) 40vw, 14vw")}</span>'
                   f'<span class="fam-name">{e(f["short"])}</span><span class="fam-count">{counts.get(slug, 0)} designs</span></a>')
    return f'<div class="fams" data-reveal-group>{"".join(out)}</div>'


def block_doorgrid(_arg='') -> str:
    doors = door_products()
    # cut-out photographs first within each family, so the wall reads evenly
    order = list(FAMILIES)
    doors.sort(key=lambda p: (order.index(p['family']), not p['images'][0].get('cut'), p['id']))
    chips = [f'<button type="button" class="chip" data-filter="all" aria-pressed="true">All doors <i>{len(doors)}</i></button>']
    for slug, f in FAMILIES.items():
        if f['kind'] == 'door':
            n = sum(1 for p in doors if p['family'] == slug)
            chips.append(f'<button type="button" class="chip" data-filter="{slug}" aria-pressed="false" id="{slug}">{e(f["short"])} <i>{n}</i></button>')
    intros = ''.join(f'<p class="fam-line" data-line="{s}" hidden><strong>{e(f["name"])}.</strong> {e(f["line"])}</p>'
                     for s, f in FAMILIES.items() if f['kind'] == 'door')
    return f'''<div class="cat-tools" data-cat-tools>
  <div class="chips" role="group" aria-label="Door families">{"".join(chips)}</div>
  <label class="cat-search"><span class="visually-hidden">Find a model number</span><svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5"/><path d="M13 13l4.5 4.5"/></svg><input type="search" placeholder="Model no., e.g. DSW-739" data-cat-search autocomplete="off"></label>
</div>
<div class="fam-lines">{intros}</div>
<div class="door-grid" data-door-grid>{"".join(door_card(p) for p in doors)}</div>
<p class="cat-empty" data-cat-empty hidden>No door matches that. Try a model number such as DSW-739, or <a href="contact.html">send us a photo of the door you want</a>.</p>'''


def block_doorwall(_arg='') -> str:
    items = [by_id(i) for i in WALL if by_id(i)]
    cards = []
    for p in items:
        img = p['images'][0]
        cards.append(f'<a class="wall-door" href="doors.html?door={p["id"]}">'
                     f'<span class="wd-img">{pic(img, p["name"], sizes="(max-width: 767px) 50vw, 20vw")}</span>'
                     f'<span class="wd-cap"><span>{e(p["name"])}</span><span class="mono">{e(p["model"] or FAMILIES[p["family"]]["short"])}</span></span></a>')
    return f'<div class="wall" data-wall><div class="wall-track">{"".join(cards)}</div></div>'


def room_card(p: dict) -> str:
    img = p['images'][0]
    studio = ' is-studio' if img.get('studio') else ''
    model = f'<span class="d-model">{e(p["model"])}</span>' if p['model'] else ''
    return (f'<button type="button" class="room{studio}" data-product="{p["id"]}" data-family="{p["family"]}">'
            f'<span class="r-img">{pic(img, p["name"], sizes="(max-width: 767px) 90vw, 30vw")}</span>'
            f'<span class="d-cap"><span class="d-name">{e(p["name"])}</span>{model}</span></button>')


def block_rooms(arg: str) -> str:
    items = [p for p in PRODUCTS if p['family'] == arg]
    cover = by_id(ROOM_COVER.get(arg, '')) or items[0]
    items.sort(key=lambda p: (p['id'] != cover['id'], p['images'][0].get('studio', False)))
    return f'<div class="rooms" data-reveal-group>{"".join(room_card(p) for p in items)}</div>'


def block_roomindex(arg='') -> str:
    out = []
    want = arg.split() or [k for k, f in FAMILIES.items() if f['kind'] == 'room' and k != 'timber']
    for slug in want:
        f = FAMILIES[slug]
        p = by_id(ROOM_COVER.get(slug, '')) or first([], slug)
        n = sum(1 for x in PRODUCTS if x['family'] == slug)
        out.append(f'<a class="ri" href="interiors.html#{slug}"><span class="ri-img">{pic(p["images"][0], "", sizes="(max-width: 767px) 50vw, 25vw")}</span>'
                   f'<span class="ri-cap"><strong>{e(f["short"])}</strong><span>{n} designs</span></span></a>')
    return f'<div class="ri-grid" data-reveal-group>{"".join(out)}</div>'


def block_woods(_arg='') -> str:
    out = []
    for slug, name, origin in WOODS:
        out.append(f'<button type="button" class="wood" data-wood="{slug}" data-name="{e(name)}" data-origin="{e(origin)}">'
                   f'<span class="w-sw"><img src="assets/wood/{slug}-sw.jpg" alt="" width="240" height="320"></span>'
                   f'<span class="w-name">{e(name)}</span><span class="w-origin">{e(origin)}</span></button>')
    return f'<div class="woods" data-woods>{"".join(out)}</div>'


def block_catalogue(_arg='') -> str:
    data = {}
    for p in PRODUCTS:
        data[p['id']] = dict(n=p['name'], m=p['model'], f=p['family'], d=p['desc'], s=p['specs'],
                             p=price_text(p), i=[[im['src'], im['sm'], im['w'], im['h'], 1 if im.get('cut') else 0] for im in p['images']])
    fams = {k: [v['name'], v['short'], v['kind']] for k, v in FAMILIES.items()}
    payload = json.dumps(dict(p=data, f=fams), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    return f'<script type="application/json" id="catalogue">{payload}</script>'


def block_count(arg: str) -> str:
    if arg == 'doors':
        return str(len(door_products()))
    if arg == 'all':
        return str(len(PRODUCTS))
    return str(sum(1 for p in PRODUCTS if p['family'] == arg))


def block_studio_models(_arg='') -> str:
    """For the door studio: a few real catalogue doors per family, with the price range of the family."""
    out = {}
    for slug, f in FAMILIES.items():
        if f['kind'] != 'door':
            continue
        ps = [p for p in door_products() if p['family'] == slug]
        prices = sorted(p['price']['value'] for p in ps if p.get('price') and p['price']['unit'] == 'sq ft')
        picks = [p for p in ps if p['images'][0].get('cut')][:6] or ps[:6]
        out[slug] = dict(name=f['name'], lo=prices[0] if prices else 0, hi=prices[-1] if prices else 0,
                         m=[[p['id'], p['name'], p['model'], p['images'][0]['sm']] for p in picks])
    return f'<script type="application/json" id="studio-models">{json.dumps(out, ensure_ascii=False, separators=(",", ":"))}</script>'


BLOCKS = {'families': block_families, 'doorgrid': block_doorgrid, 'doorwall': block_doorwall, 'rooms': block_rooms,
          'roomindex': block_roomindex, 'woods': block_woods, 'catalogue': block_catalogue, 'count': block_count,
          'studiomodels': block_studio_models}


def expand_blocks(html: str) -> str:
    def run(m):
        name, _, arg = m.group(1).strip().partition(' ')
        if name == 'site':
            if arg == 'address_html':
                return '<br>'.join(e(x) for x in SITE['address'])
            return e(SITE[arg])
        if name == 'arrow':
            return ARROW
        if name == 'out':
            return OUTLINK
        return BLOCKS[name](arg.strip())
    return re.sub(r'\{\{\s*([^}]+?)\s*\}\}', run, html)


# ---------------------------------------------------------------------------
# Shared chrome
# ---------------------------------------------------------------------------
def grain_drawing() -> str:
    """The banner backdrop: wood grain drawn line by line, flowing round two knots, like a plank's face
    sketched in pencil. Seeded, so every build draws the same grain."""
    rnd = random.Random(1977)
    W, H = 1600, 150
    knots = [(rnd.uniform(260, 420), 70, 34), (rnd.uniform(1150, 1330), 92, 26)]
    paths = []
    i = 0
    for k in range(-6, 30):
        y0 = k * 6.2 + rnd.uniform(-1.2, 1.2)
        ph, amp, per = rnd.uniform(0, 6.3), rnd.uniform(1.5, 4.5), rnd.uniform(160, 340)
        pts = []
        for x in range(-40, W + 41, 16):
            y = y0 + amp * math.sin(x / per + ph) + 2.2 * math.sin(x / 57 + ph * 1.7)
            for kx, ky, kr in knots:
                dx = x - kx
                g = math.exp(-(dx * dx) / (2 * (kr * 2.6) ** 2))
                side = 1 if y0 >= ky else -1
                dist = abs(y0 - ky)
                push = max(0, kr * 1.15 - dist * .55) * g
                y += side * push
            pts.append((x, y))
        if all(p[1] < -4 or p[1] > H + 4 for p in pts):
            continue
        d = f'M{pts[0][0]} {pts[0][1]:.1f}'
        L = 0
        for a, b in zip(pts, pts[1:]):
            mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
            d += f' Q{a[0]} {a[1]:.1f} {mx:.1f} {my:.1f}'
            L += math.hypot(b[0] - a[0], b[1] - a[1])
        w = rnd.choice([.6, .7, .8, 1.0, 1.2])
        o = rnd.uniform(.35, .9)
        paths.append(f'<path d="{d}" style="--l:{L:.0f};--i:{i};--w:{w};--o:{o:.2f}"/>')
        i += 1
    # the knots: a few closed rings each
    for kx, ky, kr in knots:
        for r in (kr * .2, kr * .38, kr * .58, kr * .8):
            rx, ry = r * 1.7, r * .62
            L = math.pi * (3 * (rx + ry) - math.sqrt((3 * rx + ry) * (rx + 3 * ry)))
            paths.append(f'<ellipse cx="{kx:.0f}" cy="{ky}" rx="{rx:.1f}" ry="{ry:.1f}" style="--l:{L:.0f};--i:{i};--w:.9;--o:.8"/>')
            i += 1
    out = []
    for n, p in enumerate(paths):
        out.append(p.replace(f'--i:{n};', f'--i:{n};--d:{2 + ((n * 37) % 170) / 10:.1f}s;'))
    return f'<svg class="mast-grain" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">{"".join(out)}</svg>'


THEME_TOGGLE = '''<div class="theme-toggle" role="group" aria-label="Theme"><span class="tt-thumb" aria-hidden="true"></span><button type="button"{t} data-theme-set="light" aria-pressed="false" aria-label="Day" title="Day"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 3v2M12 19v2M3 12h2M19 12h2M5.6 5.6l1.4 1.4M17 17l1.4 1.4M5.6 18.4 7 17M17 7l1.4-1.4"/></svg></button><button type="button"{t} data-theme-set="system" aria-pressed="true" aria-label="Match my device" title="Match my device"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="7.5"/><path class="fill" d="M12 4.5a7.5 7.5 0 0 1 0 15Z"/></svg></button><button type="button"{t} data-theme-set="dark" aria-pressed="false" aria-label="Night" title="Night"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 14.5A7.5 7.5 0 0 1 9.5 5a7.5 7.5 0 1 0 9.5 9.5Z"/></svg></button></div>'''

SISTER_MARK = '<span class="sis-logo"><img class="lg-day" src="assets/sister/ds-logo.svg" alt="" width="344" height="262" data-eager><img class="lg-night" src="assets/sister/ds-logo-night.svg" alt="" width="344" height="262" data-eager></span>'


def sister_link(cls='sister', label_top='Our design studio', label='D.S. Design Sense') -> str:
    return (f'<a class="{cls}" href="{SITE["sister"]}" data-sister>{SISTER_MARK}'
            f'<span><small>{label_top}</small><strong>{label}</strong></span>{OUTLINK}</a>')


def nav_links(current: str, tab=False) -> str:
    t = ' tabindex="-1"' if tab else ''
    out = []
    for key, label, href in NAV:
        cur = ' aria-current="page"' if key == current else ''
        out.append(f'<li><a href="{href}" data-nav="{key}"{cur}{t}>{label}</a></li>')
    return ''.join(out)


def import_map() -> str:
    imports = {'three': './vendor/three.module.js', 'three/addons/': './vendor/addons/'}
    for f in sorted((OUT / 'js').glob('*.mjs')):
        rel = f.relative_to(OUT).as_posix()
        imports[f'./{rel}'] = f'./{rel}?v={hashlib.sha1(f.read_bytes()).hexdigest()[:8]}'
    return f'<script type="importmap">{json.dumps({"imports": imports}, separators=(",", ":"))}</script>'


def head(meta: dict, has_3d: bool) -> str:
    title = meta['title']
    full = f'{SITE["name"]} · Solid wooden doors since 1977' if title == 'Home' else f'{title} | {SITE["name"]}'
    desc = meta.get('description', '')
    return f'''<!doctype html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<script>try{{var d=document.documentElement;var p=localStorage.getItem("ds-theme")||"system";d.dataset.themePref=p;if(p==="dark"||(p==="system"&&matchMedia("(prefers-color-scheme: dark)").matches))d.dataset.theme="dark";if(sessionStorage.getItem("dsd-wipe"))d.classList.add("wipe-in")}}catch(e){{}}</script>
{import_map() if has_3d else ""}
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<meta name="theme-color" content="#6b3a1c">
<meta name="dsd-build" content="{build_stamp()}">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:image" content="assets/og.jpg">
<link rel="icon" href="assets/favicon.png" type="image/png">
<link rel="icon" href="assets/mark.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400&family=Fraunces:ital,opsz,wght@0,9..144,300..600;1,9..144,300..500&family=Jost:wght@300;400;500;600&family=Oswald:wght@400;500&family=Open+Sans:wght@700&display=swap">
<link rel="stylesheet" href="css/site.css">
</head>'''


def masthead(current: str) -> str:
    return f'''<header class="masthead">
  <div class="mast-top">
    {grain_drawing()}
    <a class="lockup" href="index.html" aria-label="{SITE["name"]}, home">
      <span class="lockup-logo"><img class="lg-day" src="assets/logo.svg" alt="" width="424" height="168" data-eager><img class="lg-night" src="assets/logo-night.svg" alt="" width="424" height="168" data-eager></span>
      <span class="lockup-text"><strong>{SITE["name"]}</strong><span class="tag">Wooden Doors <i>|</i> Window Frames <i>|</i> Kitchens <i>|</i> Furniture</span></span>
    </a>
    {THEME_TOGGLE.format(t="")}
    {sister_link("sister sister-mast")}
    <button class="menu-btn" type="button" data-menu-open aria-expanded="false" aria-controls="menu">Menu <i aria-hidden="true"></i></button>
  </div>
  <div class="mast-rule" aria-hidden="true"></div>
  <nav class="mast-nav" aria-label="Main"><ul>{nav_links(current)}</ul></nav>
</header>
<div class="minibar" aria-hidden="true">
  <div class="wrap">
    <a class="mini-brand" href="index.html" tabindex="-1"><img src="assets/mark.svg" alt="" width="100" height="100" data-eager><span><strong>{SITE["name"]}</strong><span>Since 1977</span></span></a>
    <ul class="mini-nav">{nav_links(current, tab=True)}</ul>
    {THEME_TOGGLE.format(t=' tabindex="-1"')}
    <button class="menu-btn mini-menu" type="button" data-menu-open tabindex="-1">Menu <i aria-hidden="true"></i></button>
  </div>
</div>
<div class="menu" id="menu" aria-hidden="true" role="dialog" aria-label="Site menu">
  <div class="menu-head"><img src="assets/logo-night.svg" alt="" width="424" height="168"><button class="menu-close" type="button" aria-label="Close menu"><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M1 1l16 16M17 1L1 17" stroke="currentColor" stroke-width="1.4"/></svg></button></div>
  <ol>{"".join(f'<li><a href="{h}"{" aria-current=page" if k == current else ""}>{l}</a></li>' for k, l, h in NAV)}</ol>
  <div class="menu-foot">{sister_link("sister sister-menu")}<a href="{SITE["phone_href"]}">{SITE["phone"]}</a><span>{SITE["address"][0]}, Faridabad</span></div>
</div>'''


QUOTE_UI = '''<button class="q-fab" type="button" data-quote-open aria-label="Your quote list" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="3" width="12" height="18" rx="1"/><path d="M9 3v18M15.5 12h.01"/></svg><span>Quote list</span><b data-quote-count>0</b></button>
<aside class="q-drawer" aria-hidden="true" aria-label="Your quote list" data-quote-drawer>
  <div class="q-head"><div><span class="label no-line">Your quote list</span><p>Doors and furniture you want priced. It stays on this device.</p></div><button type="button" class="q-close" data-quote-close aria-label="Close"><svg width="16" height="16" viewBox="0 0 18 18" aria-hidden="true"><path d="M1 1l16 16M17 1L1 17" stroke="currentColor" stroke-width="1.4"/></svg></button></div>
  <ol class="q-items" data-quote-items></ol>
  <p class="q-empty" data-quote-empty>Nothing here yet. Open any door and choose <em>Add to quote list</em>.</p>
  <div class="q-foot"><a class="btn" href="contact.html#quote">Send this list <svg class="arr" viewBox="0 0 18 10" aria-hidden="true"><path d="M0 5h16M12 1l4 4-4 4" fill="none" stroke="currentColor" stroke-width="1.3"/></svg></a></div>
</aside>
<div class="panel" aria-hidden="true" role="dialog" aria-label="Product" data-panel>
  <div class="panel-scrim" data-panel-close></div>
  <article class="panel-box">
    <button type="button" class="panel-x" data-panel-close aria-label="Close"><svg width="16" height="16" viewBox="0 0 18 18" aria-hidden="true"><path d="M1 1l16 16M17 1L1 17" stroke="currentColor" stroke-width="1.4"/></svg></button>
    <div class="panel-media"><div class="pm-stage" data-pm-stage></div><div class="pm-thumbs" data-pm-thumbs></div></div>
    <div class="panel-text">
      <span class="label no-line" data-pt-family></span>
      <h2 class="h3" data-pt-name></h2>
      <p class="pt-model mono" data-pt-model></p>
      <p class="pt-desc" data-pt-desc></p>
      <dl class="pt-specs" data-pt-specs></dl>
      <p class="pt-price" data-pt-price></p>
      <div class="pt-actions"><button type="button" class="btn" data-pt-add>Add to quote list</button><a class="btn btn-ghost" data-pt-studio href="studio.html">Try it in the door studio</a></div>
      <div class="pt-nav"><button type="button" data-pt-step="-1" aria-label="Previous"><svg viewBox="0 0 18 10" aria-hidden="true"><path d="M18 5H2M6 1 2 5l4 4" fill="none" stroke="currentColor" stroke-width="1.3"/></svg></button><span data-pt-pos></span><button type="button" data-pt-step="1" aria-label="Next">''' + ARROW + '''</button></div>
    </div>
  </article>
</div>'''


def footer() -> str:
    links = ''.join(f'<li><a href="{h}">{l}</a></li>' for k, l, h in NAV if k != 'index')
    fams = ''.join(f'<li><a href="doors.html#{s}">{e(f["short"])}</a></li>' for s, f in FAMILIES.items() if f['kind'] == 'door')
    return f'''<footer class="foot">
  <div class="wrap">
    <div class="foot-top">
      <div class="foot-brand">
        <img class="foot-logo lg-day" src="assets/logo.svg" alt="{SITE["name"]}" width="424" height="168">
        <img class="foot-logo lg-night" src="assets/logo-night.svg" alt="" width="424" height="168">
        <p>Solid wooden doors, window frames, kitchens and furniture, made in Faridabad since 1977. Part of the DSW Group.</p>
      </div>
      <div class="foot-col"><span class="foot-k">Works</span><p>{"<br>".join(SITE["address"])}</p><a class="link-line" href="{SITE["map"]}" target="_blank" rel="noopener">Directions {OUTLINK}</a></div>
      <div class="foot-col"><span class="foot-k">Call</span><p><a href="{SITE["phone_href"]}">{SITE["phone"]}</a></p><span class="foot-k">Navigate</span><ul>{links}</ul></div>
      <div class="foot-col"><span class="foot-k">Doors</span><ul>{fams}</ul></div>
      <div class="foot-col foot-sis"><span class="foot-k">In the group</span>{sister_link("sister sister-foot", "Architecture & interiors", "D.S. Design Sense LLP")}<p class="foot-small">Upstairs at D.S. Towers, same address.</p></div>
    </div>
    <div class="foot-facts"><span>CIN U20299HR1996PLC033006</span><span>GSTIN 06AAACD5805B1ZA</span><span>IEC 0500015546</span><span>ISO 9001:2008, certified by BSI</span></div>
    <div class="foot-base"><span>© <span data-year>2026</span> {SITE["legal"]}</span><span>Craftsmanship beyond imagination</span></div>
  </div>
</footer>'''


def next_page(current: str) -> str:
    if current not in NEXT:
        return ''
    key, title, sub = NEXT[current]
    href = dict((k, h) for k, _l, h in NAV)[key]
    return (f'<nav class="next-page" aria-label="Next page"><div class="wrap"><a href="{href}">'
            f'<span class="mono">Next</span><strong>{e(title)}</strong><em>{e(sub)}</em>'
            f'<span class="np-arr" aria-hidden="true">{ARROW}</span></a></div></nav>')


LOADER = '''<div class="loader" aria-hidden="true">
  <div class="loader-inner">
    <div class="loader-blocks"><i>D</i><i>S</i><i>D</i></div>
    <div class="loader-log"></div>
    <div class="loader-year"><span>Since</span> <b>1977</b></div>
  </div>
</div>'''

CHROME_TOP = '''<a class="skip-link" href="#main">Skip to content</a>
<div class="wipe" aria-hidden="true"><div class="wipe-under"></div><div class="wipe-frame"><div class="leaf leaf-l"><i class="lp lp1"></i><i class="lp lp2"></i><i class="lp lp3"></i></div><div class="leaf leaf-r"><i class="lp lp1"></i><i class="lp lp2"></i><i class="lp lp3"></i><span class="handle"></span></div><div class="wipe-plate"><span class="wipe-label">&nbsp;</span></div></div></div>
<div class="cursor" aria-hidden="true"><div class="cursor-ring"></div><div class="cursor-dot"></div></div>'''


def scripts(has_3d: bool) -> str:
    out = ['<script src="vendor/gsap.min.js" defer></script>',
           '<script src="vendor/ScrollTrigger.min.js" defer></script>',
           '<script src="vendor/lenis.min.js" defer></script>',
           '<script src="js/site.js" defer></script>']
    if has_3d:
        out.append('<script type="module" src="./js/door3d.mjs"></script>')
    return '\n'.join(out)


# ---------------------------------------------------------------------------
# Post-processing
# ---------------------------------------------------------------------------
def add_image_attrs(html: str) -> str:
    def fix(m):
        tag = m.group(0)
        src_m = re.search(r'\ssrc="([^"]+)"', tag)
        if not src_m or src_m.group(1).startswith(('http', 'data:')):
            return tag
        src = src_m.group(1)
        path = OUT / src
        size = image_size(path) if path.suffix in ('.jpg', '.webp', '.png') else None
        if 'width=' not in tag and size:
            tag = tag.replace(' src=', f' width="{size[0]}" height="{size[1]}" src=', 1)
        sm = path.with_name(path.stem + '-sm' + path.suffix)
        if 'srcset=' not in tag and size and sm.exists() and not path.stem.endswith('-sm'):
            sms = image_size(sm)
            sizes_m = re.search(r'\sdata-sizes="([^"]+)"', tag)
            sizes = sizes_m.group(1) if sizes_m else '(max-width: 767px) 100vw, 50vw'
            lazy = 'data-eager' not in tag
            smsrc = src.rsplit('/', 1)[0] + '/' + sm.name
            tag = tag.replace(' src=', f' srcset="{smsrc} {sms[0]}w, {src} {size[0]}w" sizes="{"auto, " if lazy else ""}{sizes}" src=', 1)
        tag = re.sub(r'\sdata-sizes="[^"]*"', '', tag)
        if 'data-eager' in tag:
            tag = tag.replace(' data-eager', '')
            if 'decoding=' not in tag:
                tag = tag.replace('<img', '<img decoding="async"', 1)
        elif 'loading=' not in tag:
            tag = tag.replace('<img', '<img loading="lazy" decoding="async"', 1)
        return tag
    return re.sub(r'<img\b[^>]*>', fix, html)


_BUILD = None


def build_stamp() -> str:
    global _BUILD
    if _BUILD:
        return _BUILD
    h = hashlib.sha1()
    files = sorted([*SRC.glob('*.html'), *OUT.glob('js/*.js'), *OUT.glob('js/*.mjs'), *OUT.glob('css/*.css'),
                    HERE / 'build.py', HERE / 'src' / 'catalogue.json'])
    for f in files:
        h.update(f.read_bytes())
    digest = h.hexdigest()[:12]
    stamp_file = HERE / 'src' / 'build-stamp.json'
    try:
        saved = json.loads(stamp_file.read_text())
    except Exception:
        saved = {}
    if saved.get('hash') != digest:
        saved = {'hash': digest, 'stamp': str(int(time.time()))}
        stamp_file.write_text(json.dumps(saved) + '\n')
    _BUILD = saved['stamp']
    return _BUILD


def version_assets(html: str) -> str:
    def fix(m):
        attr, path = m.group(1), m.group(2)
        f = OUT / path.lstrip('./')
        if not f.exists():
            return m.group(0)
        return f'{attr}="{path}?v={hashlib.sha1(f.read_bytes()).hexdigest()[:8]}"'
    return re.sub(r'\b(href|src)="((?:\./)?(?:css|js)/[^"?#]+\.(?:css|js|mjs))"', fix, html)


def parse_page(text: str):
    m = re.match(r'\s*<!--(.*?)-->', text, re.S)
    meta = {}
    if m:
        for line in m.group(1).strip().splitlines():
            k, _, v = line.partition(':')
            if k.strip():
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


def render(meta: dict, body: str) -> str:
    body = expand_blocks(body)
    has_3d = 'data-door3d' in body
    nav = meta.get('nav', '')
    loader = LOADER if meta.get('loader') == 'yes' else ''
    page = f'''{head(meta, has_3d)}
<body data-page="{nav}" class="page-{nav}">
{CHROME_TOP}
{loader}
{masthead(nav)}
<main id="main" tabindex="-1">
{body.strip()}
{next_page(nav)}
</main>
{footer()}
{QUOTE_UI}
{scripts(has_3d)}
</body>
</html>
'''
    page = add_image_attrs(page)
    page = version_assets(page)
    return page


def check(pages: dict) -> list:
    problems = []
    ids = {rel: set(re.findall(r'\bid="([^"]+)"', html)) for rel, html in pages.items()}
    for rel, html in pages.items():
        low = re.sub(r'<svg class="mast-grain".*?</svg>', '', html, flags=re.S).lower()
        for word in BANNED:
            if re.search(r'(?<![a-z])' + re.escape(word) + r'(?![a-z])', low):
                problems.append(f'{rel}: contains banned text "{word}"')
        for attr, url in re.findall(r'\b(href|src)="([^"]+)"', html):
            if re.match(r'^(?:[a-z]+:|//)', url):
                continue
            path, _, frag = url.partition('#')
            path = path.partition('?')[0]
            if path:
                target = (OUT / path).resolve()
                if not target.exists():
                    problems.append(f'{rel}: missing {attr} target {url}')
                    continue
                if frag and target.suffix == '.html':
                    trel = str(target.relative_to(OUT))
                    if trel in ids and frag not in ids[trel]:
                        problems.append(f'{rel}: missing anchor {url}')
            elif frag and frag not in ids[rel]:
                problems.append(f'{rel}: missing in-page anchor #{frag}')
        for i in WALL + list(COVER.values()) + list(ROOM_COVER.values()):
            if i not in BY_ID:
                problems.append(f'chosen door "{i}" is not in the catalogue')
    return sorted(set(problems))


def main() -> int:
    pages = {}
    for src in sorted(SRC.glob('*.html')):
        meta, body = parse_page(src.read_text())
        pages[src.name] = render(meta, body)
    for rel, html in pages.items():
        (OUT / rel).write_text(html)
    problems = check(pages)
    print(f'Built {len(pages)} pages into {OUT.relative_to(HERE)}/')
    for p in problems:
        print('  !', p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
