"""Two pictures made on a small set: the display unit off the client's photograph, and the window handle.  python set.py unit|handle <width> <passes>
The unit's sizes were measured off the photograph once it had been squared up: every gap is the same, and the five boxes stand flush with the frame."""
import json, subprocess, sys
from pathlib import Path
HERE = Path(__file__).parent
what, W, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); S = []


def st(x0, x1, y0, y1, z0, z1, m, g=0): S.append(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m, abs(x1 - x0) / 2, abs(y1 - y0) / 2, abs(z1 - z0) / 2, g))


def unit():
    k = .0008; w, h, t, b, d, rec = 1500 * k, 1553 * k, 42 * k, 44 * k, .30, .052; up = .40
    st(-6, 6, -.2, 5, -.2, 0, 0); st(-6, 6, -.2, 0, 0, 6, 2); st(-6, 6, 0, .11, 0, .016, 6)
    X = lambda v: v * k - w / 2; Y = lambda v: up + h - v * k
    st(X(0), X(1500), Y(42), Y(0), .001, d, 7); st(X(0), X(1500), Y(1553), Y(1511), .001, d, 7); st(X(0), X(42), Y(1511), Y(42), .001, d, 7); st(X(1458), X(1500), Y(1511), Y(42), .001, d, 7)
    # the panel behind, with the boxes let into it
    boxes = [(142, 1358, 147, 598), (142, 832, 703, 1005), (928, 1358, 703, 1411), (142, 388, 1107, 1411), (486, 832, 1107, 1411)]
    z = d - rec; panel = [(42, 142, 42, 1511), (1358, 1458, 42, 1511), (142, 1358, 42, 147), (142, 1358, 598, 703), (142, 1358, 1411, 1511), (832, 928, 703, 1411), (142, 832, 1005, 1107), (388, 486, 1107, 1411)]
    for a, c, e, f in panel: st(X(a), X(c), Y(f), Y(e), z - .018, z, 6)
    for a, c, e, f in boxes:
        st(X(a), X(c), Y(e + 44), Y(e), .02, d, 7); st(X(a), X(c), Y(f), Y(f - 44), .02, d, 7); st(X(a), X(a + 44), Y(f - 44), Y(e + 44), .02, d, 7); st(X(c - 44), X(c), Y(f - 44), Y(e + 44), .02, d, 7); st(X(a + 44), X(c - 44), Y(f - 44), Y(e + 44), .02, .032, 6)
    st(X(930), X(1314), Y(552), Y(193), .13, .146, 6)   # the sliding panel in the long box
    for q in (.150, .178): st(X(186), X(1314), Y(554), Y(551), q, q + .006, 7)
    # a few books, to show what it is for
    fl = Y(554); x = X(200)
    for wd, ht, dp in ((.030, .232, .16), (.022, .250, .17), (.036, .222, .165), (.026, .240, .16), (.020, .212, .15), (.032, .246, .17)): st(x, x + wd, fl, fl + ht, .045, .045 + dp, 10); x += wd + .0015
    fl = Y(961)
    for wd, ht, off in ((.215, .030, 0), (.190, .026, .012), (.160, .022, .020)): st(X(230) + off, X(230) + off + wd, fl, fl + ht, .060 + off, .215 + off * .5, 10); fl += ht
    tall, small = (X(1143), Y(1367)), (X(656), Y(1367))
    return dict(uCam=[.52, 1.14, 3.35], uAt=[-.015, .93, 0], uLens=[.405, .003, 3.2], uWall=[.120, .172, .150], uVase=dict(v4=[*tall, *small])), 4 / 3


def handle():
    # sash stile with its bead, the gap, the frame and the wall; glass on the left
    st(-.049, .049, -1, 1, -.042, 0, 1, 1); st(-.066, -.049, -1, 1, -.036, -.011, 1, 1); st(-.070, -.066, -1, 1, -.034, -.020, 8); st(-1.2, -.06, -1, 1, -.026, -.022, 3)
    st(.049, .0525, -1, 1, -.08, -.030, 8); st(.0525, .098, -1, 1, -.12, -.020, 1, 1); st(.098, .104, -1, 1, -.12, -.012, 1, 1); st(.104, .150, -1, 1, -.12, -.004, 1, 1); st(.150, .165, -1, 1, -.12, .006, 1, 1); st(.16, 2, -2, 2, -.3, -.016, 0)
    return dict(uCam=[.20, .03, .66], uAt=[-.004, -.030, .0], uLens=[.205, .0030, .655], uWall=[.60, .57, .52], uHandle=1.), 4 / 5


u, ratio = globals()[what](); u.setdefault('uHandle', 0.); u.setdefault('uVase', dict(v4=[0, 0, 0, 0]))
pad = lambda a: dict(v4=[v for b in a for v in b] + [0] * (4 * 64 - 4 * len(a)))
assert len(S) <= 64, len(S)
u.update(uN=dict(int=len(S)), uA=pad([s[:4] for s in S]), uB=pad([s[4:] for s in S]))
s = (HERE.parent / 'windows' / 'run.mjs').read_text().replace('import.meta.dirname', json.dumps(str(HERE))); (HERE / 'out' / 'run.mjs').write_text(s)
jobs = dict(frag='set.frag', tex=dict(uTeak='../windows/teak.jpg', uView='out/garden.jpg'), base=dict(w=W, h=int(round(W / ratio)), n=N, e=dict(unit=.86, handle=1.28)[what]), jobs=[dict(out=f'out/{what}.png', u=u)])
(HERE / 'out' / 'jobs.json').write_text(json.dumps(jobs))
subprocess.run(['node', '--experimental-websocket', str(HERE / 'out' / 'run.mjs'), str(HERE / 'out' / 'jobs.json')], check=True)
