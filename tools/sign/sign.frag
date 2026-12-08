#version 300 es
// the old D S D sign, built again: three panel doors on half a log, the letters in white enamel, the Om in brass under an arch
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D uPrev, uTeak, uDark, uD, uS, uOm, uTx; uniform vec2 uRes; uniform int uFrame; uniform vec3 uCam, uAt; uniform float uFov, uArch, uFloor, uTurn, uBare; // uTurn: how far round each door has turned; uBare: the log alone
out vec4 o;
const float PI = 3.14159265, L = 1.66, R = .54, ZC = -.10, ZF = .30, DZ = -.10;
uint st;
float rnd() { st = st * 747796405u + 2891336453u; uint w = ((st >> ((st >> 28u) + 4u)) ^ st) * 277803737u; w = (w >> 22u) ^ w; return float(w) / 4294967296.0; }
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = 0., w = .5; for (int i = 0; i < 5; i++) { a += w * noise(p); p = p * 2.03 + 7.1; w *= .5; } return a; }
// m: 1 wood along y, 2 wood along x, 3 wood along the arch, 4 log top, 5 log end, 6 bark, 7 lacquer, 8 white, 9 black, 10 brass, 11 cream
struct Hit { float t; vec3 n; int m; vec3 l; float id; };
vec3 soft(vec3 n, vec3 l, vec3 h, float b) { // an eased edge catches the light
  vec3 e = h - abs(l), w = clamp(1. - e / b, 0., 1.) * (1. - abs(n)); return normalize(n + sign(l) * w * w * .9);
}
void bx(vec3 ro, vec3 inv, vec3 c, vec3 h, int m, float id, inout Hit H) {
  vec3 a = (c - ro) * inv, b = abs(inv) * h, t0 = a - b, t1 = a + b; float tn = max(max(t0.x, t0.y), t0.z), tf = min(min(t1.x, t1.y), t1.z);
  if (tn > tf || tn < 1e-4 || tn >= H.t) return;
  H.n = -sign(inv) * step(t0.yzx, t0.xyz) * step(t0.zxy, t0.xyz); H.t = tn; H.m = m; H.id = id; H.l = ro + tn / inv - c; H.n = soft(H.n, H.l, h, min(.007, min(h.x, min(h.y, h.z)) * .8));
}
bool near(vec3 ro, vec3 inv, vec3 c, vec3 h, float tmax) { vec3 a = (c - ro) * inv, b = abs(inv) * h, t0 = a - b, t1 = a + b; float tn = max(max(t0.x, t0.y), t0.z), tf = min(min(t1.x, t1.y), t1.z); return tf > max(tn, 0.) && tn < tmax; }
void ring(vec3 ro, vec3 rd, vec3 c, float r0, float r1, float hz, int m, float id, inout Hit H) { // the upper half of one
  for (int s = -1; s < 2; s += 2) { float t = (c.z + float(s) * hz - ro.z) / rd.z; vec3 q = ro + rd * t - c; float l = length(q.xy); if (t > 1e-4 && t < H.t && q.y >= 0. && l >= r0 && l <= r1) { H.t = t; float w1 = clamp(1. - (r1 - l) / .009, 0., 1.), w0 = r0 > 0. ? clamp(1. - (l - r0) / .009, 0., 1.) : 0.; H.n = normalize(vec3(0, 0, s) + vec3(q.xy / l, 0) * (w1 * w1 - w0 * w0) * .9); H.m = m; H.id = id; H.l = q; } }
  vec2 a = ro.xy - c.xy; float A = dot(rd.xy, rd.xy), B = dot(a, rd.xy);
  for (int s = 0; s < 2; s++) { float r = s == 0 ? r1 : r0; if (r <= 0.) continue; float D = B * B - A * (dot(a, a) - r * r); if (D < 0.) continue; float t = (-B + (s == 0 ? -1. : 1.) * sqrt(D)) / A; vec3 q = ro + rd * t - c; if (t > 1e-4 && t < H.t && q.y >= 0. && abs(q.z) <= hz) { H.t = t; H.n = vec3(q.xy / r, 0) * (s == 0 ? 1. : -1.); H.m = m; H.id = id; H.l = q; } }
}
float cut(float d, float z, float h, float r) { vec2 w = vec2(d + r, z - h + r); return min(max(w.x, w.y), 0.) + length(max(w, 0.)) - r; }
vec2 HB(int k) { return k < 2 ? vec2(.32, .52) : k == 2 ? vec2(.26) : vec2(1.5, .16); }
float sd(int k, vec2 p) { vec2 q = p / HB(k) * .5 + .5; return k == 0 ? textureLod(uD, q, 0.).r : k == 1 ? textureLod(uS, q, 0.).r : k == 2 ? textureLod(uOm, q, 0.).r : textureLod(uTx, q, 0.).r; }
float map(int k, vec3 p) { float d = sd(k, p.xy); return k < 2 ? min(cut(d - .026, p.z, .014, .005), cut(d, p.z, .040, .007)) : k == 2 ? cut(d, p.z, .034, .013) : cut(d, p.z, .022, .006); }
void ext(vec3 ro, vec3 rd, vec3 inv, int k, vec3 c, float top, inout Hit H) {
  vec3 h = vec3(HB(k), top * .5), cc = c + vec3(0, 0, top * .5), a = (cc - ro) * inv, b = abs(inv) * h, t0 = a - b, t1 = a + b; float t = max(max(max(t0.x, t0.y), t0.z), 1e-4), tf = min(min(min(t1.x, t1.y), t1.z), H.t); if (t > tf) return;
  for (int i = 0; i < 40; i++) { vec3 p = ro + rd * t - c; float d = map(k, p);
    if (d < 1.5e-4) { const vec2 e = vec2(.0012, 0); H.t = t; H.n = normalize(vec3(map(k, p + e.xyy) - map(k, p - e.xyy), map(k, p + e.yxy) - map(k, p - e.yxy), map(k, p + e.yyx) - map(k, p - e.yyx))); H.l = p; H.id = float(k); H.m = k == 2 ? 10 : k == 3 ? 11 : cut(sd(k, p.xy), p.z, .040, .007) < 8e-4 ? 8 : 9; return; }
    t += max(d * .92, 1e-4); if (t > tf) return; }
}
void log_(vec3 ro, vec3 rd, vec3 inv, inout Hit H) {
  vec3 lo = vec3(-L, -R, ZC - R), hi = vec3(L, 0, ZF), t0 = (lo - ro) * inv, t1 = (hi - ro) * inv, a = min(t0, t1), b = max(t0, t1); float tn = max(max(a.x, a.y), a.z), tf = min(min(b.x, b.y), b.z); if (tn > tf || tf < 1e-4) return;
  vec2 q = ro.yz - vec2(0, ZC); float A = dot(rd.yz, rd.yz), B = dot(q, rd.yz), D = B * B - A * (dot(q, q) - R * R); if (D < 0.) return; float s = sqrt(D), c0 = (-B - s) / A, c1 = (-B + s) / A; if (c0 > tf || c1 < tn) return;
  float t = max(tn, c0); if (t < 1e-4 || t >= H.t || t > min(tf, c1)) return; vec3 p = ro + rd * t; H.t = t; H.l = p; H.id = 50.;
  if (c0 > tn) { H.m = 6; H.n = vec3(0, p.y, p.z - ZC) / R; return; }
  H.n = a.x >= tn ? vec3(-sign(rd.x), 0, 0) : a.y >= tn ? vec3(0, -sign(rd.y), 0) : vec3(0, 0, -sign(rd.z)); H.m = abs(H.n.x) > .5 ? 5 : H.n.y > .5 ? 4 : H.n.z > .5 ? 7 : 6;
  float yb = -sqrt(R * R - (ZF - ZC) * (ZF - ZC)); vec3 e = vec3(L - abs(p.x), H.m == 7 ? min(-p.y, p.y - yb) : -p.y, ZF - p.z), w = clamp(1. - e / .010, 0., 1.); w *= w;
  if (H.m == 7) H.n = normalize(H.n + vec3(sign(p.x) * w.x, (-p.y < .05 ? 1. : -1.) * w.y, 0) * .9); if (H.m == 4) H.n = normalize(H.n + vec3(sign(p.x) * w.x, 0, w.z) * .9); if (H.m == 5) H.n = normalize(H.n + vec3(0, w.y, w.z) * .9);
}
const float X = .99; // from one door to the next
vec3 turn(vec3 v, float a) { float c = cos(a), s = sin(a); return vec3(v.x * c + v.z * s, v.y, v.z * c - v.x * s); }
bool trace(vec3 wo, vec3 wd, out Hit H) {
  vec3 ro = wo, rd = wd;
  H.t = 1e9; H.m = -1; vec3 i = 1. / rd;
  log_(ro, rd, i, H);
  if (near(ro, i, vec3(0, -.18, ZF + .02), vec3(1.5, .18, .03), H.t)) ext(ro, rd, i, 3, vec3(0, -.181, ZF), .024, H);
  if (uBare > 0.) return H.m >= 0;
  for (int k = -1; k < 2; k++) {
    float was = H.t; vec3 ax = vec3(float(k) * X, 0, DZ); ro = turn(wo - ax, -uTurn) + ax; rd = turn(wd, -uTurn); i = 1. / rd;
    float x = float(k) * X, s = float(k + 1) * 11.; if (!near(ro, i, vec3(x, k == 0 ? .97 : .66, DZ), vec3(.441, k == 0 ? .971 : .661, .075), H.t)) continue;
    vec3 c = vec3(x, .66, DZ);
    bx(ro, i, c, vec3(.34, .55, .026), 1, s + 1., H);
    bx(ro, i, c + vec3(-.3975, 0, 0), vec3(.0425, .66, .055), 1, s + 2., H); bx(ro, i, c + vec3(.3975, 0, 0), vec3(.0425, .66, .055), 1, s + 3., H);
    bx(ro, i, c + vec3(0, -.6125, 0), vec3(.355, .0475, .0545), 2, s + 4., H); bx(ro, i, c + vec3(0, .6125, 0), vec3(.355, .0475, .0545), 2, s + 5., H);
    bx(ro, i, c + vec3(-.321, 0, 0), vec3(.006, .533, .034), 1, s + 6.3, H); bx(ro, i, c + vec3(.321, 0, 0), vec3(.006, .533, .034), 1, s + 7.3, H); bx(ro, i, c + vec3(0, -.531, 0), vec3(.327, .006, .034), 2, s + 8.3, H); bx(ro, i, c + vec3(0, .531, 0), vec3(.327, .006, .034), 2, s + 9.3, H); bx(ro, i, c + vec3(-.340, 0, 0), vec3(.015, .565, .041), 1, s + 6., H); bx(ro, i, c + vec3(.340, 0, 0), vec3(.015, .565, .041), 1, s + 7., H); bx(ro, i, c + vec3(0, -.550, 0), vec3(.325, .015, .041), 2, s + 8., H); bx(ro, i, c + vec3(0, .550, 0), vec3(.325, .015, .041), 2, s + 9., H);
    ext(ro, rd, i, k == 0 ? 1 : 0, vec3(x + (k == 0 ? 0. : .0), .66, DZ + .026), .042, H);
    if (H.t < was) H.n = turn(H.n, uTurn);
  }
  float was = H.t; vec3 ax = vec3(0, 0, DZ); ro = turn(wo - ax, -uTurn) + ax; rd = turn(wd, -uTurn); i = 1. / rd;
  if (uArch > 0. && near(ro, i, vec3(0, 1.62, DZ), vec3(.441, .31, .075), H.t)) {
    float y = 1.32, yc = y + .14; vec3 c = vec3(0, yc, DZ);
    bx(ro, i, vec3(-.3975, y + .07, DZ), vec3(.0425, .07, .055), 1, 41., H); bx(ro, i, vec3(.3975, y + .07, DZ), vec3(.0425, .07, .055), 1, 42., H);
    bx(ro, i, vec3(-.340, y + .07, DZ), vec3(.015, .07, .041), 1, 43., H); bx(ro, i, vec3(.340, y + .07, DZ), vec3(.015, .07, .041), 1, 44., H); bx(ro, i, vec3(0, y + .015, DZ), vec3(.325, .015, .041), 2, 45., H);
    bx(ro, i, vec3(0, y + .11, DZ), vec3(.33, .11, .0258), 1, 46., H); ring(ro, rd, c, 0., .34, .026, 1, 46., H);
    ring(ro, rd, c, .313, .325, .034, 3, 47.2, H); bx(ro, i, vec3(-.321, y + .07, DZ), vec3(.006, .07, .034), 1, 43.3, H); bx(ro, i, vec3(.321, y + .07, DZ), vec3(.006, .07, .034), 1, 44.3, H); bx(ro, i, vec3(0, y + .036, DZ), vec3(.327, .006, .034), 2, 45.3, H); ring(ro, rd, c, .325, .355, .041, 3, 47., H); ring(ro, rd, c, .355, .44, .055, 3, 48., H);
    ext(ro, rd, i, 2, vec3(.004, 1.574, DZ + .026), .036, H);
  }
  if (H.t < was) H.n = turn(H.n, uTurn);
  return H.m >= 0;
}
vec3 cosDir(vec3 n) { float a = 2. * PI * rnd(), z = 2. * rnd() - 1., r = sqrt(max(0., 1. - z * z)); return normalize(n + vec3(r * cos(a), r * sin(a), z) * .9995); }
vec3 ggx(vec3 n, float r) { float a = r * r, u = rnd(), v = rnd(), c = sqrt((1. - u) / (1. + (a * a - 1.) * u)), s = sqrt(1. - c * c), f = 2. * PI * v; vec3 t = normalize(abs(n.y) < .9 ? cross(n, vec3(0, 1, 0)) : cross(n, vec3(1, 0, 0))), b = cross(n, t); return normalize(t * s * cos(f) + b * s * sin(f) + n * c); }
vec3 env(vec3 d) { // a plain bright room: a large soft light over the left shoulder, a smaller one to the right
  vec3 c = mix(vec3(.20, .18, .16), vec3(.62, .63, .65), smoothstep(-.4, .8, d.y));
  c += vec3(8.2, 7.8, 7.2) * smoothstep(.80, .93, dot(d, normalize(vec3(-.60, .70, .80)))); c += vec3(1.5, 1.55, 1.7) * smoothstep(.90, .97, dot(d, normalize(vec3(.95, .30, .35)))); return c;
}
vec3 wood(sampler2D s, float cr, float al, float id, float wide) { vec3 c = pow(textureLod(s, vec2(cr / .78 + .5 + (fract(id * .618) - .5) * wide, al / 1.6 + .5 + (fract(id * .377) - .5) * .28), 0.).rgb, vec3(2.2)); return c * pow(dot(c, vec3(.3, .6, .1)) / .23, .55); }
const vec3 FR = vec3(.33, .37, .44), FD = vec3(.42, .46, .52);
vec3 shade(vec3 ro, vec3 rd, out float hit) {
  vec3 col = vec3(0), thr = vec3(1); Hit H; hit = 0.;
  for (int k = 0; k < 6; k++) {
    if (!trace(ro, rd, H)) {
      if (k > 0) col += thr * env(rd);
      else if (uFloor > 0. && rd.y < -1e-3) { vec3 p = ro + rd * ((-R - ro.y) / rd.y); if (length(p.xz) < 9.) { vec3 d = cosDir(vec3(0, 1, 0)); if (trace(p + vec3(0, 1e-3, 0), d, H)) hit = min(dot(env(d), vec3(.3, .6, .1)) / 1.05, 3.) * uFloor; } }
      break; }
    hit = 1.; vec3 p = ro + rd * H.t, n = H.n, l = H.l; vec3 alb = vec3(.6); float rough = .36, coat = 1.;
    if (H.m == 1) { bool fd = H.id == 46. || (H.id < 40. && mod(H.id, 11.) == 1.); alb = H.id == 46. ? wood(uTeak, turn(p - vec3(0, 0, DZ), -uTurn).x, p.y - 1.2, 12., .2) * FD : wood(uTeak, l.x + l.z, l.y, H.id, fd ? .22 : .74) * (fd ? FD : FR); }
    else if (H.m == 2) alb = wood(uTeak, l.y + l.z, l.x, H.id, .74) * FR;
    else if (H.m == 3) { float a = atan(l.x, l.y), r = length(l.xy), sg = floor((a / PI + .5) * 5.), f = fract((a / PI + .5) * 5.); alb = wood(uTeak, r + l.z, a * .4, H.id + sg * 3.1, .5) * FR; float j = min(f, 1. - f); if (H.id > 47.5 && j < .004) alb *= .45; }
    else if (H.m == 4) alb = wood(uTeak, l.z + .17, l.x * .5, 5.3, .05) * vec3(.50, .55, .62);
    else if (H.m == 5) { // growth rings, out from a pith that is never quite in the middle
      vec2 q = vec2(l.z - ZC - .03, l.y + .10); float a = atan(q.y, q.x), r = length(q * vec2(1., 1.06)); r += .020 * (fbm(vec2(a * 1.6, r * 2.)) - .5) + .012 * sin(a * 2. + 1.) * r * 2. + .004 * (noise(q * 60.) - .5);
      float w = r * 25. + 1.4 * noise(vec2(r * 7., 2.)), f = fract(w), late = smoothstep(.45, .93, f) * (1. - smoothstep(.95, 1., f)), v = hash(vec2(floor(w), 3.));
      alb = mix(vec3(.290, .140, .052), vec3(.095, .038, .014), late * (.5 + .5 * v)); alb *= mix(1.1, .80, smoothstep(.05, .5, r)) * (.86 + .28 * fbm(q * 9.)) * (.90 + .20 * noise(vec2(a * 210., r * 8.))) * (.88 + .24 * noise(q * 420.));
      alb = mix(alb, vec3(.12, .052, .022), smoothstep(.030, .006, r));
      for (int c = 0; c < 5; c++) { float ca = -2.95 + float(c) * .62 + .25 * hash(vec2(c, 9.)), da = abs(a - ca + .05 * (noise(vec2(r * 16., c)) - .5)) * r, ln = .20 + .26 * hash(vec2(c, 5.)); alb *= 1. - .72 * smoothstep(.0042 * smoothstep(0., .12, ln - r), 0., da) * step(.02, r) * step(r, ln); }
      float rr = length(vec2(l.z - ZC, l.y)); alb = mix(alb, vec3(.42, .27, .13) * (.8 + .3 * noise(q * 90.)), smoothstep(R - .075, R - .055, rr + .012 * noise(q * 22.)) * .55); alb = mix(alb, vec3(.085, .045, .025) * (.6 + .9 * noise(q * 70.)), smoothstep(R - .030, R - .022, rr + .010 * noise(vec2(a * 26., 1.)))); rough = .6; coat = .5; }
    else if (H.m == 6) { vec2 q = vec2(l.x * 3., atan(l.y, l.z - ZC) * 5.); float f = fbm(q * vec2(1.4, 6.)); alb = mix(vec3(.045, .022, .012), vec3(.15, .08, .042), f); coat = 0.; n = normalize(n + (vec3(noise(q * 20.), noise(q * 20. + 9.), noise(q * 20. + 4.)) - .5) * .5); }
    else if (H.m == 7) { alb = vec3(.0105, .0100, .0095); rough = .22; }
    else if (H.m == 8) { alb = vec3(.95, .925, .86); rough = .24; }
    else if (H.m == 9) { alb = vec3(.011, .010, .010); rough = .25; }
    else if (H.m == 11) { alb = vec3(.95, .925, .86); rough = .28; }
    if (H.m < 5) { float g = dot(alb, vec3(.3, .6, .1)); alb = mix(vec3(g), alb, .90); }
    if (H.m == 10) { vec3 m = ggx(n, .30), r = reflect(rd, m); if (dot(r, n) <= 0.) break; thr *= vec3(1., .70, .29); ro = p + n * 1e-3; rd = r; continue; }
    float F = coat * (.04 + .96 * pow(1. - max(dot(-rd, n), 0.), 5.));
    if (rnd() < F) { vec3 m = ggx(n, rough), r = reflect(rd, m); if (dot(r, n) <= 0.) break; ro = p + n * 1e-3; rd = r; continue; }
    thr *= alb; ro = p + n * 1.2e-3; rd = cosDir(n);
  }
  return min(col, vec3(5.));
}
void main() {
  st = uint(gl_FragCoord.x) * 1973u + uint(gl_FragCoord.y) * 9277u + uint(uFrame) * 26699u + 1u; st = st * 747796405u + 2891336453u; rnd(); rnd();
  vec3 f = normalize(uAt - uCam), r = normalize(cross(f, vec3(0, 1, 0))), u = cross(r, f); vec4 acc = vec4(0);
  for (int s = 0; s < 2; s++) { vec2 j = vec2(rnd() + rnd() - 1., rnd() + rnd() - 1.) * .75 + .5, q = ((floor(gl_FragCoord.xy) + j) * 2. - uRes) / uRes.x * uFov; float h; vec3 c = shade(uCam, normalize(f + r * q.x + u * q.y), h); acc += vec4(c * h, h); }
  vec4 pv = texelFetch(uPrev, ivec2(gl_FragCoord.xy), 0); o = uFrame == 0 ? acc : pv + acc;
}
