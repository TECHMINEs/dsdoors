#version 300 es
// the room on the other side of every door: what you see through the opening, from three metres back
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D uPrev, uWood; uniform vec2 uRes; uniform int uFrame;
out vec4 o;
const float PI = 3.14159265;
uint st;
float rnd() { st = st * 747796405u + 2891336453u; uint w = ((st >> ((st >> 28u) + 4u)) ^ st) * 277803737u; w = (w >> 22u) ^ w; return float(w) / 4294967296.0; }
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = 0., w = .5; for (int i = 0; i < 5; i++) { a += w * noise(p); p = p * 2.03 + 7.1; w *= .5; } return a; }
struct Hit { float t; vec3 n; int m; vec3 l; int ax; float id; };
void bx(vec3 ro, vec3 inv, vec3 c, vec3 h, int m, int ax, float id, inout Hit H) {
  vec3 a = (c - ro) * inv, b = abs(inv) * h, t0 = a - b, t1 = a + b; float tn = max(max(t0.x, t0.y), t0.z), tf = min(min(t1.x, t1.y), t1.z);
  if (tn > tf || tn < 1e-4 || tn >= H.t) return;
  H.n = -sign(inv) * step(t0.yzx, t0.xyz) * step(t0.zxy, t0.xyz); H.t = tn; H.m = m; H.ax = ax; H.id = id; H.l = ro + tn / inv - c; // local point, for the grain
}
void el(vec3 ro, vec3 rd, vec3 c, vec3 r, int m, inout Hit H) { // ellipsoid
  vec3 a = (ro - c) / r, d = rd / r; float A = dot(d, d), B = dot(a, d), C = dot(a, a) - 1., D = B * B - A * C; if (D < 0.) return; float t = (-B - sqrt(D)) / A; if (t < 1e-4 || t >= H.t) return;
  H.t = t; H.n = normalize((a + d * t) / r); H.m = m;
}
void cyl(vec3 ro, vec3 rd, vec3 c, float r, float h, int m, inout Hit H) { // upright
  vec2 a = ro.xz - c.xz; float A = dot(rd.xz, rd.xz), B = dot(a, rd.xz), C = dot(a, a) - r * r, D = B * B - A * C; if (D < 0.) return; float t = (-B - sqrt(D)) / A, y = ro.y + rd.y * t - c.y; if (t < 1e-4 || t >= H.t || abs(y) > h) return;
  H.t = t; H.n = vec3((a + rd.xz * t) / r, 0).xzy; H.m = m;
}
const float ZB = -3.65, XW = 1.75; const vec3 K = vec3(.04, 0, -3.43);
bool trace(vec3 ro, vec3 rd, out Hit H) {
  H.t = 1e9; H.m = -1; vec3 i = 1. / rd;
  bx(ro, i, vec3(0, -.05, -1.5), vec3(3, .05, 4), 2, 0, 0., H);
  bx(ro, i, vec3(0, 1.5, ZB - .1), vec3(2.5, 1.6, .1), 0, 0, 1., H);
  bx(ro, i, vec3(-XW - .1, 1.5, -1.8), vec3(.1, 1.6, 2.1), 0, 0, 2., H);
  bx(ro, i, vec3(XW + .1, .45, -1.8), vec3(.1, .45, 2.1), 0, 0, 3., H); bx(ro, i, vec3(XW + .1, 2.65, -1.8), vec3(.1, .45, 2.1), 0, 0, 4., H);
  bx(ro, i, vec3(XW + .1, 1.55, -3.25), vec3(.1, .66, .6), 0, 0, 5., H); bx(ro, i, vec3(XW + .1, 1.55, -.55), vec3(.1, .66, .8), 0, 0, 6., H);
  bx(ro, i, vec3(XW + .1, 1.55, -2.), vec3(.025, .66, .025), 1, 1, 7., H); bx(ro, i, vec3(XW + .1, 1.34, -2.), vec3(.02, .016, .65), 1, 2, 8., H); bx(ro, i, vec3(XW + .1, 1.78, -2.), vec3(.02, .016, .65), 1, 2, 9., H);
  bx(ro, i, vec3(0, 3.05, -1.8), vec3(2, .05, 2.1), 0, 0, 10., H);
  bx(ro, i, vec3(0, .055, ZB + .009), vec3(XW, .055, .009), 1, 0, 11., H); bx(ro, i, vec3(-XW + .009, .055, -1.8), vec3(.009, .055, 1.9), 1, 2, 12., H); bx(ro, i, vec3(XW - .009, .055, -1.8), vec3(.009, .055, 1.9), 1, 2, 13., H);
  // a console, a picture over it, and what stands on it
  bx(ro, i, K + vec3(0, .815, 0), vec3(.60, .016, .19), 1, 0, 14., H); bx(ro, i, K + vec3(0, .752, .16), vec3(.555, .045, .011), 1, 0, 15., H); bx(ro, i, K + vec3(0, .17, 0), vec3(.555, .011, .165), 1, 0, 16., H);
  for (int k = 0; k < 4; k++) bx(ro, i, K + vec3(k < 2 ? -.55 : .55, .40, (k & 1) == 0 ? -.155 : .155), vec3(.023, .40, .023), 1, 1, 17. + float(k), H);
  bx(ro, i, vec3(K.x - .06, 1.62, ZB + .016), vec3(.36, .44, .016), 1, 1, 22., H); bx(ro, i, vec3(K.x - .06, 1.62, ZB + .024), vec3(.318, .398, .011), 5, 0, 23., H); bx(ro, i, vec3(K.x - .06, 1.62, ZB + .028), vec3(.19, .265, .0085), 6, 0, 24., H);
  vec3 u = K + vec3(.36, .831, .02); el(ro, rd, u + vec3(0, .105, 0), vec3(.125, .105, .125), 4, H); cyl(ro, rd, u + vec3(0, .215, 0), .052, .03, 4, H); el(ro, rd, u + vec3(0, .25, 0), vec3(.082, .012, .082), 4, H); cyl(ro, rd, u + vec3(0, .006, 0), .07, .008, 4, H);
  bx(ro, i, K + vec3(-.33, .846, .0), vec3(.15, .015, .105), 7, 0, 25., H); bx(ro, i, K + vec3(-.345, .874, .0), vec3(.13, .013, .095), 8, 0, 26., H); bx(ro, i, K + vec3(-.32, .899, .0), vec3(.115, .012, .085), 9, 0, 27., H);
  // the dhurrie on the floor
  bx(ro, i, vec3(0, .005, -1.75), vec3(.62, .005, 1.25), 3, 0, 28., H);
  return H.m >= 0;
}
const vec3 SUN = normalize(vec3(.70, .30, .60)); // towards it
const vec3 SC = vec3(30., 22.5, 14.) * .62, SKY = vec3(.86, .95, 1.06) * 3.1, AMB = vec3(.40, .355, .30);
const vec3 W0 = vec3(XW + .02, .9, -2.65), WY = vec3(0, 1.32, 0), WZ = vec3(0, 0, 1.3);
vec3 cosDir(vec3 n) { float a = 2. * PI * rnd(), z = 2. * rnd() - 1., r = sqrt(max(0., 1. - z * z)); return normalize(n + vec3(r * cos(a), r * sin(a), z) * .9995); }
vec3 ggx(vec3 n, float r) { float a = r * r, u = rnd(), v = rnd(), c = sqrt((1. - u) / (1. + (a * a - 1.) * u)), s = sqrt(1. - c * c), f = 2. * PI * v; vec3 t = normalize(abs(n.y) < .9 ? cross(n, vec3(0, 1, 0)) : cross(n, vec3(1, 0, 0))), b = cross(n, t); return normalize(t * s * cos(f) + b * s * sin(f) + n * c); }
vec3 env(vec3 d) { return d.x > .05 ? SKY : AMB; }
vec3 shade(vec3 ro, vec3 rd) {
  vec3 col = vec3(0), thr = vec3(1); bool spec = true; Hit H;
  for (int k = 0; k < 8; k++) {
    if (!trace(ro, rd, H)) { vec3 p = ro + rd * ((XW - ro.x) / rd.x); bool win = rd.x > 0. && p.z > W0.z && p.z < W0.z + 1.3 && p.y > .9 && p.y < 2.22; if (win ? spec : true) col += thr * (win ? SKY : AMB); break; }
    vec3 p = ro + rd * H.t, n = H.n, g = n; vec3 alb = vec3(.6); float rough = .4, F0 = .04, coat = 0.; bool metal = false;
    if (H.m == 0) { vec2 q = abs(g.x) > .5 ? p.zy : abs(g.y) > .5 ? p.xz : p.xy; alb = vec3(.80, .735, .62) * (.84 + .24 * fbm(q * 1.7)) * (.95 + .1 * fbm(q * 40.)); }
    else if (H.m == 1) { vec3 l = H.l; float al = H.ax == 0 ? l.x : H.ax == 1 ? l.y : l.z, cr = H.ax == 0 ? l.y + l.z : H.ax == 1 ? l.x + l.z : l.x + l.y; float s = H.id * 17.31; alb = pow(textureLod(uWood, vec2(cr / .4 + fract(s * .618), al / 1.22 + fract(s * .377)), 0.).rgb, vec3(2.2)) * vec3(.82, .78, .76); coat = 1.; rough = .34; }
    else if (H.m == 2) { // polished stone, laid square
      vec2 q = (p.xz + vec2(.3, .05)) / .6, c = floor(q), f = fract(q); float gr = min(min(f.x, 1. - f.x), min(f.y, 1. - f.y)); float v = hash(c + 3.); alb = mix(vec3(.36, .20, .135), vec3(.43, .25, .165), v) * (.72 + .5 * fbm(p.xz * 3. + v * 9.)) * (.93 + .14 * fbm(p.xz * 34.)); if (gr < .006) alb *= .45; coat = 1.; rough = .22; }
    else if (H.m == 3) { // dhurrie: bands woven across it
      float z = (p.z + 3.) / 2.5, b = fract(z * 7.); vec3 ind = vec3(.085, .13, .20), cr = vec3(.66, .58, .45), mr = vec3(.30, .06, .055); alb = b < .34 ? ind : b < .40 ? cr : b < .46 ? mr : b < .52 ? cr : b < .86 ? mix(cr, ind, .12) : b < .92 ? mr : cr; if (abs(p.x) > .58) alb = ind; alb *= (.78 + .3 * noise(p.xz * vec2(90., 420.))) * (.9 + .2 * fbm(p.xz * 5.)); }
    else if (H.m == 4) { metal = true; rough = .26; }
    else if (H.m == 5) alb = vec3(.80, .76, .68);
    else if (H.m == 6) { // the print: a red arch on indigo
      vec2 q = H.l.xy; float d = length(vec2(q.x, max(q.y - .02, 0.))); bool in1 = q.y > -.21 && d < .13, in2 = q.y > -.21 && d < .085; alb = in2 ? vec3(.66, .47, .20) : in1 ? vec3(.42, .075, .06) : vec3(.10, .155, .22); alb *= .9 + .2 * noise(q * 300.); }
    else alb = H.m == 7 ? vec3(.33, .06, .05) : H.m == 8 ? vec3(.62, .55, .42) : vec3(.10, .15, .19);
    if (metal) { vec3 m = ggx(n, rough), l = reflect(rd, m); if (dot(l, g) <= 0.) break; thr *= vec3(.87, .60, .25); ro = p + g * 1e-3; rd = l; spec = true; continue; }
    float F = coat * (F0 + (1. - F0) * pow(1. - max(dot(-rd, n), 0.), 5.));
    if (rnd() < F) { vec3 m = ggx(n, rough), l = reflect(rd, m); if (dot(l, g) <= 0.) break; ro = p + g * 1e-3; rd = l; spec = true; continue; }
    thr *= alb; ro = p + g * 1.2e-3; Hit S;
    { vec3 l = normalize(SUN + (vec3(rnd(), rnd(), rnd()) - .5) * .022); float c = dot(n, l); if (c > 0. && l.x > 0.) { float t = (XW + .1 - ro.x) / l.x; vec3 w = ro + l * t; if (w.z > W0.z && w.z < W0.z + 1.3 && w.y > .9 && w.y < 2.22 && !trace(ro, l, S)) col += thr * SC * c / PI; } }
    { vec3 q = W0 + WY * rnd() + WZ * rnd() - ro; float d2 = dot(q, q), d = sqrt(d2); vec3 l = q / d; float c = dot(n, l), cl = l.x; if (c > 0. && cl > 0. && (!trace(ro, l, S) || S.t > d)) col += thr * SKY * c * cl * (1.32 * 1.3) / (d2 * PI); }
    rd = cosDir(n); spec = false;
    if (k > 2) { float pp = min(.95, max(thr.x, max(thr.y, thr.z))); if (rnd() > pp) break; thr /= pp; }
  }
  return min(col, vec3(6.));
}
void main() {
  st = uint(gl_FragCoord.x) * 1973u + uint(gl_FragCoord.y) * 9277u + uint(uFrame) * 26699u + 1u; st = st * 747796405u + 2891336453u; rnd(); rnd();
  vec3 acc = vec3(0), cam = vec3(0, 1.4, 3.);
  for (int s = 0; s < 2; s++) { vec2 j = vec2(rnd() + rnd() - 1., rnd() + rnd() - 1.) * .75 + .5, q = (floor(gl_FragCoord.xy) + j) / uRes; vec3 w = vec3((q.x - .5) * 2.1 * uRes.x / uRes.y, q.y * 2.1, 0); acc += shade(cam, normalize(w - cam)); }
  vec4 pv = texelFetch(uPrev, ivec2(gl_FragCoord.xy), 0); o = uFrame == 0 ? vec4(acc, 2.) : pv + vec4(acc, 2.);
}
