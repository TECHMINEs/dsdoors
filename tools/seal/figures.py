"""The three woodworkers off the client's drawing, cut as clean shapes: a dark silhouette and the light cut out of it. python figures.py <drawing 4320 wide> -> figures.json"""
import json, sys
from pathlib import Path
import cv2
import numpy as np
from curves import trace
HERE = Path(__file__).parent; src = cv2.imread(sys.argv[1]); lab = cv2.cvtColor(src.astype(np.float32) / 255, cv2.COLOR_BGR2LAB); L0 = lab[..., 0]
ELDER = [(1430,1410),(1434,1362),(1456,1330),(1472,1300),(1510,1276),(1540,1250),(1580,1240),(1640,1250),(1686,1272),(1714,1318),(1712,1368),(1686,1394),(1684,1425),(1692,1457),(1672,1480),(1662,1500),(1660,1534),(1630,1554),(1592,1550),(1600,1580),(1650,1612),(1680,1602),(1726,1632),(1748,1664),(1738,1694),(1700,1728),(1652,1740),(1604,1796),(1604,1850),(1624,1990),(1626,2044),(1612,2068),(1610,2112),(1174,2128),(1192,2057),(1210,1990),(1222,1908),(1184,1880),(1204,1820),(1236,1742),(1276,1664),(1330,1566),(1362,1530),(1392,1500),(1430,1474),(1462,1458),(1462,1442),(1438,1422)]
SON = [(2108,1442),(2134,1412),(2130,1340),(2140,1290),(2168,1250),(2210,1228),(2265,1224),(2310,1236),(2366,1273),(2364,1320),(2336,1326),(2334,1362),(2348,1400),(2336,1420),(2330,1436),(2300,1470),(2240,1462),(2236,1500),(2244,1546),(2280,1600),(2312,1636),(2360,1564),(2376,1524),(2348,1494),(2352,1462),(2390,1434),(2440,1446),(2458,1470),(2456,1520),(2432,1606),(2410,1700),(2370,1780),(2328,1800),(2262,1797),(2230,1786),(2222,1846),(2219,1906),(2190,1924),(2210,1987),(2240,2100),(1878,2100),(1892,2000),(1908,1944),(1932,1894),(1902,1844),(1922,1794),(1940,1687),(1965,1587),(1990,1528),(2040,1482)]
GRAND = [(2358,2110),(2368,2064),(2392,2010),(2424,1966),(2424,1918),(2446,1880),(2480,1780),(2512,1716),(2564,1652),(2618,1627),(2676,1613),(2700,1606),(2706,1543),(2732,1484),(2780,1458),(2842,1455),(2890,1486),(2952,1540),(2944,1586),(2904,1594),(2894,1660),(2868,1674),(2842,1700),(2786,1708),(2806,1757),(2850,1857),(2852,1896),(2902,1946),(2950,1992),(3000,1996),(3042,2078),(2661,2078),(2640,2110)]
NOT = [(1594, 1651), (2665, 2055)]      # where you see past an arm
# what is bare skin, and what is wood
SKIN = {'elder': [[(1556,1398),(1690,1390),(1690,1500),(1640,1530),(1600,1520),(1556,1480)], [(1410,1745),(1480,1724),(1600,1690),(1632,1640),(1672,1612),(1720,1640),(1742,1668),(1700,1716),(1640,1730),(1560,1800),(1460,1860),(1405,1810)]],
        'son': [[(2196,1336),(2300,1290),(2346,1330),(2346,1420),(2300,1470),(2226,1500),(2190,1460),(2186,1400)], [(2290,1760),(2296,1700),(2330,1600),(2362,1510),(2350,1480),(2385,1440),(2446,1462),(2450,1500),(2418,1600),(2390,1700),(2350,1780)]],
        'grand': [[(2700,1600),(2760,1545),(2860,1540),(2905,1570),(2890,1660),(2840,1695),(2790,1700),(2740,1712),(2704,1670)], [(2536,1850),(2640,1858),(2650,1900),(2770,1985),(2830,1990),(2880,2040),(2850,2068),(2760,2060),(2560,1960),(2530,1920)], [(2766,1900),(2838,1890),(2950,2000),(2930,2014),(2850,1990),(2775,1950)]]}
WOOD = {}
OX, OY, K = 1100, 1200, .5


def area(polys, shape):
    m = np.zeros(shape, np.uint8)
    for p in polys: cv2.fillPoly(m, [np.int32(p) - (OX, OY)], 255)
    return m


H, W = 960, 2020; L = L0[OY:OY + H, OX:OX + W]; L = cv2.GaussianBlur(L, (0, 0), 1.6); near = cv2.GaussianBlur(L, (0, 0), 26); out = {}
for name, poly in (('elder', ELDER), ('son', SON), ('grand', GRAND)):
    z = area([poly], (H, W)) > 0; T = .62 * 46 + .38 * np.clip(near, 20, 78); ink = ((L < T) & z).astype(np.uint8); ink[2086 - OY:][z[2086 - OY:]] = 1; rim = z.astype(np.uint8) - cv2.erode(z.astype(np.uint8), np.ones((13, 13))); ink[(rim > 0) & (L < 62)] = 1; ink = ink if name != 'son' else cv2.polylines(ink, [np.int32([(2316,1640),(2362,1566),(2380,1524),(2354,1494),(2356,1466)]) - (OX, OY)], False, 1, 13); ink = cv2.morphologyEx(ink, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (7, 7)))
    n, lb, st, _ = cv2.connectedComponentsWithStats(ink); big = 1 + int(np.argmax(st[1:, 4])); keep = np.isin(lb, [i for i in range(1, n) if st[i][4] > 260]).astype(np.uint8)
    # closed up, so that what the ink goes round counts as part of the figure
    sh = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))) & (cv2.erode(z.astype(np.uint8), np.ones((5, 5)))); cs, _ = cv2.findContours(sh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); sil = np.zeros((H, W), np.uint8); cv2.drawContours(sil, cs, -1, 1, -1)
    light = np.clip((L - T) / 14 + .5, 0, 1) * (1 - ink) * cv2.erode(sil, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    nl, ll, sl, _ = cv2.connectedComponentsWithStats((light > .5).astype(np.uint8)); hole = np.zeros((H, W), np.uint8)
    for x, y in NOT:
        x, y = x - OX, y - OY
        if 0 <= x < W and 0 <= y < H and sil[y, x] and ll[y, x]: hole |= (ll == ll[y, x]).astype(np.uint8)
    for i in range(1, nl):
        if sl[i][4] < 240: light[ll == i] = 0
    light = light * (1 - cv2.dilate(hole, np.ones((5, 5)))); sil = np.clip(sil.astype(np.int8) - hole, 0, 1).astype(np.uint8)
    up = lambda m, s: cv2.GaussianBlur(cv2.resize(m.astype(np.float32), None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC), (0, 0), s); sk = area(SKIN.get(name, []), (H, W)) > 0; wd = (area(WOOD.get(name, []), (H, W)) > 0) & ~sk
    t = lambda m, s=3., a=120: trace(up(m, s), err=1.0, area=a, scale=K * K, span=7, deg=100)
    out[name] = dict(ink=t(sil, 3.4), cloth=t(light * ~(sk | wd)), skin=t(light * sk), wood=t(light * wd)); print(name, {k: len(v) for k, v in out[name].items()}, sil.sum())
(HERE / 'figures.json').write_text(json.dumps(out))
s = ''.join(f'<path fill="#2a130a" fill-rule="evenodd" d="{f["ink"]}"/><path fill="#f3e2bb" fill-rule="evenodd" d="{f["cloth"]}"/><path fill="#d99a5b" fill-rule="evenodd" d="{f["skin"]}"/><path fill="#c08a4e" fill-rule="evenodd" d="{f["wood"]}"/>' for f in out.values())
(HERE / 'out' / 'figures.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1010 480" width="2020" height="960"><rect width="1010" height="480" fill="#e9c98a"/>{s}</svg>')
