#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
uniform sampler2D uPrev, uWood, uView, uFloor; uniform vec2 uRes; uniform int uFrame; uniform float uOpen, uTilt, uTurn; // degrees
uniform vec3 uCam; uniform vec3 uLens; uniform float uYaw; uniform vec3 uWall; uniform vec3 uLamp; uniform float uSky; uniform vec4 uAim; // where the view sits behind the window
uniform int uN; uniform vec4 uA[64]; uniform vec4 uB[64]; // static boxes: centre+material, half+grain
uniform int uM; uniform vec4 uC[32]; uniform vec4 uD[32]; // sash boxes
out vec4 o;
const float PI = 3.14159265;
uint st;
float rnd() { st = st * 747796405u + 2891336453u; uint w = ((st >> ((st >> 28u) + 4u)) ^ st) * 277803737u; w = (w >> 22u) ^ w; return float(w) / 4294967296.0; }
float hash(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float noise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { float a = 0., w = .5; for (int i = 0; i < 5; i++) { a += w * noise(p); p = p * 2.03 + 7.1; w *= .5; } return a; }

struct Hit { float t; vec3 n; vec3 p; vec3 h; int m; float g; int grp; float id; vec3 ln; };
bool box(vec3 ro, vec3 inv, vec3 c, vec3 h, inout float best, out vec3 n) {
  vec3 a = (c - ro) * inv, b = abs(inv) * h, t0 = a - b, t1 = a + b; float tn = max(max(t0.x, t0.y), t0.z), tf = min(min(t1.x, t1.y), t1.z);
  if (tn > tf || tn < 1e-4 || tn >= best) return false;
  n = -sign(inv) * step(t0.yzx, t0.xyz) * step(t0.zxy, t0.xyz); best = tn; return true;
}
float capsule(vec3 ro, vec3 rd, vec3 pa, vec3 pb, float r) {
  vec3 ba = pb - pa, oa = ro - pa; float baba = dot(ba, ba), bard = dot(ba, rd), baoa = dot(ba, oa), rdoa = dot(rd, oa), oaoa = dot(oa, oa);
  float a = baba - bard * bard, b = baba * rdoa - baoa * bard, c = baba * oaoa - baoa * baoa - r * r * baba, h = b * b - a * c;
  if (h >= 0.) { float t = (-b - sqrt(h)) / a, y = baoa + t * bard; if (y > 0. && y < baba) return t; vec3 oc = y <= 0. ? oa : ro - pb; b = dot(rd, oc); c = dot(oc, oc) - r * r; h = b * b - c; if (h > 0.) return -b - sqrt(h); }
  return -1.;
}
// sash space: hinge or sill axis
const vec3 PIV = vec3(-.592, .918, .056);
mat3 gR; // world from sash
vec3 toS(vec3 p) { return transpose(gR) * (p - PIV) + PIV; } vec3 toSd(vec3 d) { return transpose(gR) * d; }
const vec3 HND = vec3(.538, 1.545, .056); // handle on the free stile
mat3 gH;

bool trace(vec3 ro, vec3 rd, out Hit h, bool glass) {
  h.t = 1e9; bool any = false; vec3 inv = 1. / rd, n; float b = 1e9;
  for (int i = 0; i < uN; i++) if (box(ro, inv, uA[i].xyz, uB[i].xyz, b, n)) { h.t = b; h.n = n; h.ln = n; h.m = int(uA[i].w); h.g = uB[i].w; h.p = ro + rd * b - uA[i].xyz; h.h = uB[i].xyz; h.grp = 0; h.id = float(i); any = true; }
  vec3 so = toS(ro), sd = toSd(rd), si = 1. / sd;
  float bb = b; vec3 nn; bool inside = all(lessThan(abs(so - vec3(0, 1.55, .06)), vec3(.62, .68, .16)));
  if (inside || box(so, si, vec3(0, 1.55, .06), vec3(.62, .68, .16), bb, nn)) {
    for (int i = 0; i < uM; i++) { int m = int(uC[i].w); if (m == 3 && !glass) continue; if (box(so, si, uC[i].xyz, uD[i].xyz, b, n)) { h.t = b; h.ln = n; h.n = gR * n; h.m = m; h.g = uD[i].w; h.p = so + sd * b - uC[i].xyz; h.h = uD[i].xyz; h.grp = 1; h.id = float(i) + 40.; any = true; } }
    // handle
    vec3 ho = transpose(gH) * (so - HND), hd = transpose(gH) * sd; float t;
    t = capsule(ho, hd, vec3(0, 0, .005), vec3(0, 0, .056), .0115); if (t > 1e-4 && t < b) { b = t; vec3 q = ho + hd * t; h.ln = normalize(q - vec3(0, 0, clamp(q.z, .005, .056))); h.n = gR * (gH * h.ln); h.t = b; h.m = 5; h.grp = 2; any = true; }
    t = capsule(ho, hd, vec3(0, 0, .056), vec3(0, -.138, .060), .0108); if (t > 1e-4 && t < b) { b = t; vec3 q = ho + hd * t; vec3 ax = vec3(0, -.138, .004); float k = clamp(dot(q - vec3(0, 0, .056), ax) / dot(ax, ax), 0., 1.); h.ln = normalize(q - vec3(0, 0, .056) - ax * k); h.n = gR * (gH * h.ln); h.t = b; h.m = 5; h.grp = 2; any = true; }
    t = capsule(so - HND, sd, vec3(0, -.030, .002), vec3(0, .030, .002), .019); if (t > 1e-4 && t < b) { b = t; vec3 q = so - HND + sd * t; h.ln = normalize(vec3(q.xy - vec2(0, clamp(q.y, -.030, .030)), (q.z - .002) * 2.2)); h.n = gR * h.ln; h.t = b; h.m = 5; h.grp = 2; any = true; }
  }
  return any;
}
vec3 view(vec3 d) { // the sunset, fixed to the camera's own sight of the window
  if (d.z > -.02) return vec3(.10, .12, .2) * .5;
  float yaw = atan(-d.x, -d.z), pit = d.y / length(d.xz);
  vec2 uv = vec2(uAim.x - yaw * uAim.y, uAim.z + pit * uAim.w); if (uv.y > 1.) uv.y = 2. - uv.y;
  vec2 q = clamp(uv, vec2(.004), vec2(.996)); vec3 c = pow(textureLod(uView, vec2(q.x, 1. - q.y), 0.).rgb, vec3(2.2));
  float lum = dot(c, vec3(.3, .6, .1)); return c * (1.25 + 2.6 * smoothstep(.45, .95, lum));
}
vec3 cosDir(vec3 n) { float a = 2. * PI * rnd(), z = 2. * rnd() - 1.; float r = sqrt(max(0., 1. - z * z)); return normalize(n + vec3(r * cos(a), r * sin(a), z) * .9995); }
vec3 ggx(vec3 n, float r) { float a = r * r, u = rnd(), v = rnd(), c = sqrt((1. - u) / (1. + (a * a - 1.) * u)), s = sqrt(1. - c * c), f = 2. * PI * v; vec3 t = normalize(abs(n.y) < .9 ? cross(n, vec3(0, 1, 0)) : cross(n, vec3(1, 0, 0))), b = cross(n, t); return normalize(t * s * cos(f) + b * s * sin(f) + n * c); }
// the opening, as a light
const vec3 O0 = vec3(-.58, .92, -.12), OX = vec3(1.16, 0, 0), OY = vec3(0, 1.26, 0);
// the lamp: a soft ceiling panel behind the camera
const vec3 L0 = vec3(.4, 2.93, 1.7), LX = vec3(2.2, 0, 0), LZ = vec3(0, 0, 1.8);
bool clear(vec3 p, vec3 d, float far) { Hit h; return !trace(p, d, h, false) || h.t > far - 1e-3; }

vec3 shade(vec3 ro, vec3 rd) {
  vec3 col = vec3(0), thr = vec3(1); bool spec = true, soft = false; Hit h;
  for (int k = 0; k < 8; k++) {
    if (!trace(ro, rd, h, true)) { vec3 v = view(rd); if (soft) v = min(v, vec3(.9)); if (spec) col += thr * v * uSky; break; }
    vec3 pos = ro + rd * h.t, n = h.n, g = n; if (dot(g, rd) > 0.) g = -g;
    if (h.m == 0 && pos.z < -.105) { col += thr * (g.y < -.5 ? vec3(.085, .062, .050) : g.y > .5 ? vec3(.050, .052, .060) : vec3(.065, .050, .044)); break; } // the wall outside, in the dusk
    if (h.m == 4) { if (spec) col += thr * uLamp * step(g.y, 0.); break; }
    if (h.m == 3) { // glass
      float c = abs(dot(rd, n)), F = .04 + .96 * pow(1. - c, 5.); F = 2. * F / (1. + F);
      if (abs(h.ln.z) > .5 && rnd() < F) { ro = pos + g * 1e-3; rd = reflect(rd, n); } else { ro = pos + rd * 1e-3; thr *= vec3(.965, .985, .975); }
      continue;
    }
    vec3 alb = vec3(.5); float F0 = .04, ro_ = .32; bool metal = false; float coat = 1.;
    if (h.m == 0) { // plaster, indigo wash, brushed on
      vec2 q = (pos.xy + pos.zz * .7) * 1.; float f = fbm(q * 2.1), f2 = fbm(q * vec2(9., 7.) + 3.), f3 = fbm(q * 60.);
      alb = uWall * (.62 + .70 * f) * (.86 + .28 * f2) * (.95 + .1 * f3); coat = 0.;
      float e = .004; vec2 gr = vec2(fbm((q + vec2(e, 0)) * 34.) - fbm((q - vec2(e, 0)) * 34.), fbm((q + vec2(0, e)) * 34.) - fbm((q - vec2(0, e)) * 34.));
      vec3 tx = abs(g.y) > .5 ? vec3(1, 0, 0) : normalize(cross(vec3(0, 1, 0), g)), ty = cross(g, tx); n = normalize(g - (tx * gr.x + ty * gr.y) * .22);
      if (pos.x > 2.9 || pos.x < -6.9 || pos.z > 4. || pos.y > 4.) alb = vec3(.62, .58, .52);
    } else if (h.m == 1) { // timber
      vec3 p = h.p; int ax = h.g < .5 ? 0 : h.g < 1.5 ? 1 : 2; float along = ax == 0 ? p.x : ax == 1 ? p.y : p.z;
      vec3 an = abs(h.ln); float cross_ = ax == 0 ? (an.y > .5 ? p.z : p.y) : ax == 1 ? (an.x > .5 ? p.z : p.x) : (an.x > .5 ? p.y : p.x);
      bool end = ax == 0 ? an.x > .5 : ax == 1 ? an.y > .5 : an.z > .5; float sd = h.id * 17.31 + (h.grp == 1 ? 4.7 : 0.);
      vec2 uv = vec2((cross_ + (an.z > .5 ? 0. : .09)) / .40 + fract(sd * .618), along / 1.22 + fract(sd * .377));
      alb = pow(textureLod(uWood, uv, .3).rgb, vec3(2.2)) * vec3(1.0, 1.0, 1.0) * (.86 + .28 * fract(sd * .71)); alb = mix(vec3(dot(alb, vec3(.36, .52, .12))), alb, .80) * vec3(.80, .83, .90); if (end) alb *= .42;
      vec3 q = max(abs(p) - (h.h - .0032), 0.) * sign(p); if (dot(q, q) > 0.) { vec3 bn = normalize(q); bn = dot(bn, h.ln) < .1 ? h.ln : bn; n = h.grp == 1 ? gR * bn : bn; }
      float lum = dot(alb, vec3(.33)); ro_ = .30 + .12 * (1. - smoothstep(.05, .3, lum)); coat = .9;
      if (dot(n, rd) > -.02) n = g;
    } else if (h.m == 2) { vec2 q = pos.xz; alb = pow(textureLod(uFloor, vec2(q.x / .5, q.y / 1.6), 0.).rgb, vec3(2.2)) * .5; ro_ = .28; }
    else if (h.m == 5) { metal = true; ro_ = .24; }
    else if (h.m == 6) { alb = vec3(.02); ro_ = .5; } // gasket
    if (dot(n, g) < 0.) n = g;
    vec3 v = -rd; float c = max(dot(n, v), .001);
    if (metal) { vec3 m = ggx(n, ro_), l = reflect(rd, m); if (dot(l, g) <= 0.) break; thr *= mix(vec3(.90, .66, .30), vec3(1), pow(1. - max(dot(m, v), 0.), 5.)) * .95; ro = pos + g * 1e-3; rd = l; spec = true; continue; }
    float F = (F0 + (1. - F0) * pow(1. - c, 5.)) * coat;
    if (rnd() < F) { vec3 m = ggx(n, ro_), l = reflect(rd, m); if (dot(l, g) <= 0.) break; ro = pos + g * 1e-3; rd = l; spec = true; soft = true; continue; }
    thr *= alb; ro = pos + g * 1.2e-3;
    bool near = ro.z < O0.z + .07; // too close to the opening to aim at it: let the bounce find the sky
    if (!near) { // straight to the opening
      vec3 q = O0 + OX * rnd() + OY * rnd() - ro; float d2 = dot(q, q), d = sqrt(d2); vec3 l = q / d; float cn = dot(n, l), cl = -l.z;
      if (cn > 0. && cl > 0. && dot(g, l) > 0. && clear(ro, l, 1e6)) col += thr * view(l) * uSky * cn * cl * (1.16 * 1.26) / (d2 * PI) * .93;
    }
    { vec3 q = L0 + LX * rnd() + LZ * rnd() - ro; float d2 = dot(q, q), d = sqrt(d2); vec3 l = q / d; float cn = dot(n, l), cl = l.y;
      if (cn > 0. && cl > 0. && dot(g, l) > 0. && clear(ro, l, d - .05)) col += thr * uLamp * cn * cl * (2.2 * 1.8) / (d2 * PI); }
    rd = cosDir(n); if (dot(rd, g) <= 0.) break; spec = near; soft = true;
    if (k > 2) { float p = min(.95, max(thr.x, max(thr.y, thr.z))); if (rnd() > p) break; thr /= p; }
  }
  return min(col, vec3(4.));
}
mat3 rotY(float a) { float c = cos(a), s = sin(a); return mat3(c, 0, -s, 0, 1, 0, s, 0, c); }
mat3 rotX(float a) { float c = cos(a), s = sin(a); return mat3(1, 0, 0, 0, c, s, 0, -s, c); }
mat3 rotZ(float a) { float c = cos(a), s = sin(a); return mat3(c, s, 0, -s, c, 0, 0, 0, 1); }
void main() {
  st = uint(gl_FragCoord.x) * 1973u + uint(gl_FragCoord.y) * 9277u + uint(uFrame) * 26699u + 1u; st = st * 747796405u + 2891336453u; rnd(); rnd();
  gR = uOpen > .001 ? rotY(radians(-uOpen)) : rotX(radians(uTilt)); gH = rotZ(radians(uTurn));
  vec3 fw = vec3(-sin(uYaw), 0, -cos(uYaw)), rt = vec3(cos(uYaw), 0, -sin(uYaw)), up = vec3(0, 1, 0); vec3 acc = vec3(0);
  for (int s = 0; s < 2; s++) {
    vec2 j = vec2(rnd() + rnd() - 1., rnd() + rnd() - 1.) * .75 + .5; vec2 q = (floor(gl_FragCoord.xy) + j) / uRes * 2. - 1.; q.y += uLens.y; q.x = (q.x - uLens.z) * uRes.x / uRes.y;
    vec3 rd = normalize(fw + (rt * q.x + up * q.y) * uLens.x); acc += shade(uCam, rd);
  }
  vec4 pv = texelFetch(uPrev, ivec2(gl_FragCoord.xy), 0); o = uFrame == 0 ? vec4(acc, 2.) : pv + vec4(acc, 2.);
}
