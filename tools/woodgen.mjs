// Wood grain textures for the sixteen species on the firm's list, made procedurally so the
// 3D door, the swatches and the door-leaf page transition all share one look.
// A face is glued up from a few boards. Each board is flat-sawn: the tree's axis runs a little
// below the surface, so the growth rings break through it in long cathedral arches.
//   node tools/woodgen.mjs <out dir>      (writes <species>.ppm, converted to JPEG by tools/wood.py)
import { writeFileSync, mkdirSync } from "node:fs";

const OUT = process.argv[2];
mkdirSync(OUT, { recursive: true });
const W = 512, H = 1024;           // pixels
const WCM = 92, HCM = 212;          // the face of a 7 ft x 3 ft door, in centimetres

// value noise + fbm
function rng(seed) { let s = seed >>> 0; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
function makeNoise(seed) {
  const r = rng(seed), P = new Uint8Array(512), V = new Float32Array(256);
  for (let i = 0; i < 256; i++) { P[i] = i; V[i] = r(); }
  for (let i = 255; i > 0; i--) { const j = (r() * (i + 1)) | 0; [P[i], P[j]] = [P[j], P[i]]; }
  for (let i = 0; i < 256; i++) P[i + 256] = P[i];
  const fade = (t) => t * t * (3 - 2 * t);
  return (x, y) => {
    const xi = Math.floor(x), yi = Math.floor(y), xf = x - xi, yf = y - yi;
    const a = P[(xi & 255) + P[yi & 255]], b = P[((xi + 1) & 255) + P[yi & 255]];
    const c = P[(xi & 255) + P[(yi + 1) & 255]], d = P[((xi + 1) & 255) + P[(yi + 1) & 255]];
    const u = fade(xf), v = fade(yf);
    return (V[a] * (1 - u) + V[b] * u) * (1 - v) + (V[c] * (1 - u) + V[d] * u) * v;
  };
}
const fbm = (n, x, y, oct = 4) => { let s = 0, a = .5, f = 1, t = 0; for (let i = 0; i < oct; i++) { s += a * n(x * f, y * f); t += a; a *= .5; f *= 2.03; } return s / t; };
const hex = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];
const mix = (a, b, t) => a + (b - a) * t;
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };

// light, dark: earlywood and latewood colours; ring: ring spacing (cm); rs: ring strength;
// st: fibre streaks; po: pores; wa: warp; boards: how many boards across the face
export const SPECIES = {
  "nagpur-teak":      { light: "#c58d50", dark: "#7c4a22", ring: .62, rs: .55, st: .30, po: .30, wa: 1.6, boards: 4, seed: 11 },
  "ghana-teak":       { light: "#cf975a", dark: "#8d5528", ring: .70, rs: .48, st: .28, po: .28, wa: 1.3, boards: 4, seed: 12 },
  "ivory-coast-teak": { light: "#bb8654", dark: "#6c4223", ring: .58, rs: .55, st: .34, po: .30, wa: 1.8, boards: 4, seed: 13 },
  "mango-teak":       { light: "#c7a173", dark: "#8a643e", ring: .80, rs: .38, st: .40, po: .18, wa: 2.6, boards: 5, seed: 14 },
  "sheesham":         { light: "#a2613a", dark: "#4b2516", ring: .46, rs: .62, st: .55, po: .22, wa: 2.2, boards: 4, seed: 21 },
  "rosewood":         { light: "#73392a", dark: "#2a120c", ring: .40, rs: .55, st: .65, po: .18, wa: 1.8, boards: 4, seed: 22 },
  "sal":              { light: "#a3744b", dark: "#5c3b22", ring: .78, rs: .40, st: .45, po: .35, wa: 1.4, boards: 4, seed: 23 },
  "champ":            { light: "#bc955f", dark: "#7b5a33", ring: .66, rs: .42, st: .30, po: .20, wa: 1.6, boards: 4, seed: 24 },
  "hollock":          { light: "#b27b52", dark: "#734729", ring: .64, rs: .46, st: .36, po: .24, wa: 1.7, boards: 4, seed: 25 },
  "cedar":            { light: "#d3ad81", dark: "#9a6c43", ring: .55, rs: .52, st: .22, po: .05, wa: 1.5, boards: 5, seed: 31 },
  "european-oak":     { light: "#cda672", dark: "#8c673c", ring: .52, rs: .50, st: .30, po: .65, wa: 1.2, boards: 5, seed: 41 },
  "european-ash":     { light: "#dfc79d", dark: "#a68456", ring: .60, rs: .62, st: .20, po: .55, wa: 1.0, boards: 5, seed: 42 },
  "european-beech":   { light: "#dcb28a", dark: "#b88862", ring: .70, rs: .24, st: .18, po: .10, wa: 1.0, boards: 5, seed: 43, fleck: .5 },
  "european-maple":   { light: "#ead8b9", dark: "#cdb28a", ring: .80, rs: .22, st: .16, po: .04, wa: .9, boards: 5, seed: 44 },
  "meranti":          { light: "#ad6343", dark: "#733829", ring: 1.0, rs: .26, st: .55, po: .40, wa: 1.0, boards: 4, seed: 51 },
  "rubber-wood":      { light: "#dfc6a0", dark: "#b6946a", ring: .85, rs: .25, st: .24, po: .12, wa: 1.4, boards: 6, seed: 52 },
};

function render(name, sp) {
  const n1 = makeNoise(sp.seed), n2 = makeNoise(sp.seed * 7 + 3), n3 = makeNoise(sp.seed * 13 + 5);
  const L = hex(sp.light), D = hex(sp.dark);
  const r = rng(sp.seed * 31 + 1);
  // board layout: widths vary a little, each board its own log
  const nb = sp.boards, edges = [0];
  for (let i = 1; i < nb; i++) edges.push((i / nb + (r() - .5) * .08) * WCM);
  edges.push(WCM);
  const boards = [];
  for (let i = 0; i < nb; i++) {
    const w = edges[i + 1] - edges[i];
    boards.push({ x0: edges[i], w, u0: edges[i] + w * (.25 + r() * .5), depth: 1.5 + r() * 4, slope: (r() - .5) * .05,
      phase: r() * 10, tone: (r() - .5) * .10, flip: r() < .5 ? 1 : -1, wob: 6 + r() * 10 });
  }
  const buf = Buffer.alloc(W * H * 3 + 20);
  const head = Buffer.from(`P6\n${W} ${H}\n255\n`);
  head.copy(buf, 0);
  let o = head.length;
  for (let py = 0; py < H; py++) {
    const v = (py + .5) / H * HCM;
    for (let px = 0; px < W; px++) {
      const u = (px + .5) / W * WCM;
      let bi = 0; while (bi < nb - 1 && u >= edges[bi + 1]) bi++;
      const b = boards[bi];
      // distance from the tree's axis, which wanders along the board
      const wob = (fbm(n1, v * .010 + bi * 9.3, b.phase) - .5) * 16 + (fbm(n2, v * .035, bi * 4.1) - .5) * 3;
      const du = u - b.u0 + (fbm(n2, u * .12, v * .015) - .5) * sp.wa * 2.2;
      const dz = b.depth + v * b.slope + wob * .5 + (fbm(n1, u * .08, v * .02 + 40) - .5) * sp.wa;
      const rad = Math.sqrt(du * du + dz * dz);
      const ring = sp.ring * 1.45;
      const ringf = (rad + (fbm(n3, rad * .32, bi * 3.1 + 7) - .5) * ring * 2.6) / ring + b.phase;
      const k = Math.floor(ringf), f = ringf - k;
      const kh = Math.sin(k * 12.9898 + bi * 78.233) * 43758.5453;
      const kv = .55 + (kh - Math.floor(kh)) * .7;           // some rings darker than others
      // earlywood rises slowly, latewood darkens and drops back
      let late = Math.pow(f, 2.4) * smooth(1, .93, f) * kv;
      late = clamp(late * 1.15);
      // fibres: fine lines along the grain
      const fib = fbm(n3, u * 4.2, v * .05, 3);
      const fib2 = n2(u * 11, v * .12);
      // pores: short dark dashes, more of them in the latewood
      const pore = smooth(.78 - sp.po * .12, .9, n1(u * 18, v * .55)) * sp.po * (.5 + late * .8);
      const tone = (fbm(n2, u * .05, v * .006, 3) - .5) * .32 + (fbm(n1, u * .6, v * .01, 2) - .5) * .12 + b.tone;
      let t = late * sp.rs + (fib - .5) * sp.st * .9 + (fib2 - .5) * sp.st * .25 + pore * .45 + tone;
      if (sp.fleck) t -= smooth(.86, .93, n3(u * 3, v * 1.2)) * .12 * sp.fleck;
      // the glue line between boards
      const edge = Math.min(u - b.x0, b.x0 + b.w - u);
      if (bi > 0 && u - b.x0 < .12) t += .10;
      if (bi < nb - 1 && b.x0 + b.w - u < .12) t += .10;
      t = clamp(t + .12, 0, 1);
      const shade = 1 + (n3(u * .3, v * .01) - .5) * .06;
      buf[o++] = clamp(mix(L[0], D[0], t) * shade, 0, 255);
      buf[o++] = clamp(mix(L[1], D[1], t) * shade, 0, 255);
      buf[o++] = clamp(mix(L[2], D[2], t) * shade, 0, 255);
      void edge;
    }
  }
  writeFileSync(`${OUT}/${name}.ppm`, buf.subarray(0, o));
}

const only = process.argv[3];
for (const [name, sp] of Object.entries(SPECIES)) {
  if (only && name !== only) continue;
  render(name, sp);
  process.stdout.write(name + " ");
}
console.log();
