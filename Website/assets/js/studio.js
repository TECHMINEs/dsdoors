"use strict";
(() => {
  const { $, $$, D, byId, base, esc, inr, src, plate, List, hang, latch, toast, copy, setWall } = window.dsd, Warp = window.Warp;
  const q = new URLSearchParams(location.search), root = $("[data-studio]");
  const S = { id: byId[q.get("door")] ? q.get("door") : "dsw-735", stain: D.stains.some(([k]) => k === q.get("stain")) ? q.get("stain") : "asmade", mode: "wall", kind: "all" };
  if (q.get("wall") && D.walls.some(([k]) => k === q.get("wall"))) setWall(q.get("wall"));
  const load = (u) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u; });
  const el = $("[data-st-hang]"), openB = $("[data-open]"), own = $("[data-st-own]"), cv = $("canvas", own), hb = $("[data-st-h]"), drop = $("[data-st-drop]");
  const W = new Warp(cv); let sw = null, pic = null, tok = 0, old = [];
  const blob = (c) => new Promise((r) => c.toBlob((b) => r(URL.createObjectURL(b)), "image/webp", 0.9));
  const parts = async (d, c) => { const [x0, y0, x1, , y1] = d.leaf, w = c.width / 100, h = c.height / 100; return Promise.all([["-v", x0 * w, y0 * h, (x1 - x0) * w, (y1 - y0) * h], ["-f", 0, 0, c.width, c.height]].map(async ([p, l, t, pw, ph]) => { const m = await load(src(d.id + p, "l")), k = document.createElement("canvas"), x = k.getContext("2d"); k.width = m.naturalWidth; k.height = m.naturalHeight; x.drawImage(c, l, t, pw, ph, 0, 0, k.width, k.height); x.globalCompositeOperation = "destination-in"; x.drawImage(m, 0, 0); return blob(k); })); };

  async function draw() {
    const t = ++tok, d = byId[S.id]; $("[data-st-name]").textContent = d.name; $("[data-st-meta]").innerHTML = [plate(d.model), d.price ? ` ₹${inr(d.price)} per sq ft*` : " Price on request"].join(""); $("[data-st-link]").href = `door/${d.id}.html`; $("[data-st-stain-n]").textContent = D.stains.find(([k]) => k === S.stain)[1];
    $$("[data-d]").forEach((b) => b.setAttribute("aria-selected", b.dataset.d === S.id)); $$("[data-s]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.s === S.stain)); openB.hidden = d.still || S.mode !== "wall";
    const p = new URLSearchParams(); p.set("door", S.id); if (S.stain !== "asmade") p.set("stain", S.stain); history.replaceState(null, "", `?${p}${location.hash}`);
    const im = await load(src(S.id, "l")); if (t !== tok) return; const c = S.stain === "asmade" ? im : Warp.stain(im, S.stain); let use;
    if (c !== im) { use = d.leaf ? await parts(d, c) : await blob(c); if (t !== tok) return; const o = old; old = [use].flat(); setTimeout(() => o.forEach((u) => URL.revokeObjectURL(u)), 3000); }
    pic = c;
    const a = sw.is(); el.style.setProperty("--ar", d.ar); hang(el, d, { src: use }); sw.set(a); W.door(c); W.render();
  }
  sw = latch(el, openB);

  const kinds = $("[data-st-kinds]"), ds = $("[data-st-doors]");
  kinds.innerHTML = [["all", "All"], ...Object.entries(D.short)].map(([k, n]) => `<button type="button" class="chip" data-k="${k}" aria-pressed="${k === "all"}">${esc(n)}</button>`).join("");
  const doors = () => { ds.innerHTML = D.doors.filter((d) => S.kind === "all" || d.kind === S.kind).sort((a, b) => (a.top === "m") - (b.top === "m")).map((d) => `<button type="button" role="option" data-d="${d.id}" aria-selected="${d.id === S.id}" aria-label="${esc(d.name)} ${esc(d.model)}" title="${esc(d.name)}"><img src="${src(d.id, "s")}" alt="" loading="lazy"></button>`).join(""); };
  kinds.addEventListener("click", (e) => { const b = e.target.closest("[data-k]"); if (!b) return; S.kind = b.dataset.k; $$("[data-k]", kinds).forEach((x) => x.setAttribute("aria-pressed", x === b)); doors(); });
  ds.addEventListener("click", (e) => { const b = e.target.closest("[data-d]"); if (b) { S.id = b.dataset.d; draw(); } });
  $("[data-st-stains]").innerHTML = D.stains.map(([k, n]) => `<button type="button" data-s="${k}" aria-label="${n}" title="${n}" style="--s:${k === "asmade" ? "conic-gradient(#c1894c 0 25%,#5d4333 0 50%,#7a3523 0 75%,#312f2e 0)" : Warp.RAMP[k][k === "white" ? 3 : 2]}"></button>`).join("");
  $("[data-st-stains]").addEventListener("click", (e) => { const b = e.target.closest("[data-s]"); if (b) { S.stain = b.dataset.s; draw(); } });
  doors();

  function mode(m) { S.mode = m; $$("[data-mode]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.mode === m)); $("[data-st-wall]").hidden = m !== "wall"; own.hidden = m !== "own"; $$("[data-only]").forEach((g) => (g.hidden = g.dataset.only !== m)); const d = byId[S.id]; openB.hidden = m !== "wall" || d.still; const ph = m === "own" && W.hasP; $("[data-st-ba]").hidden = !ph; $("[data-st-new]").hidden = !ph; if (m === "own") { drop.hidden = W.hasP; fit(); } }
  $$("[data-mode]").forEach((b) => b.addEventListener("click", () => mode(b.dataset.mode)));

  const names = ["Top left", "Top right", "Bottom right", "Bottom left"];
  hb.innerHTML = `<svg aria-hidden="true"><path/></svg>` + names.map((n, i) => `<button type="button" data-c="${i}" aria-label="${n} corner"></button>`).join("");
  function fit() { if (own.hidden || !W.hasP) { hb.hidden = true; return; } hb.hidden = false; const b = own.getBoundingClientRect(), r = cv.getBoundingClientRect(), pts = W.corners.map(([x, y]) => [r.left - b.left + x * r.width, r.top - b.top + y * r.height]); $$("[data-c]", hb).forEach((h, i) => { h.style.left = pts[i][0] + "px"; h.style.top = pts[i][1] + "px"; }); $("path", hb).setAttribute("d", "M" + pts.map((p) => p.map((v) => v.toFixed(1)).join(" ")).join("L") + "Z"); }
  const move = (i, x, y) => { W.corners[i] = [Math.max(-0.2, Math.min(1.2, x)), Math.max(-0.2, Math.min(1.2, y))]; W.render(); fit(); };
  hb.addEventListener("pointerdown", (e) => { const h = e.target.closest("[data-c]"); if (!h) return; e.preventDefault(); h.setPointerCapture(e.pointerId); const i = +h.dataset.c, mv = (ev) => { const r = cv.getBoundingClientRect(); move(i, (ev.clientX - r.left) / r.width, (ev.clientY - r.top) / r.height); }; h.addEventListener("pointermove", mv); h.addEventListener("pointerup", () => { h.removeEventListener("pointermove", mv); h.focus(); }, { once: true }); });
  hb.addEventListener("keydown", (e) => { const h = e.target.closest("[data-c]"), k = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, -1], ArrowDown: [0, 1] }[e.key]; if (!h || !k) return; e.preventDefault(); const s = e.shiftKey ? 0.01 : 0.002, i = +h.dataset.c; move(i, W.corners[i][0] + k[0] * s, W.corners[i][1] + k[1] * s); });
  addEventListener("resize", fit); new ResizeObserver(fit).observe(cv);
  const rng = (n) => $(`[data-st-r="${n}"]`), sync = () => { rng("bright").value = W.bright * 100; rng("warm").value = W.warm * 200; };
  $$("[data-st-r]").forEach((r) => r.addEventListener("input", () => { W.bright = rng("bright").value / 100; W.warm = rng("warm").value / 200; W.render(); }));
  $("[data-st-auto]").addEventListener("click", () => { W.auto(); sync(); W.render(); });
  function start(im, c, b, w) { if (!W.ok) { toast("This browser cannot draw the door into a photo"); return; } W.photo(im, 2200); const ar = byId[S.id].ar, ph = W.cv.width / W.cv.height, hh = 0.62, ww = Math.min(0.7, (hh * ar) / ph); W.corners = (c || [[0.5 - ww / 2, 0.22], [0.5 + ww / 2, 0.22], [0.5 + ww / 2, 0.22 + hh], [0.5 - ww / 2, 0.22 + hh]]).map((p) => [...p]); if (b) { W.bright = b; W.warm = w; } else W.auto(); sync(); drop.hidden = true; W.render(); mode("own"); requestAnimationFrame(fit); if (!c) toast("Drag the four corners onto your doorway"); }
  $$("[data-st-file]").forEach((i) => i.addEventListener("change", async () => { const f = i.files[0]; if (!f) return; try { const u = URL.createObjectURL(f), im = await load(u); start(im); URL.revokeObjectURL(u); } catch { toast("That file would not open as a photo"); } i.value = ""; }));
  $$("[data-sample]").forEach((b) => b.addEventListener("click", async () => { const s = Warp.SAMPLES[b.dataset.sample]; let im; try { im = await load(`${base}assets/images/rooms/${b.dataset.sample}-m.webp`); } catch { toast("That picture did not load. Please try again"); return; } if (b.dataset.sample === "hall" && byId[S.id].ar < 0.6) { S.id = "dsw-1228"; draw(); } start(im, s.c, s.b, s.w); }));
  own.addEventListener("dragover", (e) => e.preventDefault()); own.addEventListener("drop", async (e) => { e.preventDefault(); const f = e.dataTransfer.files[0]; if (!f) return; try { const u = URL.createObjectURL(f), im = await load(u); start(im); URL.revokeObjectURL(u); } catch { toast("That file would not open as a photo"); } });
  $("[data-st-new]").addEventListener("click", () => { W.hasP = false; drop.hidden = false; mode("own"); });
  const ba = $("[data-st-ba]"), before = (v) => { W.mix = v; W.render(); hb.style.opacity = v; }; ["pointerdown", "keydown"].forEach((n) => ba.addEventListener(n, () => before(0))); ["pointerup", "pointerleave", "keyup", "blur"].forEach((n) => ba.addEventListener(n, () => before(1)));

  $("[data-st-add]").addEventListener("click", () => { const d = byId[S.id]; List.add({ id: d.id, name: d.name, model: d.model, w: d.ar > 0.6 ? 60 : 36, h: 96, price: d.price, stain: S.stain === "asmade" ? "" : D.stains.find(([k]) => k === S.stain)[1] }); });
  $("[data-st-share]").addEventListener("click", async () => { const u = new URL(location.href); u.hash = ""; u.searchParams.set("wall", document.documentElement.dataset.wall); toast((await copy(u.href)) ? "Link copied" : u.href); });
  $("[data-st-save]").addEventListener("click", async () => {
    let c = cv; const d = byId[S.id];
    if (S.mode === "wall") { const im = pic || (await load(src(S.id, "l"))), H = 2000, Wd = 1600; c = document.createElement("canvas"); c.width = Wd; c.height = H; const x = c.getContext("2d"), cs = getComputedStyle(document.documentElement).getPropertyValue("--wall").trim(); x.fillStyle = cs; x.fillRect(0, 0, Wd, H); const pl = await load(`${base}assets/images/ui/plaster.webp`); x.globalCompositeOperation = "soft-light"; for (let a = 0; a < Wd; a += 900) for (let b = 0; b < H; b += 900) x.drawImage(pl, a, b); x.globalCompositeOperation = "source-over"; const g = x.createLinearGradient(0, 0, 0, H); g.addColorStop(0, "rgba(255,255,255,.12)"); g.addColorStop(1, "rgba(0,0,0,.2)"); x.fillStyle = g; x.fillRect(0, 0, Wd, H); const fy = H * 0.88; x.fillStyle = "#f2f0ea"; x.fillRect(0, fy - 26, Wd, 26); const fl = x.createLinearGradient(0, fy, 0, H); fl.addColorStop(0, "#a5a49c"); fl.addColorStop(1, "#cfcec6"); x.fillStyle = fl; x.fillRect(0, fy, Wd, H - fy); const dh = H * 0.76, dw = Math.min(Wd * 0.86, dh * d.ar), dh2 = dw / d.ar; x.shadowColor = "rgba(0,0,0,.45)"; x.shadowBlur = 28; x.shadowOffsetX = 12; if (!d.leaf) { const f = dh2 * 0.031, l = (Wd - dw) / 2 - f, t = fy - dh2 - f; x.fillStyle = d.hex; x.fillRect(l, t, dw + 2 * f, dh2 + f); x.shadowColor = "transparent"; const gr = x.createLinearGradient(l, 0, l + f, 0); gr.addColorStop(0, "rgba(0,0,0,.05)"); gr.addColorStop(1, "rgba(0,0,0,.6)"); x.fillStyle = gr; x.fillRect(l, t, dw + 2 * f, dh2 + f); } x.drawImage(im, (Wd - dw) / 2, fy - dh2, dw, dh2); x.shadowColor = "transparent"; }
    else { if (!W.hasP) { toast("Choose a photo first"); return; } W.render(); }
    c.toBlob((b) => { if (!b) return; const a = document.createElement("a"); a.href = URL.createObjectURL(b); a.download = `ds-doors-${S.id}.jpg`; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 4000); }, "image/jpeg", 0.92);
  });
  draw(); if (location.hash === "#yours") mode("own"); else mode("wall");
})();
