#version 300 es
precision highp float; precision highp int; precision highp sampler2D;
// one window, straight on, in millimetres. uPart 0: the frame, 1: the sash. Written with alpha, so the view shows through the glass
uniform sampler2D uPrev, w801, w804, w820, w826, w834; uniform vec2 uRes; uniform int uFrame, uKind, uPart, uFill, uSide;
out vec4 o;
const float PI = 3.14159265;
const vec2 OUT = vec2(350, 500);   // half the frame
const float FW = 52., GAP = 3.;    // frame width, clearance
const vec2 SH = OUT - FW - GAP;    // half the sash
uint st;
float rnd() { st = st * 747796405u + 2891336453u; uint w = ((st >> ((st >> 28u) + 4u)) ^ st) * 277803737u; w = (w >> 22u) ^ w; return float(w) / 4294967296.0; }
float sdBox(vec2 p, vec2 h) { vec2 d = abs(p) - h; return length(max(d, 0.)) + min(max(d.x, d.y), 0.); }
const float ST = 68.; // stile
float lightB() { return uKind == 2 ? -SH.y + 92. : -SH.y + 82.; }
// the glazed opening: negative inside
float opening(vec2 p) {
  float x = SH.x - ST, b = -SH.y + 84., t = SH.y - 78.;
  if (uKind == 804) { float spring = t - 64., d = max(abs(p.x) - x, b - p.y); float R = (x * x + 64. * 64.) / 128.; float a = length(p - vec2(0, t - R)) - R; return p.y > spring - 6. ? max(d, a) : max(d, p.y - t); }
  if (uKind == 826) { float u = p.x / x; float top = t - 66. * (1. - exp(-u * u * 3.4)) - 6. * smoothstep(.72, 1., abs(u)); return max(max(abs(p.x) - x, b - p.y), (p.y - top) * .86); }
  if (uKind == 834) { float u = abs(p.x) / x; float top = t + 4. - 62. * u - 18. * u * u * u * u; float d = max(max(abs(p.x) - x, b - p.y), (p.y - top) * .84); return d; }
  float d = sdBox(p - vec2(0, (t + b) * .5), vec2(x, (t - b) * .5));
  return d;
}
float bars(vec2 p) { // glazing bars of the six-pane: negative on the bar
  if (uKind != 820) return 1e3;
  float b = -SH.y + 84., t = SH.y - 78., h = (t - b) / 3.; float v = abs(p.x) - 15.; float y = p.y - b; float r = min(abs(y - h), abs(y - 2. * h)) - 15.;
  return max(min(v, r), opening(p));
}
float prof(float d, float w, float dep) { float t = clamp(d / w, 0., 1.); return dep * (t < .18 ? .0 : t < .3 ? smoothstep(.18, .3, t) * .34 : .34 + .66 * sqrt(1. - pow(1. - clamp((t - .3) / .7, 0., 1.), 2.))); }
float height(vec2 p) {
  if (uPart == 0) { float a = -sdBox(p, OUT), b = sdBox(p, OUT - FW); if (a < 0. || b < 0.) return -60.; float e = min(a, b); float h = 14. + min(a, 5.) * .6 - 3.; h -= 5. * (1. - smoothstep(0., 7., b)); float g = abs(b - 22.); h -= 2.4 * (1. - smoothstep(.0, 2.6, g)); return h; }
  float s = -sdBox(p, SH); if (s < 0.) return -60.;
  float h = 26. - 2.6 * (1. - smoothstep(0., 4.5, s)); float d = opening(p);
  if (uKind == 820) { d = max(d, -bars(p)); float m = abs(bars(p)) ; }
  if (d < 0.) return 4.;
  h = min(h, 10. + prof(d, 22., 16.)); h = min(h, 26.);
  if (uKind == 820 && opening(p) < 0.) h = min(h, 10. + prof(d, 15., 12.));
  // joints
  float jy = 1e3; float top = SH.y - 78. , bot = -SH.y + 84.; if (opening(vec2(p.x, 0.)) > 0. || true) { float jx = abs(abs(p.x) - (SH.x - ST)); bool rail = p.y > top - 66. * float(uKind == 804 || uKind == 826 || uKind == 834) || p.y < bot; if (rail) h -= 1.3 * (1. - smoothstep(0., 1.4, jx)) * smoothstep(0., 3., s); }
  return h;
}
vec3 nrm(vec2 p) { float e = .55; return normalize(vec3(height(p - vec2(e, 0)) - height(p + vec2(e, 0)), height(p - vec2(0, e)) - height(p + vec2(0, e)), 2. * e)); }
vec3 sky(vec3 d) { // a lit room: a big window to the upper left, a softer one to the right
  float a = smoothstep(.52, .78, dot(d, normalize(vec3(-.62, .58, .55)))), b = smoothstep(.72, .9, dot(d, normalize(vec3(.8, .15, .45))));
  return vec3(.22, .235, .26) * (.55 + .6 * d.y) + vec3(1.2, 1.14, 1.04) * 2.2 * a + vec3(1., .85, .68) * .45 * b;
}
float rodD; vec2 rodN;
// handle and bars are round: returns height above p, or -1
float cap(vec2 p, vec2 a, vec2 b, float r, float z, out vec3 n) { vec2 q = b - a, w = p - a; float k = clamp(dot(w, q) / dot(q, q), 0., 1.); vec2 v = w - q * k; float l2 = dot(v, v); n = vec3(0, 0, 1); if (l2 > r * r) return -1.; float h = sqrt(r * r - l2); n = normalize(vec3(v, h)); return z + h; }
float handle(vec2 p, out vec3 n) {
  n = vec3(0, 0, 1); vec2 c = vec2(float(uSide) * (SH.x - ST * .5), -8.); p -= c; float best = -1.; vec3 m; float h;
  if (abs(p.y) < 64. && abs(p.x) < 22.) {
    h = cap(p, vec2(0, 46), vec2(0, 52), 9.5, 24., m); if (h > best) { best = h; n = normalize(m * vec3(1, 1, 1.8)); }
    h = cap(p, vec2(0, -46), vec2(0, -52), 9.5, 24., m); if (h > best) { best = h; n = normalize(m * vec3(1, 1, 1.8)); }
    for (int i = 0; i < 12; i++) { float a = -1. + 2. * float(i) / 12., b = -1. + 2. * float(i + 1) / 12.; float za = 26. + 26. * sqrt(max(0., 1. - a * a)), zb = 26. + 26. * sqrt(max(0., 1. - b * b)); float ra = 5.2 + 1.6 * (1. - a * a); h = cap(p, vec2(0, a * 46.), vec2(0, b * 46.), ra, (za + zb) * .5, m); if (h > best) { best = h; float sl = (zb - za) / (46. * 2. / 12.); n = normalize(m + vec3(0, -sl * .8, 0)); } }
  }
  return best;
}
vec3 tex(vec2 uv) { vec3 c = uKind == 804 ? textureLod(w804, uv, .4).rgb : uKind == 820 ? textureLod(w820, uv, .4).rgb : uKind == 826 ? textureLod(w826, uv, .4).rgb : uKind == 834 ? textureLod(w834, uv, .4).rgb : textureLod(w801, uv, .4).rgb; return pow(c, vec3(2.2)); }
vec3 wood(vec2 p) {
  bool rail; float id = 0.;
  if (uPart == 0) { vec2 q = OUT - abs(p); rail = q.y < q.x; id = rail ? (p.y > 0. ? 1. : 2.) : (p.x > 0. ? 3. : 4.); if (min(q.x, q.y) > FW) rail = false; }
  else { float x = SH.x - ST; rail = abs(p.x) < x; id = rail ? (p.y > 0. ? 5. : 6.) : (p.x > 0. ? 7. : 8.); if (uKind == 820 && bars(p) < 0.) { rail = !(abs(p.x) < 15.); id = rail ? 9. + floor(p.y / 100.) : 12.; } }
  vec2 g = rail ? vec2(p.y, p.x) : p; float k = fract(sin(id * 91.7 + float(uKind)) * 437.5);
  vec2 uv = vec2(g.x / 330. + k * 3.1, g.y / 1000. + k * 1.7);
  return tex(uv) * (.88 + .24 * fract(k * 7.3));
}
vec3 cosDir(vec3 n) { float a = 2. * PI * rnd(), z = 2. * rnd() - 1.; float r = sqrt(max(0., 1. - z * z)); return normalize(n + vec3(r * cos(a), r * sin(a), z) * .999); }
vec3 ggx(vec3 n, float r) { float a = r * r, u = rnd(), v = rnd(), c = sqrt((1. - u) / (1. + (a * a - 1.) * u)), s = sqrt(1. - c * c), f = 2. * PI * v; vec3 t = normalize(abs(n.y) < .9 ? cross(n, vec3(0, 1, 0)) : cross(n, vec3(1, 0, 0))), b = cross(n, t); return normalize(t * s * cos(f) + b * s * sin(f) + n * c); }
float top(vec2 p) { vec3 m; float h = height(p); if (uPart == 1) h = max(h, handle(p, m)); return h; }
bool hit(vec3 q, vec3 d, out vec3 at) { float t = .6; for (int i = 0; i < 26; i++) { at = q + d * t; if (at.z > 62.) return false; float h = top(at.xy); if (at.z < h) return true; t += max(.7, (at.z - h) * .42) + t * .03; } return false; }
vec3 light(vec3 q, vec3 d) { vec3 at; if (!hit(q, d, at)) return sky(d); return (uPart == 1 && opening(at.xy) < 0. && at.z < 8. ? vec3(.2) : wood(at.xy) * .42); }

void main() {
  st = uint(gl_FragCoord.x) * 1973u + uint(gl_FragCoord.y) * 9277u + uint(uFrame) * 26699u + 1u; st = st * 747796405u + 2891336453u; rnd(); rnd();
  vec4 acc = vec4(0);
  for (int s = 0; s < 3; s++) {
    vec2 j = vec2(rnd(), rnd()); vec2 p = ((floor(gl_FragCoord.xy) + j) / uRes - .5) * 2. * OUT;
    vec3 hn; float hh = uPart == 1 ? handle(p, hn) : -1.; float h = height(p);
    if (hh > 0. && hh > h) { vec3 m = ggx(hn, .22), v = vec3(0, 0, 1), l = reflect(-v, m); vec3 q = vec3(p, hh) + hn * .8; vec3 c = light(q, l) * mix(vec3(.80, .79, .77), vec3(1), pow(1. - max(dot(m, v), 0.), 5.)); acc += vec4(c, 1.); continue; }
    if (h < -50.) { if (uPart == 0) { float b = sdBox(p, OUT - FW); if (b < 0. && b > -16.) acc += vec4(wood(p) * .05, 1.); } continue; }
    float d = opening(p); if (uKind == 820) d = max(d, -bars(p));
    if (uPart == 1 && d < 0.) {
      // the infill, seen against the view. premultiplied
      vec3 q = vec3(p, 5.); vec3 at; float sh = 0.; if (!hit(q, normalize(vec3(-.5, .58, .62)), at)) sh = 1.;
      float edge = smoothstep(-26., 0., d); vec4 c = vec4(0);
      if (uFill == 0) { // glass: a soft sheen, and the room in it
        float band = smoothstep(.0, 1., sin((p.x * .8 + p.y) * .0062 + .6) * .5 + .5); c = vec4(vec3(.80, .88, .95) * (.05 + .09 * band), .10 + .05 * band); float da = .34 * edge * (1. - sh * .5); c.rgb *= 1. - da; c.a = c.a + da * (1. - c.a);
      } else { // mesh, with flat bars behind it where there are any
        vec4 back = vec4(0); vec3 bn = vec3(0, 0, 1);
        if (uFill == 2) { float b = -SH.y + 84., tp = SH.y - 78.; vec2 g = abs(vec2(mod(p.x + 37., 74.) - 37., mod(p.y - 20. + 62., 124.) - 62.)); float bd = min(g.x, g.y) - 8.5; if (bd < 0.) { float t = -bd / 8.5; back = vec4(vec3(.36, .35, .31) * (.55 + .45 * smoothstep(0., .35, t)) * (.75 + .25 * sh), 1.); } }
        if (uFill == 3) { float k = mod(p.x * .78 + p.y * .63 + 30., 172.) - 86.; float bd = abs(k) - 19.; if (bd < 0.) { float t = -bd / 19.; vec3 w = tex(vec2((p.x * .78 + p.y * .63) / 330., (p.y * .78 - p.x * .63) / 900.)); back = vec4(w * .42 * (.6 + .4 * smoothstep(0., .2, t)) * (.6 + .4 * sh), 1.); } }
        float wire = 0.; vec2 g = abs(fract(p / 8.6) - .5) * 5.2; vec2 e = abs(g - 2.6); float wr = min(2.6 - e.x, 2.6 - e.y);
        float onw = (uFill == 3) ? 0. : (min(abs(fract(p.x / 8.6) - .5), abs(fract(p.y / 8.6) - .5)) * 8.6 < 1.05 ? 1. : 0.);
        vec3 wc = uKind == 826 ? vec3(.46, .45, .42) : uKind == 804 ? vec3(.20, .23, .15) : vec3(.07, .075, .08); wc *= .5 + .5 * sh;
        c = back; if (onw > .5) c = vec4(wc, .95);
        if (uFill == 3) { float band = smoothstep(.0, 1., sin((p.x * .8 + p.y) * .0062 + .6) * .5 + .5); vec4 gl = vec4(vec3(.55, .66, .85) * (.05 + .08 * band), .16); c = gl + c * (1. - gl.a); }
        float da = .34 * edge * (1. - sh * .4); c.rgb *= 1. - da; c.a = c.a + da * (1. - c.a);
      }
      acc += c; continue;
    }
    vec3 n = nrm(p), q = vec3(p, h) + n * .7, v = vec3(0, 0, 1); vec3 alb = wood(p); vec3 gp = alb; float lum = dot(alb, vec3(.33));
    float F = .04 + .96 * pow(1. - max(dot(n, v), 0.), 5.); vec3 c;
    c = alb * light(q, cosDir(n)) * (1. - F); vec3 m = ggx(n, .34), l = reflect(-v, m); if (l.z > .02) c += F * .9 * light(q, l);
    acc += vec4(c, 1.);
  }
  vec4 pv = texelFetch(uPrev, ivec2(gl_FragCoord.xy), 0); o = uFrame == 0 ? acc : pv + acc;
}
