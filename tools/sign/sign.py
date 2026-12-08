"""Renders the D S D sign with nothing behind it. python sign.py <width> <passes> <out.png> [front | home] [floor] [solid]"""
import json, math, subprocess, sys
from pathlib import Path
HERE = Path(__file__).parent
W, N, OUT = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
YAW, PITCH, DIST, AT, FOV, RATIO = (0, 3.2, 14, (0, .66, 0), .142, 1.5) if 'front' in sys.argv else (17, 8.5, 14, (-.03, .60, 0), .152, 1.40) if 'home' in sys.argv else (33, 9, 10.5, (-.06, .62, -.05), .200 if 'floor' in sys.argv else .182, 1.30 if 'floor' in sys.argv else 1.22)
s = (HERE.parent / 'windows' / 'run.mjs').read_text()
# this one keeps what is behind the sign clear, and reads the letters as plain numbers
s = s.replace('readFileSync(join(here, jobs.frag)', 'readFileSync(join(here, jobs.frag)').replace('''const load=(u)=>''', '''const raw=(f)=>{const b=Uint8Array.from(atob(f.b),(c)=>c.charCodeAt(0)),t=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,t);gl.texImage2D(gl.TEXTURE_2D,0,gl.R32F,f.w,f.h,0,gl.RED,gl.FLOAT,new Float32Array(b.buffer));for(const [k,v] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);return t};const load=(u)=>u.b?raw(u):''')
s = s.replace('const b64 = (f) => `data', 'const b64 = (f) => f.f ? { w: f.w, h: f.h, b: readFileSync(join(here, f.f)).toString("base64") } : `data')
s = s.replace('if(raw==1){float a=c.a;o=vec4(a>0.?pow(clamp(c.rgb/a,0.,1.),vec3(1./2.2)):vec3(0),a/e);return;}', 'if(raw==1){float a=c.a;vec3 x=a>0.?c.rgb/a*.76:vec3(0);x=clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);o=vec4(pow(x,vec3(1./2.2)),a/e);return;}')
(HERE / 'out' / 'run.mjs').write_text(s.replace('import.meta.dirname', json.dumps(str(HERE))))
y, p = math.radians(YAW), math.radians(PITCH)
cam = [AT[0] - DIST * math.sin(y) * math.cos(p), AT[1] + DIST * math.sin(p), AT[2] + DIST * math.cos(y) * math.cos(p)]
H = int(round(W / RATIO))
size = {'uD': (640, 1040, 'd'), 'uS': (640, 1040, 's'), 'uOm': (520, 520, 'om'), 'uTx': (2100, 224, 'tx')}
jobs = dict(frag='sign.frag', tex=dict({'uTeak': '../windows/teak.jpg', 'uDark': '../windows/w820.jpg'}, **{k: dict(w=w, h=h, f=f'out/{n}.f32') for k, (w, h, n) in size.items()}),
            base=dict(w=W, h=H, n=N, e=N * 2, raw=True), jobs=[dict(out=OUT, u=dict(uCam=cam, uAt=list(AT), uFov=FOV, uArch=1, uFloor=.62 if 'floor' in sys.argv and 'solid' not in sys.argv else 0, uTurn=0, uBare=1 if 'bare' in sys.argv else 0))])
if 'turn' in sys.argv:      # the home page's sign with its doors part-way round, one picture for each angle (put together by turn.py)
    u = jobs['jobs'][0]['u']; jobs['jobs'] = [dict(out=OUT.replace('#', str(n)), u=dict(u, uTurn=math.radians(a))) for n, a in enumerate(json.loads((HERE / 'turn.json').read_text()))]
(HERE / 'out' / 'jobs.json').write_text(json.dumps(jobs))
subprocess.run(['node', '--experimental-websocket', str(HERE / 'out' / 'run.mjs'), str(HERE / 'out' / 'jobs.json')], check=True)
