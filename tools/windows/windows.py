"""Render the windows on the site, in the firm's own timber, with the rooftop sign outside.

  python3 windows.py room      32 pictures of the teak window turning its handle, opening and tilting, into out/
  python3 windows.py handle    the close-up of the handle
  python3 windows.py six       the six catalogue designs, frame and sash apart
  python3 windows.py save      crop and compress out/ into Website/assets (needs Pillow)

The wood is cut from the photographs of the firm's doors (teak.jpg, w801.jpg and so on); view.jpg is the photograph of the
sign at sunset. The scene is made of boxes: centre, material, half size, and which way the grain runs.
Needs Node and Chrome. The room takes about half an hour on an M-series Mac.
"""
import glob
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent
OUT = HERE / 'out'
S, D = [], []  # what stays still, and the sash


def st(x0, x1, y0, y1, z0, z1, m, g=0): S.append(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m, (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2, g))


def sa(x0, x1, y0, y1, z0, z1, m, g=0): D.append(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2, m, (x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2, g))


OX,OY0,OY1=.65,.85,2.25  # the hole
# wall
st(-8,-OX,-.9,4.6,-.26,0,0); st(OX,4,-.9,4.6,-.26,0,0); st(-OX,OX,OY1,4.6,-.26,0,0); st(-OX,OX,-.9,OY0,-.26,0,0)
st(-8,4,-.9,-.7,0,5.2,2); st(-8,4,4.4,4.6,0,5.2,0); st(-8.2,-7,0,4.6,0,5.2,0); st(3.0,4.2,0,4.6,0,5.2,0); st(-8,4,0,4.6,5,5.2,0)
st(.4,2.6,2.94,2.96,1.7,3.5,4)
# frame
F=.072; ix=OX-F; y0=OY0+F; y1=OY1-F
st(-OX,-ix,OY0,OY1,-.11,.012,1,1); st(ix,OX,OY0,OY1,-.11,.012,1,1); st(-ix,ix,y1,OY1,-.11,.012,1,0); st(-ix,ix,OY0,y0,-.11,.012,1,0)
R=.016
st(-ix,-ix+R,y0,y1,-.11,-.052,1,1); st(ix-R,ix,y0,y1,-.11,-.052,1,1); st(-ix+R,ix-R,y1-R,y1,-.11,-.052,1,0); st(-ix+R,ix-R,y0,y0+R,-.11,-.052,1,0)
# architrave
A = .085; a0=OX-.014
st(-a0-A,-a0,OY0,OY1+A-.014,0,.022,1,1); st(a0,a0+A,OY0,OY1+A-.014,0,.022,1,1); st(-a0,a0,OY1-.014,OY1-.014+A,0,.022,1,0)
st(-a0-A-.006,-a0-A+.016,OY0,OY1+A-.008,0,.032,1,1); st(a0+A-.016,a0+A+.006,OY0,OY1+A-.008,0,.032,1,1); st(-a0-A-.006,a0+A+.006,OY1+A-.030,OY1+A-.008,0,.0325,1,0)
# sill and apron
st(-a0-A-.05,a0+A+.05,OY0-.036,OY0,-.1,.115,1,0); st(-a0-A,a0+A,OY0-.125,OY0-.036,0,.02,1,0)
# outside ledge
st(-.8,.8,OY0-.05,OY0+.02,-.36,-.11,0)
# sash: a lip over the frame, and a body inside it
def ring(x,yb,yt,w,wr,z0,z1,m=1):
    sa(-x,-x+w,yb,yt,z0,z1,m,1); sa(x-w,x,yb,yt,z0,z1,m,1); sa(-x+w,x-w,yt-wr,yt,z0,z1,m,0); sa(-x+w,x-w,yb,yb+wr,z0,z1,m,0)
L=.012
ring(ix+L,y0-.004,y1+L,.098,.098,.014,.056)
ring(ix-.004,y0+.005,y1-.004,.082,.085,-.044,.0139)
# bead
gx=ix+L-.098
ring(gx,y0-.004+.098,y1+L-.098,.015,.015,.020,.044)
ring(gx-.015,y0-.004+.113,y1+L-.113,.004,.004,.018,.03,6)
sa(-gx,gx,y0+.09,y1-.08,.012,.018,3)


def run(jobs):
    OUT.mkdir(exist_ok=True); f = OUT / 'jobs.json'; f.write_text(json.dumps(jobs))
    subprocess.run(['node', '--experimental-websocket', str(HERE / 'run.mjs'), str(f)], check=True)


def scene(w, h, n, cam, lens, yaw, aim, jobs):
    pad = lambda a, n: dict(v4=[v for b in a for v in b] + [0] * (4 * n - 4 * len(a)))
    u = dict(uN=dict(int=len(S)), uM=dict(int=len(D)), uA=pad([s[:4] for s in S], 64), uB=pad([s[4:] for s in S], 64), uC=pad([s[:4] for s in D], 32), uD=pad([s[4:] for s in D], 32),
             uCam=cam, uLens=lens, uYaw=yaw, uAim=dict(v4=aim), uWall=[.13, .24, .38], uLamp=[9.5, 8.6, 7.2], uSky=1.0)
    run(dict(frag='room.frag', tex=dict(uWood='teak.jpg', uView='view.jpg', uFloor='w820.jpg'), base=dict(w=w, h=h, n=n, e=.95, u=u), jobs=jobs))


def job(out, o=0, t=0, h=0): return dict(out=f'out/{out}.png', u=dict(uOpen=o, uTilt=t, uTurn=h))


def room():
    J = [job('f-a0')] + [job(f'f-h{i}', h=-18 * i) for i in range(1, 6)] + [job(f'f-o{i:02d}', o=40 * i / 14, h=-90) for i in range(1, 15)]
    J += [job(f'f-u{i}', h=-90 - 18 * i) for i in range(1, 6)] + [job(f'f-t{i}', t=9 * i / 7, h=-180) for i in range(1, 8)]
    scene(2400, 1200, 380, [1.35, 1.53, 2.75], [.335, -.01, .33], .42, [.934, 1, .455, 1.9], J)


def handle(): scene(1080, 1350, 260, [.93, 1.6, .62], [.52, -.02, 0], .638, [1.191, .865, .44, 1.73], [job('handle')])


def six():
    # id, shape, infill (0 glass, 1 mesh, 2 mesh and bars, 3 glass and slats), handle side
    K = [('801g', 801, 0, 1), ('801j', 801, 1, 1), ('804', 804, 2, -1), ('820', 820, 0, -1), ('826', 826, 1, 1), ('834', 834, 3, -1)]
    J = [dict(out=f'out/win-{i}-{"fs"[p]}.png', u=dict(uKind=dict(int=k), uPart=dict(int=p), uFill=dict(int=f), uSide=dict(int=s))) for i, k, f, s in K for p in (0, 1)]
    run(dict(frag='sash.frag', tex={k: k + '.jpg' for k in ('w801', 'w804', 'w820', 'w826', 'w834')}, base=dict(w=700, h=1000, n=150, raw=True, e=450), jobs=J))


def save():
    from PIL import Image, ImageEnhance
    web = HERE.parent.parent / 'Website' / 'assets'; win, p = web / 'images' / 'windows', web / 'images' / 'rooms'; pic = lambda f: Image.open(f).convert('RGB')
    put = lambda im, f, q=84, **k: im.save(f, quality=q, method=6, **k)
    if (OUT / 'f-a0.png').exists():
        r = pic(OUT / 'f-a0.png'); W, H = r.size; put(r, win / 'room-l.webp', 86); put(r.resize((1400, 700), Image.LANCZOS), win / 'room-m.webp', 82)
        box = int(W * .45), int(H * .02), int(W * .84), int(H * .96); w, h = box[2] - box[0], box[3] - box[1]  # the part that moves
        for f in sorted(glob.glob(str(OUT / 'f-*.png'))):
            k = Path(f).stem[2:]; c = pic(f).crop(box)
            for d, z in (('l', 1), ('s', 2)): (win / d).mkdir(exist_ok=True); put(c.resize((w // z, h // z), Image.LANCZOS), win / d / f'{k}.webp', 80)
    if (OUT / 'handle.png').exists():
        c = pic(OUT / 'handle.png').crop((150, 110, 1020, 1197)); put(c, p / 'handle-m.webp', 86); put(c.resize((480, 600), Image.LANCZOS), p / 'handle-s.webp')
    view = pic(HERE / 'view.jpg'); put(view.resize((2200, 1100), Image.LANCZOS), win / 'view.webp'); V = view.resize((2352, 1176), Image.LANCZOS)
    for i, along in zip(('801g', '801j', '804', '820', '826', '834'), (0, .14, .25, .508, .8, 1)):  # the same places as block_windows in build.py
        if not (OUT / f'win-{i}-f.png').exists(): continue
        x, y = int(1764 * along), int(296 * .8); c = ImageEnhance.Color(ImageEnhance.Brightness(V.crop((x, y, x + 588, y + 880))).enhance(1.15)).enhance(1.1)
        o = Image.new('RGB', (700, 1000), '#b98a55'); o.paste(c, (56, 60))
        for l in 'fs':
            z = Image.open(OUT / f'win-{i}-{l}.png').convert('RGBA').resize((700, 1000), Image.LANCZOS); put(z, win / f'win-{i}-{l}.webp'); o.paste(z, (0, 0), z)
        put(o, p / f'win-{i}-m.webp', 86); put(o.resize((352, 503), Image.LANCZOS), p / f'win-{i}-s.webp')


if __name__ == '__main__':
    {'room': room, 'handle': handle, 'six': six, 'save': save}[sys.argv[1]]()
