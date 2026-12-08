#version 300 es
// a small photographic set: boxes of painted wood and teak, a window handle, and soft lights all round
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D uPrev, uTeak, uView; uniform vec2 uRes; uniform int uFrame; uniform vec3 uCam, uAt, uWall, uLens; uniform float uHandle; // uLens: field, aperture, focus
uniform vec4 uVase; // where the two pots stand
uniform int uN; uniform vec4 uA[64]; uniform vec4 uB[64]; // centre and material, half size and which way the grain runs
out vec4 o;
const float PI = 3.14159265;
uint st;
float rnd() { st = st * 747796405u + 2891336453u; uint w = ((st >> ((st >> 28u) + 4u)) ^ st) * 277803737u; w = (w >> 22u) ^ w; return float(w) / 4294967296.0; }
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = 0., w = .5; for (int i = 0; i < 5; i++) { a += w * noise(p); p = p * 2.03 + 7.1; w *= .5; } return a; }
struct Hit { float t; vec3 n; int m; vec3 l; float id; float g; };
void bx(vec3 ro, vec3 inv, vec3 c, vec3 h, int m, float id, float g, inout Hit H) {
  vec3 a = (c - ro) * inv, b = abs(inv) * h, t0 = a - b, t1 = a + b; float tn = max(max(t0.x, t0.y), t0.z), tf = min(min(t1.x, t1.y), t1.z);
  if (tn > tf || tn < 1e-4 || tn >= H.t) return;
  H.n = -sign(inv) * step(t0.yzx, t0.xyz) * step(t0.zxy, t0.xyz); H.t = tn; H.m = m; H.id = id; H.g = g; H.l = ro + tn / inv - c;
  if (m != 0 && m != 2) { float r = min(m == 1 ? .0016 : .0022, min(h.x, min(h.y, h.z)) * .8); vec3 e = h - abs(H.l), w = clamp(1. - e / r, 0., 1.) * (1. - abs(H.n)); H.n = normalize(H.n + sign(H.l) * w * w * .9); }
}
// ---- the handle: a plate, a neck and a lever, run into one another
float rbox(vec3 p, vec3 b, float r) { vec3 q = abs(p) - b + r; return length(max(q, 0.)) + min(max(q.x, max(q.y, q.z)), 0.) - r; }
float smin(float a, float b, float k) { float h = max(k - abs(a - b), 0.) / k; return min(a, b) - h * h * k * .25; }
float plate(vec3 p) { vec2 q = p.xy; q.y -= clamp(q.y, -.019, .019); float d = length(q) - .0155; vec2 w = vec2(d, abs(p.z - .0045) - .0045) + .0026; return min(max(w.x, w.y), 0.) + length(max(w, 0.)) - .0026; }
float neck(vec3 p) { vec2 w = vec2(length(p.xy) - (.0092 + .0020 * smoothstep(.020, .008, p.z)), abs(p.z - .024) - .024) + .001; return min(max(w.x, w.y), 0.) + length(max(w, 0.)) - .001; }
float lever(vec3 p) { float t = clamp(-p.y / .124, 0., 1.); vec3 q = p - vec3(0, 0, .0475 + .0060 * sin(t * PI) - .004 * t); q.y += .052; return rbox(q, vec3(.0108 - .0020 * t, .066, .0062 - .0012 * t), .0052); }
float hmap(vec3 p) { return min(plate(p), smin(neck(p), lever(p), .010)); }
void handle(vec3 ro, vec3 rd, inout Hit H) {
  vec3 inv = 1. / rd, c = vec3(0, -.045, .029), h = vec3(.024, .085, .0315), a = (c - ro) * inv, b = abs(inv) * h, t0 = a - b, t1 = a + b; float t = max(max(max(t0.x, t0.y), t0.z), 1e-4), tf = min(min(min(t1.x, t1.y), t1.z), H.t); if (t > tf) return;
  for (int i = 0; i < 90; i++) { vec3 p = ro + rd * t; float d = hmap(p); if (d < 2e-5) { const vec2 e = vec2(2e-4, 0); H.t = t; H.n = normalize(vec3(hmap(p + e.xyy) - hmap(p - e.xyy), hmap(p + e.yxy) - hmap(p - e.yxy), hmap(p + e.yyx) - hmap(p - e.yyx))); H.m = 5; H.l = p; H.id = 99.; return; } t += d * .9; if (t > tf) return; }
}
// ---- two pots, turned on a wheel
float turned(vec3 p, int k) { float y = p.y, r = k == 0 ? .052 + .030 * sin(clamp(y / .30, 0., 1.) * 3.6 + .25) - .030 * smoothstep(.20, .30, y) + .012 * smoothstep(.31, .335, y) : .030 + .045 * sqrt(clamp(y / .09, 0., 1.)) - .012 * smoothstep(.06, .105, y), h = k == 0 ? .335 : .105; float d = length(p.xz) - r; d = max(d, -(d + .006)); vec2 w = vec2(d, abs(y - h * .5) - h * .5) + .002; return min(max(w.x, w.y), 0.) + length(max(w, 0.)) - .002; }
void pot(vec3 ro, vec3 rd, vec2 at, int k, inout Hit H) {
  vec3 b = vec3(at, .165), inv = 1. / rd, h = k == 0 ? vec3(.1, .17, .1) : vec3(.09, .055, .09), c = b + vec3(0, h.y, 0), a = (c - ro) * inv, q = abs(inv) * h, t0 = a - q, t1 = a + q; float t = max(max(max(t0.x, t0.y), t0.z), 1e-4), tf = min(min(min(t1.x, t1.y), t1.z), H.t); if (t > tf) return;
  for (int i = 0; i < 90; i++) { vec3 p = ro + rd * t - b; float d = turned(p, k); if (d < 1e-4) { const vec2 e = vec2(4e-4, 0); H.t = t; H.n = normalize(vec3(turned(p + e.xyy, k) - turned(p - e.xyy, k), turned(p + e.yxy, k) - turned(p - e.yxy, k), turned(p + e.yyx, k) - turned(p - e.yyx, k))); H.m = 9; H.l = p; H.id = float(90 + k); return; } t += d * .6; if (t > tf) return; }
}
bool trace(vec3 ro, vec3 rd, out Hit H) {
  H.t = 1e9; vec3 inv = 1. / rd; for (int i = 0; i < uN; i++) bx(ro, inv, uA[i].xyz, uB[i].xyz, int(uA[i].w), float(i), uB[i].w, H);
  if (uHandle > .5) handle(ro, rd, H); else if (uVase.y > 0.) { pot(ro, rd, uVase.xy, 0, H); pot(ro, rd, uVase.zw, 1, H); } return H.t < 1e8;
}
vec3 cosDir(vec3 n) { float a = 2. * PI * rnd(), z = 2. * rnd() - 1., r = sqrt(max(0., 1. - z * z)); return normalize(n + vec3(r * cos(a), r * sin(a), z) * .9995); }
vec3 ggx(vec3 n, float r) { float a = r * r, u = rnd(), v = rnd(), c = sqrt((1. - u) / (1. + (a * a - 1.) * u)), s = sqrt(1. - c * c), f = 2. * PI * v; vec3 t = normalize(abs(n.y) < .9 ? cross(n, vec3(0, 1, 0)) : cross(n, vec3(1, 0, 0))), b = cross(n, t); return normalize(t * s * cos(f) + b * s * sin(f) + n * c); }
vec3 garden(vec3 d) { vec2 q = vec2(.5 + (d.x / -d.z + .10) * .62, .56 - d.y / -d.z * .78); vec3 c = pow(textureLod(uView, clamp(q, vec2(.01), vec2(.99)), 0.).rgb, vec3(2.2)); return c * (1. + 1.2 * smoothstep(.5, 1., dot(c, vec3(.33)))); }
vec3 env(vec3 d, bool seen) {
  if (uHandle > .5) {
    if (d.z < -.05) return garden(d) * (seen ? 1.15 : 2.6);
    vec3 c = mix(vec3(.12, .112, .10), vec3(.58, .575, .56), smoothstep(-.6, .7, d.y)); // the room behind you
    c += vec3(5.6, 5.5, 5.3) * smoothstep(.10, .03, abs(d.x + .62)) * smoothstep(.62, .5, abs(d.y - .12)) * step(0., d.z); // a tall window on the left
    c += vec3(2.4, 2.35, 2.25) * smoothstep(.26, .10, abs(d.x - .46)) * smoothstep(.55, .35, abs(d.y - .25)) * step(0., d.z); c += vec3(2.6, 2.5, 2.4) * smoothstep(.82, .95, d.y); return c;
  }
  vec3 c = mix(vec3(.16, .14, .12), vec3(.36, .36, .36), smoothstep(-.4, .8, d.y));
  c += vec3(10.5, 10., 9.3) * smoothstep(.84, .95, dot(d, normalize(vec3(-.74, .52, .62)))); c += vec3(1.0, 1.05, 1.15) * smoothstep(.80, .95, dot(d, normalize(vec3(.85, .30, .50)))); return c;
}
vec3 teak(vec3 p, vec3 n, float id, float g) { // along the grain, across it: the photograph for colour, and fine fibres on top so it stays sharp up close
  vec3 an = abs(n); float al = g < .5 ? p.x : g < 1.5 ? p.y : p.z, cr = g < .5 ? (an.y > .5 ? p.z : p.y) : g < 1.5 ? (an.x > .5 ? p.z : p.x) : (an.x > .5 ? p.y : p.x);
  vec3 c = pow(textureLod(uTeak, vec2(cr / .34 + fract(id * .618), al / 1.0 + fract(id * .377 + .31)), 0.).rgb, vec3(2.2)); c = mix(vec3(dot(c, vec3(.36, .52, .12))), c, .86);
  float wv = (noise(vec2(al * 5., id)) - .5) * .004; vec2 q = vec2((cr + wv) * 1.0, al);
  float fib = fbm(q * vec2(1500., 26.) + id * 7.), por = smoothstep(.74, .86, noise(q * vec2(2300., 85.) + id * 3.)) * smoothstep(.35, .75, fbm(q * vec2(140., 5.) + id)), band = fbm(q * vec2(110., 2.2) + id * 5.);
  return c * (.74 + .52 * fib) * (1. - .55 * por) * (.72 + .56 * band);
}
vec3 shade(vec3 ro, vec3 rd) {
  vec3 col = vec3(0), thr = vec3(1); Hit H; bool seen = true;
  for (int k = 0; k < 7; k++) {
    if (!trace(ro, rd, H)) { col += thr * env(rd, seen); break; }
    vec3 p = ro + rd * H.t, n = H.n, v = -rd, alb = vec3(.6); float rough = .4, coat = 1.;
    if (dot(n, v) < .01) n = normalize(n + v * (.02 - dot(n, v)));
    if (H.m == 3) { float c = abs(dot(rd, n)), F = .04 + .96 * pow(1. - c, 5.); if (rnd() < F * 1.6) { ro = p + n * 1e-4; rd = reflect(rd, n); seen = false; } else ro = p + rd * .012; continue; } // glass
    if (H.m == 0) { vec2 q = p.xy + p.z; float f = fbm(q * 2.3), f2 = fbm(q * vec2(11., 8.) + 3.), f3 = fbm(q * 70.); alb = uWall * (.78 + .40 * f) * (.92 + .16 * f2) * (.97 + .06 * f3); coat = 0.; }
    else if (H.m == 1) { alb = teak(H.l, H.n, H.id, H.g) * vec3(.86, .88, .92); rough = .34; coat = .9; float gl = noise(vec2(H.g > .5 ? p.x : p.y, 0.) * 1400.) - .5; n = normalize(n + vec3(gl * .03, 0, 0)); }
    else if (H.m == 2) { float row = floor(p.z / .13), off = hash(vec2(row, 3.)) * 1.4, pl = floor((p.x + off) / 1.1); vec2 f = vec2(fract((p.x + off) / 1.1) * 1.1, fract(p.z / .13) * .13); alb = pow(textureLod(uTeak, vec2(f.y / .5 + hash(vec2(row, pl)), p.x / 1.4 + hash(vec2(pl, row)) * 3.), 0.).rgb, vec3(2.2)) * vec3(.62, .60, .58) * (.75 + .4 * hash(vec2(pl * 1.7, row))); float j = min(min(f.y, .13 - f.y), min(f.x, 1.1 - f.x)); alb *= smoothstep(0., .0022, j) * .7 + .3; rough = .34; }
    else if (H.m == 6) { alb = vec3(.80, .79, .765); rough = .42; } // white paint
    else if (H.m == 7) { alb = vec3(.47, .478, .488); rough = .42; } // pale grey paint
    else if (H.m == 8) { alb = vec3(.012); rough = .6; coat = .3; }
    else if (H.m == 9) { alb = H.id < 90.5 ? mix(vec3(.235, .085, .040), vec3(.30, .13, .070), fbm(H.l.xy * 30.)) * (.9 + .2 * noise(vec2(H.l.y * 260., 1.))) : vec3(.045, .075, .085) * (.8 + .5 * fbm(H.l.xy * 40.)); rough = H.id < 90.5 ? .55 : .3; coat = H.id < 90.5 ? .5 : 1.; }
    else if (H.m == 10) { float q = hash(vec2(H.id, 3.)); alb = q < .2 ? vec3(.23, .07, .045) : q < .4 ? vec3(.06, .10, .12) : q < .6 ? vec3(.46, .36, .22) : q < .8 ? vec3(.05, .075, .05) : vec3(.42, .40, .36); if (abs(H.n.y) > .5 || (H.id < 59.5 && H.n.z < -.5)) alb = vec3(.66, .60, .48) * (.85 + .25 * noise(vec2(H.l.x * 2600., 1.))); rough = .5; coat = .6; }
    if (H.m == 5) { // satin silver, brushed along its length
      vec3 m = ggx(normalize(n + vec3(0, (noise(vec2(H.l.x, H.l.z) * 5200.) - .5) * .03, 0)), .22), r = reflect(rd, m); if (dot(r, n) <= 0.) break; thr *= mix(vec3(.80, .80, .79), vec3(1), pow(1. - max(dot(m, v), 0.), 5.)); ro = p + n * 1e-4; rd = r; seen = false; continue; }
    float F = coat * (.04 + .96 * pow(1. - max(dot(v, n), 0.), 5.));
    if (rnd() < F) { vec3 m = ggx(n, rough), r = reflect(rd, m); if (dot(r, H.n) <= 0.) break; ro = p + H.n * 2e-4; rd = r; seen = false; continue; }
    thr *= alb; ro = p + H.n * 2e-4; rd = cosDir(n); seen = false;
    if (k > 3) { float q = min(.95, max(thr.x, max(thr.y, thr.z))); if (rnd() > q) break; thr /= q; }
  }
  return min(col, vec3(6.));
}
void main() {
  st = uint(gl_FragCoord.x) * 1973u + uint(gl_FragCoord.y) * 9277u + uint(uFrame) * 26699u + 1u; st = st * 747796405u + 2891336453u; rnd(); rnd();
  vec3 f = uAt - uCam; float pit = f.y / length(f.xz); f = normalize(vec3(f.x, 0, f.z)); vec3 r = normalize(cross(f, vec3(0, 1, 0))), u = vec3(0, 1, 0), acc = vec3(0); // uprights stay upright
  for (int s = 0; s < 2; s++) { vec2 j = vec2(rnd() + rnd() - 1., rnd() + rnd() - 1.) * .75 + .5, q = ((floor(gl_FragCoord.xy) + j) * 2. - uRes) / uRes.x * uLens.x;
    vec3 d = f + r * q.x + u * (q.y + pit), c = uCam; float a = 2. * PI * rnd(), l = sqrt(rnd()) * uLens.y; vec3 off = (r * cos(a) + u * sin(a)) * l; acc += shade(c + off, normalize(d * uLens.z - off)); }
  vec4 pv = texelFetch(uPrev, ivec2(gl_FragCoord.xy), 0); o = uFrame == 0 ? vec4(acc, 2.) : pv + vec4(acc, 2.);
}
