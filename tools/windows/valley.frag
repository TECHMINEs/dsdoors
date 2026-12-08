#version 300 es
// what all six windows look out on: a valley in the hills, first thing in the morning. One wide picture, seen all the way round.
precision highp float; precision highp int;
uniform sampler2D uPrev; uniform vec2 uRes; uniform int uFrame;
out vec4 o;
uint st;
float rnd() { st = st * 747796405u + 2891336453u; uint w = ((st >> ((st >> 28u) + 4u)) ^ st) * 277803737u; w = (w >> 22u) ^ w; return float(w) / 4294967296.0; }
float h21(vec2 p) { uvec2 q = uvec2(ivec2(p) + 32768); uint n = q.x * 1597334677u ^ q.y * 3812015801u; n = (n ^ (n >> 15u)) * 2246822519u; n ^= n >> 13u; return float(n & 0xffffffu) / 16777215.; }
vec3 nd(vec2 x) { vec2 p = floor(x), f = fract(x), u = f * f * f * (f * (f * 6. - 15.) + 10.), du = 30. * f * f * (f * (f - 2.) + 1.); float a = h21(p), b = h21(p + vec2(1, 0)), c = h21(p + vec2(0, 1)), d = h21(p + vec2(1, 1));
  return vec3(a + (b - a) * u.x + (c - a) * u.y + (a - b - c + d) * u.x * u.y, du * (vec2(b - a, c - a) + (a - b - c + d) * u.yx)); }
const mat2 M = mat2(.8, -.6, .6, .8);
float fbm(vec2 p, int n) { float a = 0., w = .5; for (int i = 0; i < n; i++) { a += w * nd(p).x; p = M * p * 2.02; w *= .5; } return a; }
float worn(vec2 p, int n) { float a = 0., b = 1.; vec2 d = vec2(0); for (int i = 0; i < n; i++) { vec3 k = nd(p); d += k.yz; a += b * k.x / (1. + dot(d, d)); b *= .5; p = M * p * 2.; } return a; }
float crest(vec2 p, int n) { float a = 0., w = .5, g = 1.; for (int i = 0; i < n; i++) { float k = 1. - abs(2. * nd(p).x - 1.); k *= k; a += w * k * g; g = clamp(k * 1.6, 0., 1.); p = M * p * 2.03 + 3.1; w *= .5; } return a; }
float bank(vec2 p) { return 2.05 + 1.25 * fbm(p * .55 + 4., 4); }
float ground(vec2 p, int n) {
  float r = length(p), s = r - bank(p), hh = -.05 + .085 * smoothstep(-.1, .9, s);
  hh += smoothstep(.2, 6., s) * .60 * pow(worn(p * .34 + 11.3, n), 1.25);
  if (r > 5.) hh += smoothstep(5., 12., r) * .80 * crest(p * .17 + 2.7, n);
  if (r > 12.) hh += smoothstep(12., 24., r) * (1.35 + 2.75 * pow(crest(p * .082 + vec2(1.3, 5.2), min(n + 3, 11)), 1.15) + .30 * worn(p * .9 + 3., n));
  return hh;
}
float wooded(vec2 p) { return smoothstep(.44, .56, fbm(p * .9 + 20., 4) + .10 * smoothstep(.5, 3., length(p) - bank(p))); }
float pines(vec2 p, float wd, out float id) { // conical trees, two layers of cells
  float t = 0.; id = 0.; if (wd < .02) return 0.;
  for (int k = 0; k < 2; k++) { vec2 q = p * (k == 0 ? 27. : 41.) + float(k) * 17.3, c = floor(q); for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { vec2 g = c + vec2(i, j); float a = h21(g + float(k) * 91.); if (a > wd * .92) continue; vec2 w = g + .5 + (vec2(h21(g + 3.7), h21(g + 9.1)) - .5) * .8; float R = .34 + .22 * h21(g + 5.5), d = length(q - w) / R; if (d < 1.) { float z = (1. - pow(d, .82)) * (.024 + .022 * h21(g + 7.7)) * (k == 0 ? 1. : .72); if (z > t) { t = z; id = h21(g + 1.3) + .001; } } } }
  return t;
}
const vec3 SUN = normalize(vec3(-.72, .40, -.20));
vec3 sky(vec3 rd) {
  float y = max(rd.y, 0.), s = max(dot(rd, SUN), 0.); vec3 c = mix(vec3(1.10, .86, .66), vec3(.44, .66, .98), smoothstep(-.01, .14, y)); c = mix(c, vec3(.085, .27, .72), smoothstep(.10, .30, y)); c += vec3(1., .66, .34) * (.16 * pow(s, 5.));
  vec2 p = rd.xz / (y + .07); float f = fbm(p * vec2(.42, .9) + vec2(3.2, 8.4) + .8 * fbm(p * .6, 4), 7), m = smoothstep(.50, .86, f) * smoothstep(.03, .14, y); float lit = clamp((f - fbm(p * vec2(.42, .9) + vec2(3.2, 8.4) + SUN.xz * .16 + .8 * fbm(p * .6, 4), 5)) * 2.2 + .62, 0., 1.);
  return mix(c, mix(vec3(.74, .77, .86), vec3(1.30, 1.10, .94), lit), m * .85);
}
vec3 air(vec3 c, float t, vec3 ro, vec3 rd) {
  float s = pow(max(dot(rd, SUN), 0.), 4.), y = rd.y + 1e-4, a = 1. - exp(-pow(t * .0225, 1.35)), m = .030 / 2.6 * exp(-max(ro.y, 0.) * 2.6) * (1. - exp(-t * y * 2.6)) / y; m = 1. - exp(-max(m, 0.));
  vec3 f = mix(vec3(.42, .58, .86), vec3(.98, .82, .66), clamp(.16 + s, 0., 1.)); c = mix(c, f, clamp(a, 0., .93)); return mix(c, mix(vec3(.86, .88, .92), vec3(1.08, .92, .76), .35 + .65 * s), clamp(m, 0., .7) * .8);
}
float march(vec3 ro, vec3 rd, float t0, float far, int steps, int oct, bool trees, out float id) {
  float t = t0, pt = t0; id = 0.; for (int i = 0; i < steps; i++) { vec3 p = ro + rd * t; if (p.y > 9. && rd.y > 0.) return -1.; float g = ground(p.xz, oct), d = p.y - g, k = 0.;
    if (trees && d < .07 && t < 13.) { float e; k = pines(p.xz, wooded(p.xz) * smoothstep(.012, .05, g) * (1. - smoothstep(.70, 1.0, g)), e); d -= k; id = k > 0. ? e : 0.; }
    if (d < .00028 * t) return t; pt = t; t += max(d * (trees && d < .07 ? .30 : .42), .00035 * t + .0003); if (t > far) return -1.; } return t < far && t > 12. ? t : -1.; }
vec3 land(vec3 ro, vec3 rd, float t, float id, bool fine) {
  vec3 p = ro + rd * t; float e = .0012 * t; int n = fine ? 9 : 7; float g = ground(p.xz, n); vec3 nor = normalize(vec3(ground(p.xz - vec2(e, 0), n) - ground(p.xz + vec2(e, 0), n), 2. * e, ground(p.xz - vec2(0, e), n) - ground(p.xz + vec2(0, e), n)));
  float wd = wooded(p.xz) * smoothstep(.012, .05, g) * (1. - smoothstep(.70, 1.0, g)), n1 = fbm(p.xz * 2.3, 5), n2 = fbm(p.xz * 14., 4), far = smoothstep(9., 13., t); vec3 up = nor;
  vec3 grass = mix(vec3(.105, .150, .030), vec3(.21, .20, .055), smoothstep(.35, .7, n1)) * (.72 + .55 * n2), wood = mix(vec3(.016, .042, .022), vec3(.050, .082, .026), n2), rock = mix(vec3(.17, .16, .155), vec3(.27, .25, .23), n2);
  vec3 c = mix(grass, wood, wd * (.35 + .65 * far)); if (id > 0.) { float a = fract(id * 7.31); c = mix(vec3(.014, .040, .020), vec3(.046, .082, .024), a); if (id > .965) c = vec3(.17, .115, .025); float q = .004; float i2; vec3 tn = normalize(vec3(pines(p.xz - vec2(q, 0), wd, i2) - pines(p.xz + vec2(q, 0), wd, i2), 2. * q, pines(p.xz - vec2(0, q), wd, i2) - pines(p.xz + vec2(0, q), wd, i2))); nor = normalize(nor * .35 + tn); c *= .62 + 18. * clamp(p.y - g, 0., .04); }
  if (id <= 0.) { c = mix(c, mix(grass * .8 + .03, rock, .6), smoothstep(1.0, 1.5, g + .25 * (n1 - .5))); c = mix(c, rock, smoothstep(.82, .62, up.y) * smoothstep(.3, 1.0, g)); c = mix(c, rock * .9, smoothstep(1.4, 2.0, g + .3 * n1));
  float sn = smoothstep(1.45, 1.95, g + .9 * (n1 - .5) + .35 * (n2 - .5)) * smoothstep(.34, .66, up.y + .12 * (n2 - .5)); c = mix(c, vec3(.50, .55, .64), sn); c = mix(c, vec3(.30, .27, .22), smoothstep(.012, .0, g) * .7); }
  float sh = 1.; { float q = .02 + .004 * t, id2; vec3 s = p + nor * (.003 + .0006 * t); if (id <= 0.) s.y += .002; for (int i = 0; i < 36; i++) { vec3 w = s + SUN * q; float d = w.y - ground(w.xz, 5); if (t < 8. && q < .25) d -= pines(w.xz, wooded(w.xz) * smoothstep(.012, .05, w.y - d) * (1. - smoothstep(.70, 1.0, w.y - d)), id2); sh = min(sh, 9. * d / q + .2); if (sh < 0. || w.y > 9.) break; q += clamp(d * .6, .012 + .002 * t, .6); } sh = clamp(sh, 0., 1.); }
  float dif = clamp(dot(nor, SUN), 0., 1.) * sh, am = clamp(.55 + .45 * nor.y, 0., 1.), bk = clamp(dot(nor, normalize(vec3(-SUN.x, .1, -SUN.z))), 0., 1.);
  return c * (dif * vec3(4.7, 3.35, 2.1) + am * vec3(.50, .70, 1.06) * .85 + bk * vec3(.34, .29, .24));
}
vec3 look(vec3 ro, vec3 rd) {
  float id, t = march(ro, rd, .3, 60., 420, 7, true, id), tw = rd.y < 0. ? -ro.y / rd.y : 1e9; bool wet = tw < 1e8 && (t < 0. || tw < t) && ground((ro + rd * tw).xz, 6) < 0.;
  if (wet) { vec3 p = ro + rd * tw; vec2 q = p.xz * vec2(16., 44.); vec2 rp = (vec2(fbm(q, 4), fbm(q + 31., 4)) - .47) * (.010 + .030 * smoothstep(.45, .75, fbm(p.xz * 1.1 + 5., 4))); vec3 n = normalize(vec3(rp.x * .5, 1., rp.y)), rf = reflect(rd, n); rf.y = abs(rf.y) + .0004; float i2, t2 = march(p + vec3(0, .002, 0), rf, .006, 60., 300, 6, true, i2);
    vec3 c = t2 > 0. ? air(land(p, rf, t2, i2, false), t2, p, rf) : sky(rf); float fr = .04 + .96 * pow(1. - max(dot(-rd, n), 0.), 5.); c = mix(vec3(.030, .095, .105), c * vec3(.90, .95, .97), clamp(fr * 1.25, 0., 1.)); return air(c, tw, ro, rd); }
  if (t < 0.) return sky(rd); vec3 c = air(land(ro, rd, t, id, true), t, ro, rd), p = ro + rd * t; float mi = smoothstep(3.6, 8.5, t) * exp(-max(p.y - .10, 0.) * 4.6) * smoothstep(.28, .72, fbm(p.xz * .42 + 2., 5)); return mix(c, vec3(1.02, .93, .84), mi * .62);
}
uniform float uSpan, uTilt, uYaw;
void main() {
  ivec2 f = ivec2(gl_FragCoord.xy); st = uint(f.x) * 1973u + uint(f.y) * 9277u + uint(uFrame) * 26699u | 1u; for (int i = 0; i < 3; i++) rnd();
  vec2 p = (gl_FragCoord.xy + vec2(rnd(), rnd()) - .5) / uRes; float a = (p.x - .5) * uSpan + uYaw, y = (p.y - .5) * uSpan * uRes.y / uRes.x + uTilt; vec3 rd = normalize(vec3(sin(a), y, cos(a))), ro = vec3(0, .185, 0);
  vec3 c = look(ro, rd); if (any(isnan(c)) || any(isinf(c))) c = vec3(0); vec4 v = vec4(min(c, vec3(6.)), 1.); o = uFrame == 0 ? v : texelFetch(uPrev, f, 0) + v;
}
