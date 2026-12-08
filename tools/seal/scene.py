"""The picture on the 1873 seal, drawn as flat shapes: the tree, the log and the bench, and one man of each generation. scene(palette) gives it in a 2400 square."""
import json, math
from pathlib import Path
HERE = Path(__file__).parent; FIG = json.loads((HERE / 'figures.json').read_text())
FULL = dict(ink='#2b140a', cloth='#f6e6c2', skin='#d9995c', wood='#b9793f', pale='#e6bd80', sky='#fbf0d6', ray='#f4dca6', sun='#eda63c', sun2='#f6c566', far='#cfc793', hill='#a9b27a', near='#7d8f54', leaf='#3f6238', leaf2='#587f45', leaf3='#86a356', trunk='#6d4325', ground='#c9a868', halo='#fbf0d6')
K, X0, Y0 = 1.78, 338, 548


def rays(cx, cy, n, r, c): return ''.join(f'<path fill="{c}" d="M{cx} {cy}L{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}L{cx + r * math.cos(b):.1f} {cy + r * math.sin(b):.1f}Z"/>' for i in range(n) for a, b in [((i * 2 - .5) * math.pi / n - math.pi / 2, (i * 2 + .5) * math.pi / n - math.pi / 2)])


def end(x, y, r, c, squash=1.):
    """The end of a log."""
    g = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="{r * k * squash:.1f}" ry="{r * k:.1f}" fill="none" stroke="{c["wood"]}" stroke-width="{max(3, r * .055):.1f}"/>' for k in (.62, .38, .15)); return f'<ellipse cx="{x}" cy="{y}" rx="{r * squash}" ry="{r}" fill="{c["ink"]}"/><ellipse cx="{x}" cy="{y}" rx="{r * .84 * squash:.1f}" ry="{r * .84:.1f}" fill="{c["pale"]}"/>{g}'


def pine(x, y, h, c): return f'<path fill="{c}" d="M{x} {y - h}L{x + h * .17:.0f} {y - h * .62:.0f}L{x + h * .09:.0f} {y - h * .62:.0f}L{x + h * .24:.0f} {y - h * .30:.0f}L{x + h * .13:.0f} {y - h * .30:.0f}L{x + h * .30:.0f} {y}L{x - h * .30:.0f} {y}L{x - h * .13:.0f} {y - h * .30:.0f}L{x - h * .24:.0f} {y - h * .30:.0f}L{x - h * .09:.0f} {y - h * .62:.0f}L{x - h * .17:.0f} {y - h * .62:.0f}Z"/>'


def tree(c):
    trunk = 'M222 1480C262 1380 270 1250 262 1130C240 1080 214 1050 180 1030L196 1006C234 1022 262 1046 280 1078C292 1030 296 980 290 930L326 930C330 990 336 1036 348 1076C372 1046 404 1024 444 1012L454 1036C410 1056 380 1086 368 1124C360 1250 372 1390 420 1480Z'
    blobs = [(176, 880, 128), (300, 770, 148), (452, 812, 128), (250, 960, 104), (420, 940, 100), (560, 770, 84), (430, 690, 112), (292, 640, 112), (540, 880, 70)]
    lit = [(214, 826, 92), (338, 716, 104), (478, 764, 88), (292, 922, 70), (452, 906, 64), (572, 752, 54), (456, 652, 74), (320, 606, 70)]; U = lambda q, c: f'<g fill="{c}">' + ''.join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in q) + '</g>'
    leaf = ''.join(f'<path transform="translate({x} {y}) rotate({r})" d="M-30 0Q0 -20 30 0Q0 20 -30 0Z" fill="{c["leaf3"]}"/>' for x, y, r in ((250, 790, -30), (330, 660, 20), (360, 760, -50), (200, 860, 40), (420, 720, -10), (470, 640, 35), (500, 780, -35), (440, 880, 15), (300, 900, -20), (560, 740, 50), (270, 600, -15), (150, 800, 10), (380, 830, 40), (520, 700, -60)))
    return f'<path fill="{c["trunk"]}" d="{trunk}"/><path fill="{c["ink"]}" opacity=".35" d="M330 1480C322 1330 318 1200 326 1080L348 1076C372 1046 404 1024 444 1012L454 1036C410 1056 380 1086 368 1124C360 1250 372 1390 420 1480Z"/>' + U(blobs, c['leaf']) + U(lit, c['leaf2']) + leaf


def figures(c, halo=12):
    g = f'<g transform="translate({X0} {Y0}) scale({K / 2}) translate(-1100 -1200)">'; f = f'<g transform="translate({X0} {Y0}) scale({K})">'; o = ''
    def man(n): d = FIG[n]; return f + (f'<path d="{d["ink"]}" fill="none" stroke="{c["halo"]}" stroke-width="{halo}" stroke-linejoin="round"/>' if halo else '') + f'<path fill="{c["ink"]}" d="{d["ink"]}"/><path fill="{c["cloth"]}" d="{d["cloth"]}"/><path fill="{c["skin"]}" d="{d["skin"]}"/></g>'
    hl = lambda w: f'stroke="{c["halo"]}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"' if halo else 'stroke="none"'
    ext = lambda d: g + f'<path fill="{c["ink"]}" d="{d}"/></g>'      # so that nobody stops short above the banner
    # the bench and the plane, then the youngest
    o += g + f'<path d="M2640 2074H3500V2126H2640Z" fill="{c["ink"]}"/><path d="M2652 2086H3500V2112H2652Z" fill="{c["wood"]}"/><path d="M2652 2086H3500V2094H2652Z" fill="{c["pale"]}"/></g>' + man('grand') + ext('M2362 2094L2634 2094L2650 2330L2332 2330Z')
    o += g + f'<path d="M2866 2074V2046Q2866 2036 2880 2036H2900L2914 2022Q2926 2014 2936 2030L2940 2036H3030Q3058 2040 3068 2074Z" fill="{c["wood"]}" stroke="{c["ink"]}" stroke-width="10" stroke-linejoin="round"/></g>'
    # the log goes behind the second man's neck
    o += g + f'<g transform="translate(2158 1472) rotate(9.4)"><path d="M-424 -70H424V70H-424C-452 40-452 -40-424 -70Z" fill="{c["ink"]}" {hl(26)}/><path d="M-424 -70H424V70H-424C-452 40-452 -40-424 -70Z" fill="{c["ink"]}"/><path d="M-418 -56H420V8C200 22-100 -2-432 14C-440 -10-436 -36-418 -56Z" fill="{c["wood"]}"/><path d="M-410 -48H420V-28C160 -18-120 -34-424 -24Z" fill="{c["pale"]}"/><path d="M-330 -8C-200 -16-120 2 0 -8M60 -14C150 -20 220 -4 330 -12" stroke="{c["ink"]}" stroke-width="7" fill="none" stroke-linecap="round"/>{end(424, 0, 70, c, .42)}</g></g>' + man('son') + ext('M1884 2078L2236 2078L2266 2330L1862 2330Z')
    # the axe lies over the eldest man's shoulder, and his hand over the axe
    sh = 'M1300 1432L1846 1758'; o += man('elder') + ext('M1182 2100L1608 2100L1620 2330L1120 2330Z') + g + f'<path d="{sh}" stroke="{c["halo"] if halo else "none"}" stroke-width="72" stroke-linecap="round" stroke-dasharray="130 260 0 0" opacity="0"/><path d="{sh}" stroke="{c["ink"]}" stroke-width="50" stroke-linecap="round"/><path d="{sh}" stroke="{c["wood"]}" stroke-width="30" stroke-linecap="round"/><path d="M1306 1428L1846 1750" stroke="{c["pale"]}" stroke-width="9" stroke-linecap="round"/>'
    ax = 'M1206 1362C1246 1376 1290 1398 1326 1424L1296 1480C1288 1476 1280 1476 1274 1478C1272 1520 1258 1570 1232 1612C1180 1596 1126 1564 1090 1522C1140 1478 1180 1424 1206 1362Z'
    o += f'<path d="{ax}" fill="none" {hl(30)}/><path d="{ax}" fill="{c["ink"]}"/><path d="M1112 1521C1148 1556 1190 1582 1226 1593C1234 1577 1240 1562 1245 1546C1206 1532 1172 1512 1142 1488C1132 1500 1122 1511 1112 1521Z" fill="{c["pale"]}"/>'
    o += f'<path d="M1606 1700C1604 1664 1634 1616 1672 1602C1712 1600 1754 1644 1758 1672C1752 1704 1718 1730 1686 1734C1650 1738 1620 1728 1606 1700Z" fill="{c["ink"]}"/><path d="M1600 1716C1606 1676 1640 1634 1676 1616C1706 1616 1738 1648 1744 1672C1736 1696 1708 1716 1682 1720C1650 1724 1616 1730 1600 1716Z" fill="{c["skin"]}"/><path d="M1684 1634L1664 1664M1706 1650L1686 1682M1726 1668L1706 1698" stroke="{c["ink"]}" stroke-width="8" stroke-linecap="round"/></g>'
    return o


def scene(c=FULL, halo=12):
    s = f'<rect width="2400" height="2400" fill="{c["sky"]}"/>' + rays(1200, 1060, 22, 1700, c['ray']) + f'<circle cx="1200" cy="1010" r="452" fill="{c["sun2"]}"/><circle cx="1200" cy="1010" r="404" fill="{c["sun"]}"/>'
    s += '<g transform="translate(0 -80)">' + f'<path fill="{c["far"]}" d="M150 1240L420 1060L560 1130L760 1010L980 1180L1120 1130L1330 1190L1560 1030L1720 1120L1960 980L2260 1180V1700H150Z"/>'
    s += f'<path fill="{c["hill"]}" d="M150 1290C420 1180 620 1230 860 1262C1100 1290 1330 1270 1560 1232C1800 1196 2040 1230 2260 1180V1700H150Z"/>'
    s += ''.join(pine(x, y, h, c['near']) for x, y, h in ((560, 1330, 190), (640, 1340, 240), (706, 1340, 170), (1000, 1340, 200), (1072, 1345, 260), (1140, 1345, 180), (1600, 1335, 210), (1668, 1335, 260), (2000, 1320, 290), (2080, 1310, 350), (2152, 1300, 270), (1930, 1330, 220)))
    s += f'<path fill="{c["ground"]}" d="M150 1392C500 1322 800 1318 1200 1330C1600 1318 1900 1322 2260 1372V1800H150Z"/></g>' + tree(c)
    s += f'<g>{end(2046, 1262, 70, c)}{end(2180, 1262, 70, c)}{end(2113, 1150, 70, c)}</g>'
    return s + figures(c, halo)


if __name__ == '__main__': (HERE / 'out' / 'scene.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 2400 2400" width="1200" height="1200"><clipPath id="c"><circle cx="1200" cy="1200" r="985"/></clipPath><g clip-path="url(#c)">{scene()}</g><path d="M130 1600Q1200 1200 2270 1600V1920Q1200 1560 130 1920Z" fill="#4a2716" opacity="1"/></svg>')
