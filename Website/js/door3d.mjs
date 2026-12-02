// The 3D door: a solid wooden door in its chowkhat, set in a plastered wall, with a warm room
// behind it. Used twice: as the Home hero (drag to turn, scroll to open) and as the Door studio
// (eight designs, eight woods, three finishes, three handle metals).
// Designs are drawn on a canvas as height maps (stiles, rails, raised panels, CNC grooves),
// turned into normal and shading maps, and laid over the procedural wood grain of the chosen species.
import * as THREE from "three";
import { RoomEnvironment } from "three/addons/RoomEnvironment.js";
import { OrbitControls } from "../vendor/OrbitControls.js";

const reduceMotion = matchMedia("(prefers-reduced-motion: reduce)").matches;
const small = matchMedia("(max-width: 760px)").matches || (navigator.deviceMemory && navigator.deviceMemory <= 4);
const MM = 0.001;
const H_MM = 2134, W_MM = 914, T_MM = 42;

export const DESIGNS = {
  sixpanel: { name: "Six-panel door", family: "panel" },
  wave: { name: "CNC wave door", family: "designer" },
  arch: { name: "Arched carved door", family: "carved" },
  glass: { name: "Glass and wood door", family: "glass" },
  flush: { name: "Flush door with steel strips", family: "flush" },
  grooves: { name: "Horizontal groove door", family: "designer" },
  inlay: { name: "Diamond inlay door", family: "carved" },
  double: { name: "Double entrance door", family: "entrance", double: true },
};
export const WOODS = {
  "nagpur-teak": "Nagpur teak", "ghana-teak": "Ghana teak", sheesham: "Sheesham", rosewood: "Rosewood", sal: "Sal",
  "european-oak": "European oak", "european-ash": "European ash", meranti: "Meranti", "ivory-coast-teak": "Ivory Coast teak",
  "mango-teak": "Mango teak", champ: "Champ", hollock: "Hollock", cedar: "Cedar", "european-beech": "European beech",
  "european-maple": "European maple", "rubber-wood": "Rubber wood",
};
const FINISH = { matt: { r: 0.7, cc: 0, ccr: 0.5 }, satin: { r: 0.48, cc: 0.35, ccr: 0.28 }, gloss: { r: 0.3, cc: 1, ccr: 0.06 } };
const METAL = { brass: { c: 0xc9a25e, r: 0.28, m: 1 }, steel: { c: 0xc9ccd0, r: 0.22, m: 1 }, black: { c: 0x1d1c1b, r: 0.45, m: 0.6 } };
const INLAY_FOR = (w) => (["rosewood", "sheesham", "ivory-coast-teak", "meranti", "hollock", "sal"].includes(w) ? "european-maple" : "rosewood");

/* ------------------------------------------------------------------ images */
const imgCache = new Map();
function loadImage(src) {
  if (!imgCache.has(src)) {
    imgCache.set(src, new Promise((res, rej) => { const im = new Image(); im.decoding = "async"; im.onload = () => res(im); im.onerror = rej; im.src = src; }));
  }
  return imgCache.get(src);
}
const woodSrc = (s) => new URL(`../assets/wood/${s}.jpg`, import.meta.url).href;

/* ------------------------------------------------------------------ design maps */
// Each design draws into a height field (0 = deepest, 1 = the face), plus an optional glass mask,
// an inlay mask and a list of rail rectangles whose grain runs across.
function makeField(wmm, hmm) {
  const scale = small ? 0.42 : 0.62; // px per mm
  const W = Math.round(wmm * scale), H = Math.round(hmm * scale);
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const ctx = cv.getContext("2d", { willReadFrequently: true });
  ctx.scale(scale, scale);
  ctx.fillStyle = "#fff"; ctx.fillRect(0, 0, wmm, hmm);
  return { cv, ctx, W, H, scale, wmm, hmm, rails: [], glass: null, inlay: null, strips: [] };
}
const grey = (v) => { const g = Math.round(Math.max(0, Math.min(1, v)) * 255); return `rgb(${g},${g},${g})`; };
function rect(ctx, x, y, w, h, v) { ctx.fillStyle = grey(v); ctx.fillRect(x, y, w, h); }
// a raised panel: recess with a sticking moulding at the frame, a bevel rising to a flat field
function raisedPanel(ctx, x, y, w, h, { bevel = 42, recess = 0.36, field = 0.84, arch = 0 } = {}) {
  const path = (inset) => {
    const xx = x + inset, yy = y + inset, ww = w - inset * 2, hh = h - inset * 2;
    ctx.beginPath();
    if (arch) { const r = ww / 2; ctx.moveTo(xx, yy + hh); ctx.lineTo(xx, yy + r); ctx.arc(xx + r, yy + r, r, Math.PI, 0); ctx.lineTo(xx + ww, yy + hh); ctx.closePath(); }
    else ctx.rect(xx, yy, ww, hh);
  };
  ctx.save();
  path(0); ctx.fillStyle = grey(0.62); ctx.fill();          // sticking moulding
  path(5); ctx.fillStyle = grey(0.3); ctx.fill();           // quirk
  path(8); ctx.fillStyle = grey(recess); ctx.fill();
  const steps = 14;
  for (let i = 0; i <= steps; i++) { path(10 + (bevel * i) / steps); ctx.fillStyle = grey(recess + ((field - recess) * i) / steps); ctx.fill(); }
  path(10 + bevel + 4); ctx.fillStyle = grey(field + 0.03); ctx.fill();
  ctx.restore();
}
function groove(ctx, drawPath, width = 9, depth = 0.22) {
  ctx.save(); ctx.lineCap = "round"; ctx.lineJoin = "round";
  [[width, depth + 0.35], [width * 0.66, depth + 0.16], [width * 0.33, depth]].forEach(([w, v]) => { ctx.lineWidth = w; ctx.strokeStyle = grey(v); drawPath(); ctx.stroke(); });
  ctx.restore();
}

const DRAW = {
  sixpanel(f) {
    const { ctx, wmm: W, hmm: H } = f, s = 115, mid = 115;
    const r1 = 330, r2 = 515, top = s, rail2 = top + r1, lock = rail2 + 115 + r2, bot = H - 230;
    const cw = (W - s * 2 - mid) / 2;
    [[top, r1], [rail2 + 115, r2], [lock + 200, bot - lock - 200]].forEach(([y, h]) => {
      raisedPanel(ctx, s, y, cw, h); raisedPanel(ctx, s + cw + mid, y, cw, h);
    });
    f.rails = [[s, 0, W - s * 2, s], [s, rail2, W - s * 2, 115], [s, lock, W - s * 2, 200], [s, bot, W - s * 2, 230]];
  },
  wave(f) {
    const { ctx, wmm: W, hmm: H } = f, m = 75;
    groove(ctx, () => { ctx.beginPath(); ctx.rect(m, m, W - m * 2, H - m * 2); }, 8, 0.25);
    const n = 5;
    for (let i = 0; i < n; i++) {
      const x0 = m + ((W - m * 2) * (i + 0.5)) / n, ph = i * 0.9;
      groove(ctx, () => { ctx.beginPath(); for (let y = m + 30; y <= H - m - 30; y += 12) { const x = x0 + Math.sin(y / 260 + ph) * 46 + Math.sin(y / 97 + ph * 2) * 8; y === m + 30 ? ctx.moveTo(x, y) : ctx.lineTo(x, y); } }, 10, 0.18);
    }
  },
  arch(f) {
    const { ctx, wmm: W, hmm: H } = f, s = 120, top = 120, lock = 1080, bot = H - 240;
    const pw = W - s * 2;
    raisedPanel(ctx, s, top, pw, lock - top, { arch: 1, bevel: 46 });
    // sunburst in the arch: rays from a rosette
    const cx = W / 2, cy = top + pw / 2 + 40, R = pw / 2 - 70;
    for (let i = 0; i <= 14; i++) {
      const a = Math.PI + (Math.PI * i) / 14;
      groove(ctx, () => { ctx.beginPath(); ctx.moveTo(cx + Math.cos(a) * 70, cy + Math.sin(a) * 70); ctx.lineTo(cx + Math.cos(a) * R, cy + Math.sin(a) * R); }, 9, 0.3);
    }
    groove(ctx, () => { ctx.beginPath(); ctx.arc(cx, cy, 58, 0, Math.PI * 2); }, 10, 0.3);
    groove(ctx, () => { ctx.beginPath(); ctx.arc(cx, cy, 30, 0, Math.PI * 2); }, 8, 0.32);
    for (let i = 0; i < 8; i++) { const a = (Math.PI * 2 * i) / 8; groove(ctx, () => { ctx.beginPath(); ctx.arc(cx + Math.cos(a) * 44, cy + Math.sin(a) * 44, 6, 0, Math.PI * 2); }, 5, 0.35); }
    // a diamond and rosettes lower down the tall panel
    const dy = lock - 330;
    groove(ctx, () => { ctx.beginPath(); ctx.moveTo(cx, dy - 120); ctx.lineTo(cx + 110, dy); ctx.lineTo(cx, dy + 120); ctx.lineTo(cx - 110, dy); ctx.closePath(); }, 9, 0.3);
    groove(ctx, () => { ctx.beginPath(); ctx.arc(cx, dy, 40, 0, Math.PI * 2); }, 8, 0.3);
    // lock rail with a row of carved rosettes
    for (let i = 0; i < 5; i++) { const x = s + 60 + ((pw - 120) * i) / 4; groove(ctx, () => { ctx.beginPath(); ctx.arc(x, lock + 100, 34, 0, Math.PI * 2); }, 7, 0.32); groove(ctx, () => { ctx.beginPath(); ctx.arc(x, lock + 100, 12, 0, Math.PI * 2); }, 6, 0.32); }
    const cw = (pw - 110) / 2;
    raisedPanel(ctx, s, lock + 200, cw, bot - lock - 200); raisedPanel(ctx, s + cw + 110, lock + 200, cw, bot - lock - 200);
    f.rails = [[s, lock, pw, 200], [s, bot, pw, 240], [s, 0, pw, top]];
  },
  glass(f) {
    const { ctx, wmm: W, hmm: H } = f, s = 110, top = 110, lock = 1240, bot = H - 230, bar = 32;
    const gw = W - s * 2, gh = lock - top;
    const mask = document.createElement("canvas"); mask.width = f.W; mask.height = f.H;
    const mc = mask.getContext("2d"); mc.scale(f.scale, f.scale); mc.fillStyle = "#fff"; mc.fillRect(0, 0, W, H);
    // moulded edge round the glazing
    raisedPanel(ctx, s, top, gw, gh, { bevel: 6, recess: 0.5, field: 0.95 });
    const cols = 2, rows = 4, lw = (gw - 30 - bar * (cols - 1)) / cols, lh = (gh - 30 - bar * (rows - 1)) / rows;
    mc.fillStyle = "#000";
    for (let c = 0; c < cols; c++) for (let r = 0; r < rows; r++) {
      const x = s + 15 + c * (lw + bar), y = top + 15 + r * (lh + bar);
      rect(ctx, x - 6, y - 6, lw + 12, lh + 12, 0.7); rect(ctx, x, y, lw, lh, 0.5); mc.fillRect(x, y, lw, lh);
    }
    raisedPanel(ctx, s, lock + 200, gw, bot - lock - 200);
    f.glass = mask;
    f.rails = [[s, 0, gw, top], [s, lock, gw, 200], [s, bot, gw, 230]];
  },
  flush(f) {
    const { ctx, wmm: W, hmm: H } = f;
    const x = W - 250;
    [[x, 140, 7, H - 280], [x + 26, 140, 7, H - 280], [110, 1060, x - 110 + 33, 7]].forEach(([a, b, w, h]) => { rect(ctx, a - 2, b - 2, w + 4, h + 4, 0.55); f.strips.push([a, b, w, h]); });
  },
  grooves(f) {
    const { ctx, wmm: W, hmm: H } = f;
    for (let y = 150; y < H - 120; y += 124) groove(ctx, () => { ctx.beginPath(); ctx.moveTo(-10, y); ctx.lineTo(W + 10, y); }, 9, 0.2);
    groove(ctx, () => { ctx.beginPath(); ctx.moveTo(W - 210, 60); ctx.lineTo(W - 210, H - 60); }, 7, 0.3);
  },
  inlay(f) {
    const { ctx, wmm: W, hmm: H } = f;
    const m = document.createElement("canvas"); m.width = f.W; m.height = f.H;
    const mc = m.getContext("2d"); mc.scale(f.scale, f.scale);
    const cx = W / 2, cy = H * 0.47;
    const dia = (r, ry) => { const p = new Path2D(); p.moveTo(cx, cy - ry); p.lineTo(cx + r, cy); p.lineTo(cx, cy + ry); p.lineTo(cx - r, cy); p.closePath(); return p; };
    mc.fillStyle = "#fff";
    mc.fill(dia(300, 760)); mc.globalCompositeOperation = "destination-out"; mc.fill(dia(250, 640)); mc.globalCompositeOperation = "source-over";
    mc.fill(dia(170, 420)); mc.globalCompositeOperation = "destination-out"; mc.fill(dia(120, 300)); mc.globalCompositeOperation = "source-over";
    mc.fill(dia(55, 130));
    mc.fillRect(80, 80, W - 160, 22); mc.fillRect(80, H - 102, W - 160, 22); mc.fillRect(80, 80, 22, H - 160); mc.fillRect(W - 102, 80, 22, H - 160);
    // hairline joints round every inlaid piece
    ctx.save(); ctx.strokeStyle = grey(0.7); ctx.lineWidth = 2.2;
    [dia(300, 760), dia(250, 640), dia(170, 420), dia(120, 300), dia(55, 130)].forEach((p) => ctx.stroke(p));
    ctx.strokeRect(80, 80, W - 160, H - 160); ctx.strokeRect(102, 102, W - 204, H - 204);
    ctx.restore();
    f.inlay = m;
  },
  double(f) { // one leaf; the other is its mirror
    const { ctx, wmm: W, hmm: H } = f, s = 105, top = 110, lock = 1150, bot = H - 240;
    const pw = W - s * 2;
    raisedPanel(ctx, s, top, pw, lock - top, { arch: 1, bevel: 40 });
    const cx = W / 2, cy = top + pw / 2 + 120;
    groove(ctx, () => { ctx.beginPath(); ctx.ellipse(cx, cy + 260, 80, 190, 0, 0, Math.PI * 2); }, 9, 0.3);
    groove(ctx, () => { ctx.beginPath(); ctx.ellipse(cx, cy + 260, 40, 120, 0, 0, Math.PI * 2); }, 7, 0.32);
    raisedPanel(ctx, s, lock + 200, pw, bot - lock - 200);
    for (let i = 0; i < 3; i++) groove(ctx, () => { ctx.beginPath(); ctx.arc(s + pw * (i + 0.5) / 3, lock + 100, 26, 0, Math.PI * 2); }, 7, 0.3);
    f.rails = [[s, 0, pw, top], [s, lock, pw, 200], [s, bot, pw, 240]];
  },
};

function boxBlur(src, W, H, r) {
  const tmp = new Float32Array(W * H), out = new Float32Array(W * H), d = r * 2 + 1;
  for (let y = 0; y < H; y++) { let acc = 0; const o = y * W; for (let x = -r; x <= r; x++) acc += src[o + Math.min(W - 1, Math.max(0, x))]; for (let x = 0; x < W; x++) { tmp[o + x] = acc / d; acc += src[o + Math.min(W - 1, x + r + 1)] - src[o + Math.max(0, x - r)]; } }
  for (let x = 0; x < W; x++) { let acc = 0; for (let y = -r; y <= r; y++) acc += tmp[Math.min(H - 1, Math.max(0, y)) * W + x]; for (let y = 0; y < H; y++) { out[y * W + x] = acc / d; acc += tmp[Math.min(H - 1, y + r + 1) * W + x] - tmp[Math.max(0, y - r) * W + x]; } }
  return out;
}

const designCache = new Map();
function designMaps(key, wmm) {
  const ck = `${key}:${wmm}`;
  if (designCache.has(ck)) return designCache.get(ck);
  const f = makeField(wmm, H_MM);
  DRAW[key](f);
  const { W, H } = f;
  const px = f.ctx.getImageData(0, 0, W, H).data;
  let h = new Float32Array(W * H);
  for (let i = 0; i < W * H; i++) h[i] = px[i * 4] / 255;
  h = boxBlur(h, W, H, small ? 1 : 2);
  const wide = boxBlur(h, W, H, Math.round(14 * f.scale));
  // normal map
  const nc = document.createElement("canvas"); nc.width = W; nc.height = H;
  const nctx = nc.getContext("2d"); const nd = nctx.createImageData(W, H);
  const k = 2.2 / f.scale; // stronger slope per pixel at lower resolution
  // shading: cavities darker, recessed areas a touch darker
  const sh = new Float32Array(W * H);
  for (let y = 0; y < H; y++) {
    for (let x = 0; x < W; x++) {
      const i = y * W + x;
      const l = h[y * W + Math.max(0, x - 1)], r = h[y * W + Math.min(W - 1, x + 1)];
      const u = h[Math.max(0, y - 1) * W + x], d = h[Math.min(H - 1, y + 1) * W + x];
      let nx = -(r - l) * 0.5 * k * 6, ny = (d - u) * 0.5 * k * 6, nz = 1;
      const len = Math.hypot(nx, ny, nz); nx /= len; ny /= len; nz /= len;
      nd.data[i * 4] = (nx * 0.5 + 0.5) * 255; nd.data[i * 4 + 1] = (ny * 0.5 + 0.5) * 255; nd.data[i * 4 + 2] = (nz * 0.5 + 0.5) * 255; nd.data[i * 4 + 3] = 255;
      sh[i] = Math.max(0.45, Math.min(1, (0.8 + 0.2 * h[i]) - Math.max(0, wide[i] - h[i]) * 1.6));
    }
  }
  nctx.putImageData(nd, 0, 0);
  const out = { f, normal: nc, shade: sh, W, H };
  designCache.set(ck, out);
  return out;
}

// compose the colour map: grain (rails turned across), inlay wood, then the shading
async function colourMap(key, wmm, wood, mirror = false) {
  const dm = designMaps(key, wmm);
  const { f, W, H } = dm;
  const [img, inl] = await Promise.all([loadImage(woodSrc(wood)), dm.f.inlay ? loadImage(woodSrc(INLAY_FOR(wood))) : null]);
  const cv = document.createElement("canvas"); cv.width = W; cv.height = H;
  const ctx = cv.getContext("2d");
  const sx = (W_MM / wmm);
  // the wood face is a 92 cm x 212 cm board; narrower leaves show part of it
  ctx.drawImage(img, 0, 0, img.width / sx, img.height, 0, 0, W, H);
  f.rails.forEach(([x, y, w, h], i) => {
    ctx.save(); ctx.beginPath(); ctx.rect(x * f.scale, y * f.scale, w * f.scale, h * f.scale); ctx.clip();
    ctx.translate((x + w / 2) * f.scale, (y + h / 2) * f.scale); ctx.rotate(Math.PI / 2);
    const len = w * f.scale * 1.1, th = (img.width / img.height) * len;
    ctx.drawImage(img, 0, (i * 211) % (img.height * 0.6), img.width, img.height * 0.55, -th / 2, -len / 2, th, len);
    ctx.restore();
  });
  if (f.inlay && inl) {
    const t = document.createElement("canvas"); t.width = W; t.height = H; const tc = t.getContext("2d");
    tc.drawImage(inl, 0, 0, W, H); tc.globalCompositeOperation = "destination-in"; tc.drawImage(f.inlay, 0, 0);
    ctx.drawImage(t, 0, 0);
  }
  const id = ctx.getImageData(0, 0, W, H), d = id.data, sh = dm.shade;
  for (let i = 0; i < W * H; i++) { const s = sh[i]; d[i * 4] *= s; d[i * 4 + 1] *= s; d[i * 4 + 2] *= s; }
  ctx.putImageData(id, 0, 0);
  if (mirror) { const m = document.createElement("canvas"); m.width = W; m.height = H; const mc = m.getContext("2d"); mc.translate(W, 0); mc.scale(-1, 1); mc.drawImage(cv, 0, 0); return m; }
  return cv;
}
function mirrored(cv) { const m = document.createElement("canvas"); m.width = cv.width; m.height = cv.height; const c = m.getContext("2d"); c.translate(cv.width, 0); c.scale(-1, 1); c.drawImage(cv, 0, 0); return m; }

/* ------------------------------------------------------------------ the scene */
class DoorScene {
  constructor(host, mode) {
    this.host = host; this.mode = mode;
    this.state = { design: "sixpanel", wood: "nagpur-teak", finish: "satin", metal: "brass", open: 0, night: document.documentElement.dataset.theme === "dark" };
    this.angle = mode === "hero" ? 0.07 : 0; this.target = this.angle; this.scrollOpen = 0;
    this.yaw = 0; this.pitch = 0; this.tYaw = mode === "hero" ? 0.24 : 0; this.tPitch = 0; this.parX = 0; this.parY = 0;
    this.renderUntil = 0; this.visible = true; this.disposed = false;
    this.leaves = [];
  }

  async init() {
    const r = this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: "high-performance" });
    r.setPixelRatio(Math.min(devicePixelRatio, small ? 1.5 : 2));
    r.outputColorSpace = THREE.SRGBColorSpace;
    r.toneMapping = THREE.NeutralToneMapping;
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap;
    this.host.appendChild(r.domElement);
    r.domElement.setAttribute("aria-hidden", "true");
    const scene = this.scene = new THREE.Scene();
    const pmrem = new THREE.PMREMGenerator(r);
    this.env = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = this.env;
    scene.environmentIntensity = 0.55;
    this.camera = new THREE.PerspectiveCamera(this.mode === "hero" ? 30 : 32, 1, 0.05, 40);
    this.buildRoom();
    this.buildLights();
    await this.buildDoor();
    this.applyTheme();
    this.resize();
    new ResizeObserver(() => this.resize()).observe(this.host);
    if (this.mode === "studio") this.setupOrbit(); else this.setupDrag();
    const io = new IntersectionObserver((en) => { this.visible = en[0].isIntersecting; if (this.visible) this.kick(); }, { threshold: 0.01 });
    io.observe(this.host);
    document.addEventListener("visibilitychange", () => { if (!document.hidden) this.kick(); });
    document.addEventListener("themechange", (e) => { if (!this.lightLocked) { this.state.night = e.detail.dark; this.applyTheme(); } });
    this.host.classList.add("d3-ready");
    this.kick(2500);
    this.loop();
  }

  kick(ms = 1600) { this.renderUntil = Math.max(this.renderUntil, performance.now() + ms); }

  /* room, wall, floor */
  buildRoom() {
    const s = this.scene;
    const W = this.doorWidth(), Hd = H_MM * MM, fw = 0.075; // frame face width
    this.wallMat = new THREE.MeshStandardMaterial({ color: 0xebe4d8, roughness: 0.94, metalness: 0, bumpMap: plasterTexture(), bumpScale: 0.6 });
    this.floorMat = new THREE.MeshStandardMaterial({ color: 0xd8cfc2, roughness: 0.32, metalness: 0 });
    this.roomMat = new THREE.MeshStandardMaterial({ color: 0xead2ae, roughness: 0.9, side: THREE.BackSide });
    const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 10), this.floorMat);
    floor.rotation.x = -Math.PI / 2; floor.position.set(0, 0, 2); floor.receiveShadow = true; s.add(floor);
    this.wallGroup = new THREE.Group(); s.add(this.wallGroup);
    this.rebuildWall(W);
    // the room behind
    const room = new THREE.Mesh(new THREE.BoxGeometry(4.5, 3.2, 4), this.roomMat);
    room.position.set(0.4, 1.6, -2.25); room.receiveShadow = true; s.add(room);
    const rfloor = new THREE.Mesh(new THREE.PlaneGeometry(4.5, 4), new THREE.MeshStandardMaterial({ color: 0x9a6a42, roughness: 0.5 }));
    rfloor.rotation.x = -Math.PI / 2; rfloor.position.set(0.4, 0.002, -2.25); rfloor.receiveShadow = true; s.add(rfloor);
    void Hd; void fw;
  }
  doorWidth() { return (DESIGNS[this.state.design].double ? 1372 : W_MM) * MM; }
  rebuildWall(W) {
    const g = this.wallGroup;
    while (g.children.length) { const c = g.children.pop(); c.geometry && c.geometry.dispose(); }
    const Hd = H_MM * MM, gap = 0.003, fw = 0.072, fd = 0.11, open = W + gap * 2, wt = 0.23;
    const shape = new THREE.Shape(); shape.moveTo(-6, 0); shape.lineTo(6, 0); shape.lineTo(6, 4.2); shape.lineTo(-6, 4.2); shape.closePath();
    const hole = new THREE.Path(); const ho = open / 2 + fw; hole.moveTo(-ho, 0); hole.lineTo(ho, 0); hole.lineTo(ho, Hd + gap + fw); hole.lineTo(-ho, Hd + gap + fw); hole.closePath();
    shape.holes.push(hole);
    const wall = new THREE.Mesh(new THREE.ShapeGeometry(shape), this.wallMat);
    wall.position.z = 0.0; wall.receiveShadow = true; wall.castShadow = true; g.add(wall);
    // reveals
    const revMat = this.wallMat;
    [[-ho - 0.0, 1], [ho, -1]].forEach(([x]) => { const m = new THREE.Mesh(new THREE.BoxGeometry(0.01, Hd + gap + fw, wt), revMat); m.position.set(x + (x < 0 ? -0.005 : 0.005), (Hd + gap + fw) / 2, -wt / 2); m.receiveShadow = true; g.add(m); });
    const top = new THREE.Mesh(new THREE.BoxGeometry(open + fw * 2, 0.01, wt), revMat); top.position.set(0, Hd + gap + fw + 0.005, -wt / 2); g.add(top);
    // chowkhat: two jambs and a head, the door sits in their rebate
    this.frameMat = this.frameMat || new THREE.MeshPhysicalMaterial({ color: 0xffffff, roughness: 0.5 });
    const jambGeo = new THREE.BoxGeometry(fw, Hd + gap + fw, fd);
    const jl = new THREE.Mesh(jambGeo, this.frameMat); jl.position.set(-open / 2 - fw / 2, (Hd + gap + fw) / 2, -0.02); jl.castShadow = true; g.add(jl);
    const jr = jl.clone(); jr.position.x = open / 2 + fw / 2; g.add(jr);
    const head = new THREE.Mesh(new THREE.BoxGeometry(open + fw * 2, fw, fd), this.frameMat); head.position.set(0, Hd + gap + fw / 2, -0.02); head.castShadow = true; g.add(head);
    // architrave on the wall face: a flat band with a stepped inner edge
    const aw = 0.085, ad = 0.018, len = Hd + gap + fw + aw;
    const band = (w, h, d, x, y, z) => { const m = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), this.frameMat); m.position.set(x, y, z); m.castShadow = true; g.add(m); };
    band(aw, len, ad, -ho - aw / 2, len / 2, ad / 2); band(aw, len, ad, ho + aw / 2, len / 2, ad / 2);
    band(open + fw * 2 + aw * 2, aw, ad, 0, Hd + gap + fw + aw / 2, ad / 2);
    band(0.02, len - aw, ad + 0.008, -ho - 0.012, (len - aw) / 2, (ad + 0.008) / 2); band(0.02, len - aw, ad + 0.008, ho + 0.012, (len - aw) / 2, (ad + 0.008) / 2);
    band(open + fw * 2 - 0.004, 0.02, ad + 0.008, 0, Hd + gap + fw + 0.012, (ad + 0.008) / 2);
    this.ho = ho;
  }

  buildLights() {
    const s = this.scene;
    this.hemi = new THREE.HemisphereLight(0xfff6ea, 0x8a7560, 1.0); s.add(this.hemi);
    const sun = this.sun = new THREE.DirectionalLight(0xfff1de, 2.4);
    sun.position.set(-2.6, 3.6, 3.2); sun.target.position.set(0.1, 1, 0);
    sun.castShadow = true; sun.shadow.mapSize.set(small ? 1024 : 2048, small ? 1024 : 2048);
    Object.assign(sun.shadow.camera, { left: -2.2, right: 2.2, top: 3, bottom: -0.5, near: 0.5, far: 10 });
    sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.02; sun.shadow.radius = 5;
    s.add(sun, sun.target);
    // a warm wash from above at night
    const wash = this.wash = new THREE.SpotLight(0xffd29a, 0, 7, 0.75, 0.6, 1.4);
    wash.position.set(0.2, 3.3, 1.6); wash.target.position.set(0, 1.1, 0); wash.castShadow = true; wash.shadow.mapSize.set(1024, 1024); wash.shadow.bias = -0.0005;
    s.add(wash, wash.target);
    // the room's own light, which spills out through the opening
    const inner = this.inner = new THREE.SpotLight(0xffc887, 30, 9, 0.85, 0.5, 1.2);
    inner.position.set(0.3, 2.4, -2.6); inner.target.position.set(0, 0.2, 1.4); inner.castShadow = true; inner.shadow.mapSize.set(1024, 1024); inner.shadow.bias = -0.0006;
    s.add(inner, inner.target);
    const fill = this.innerFill = new THREE.PointLight(0xffd8a8, 6, 6, 1.6); fill.position.set(0.6, 2.2, -2.2); s.add(fill);
  }

  applyTheme() {
    const n = this.state.night;
    if (n) {
      this.hemi.intensity = 0.12; this.hemi.color.set(0x8fa0c0); this.hemi.groundColor.set(0x1a1410);
      this.sun.intensity = 0.0; this.wash.intensity = 34; this.inner.intensity = 70; this.innerFill.intensity = 14;
      this.wallMat.color.set(0x3a322b); this.floorMat.color.set(0x2a2420); this.floorMat.roughness = 0.24;
      this.roomMat.color.set(0xf0c98e); this.roomMat.emissive = new THREE.Color(0x4a2a10); this.roomMat.emissiveIntensity = 0.5;
      this.scene.environmentIntensity = 0.18; this.renderer.toneMappingExposure = 1.05;
    } else {
      this.hemi.intensity = 1.05; this.hemi.color.set(0xfff6ea); this.hemi.groundColor.set(0x8a7560);
      this.sun.intensity = 2.5; this.wash.intensity = 0; this.inner.intensity = 26; this.innerFill.intensity = 5;
      this.wallMat.color.set(0xebe3d6); this.floorMat.color.set(0xd6ccbe); this.floorMat.roughness = 0.34;
      this.roomMat.color.set(0xead6b8); this.roomMat.emissive = new THREE.Color(0x000000); this.roomMat.emissiveIntensity = 0;
      this.scene.environmentIntensity = 0.55; this.renderer.toneMappingExposure = 1.0;
    }
    this.kick();
  }

  /* the door leaf (or two) */
  async buildDoor() {
    const st = this.state, D = DESIGNS[st.design];
    const wmm = D.double ? 1372 / 2 : W_MM;
    const W = this.doorWidth();
    if (Math.abs((this.ho || 0) - (W / 2 + 0.003 + 0.072)) > 0.001) this.rebuildWall(W);
    const dm = designMaps(st.design, wmm);
    const col = await colourMap(st.design, wmm, st.wood);
    const tex = (cv, srgb) => { const t = new THREE.CanvasTexture(cv); t.anisotropy = this.renderer.capabilities.getMaxAnisotropy(); if (srgb) t.colorSpace = THREE.SRGBColorSpace; return t; };
    // dispose the old leaves
    this.leaves.forEach((l) => { this.scene.remove(l.pivot); l.dispose(); });
    this.leaves = [];
    const fin = FINISH[st.finish];
    const mkMat = (map, nmap) => new THREE.MeshPhysicalMaterial({ map, normalMap: nmap, normalScale: new THREE.Vector2(1, 1), roughness: fin.r, clearcoat: fin.cc, clearcoatRoughness: fin.ccr, metalness: 0 });
    const frontMap = tex(col, true), backMap = tex(mirrored(col), true);
    const nFront = tex(dm.normal, false), nBack = tex(mirrored(dm.normal), false);
    const edgeMap = frontMap;
    const front = mkMat(frontMap, nFront), back = mkMat(backMap, nBack), edge = mkMat(edgeMap, null);
    let alpha = null;
    if (dm.f.glass) { alpha = tex(dm.f.glass, false); [front, back].forEach((m) => { m.alphaMap = alpha; m.alphaTest = 0.5; }); }
    const metal = this.metalMat = new THREE.MeshPhysicalMaterial({ color: METAL[st.metal].c, metalness: METAL[st.metal].m, roughness: METAL[st.metal].r, clearcoat: 0.3 });
    const glassMat = new THREE.MeshPhysicalMaterial({ color: 0xdfeaec, transparent: true, opacity: 0.32, roughness: 0.08, metalness: 0, envMapIntensity: 1.4, side: THREE.DoubleSide, depthWrite: false });
    const Hd = H_MM * MM, T = T_MM * MM, lw = wmm * MM, gap = 0.003;
    const count = D.double ? 2 : 1;
    this.frameMat.map = await this.frameMap(st.wood); this.frameMat.roughness = fin.r; this.frameMat.clearcoat = fin.cc * 0.6; this.frameMat.needsUpdate = true;
    for (let k = 0; k < count; k++) {
      const right = k === 1;
      const pivot = new THREE.Group();
      const hingeX = right ? W / 2 : -W / 2;
      pivot.position.set(hingeX, gap, -T / 2 - 0.004);
      const geo = new THREE.BoxGeometry(lw - gap, Hd - gap, T);
      // the right leaf of a pair is the left one mirrored (negative scale), so the pair is symmetrical
      const mats = [edge, edge, edge, edge, front, back];
      const leaf = new THREE.Mesh(geo, mats);
      leaf.castShadow = true; leaf.receiveShadow = true;
      leaf.position.set(right ? -(lw - gap) / 2 : (lw - gap) / 2, (Hd - gap) / 2, 0);
      if (right) { leaf.scale.x = -1; }
      pivot.add(leaf);
      if (dm.f.glass) { const gp = new THREE.Mesh(new THREE.PlaneGeometry(lw - gap, Hd - gap), glassMat); gp.position.copy(leaf.position); gp.material.alphaMap = null; pivot.add(gp); this.addGlass(gp, dm.f.glass); }
      // steel strips (flush design)
      dm.f.strips.forEach(([x, y, w, h]) => {
        [1, -1].forEach((side) => {
          const sm = new THREE.Mesh(new THREE.BoxGeometry(w * MM, h * MM, 0.003), metal);
          const lx = (x + w / 2) * MM, ly = Hd - (y + h / 2) * MM;
          sm.position.set(side > 0 ? lx : lx, ly, side * (T / 2 + 0.0005));
          if (side < 0) sm.position.x = lw - lx;
          if (right) sm.position.x = -sm.position.x;
          sm.castShadow = true; pivot.add(sm);
        });
      });
      // hardware: lever handles both sides near the free edge, three hinges on the hinge edge
      const hx = right ? -(lw - (D.double ? 0.075 : 0.07)) : lw - 0.07;
      [1, -1].forEach((side) => pivot.add(this.handle(metal, hx, 1.0, side * T / 2, side, right)));
      [0.23, Hd / 2 + 0.05, Hd - 0.25].forEach((y) => { const h = new THREE.Mesh(new THREE.CylinderGeometry(0.007, 0.007, 0.1, 12), metal); h.position.set(0, y, T / 2 - 0.004); pivot.add(h); });
      this.scene.add(pivot);
      this.leaves.push({ pivot, right, dispose: () => { geo.dispose(); } });
    }
    [frontMap, backMap, nFront, nBack].forEach((t) => (t.needsUpdate = true));
    this.setAngle(this.angle);
    this.kick();
  }
  addGlass(mesh, mask) {
    // show the glass only where the leaf is cut away
    const inv = document.createElement("canvas"); inv.width = mask.width; inv.height = mask.height;
    const c = inv.getContext("2d"); c.drawImage(mask, 0, 0); c.globalCompositeOperation = "difference"; c.fillStyle = "#fff"; c.fillRect(0, 0, inv.width, inv.height);
    const t = new THREE.CanvasTexture(inv); mesh.material = mesh.material.clone(); mesh.material.alphaMap = t; mesh.material.needsUpdate = true;
  }
  async frameMap(wood) {
    this.frameTex = this.frameTex || {};
    if (!this.frameTex[wood]) {
      const img = await loadImage(woodSrc(wood));
      const t = new THREE.Texture(img);
      t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(0.12, 1.05); t.anisotropy = 8; t.needsUpdate = true;
      this.frameTex[wood] = t;
    }
    return this.frameTex[wood];
  }
  handle(mat, x, y, z, side, right) {
    const g = new THREE.Group();
    const rose = new THREE.Mesh(new THREE.CylinderGeometry(0.026, 0.028, 0.01, 32), mat); rose.rotation.x = Math.PI / 2; rose.position.z = side * 0.005; g.add(rose);
    const neck = new THREE.Mesh(new THREE.CylinderGeometry(0.009, 0.009, 0.05, 16), mat); neck.rotation.x = Math.PI / 2; neck.position.z = side * 0.03; g.add(neck);
    const lever = new THREE.Mesh(new THREE.CapsuleGeometry(0.0095, 0.12, 6, 16), mat); lever.rotation.z = Math.PI / 2;
    const dir = right ? 1 : -1; lever.position.set(dir * 0.065, 0, side * 0.055); g.add(lever);
    const esc = new THREE.Mesh(new THREE.BoxGeometry(0.03, 0.075, 0.006), mat); esc.position.set(0, -0.11, side * 0.003); g.add(esc);
    g.position.set(x, y, z); g.children.forEach((c) => (c.castShadow = true));
    this.levers = this.levers || []; this.levers.push(lever);
    return g;
  }

  setAngle(a) {
    this.leaves.forEach((l) => { l.pivot.rotation.y = l.right ? -a : a; });
  }

  /* camera */
  resize() {
    const w = this.host.clientWidth, h = this.host.clientHeight;
    if (!w || !h) return;
    this.renderer.setSize(w, h, false);
    this.camera.aspect = w / h;
    // keep the whole door in view whatever the shape of the box
    const fit = this.mode === "hero" ? 2.95 : 3.0, vfov = THREE.MathUtils.degToRad(this.camera.fov);
    const needH = fit, needW = fit * 0.78 + (DESIGNS[this.state.design].double ? 0.5 : 0);
    const dH = needH / 2 / Math.tan(vfov / 2), dW = needW / 2 / (Math.tan(vfov / 2) * this.camera.aspect);
    this.dist = Math.max(dH, dW, 2.6);
    this.camera.updateProjectionMatrix();
    if (this.controls) { this.controls.maxDistance = this.dist * 1.25; this.controls.minDistance = 1.4; }
    this.kick();
  }
  placeCamera() {
    const yaw = this.yaw + this.parX * 0.06, pitch = this.pitch + this.parY * 0.03;
    const d = this.dist * (1 - this.scrollOpen * 0.18);
    const cy = 1.0;
    this.camera.position.set(Math.sin(yaw) * d, cy + Math.sin(pitch) * d + 0.18, Math.cos(yaw) * d);
    this.camera.lookAt(0, cy, 0);
  }
  setupDrag() {
    const el = this.renderer.domElement;
    el.style.touchAction = "pan-y";
    let down = false, sx = 0, sy = 0, y0 = 0, p0 = 0, type = "mouse";
    el.addEventListener("pointerdown", (e) => { down = true; type = e.pointerType; sx = e.clientX; sy = e.clientY; y0 = this.tYaw; p0 = this.tPitch; el.setPointerCapture(e.pointerId); });
    el.addEventListener("pointermove", (e) => {
      if (down) {
        this.tYaw = Math.max(-0.75, Math.min(0.75, y0 - (e.clientX - sx) * 0.005));
        if (type === "mouse") this.tPitch = Math.max(-0.12, Math.min(0.22, p0 + (e.clientY - sy) * 0.002));
        this.kick();
      } else if (e.pointerType === "mouse") {
        const r = el.getBoundingClientRect();
        this.parX = ((e.clientX - r.left) / r.width - 0.5) * -2; this.parY = ((e.clientY - r.top) / r.height - 0.5) * 2;
        this.kick(900);
      }
    });
    const up = () => { down = false; };
    el.addEventListener("pointerup", up); el.addEventListener("pointercancel", up);
    el.addEventListener("pointerleave", () => { this.parX = 0; this.parY = 0; this.kick(900); });
    // scrolling past the hero swings the door open and draws the camera in
    const hero = this.host.closest("[data-hero]");
    const onScroll = () => {
      if (!hero) return;
      const r = hero.getBoundingClientRect();
      const p = Math.max(0, Math.min(1, -r.top / (r.height * 0.55)));
      if (Math.abs(p - this.scrollOpen) > 0.001) { this.scrollOpen = p; this.kick(); }
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }
  setupOrbit() {
    const c = this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    c.target.set(0, 1.08, 0); c.enableDamping = true; c.dampingFactor = 0.08; c.enablePan = false;
    c.minAzimuthAngle = -1.0; c.maxAzimuthAngle = 1.0; c.minPolarAngle = 1.05; c.maxPolarAngle = 1.75;
    this.resetView(true);
    c.addEventListener("change", () => this.kick(400));
  }
  resetView(now) {
    if (!this.controls) { this.tYaw = 0; this.tPitch = 0; this.kick(); return; }
    const d = this.dist || 4, yaw = -0.3, pos = new THREE.Vector3(Math.sin(yaw) * d, 1.2, Math.cos(yaw) * d);
    if (now) { this.camera.position.copy(pos); this.controls.update(); return; }
    this.flyFrom = this.camera.position.clone(); this.flyTo = pos; this.flyT = 0; this.kick(1500);
  }

  loop() {
    if (this.disposed) return;
    requestAnimationFrame(() => this.loop());
    const now = performance.now();
    if (!this.visible || document.hidden || now > this.renderUntil) return;
    const target = Math.max(this.target, this.scrollOpen * 1.45);
    const ease = reduceMotion ? 1 : 0.075;
    this.angle += (target - this.angle) * ease;
    if (Math.abs(target - this.angle) > 0.0005) this.kick(400);
    this.setAngle(this.angle);
    if (this.controls) {
      if (this.flyTo) { this.flyT = Math.min(1, this.flyT + 0.04); const k = 1 - Math.pow(1 - this.flyT, 3); this.camera.position.lerpVectors(this.flyFrom, this.flyTo, k); if (this.flyT >= 1) this.flyTo = null; }
      this.controls.update();
    } else {
      this.yaw += (this.tYaw - this.yaw) * (reduceMotion ? 1 : 0.08);
      this.pitch += (this.tPitch - this.pitch) * (reduceMotion ? 1 : 0.08);
      if (Math.abs(this.tYaw - this.yaw) > 0.0005) this.kick(300);
      this.placeCamera();
    }
    this.renderer.render(this.scene, this.camera);
  }

  /* public */
  async set(changes) {
    const prev = { ...this.state };
    Object.assign(this.state, changes);
    if (changes.metal && this.metalMat && Object.keys(changes).length === 1) {
      const m = METAL[changes.metal]; this.metalMat.color.set(m.c); this.metalMat.metalness = m.m; this.metalMat.roughness = m.r; this.kick(); return;
    }
    if (changes.finish && Object.keys(changes).length === 1) {
      const f = FINISH[changes.finish];
      this.leaves.forEach((l) => l.pivot.traverse((o) => { if (o.isMesh && Array.isArray(o.material)) o.material.forEach((m) => { m.roughness = f.r; m.clearcoat = f.cc; m.clearcoatRoughness = f.ccr; }); }));
      this.frameMat.roughness = f.r; this.frameMat.clearcoat = f.cc * 0.6; this.kick(); return;
    }
    if (prev.design !== this.state.design || prev.wood !== this.state.wood || changes.finish || changes.metal) {
      this.levers = [];
      await this.buildDoor();
      if (prev.design !== this.state.design) this.resize();
    }
  }
  toggleOpen(force) { const open = force ?? this.target < 0.5; this.target = open ? (DESIGNS[this.state.design].double ? 1.15 : 1.3) : (this.mode === "hero" ? 0.07 : 0); this.kick(3000); return open; }
  setNight(n, lock) { this.lightLocked = !!lock; this.state.night = n; this.applyTheme(); }
}

function plasterTexture() {
  const c = document.createElement("canvas"); c.width = c.height = 256;
  const x = c.getContext("2d"); const d = x.createImageData(256, 256);
  for (let i = 0; i < 256 * 256; i++) { const v = 128 + (Math.random() - 0.5) * 40; d.data[i * 4] = d.data[i * 4 + 1] = d.data[i * 4 + 2] = v; d.data[i * 4 + 3] = 255; }
  x.putImageData(d, 0, 0);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(12, 8); return t;
}

/* ------------------------------------------------------------------ wiring */
function webgl() { try { const c = document.createElement("canvas"); return !!(c.getContext("webgl2") || c.getContext("webgl")); } catch (e) { return false; } }

async function boot() {
  const host = document.querySelector("[data-door3d]");
  if (!host || !webgl()) return;
  const mode = host.dataset.door3d;
  const ds = new DoorScene(host, mode);
  const params = new URLSearchParams(location.search);
  if (mode === "studio") {
    if (DESIGNS[params.get("design")]) ds.state.design = params.get("design");
    if (WOODS[params.get("wood")]) ds.state.wood = params.get("wood");
  }
  try { await ds.init(); } catch (e) { console.warn("3D door unavailable", e); return; }
  window.__door = ds;
  const openBtns = document.querySelectorAll("[data-d3-open]");
  openBtns.forEach((b) => b.addEventListener("click", () => { const o = ds.toggleOpen(); openBtns.forEach((x) => x.setAttribute("aria-pressed", String(o))); }));
  document.querySelectorAll("[data-d3-wood]").forEach((b) => b.addEventListener("click", async () => {
    document.querySelectorAll("[data-d3-wood]").forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    await ds.set({ wood: b.dataset.d3Wood });
  }));
  if (mode === "studio") wireStudio(ds);
}

function wireStudio(ds) {
  const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
  let models = {};
  try { models = JSON.parse($("#studio-models").textContent); } catch (e) { /* */ }
  const title = $("[data-st-title]"), woodName = $("[data-st-wood-name]"), price = $("[data-st-price]"), list = $("[data-st-models]");
  const fmt = (v) => v.toLocaleString("en-IN");
  const radio = (group, attr, val) => $$(`${group} [${attr}]`).forEach((b) => b.setAttribute("aria-checked", String(b.getAttribute(attr) === val)));
  const refresh = () => {
    const s = ds.state, D = DESIGNS[s.design];
    title.textContent = `${D.name.replace(/ door$/, "")} in ${WOODS[s.wood]}`.replace(/^(\w)/, (m) => m.toUpperCase());
    woodName.textContent = WOODS[s.wood];
    radio("[data-st-designs]", "data-design", s.design); radio("[data-st-woods]", "data-wood", s.wood);
    radio("[data-st-finish]", "data-finish", s.finish); radio("[data-st-metal]", "data-metal", s.metal);
    const dims = document.querySelector(".st-dims"); if (dims) dims.textContent = D.double ? "2134 × 1372 × 42 mm · double leaf" : "2134 × 914 × 42 mm · single leaf";
    const m = models[D.family];
    if (m) {
      price.textContent = m.lo ? `${m.name}: ₹${fmt(m.lo)} to ₹${fmt(m.hi)} per sq ft in our catalogue.` : m.name;
      list.innerHTML = m.m.slice(0, 4).map(([id, n, mo, img]) => `<a href="doors.html?door=${encodeURIComponent(id)}"><span><img src="${img}" alt="${n}${mo ? " " + mo : ""}" loading="lazy"></span><span class="mono">${mo || n}</span></a>`).join("");
    }
    const u = new URL(location.href); u.searchParams.set("design", s.design); u.searchParams.set("wood", s.wood); history.replaceState(null, "", u);
  };
  $$("[data-st-designs] [data-design]").forEach((b) => b.addEventListener("click", async () => { radio("[data-st-designs]", "data-design", b.dataset.design); await ds.set({ design: b.dataset.design }); refresh(); }));
  $$("[data-st-woods] [data-wood]").forEach((b) => b.addEventListener("click", async () => { radio("[data-st-woods]", "data-wood", b.dataset.wood); await ds.set({ wood: b.dataset.wood }); refresh(); }));
  $$("[data-st-finish] [data-finish]").forEach((b) => b.addEventListener("click", () => { ds.set({ finish: b.dataset.finish }); refresh(); }));
  $$("[data-st-metal] [data-metal]").forEach((b) => b.addEventListener("click", () => { ds.set({ metal: b.dataset.metal }); refresh(); }));
  const lightBtn = $("[data-d3-light]");
  if (lightBtn) {
    lightBtn.setAttribute("aria-pressed", String(ds.state.night));
    lightBtn.addEventListener("click", () => { const n = !ds.state.night; ds.setNight(n, true); lightBtn.setAttribute("aria-pressed", String(n)); });
    document.addEventListener("themechange", (e) => { if (!ds.lightLocked) lightBtn.setAttribute("aria-pressed", String(e.detail.dark)); });
  }
  const reset = $("[data-d3-reset]"); if (reset) reset.addEventListener("click", () => ds.resetView(false));
  $("[data-st-add]").addEventListener("click", (e) => {
    const s = ds.state, D = DESIGNS[s.design];
    const Q = window.DSDQuote; if (!Q) return;
    Q.add({ id: `studio-${s.design}-${s.wood}-${s.finish}-${s.metal}`, name: `${D.name}, ${WOODS[s.wood]}`, sub: `Door studio · ${s.finish} finish · ${s.metal} handle`, wood: s.wood });
    e.currentTarget.textContent = "Added to your quote list";
    setTimeout(() => (e.currentTarget.textContent = "Add this door to my quote list"), 2200);
  });
  refresh();
}

boot();
