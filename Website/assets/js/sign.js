"use strict";
(() => {
  const { $, still, base } = window.dsd, sgn = $("[data-sgn]");
  if (!sgn) return;
  if (still) { sgn.disabled = true; sgn.setAttribute("aria-label", "The D S D sign"); return; }
  const ANG = [0, 4, 9, 15, 22, 30, 39, 48, 57, 66, 75, 84, 93, 102, 111, 120, 129, 138, 147, 156, 165, 174, 183, 192, 201, 210, 219, 228, 237, 246, 255, 264, 273, 282, 291, 300, 309, 318, 330, 338, 345, 351, 356];
  const W = 480, H = 327, X0 = 63, CW = 348, CH = 243, COLS = 8, CUT = [0, 120, 233, 348], TAU = Math.PI * 2;
  const th = [0, 0, 0], om = [0, 0, 0], cv = document.createElement("canvas"), cx = cv.getContext("2d"), off = document.createElement("canvas"), ox = off.getContext("2d");
  cv.width = W; cv.height = H; off.width = CW; off.height = CH;
  let sheet, log, loading, raf = 0, last = 0;
  const pic = async (n) => { const i = new Image(); i.src = `${base}assets/images/brand/${n}.webp`; await i.decode(); return i; };
  const load = () => (loading ||= Promise.all([pic("dsd-turn"), pic("dsd-log")]).then(([a, b]) => { sheet = a; log = b; draw(); sgn.append(cv); sgn.classList.add("live"); }).catch(() => { loading = null; }));
  const cell = (n, p, a) => { if (a <= 0) return; const l = CUT[p], w = CUT[p + 1] - l; ox.globalAlpha = a; ox.drawImage(sheet, (n % COLS) * CW + l, Math.floor(n / COLS) * CH, w, CH, l, 0, w, CH); };
  function draw() {
    ox.globalCompositeOperation = "source-over"; ox.clearRect(0, 0, CW, CH); ox.globalCompositeOperation = "lighter";
    th.forEach((t, p) => { const d = ((((t % TAU) + TAU) % TAU) * 180) / Math.PI; let n = ANG.length - 1; while (ANG[n] > d) n--; const to = n + 1 < ANG.length ? ANG[n + 1] : 360, f = (d - ANG[n]) / (to - ANG[n]); cell(n, p, 1 - f); cell((n + 1) % ANG.length, p, f); });
    cx.clearRect(0, 0, W, H); cx.drawImage(log, 0, 0); cx.drawImage(off, X0, 0);
  }
  function step(now) {
    let left = Math.min(0.05, (now - last) / 1000), moving = false; last = now;
    while (left > 0) { const h = Math.min(0.004, left); left -= h; for (let p = 0; p < 3; p++) { om[p] += (-30 * Math.sin(th[p]) - 1.7 * om[p]) * h; th[p] += om[p] * h; } }
    for (let p = 0; p < 3; p++) { const a = Math.atan2(Math.sin(th[p]), Math.cos(th[p])); if (Math.abs(a) < 0.006 && Math.abs(om[p]) < 0.05) { th[p] = 0; om[p] = 0; } else { moving = true; if (Math.abs(om[p]) < 0.02 && Math.abs(a) > 3.1) om[p] += 0.4; } }
    draw(); raf = moving ? requestAnimationFrame(step) : 0;
  }
  const wake = () => { if (sheet && !raf) { last = performance.now(); raf = requestAnimationFrame(step); } };
  const push = (p, v, wait = 0) => load().then(() => { if (!sheet) return; if (wait) setTimeout(() => { om[p] = v; wake(); }, wait); else { om[p] = v; wake(); } });
  const at = (e) => { const r = sgn.getBoundingClientRect(), x = ((e.clientX - r.left) / r.width) * W - X0, y = ((e.clientY - r.top) / r.height) * H; if (x < 0 || x >= CW || y > CH) return null; const p = x < CUT[1] ? 0 : x < CUT[2] ? 1 : 2; return { p, side: x > (CUT[p] + CUT[p + 1]) / 2 ? 1 : -1, w: ((CUT[p + 1] - CUT[p]) / W) * r.width }; };
  let px = 0, pt = 0, held = null, gone = 0;
  const brush = (e) => {
    const h = held !== null ? { p: held, w: sgn.clientWidth * 0.24 } : at(e), dx = e.clientX - px, dt = Math.max(4, e.timeStamp - pt); px = e.clientX; pt = e.timeStamp; gone += Math.abs(dx);
    if (!h || !sheet || dt > 120) return;
    const v = Math.max(-24, Math.min(24, (dx / dt) * 1000 / (h.w * 0.5))); om[h.p] += (v - om[h.p]) * 0.35; wake();
  };
  sgn.addEventListener("pointermove", (e) => { if (e.pointerType === "mouse" || held !== null) brush(e); });
  sgn.addEventListener("pointerdown", (e) => { load(); px = e.clientX; pt = e.timeStamp; gone = 0; held = at(e)?.p ?? null; if (held !== null) sgn.setPointerCapture(e.pointerId); });
  ["pointerup", "pointercancel"].forEach((n) => sgn.addEventListener(n, () => { held = null; }));
  sgn.addEventListener("click", (e) => {
    const h = e.detail ? at(e) : null;
    if (e.detail && gone > 8) return;
    if (!h) [0, 1, 2].forEach((p) => push(p, 13.5, p * 130));
    else [0, 1, 2].forEach((p) => push(p, h.side * (p === h.p ? 14 : 3.2), Math.abs(p - h.p) * 120));
  });
  let greeted = false;
  sgn.closest("section").addEventListener("pointermove", (e) => { if (greeted || e.pointerType !== "mouse" || navigator.connection?.saveData) return; greeted = true; load().then(() => { [0, 1, 2].forEach((p) => push(p, 1.9, p * 140)); }); });
})();
