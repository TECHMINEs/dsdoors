"use strict";
(() => {
  const { $, $$, byId, inr, src, hang, still, base, esc, ready } = window.dsd;
  const enf = $("[data-enf]"), stage = $("[data-enf-stage]");
  if (enf) {
    const TOUR = [["chakra", "#3f5d73"], ["dsw-735", "#7a3f35"], ["dsw-2011a", "#2f4f4a"], ["ds-745", "#4a5a3c"], ["dsw-780", "#3d5347"], ["ds-1014", "#b98d3c"], ["dsw-625", "#56354c"], ["ds-733", "#2f5560"], ["dsw-1104", "#96492f"], ["dsw-622", "#3a4450"]];
    const DEPTH = 1000; let k = 0, busy = false, rooms = [], world, G;
    const signW = (W, m) => (m ? Math.min(84, W * 0.22) : Math.max(84, Math.min(W * 0.105, 190))), gapW = (W) => Math.max(20, W * 0.026), pad = () => parseFloat(getComputedStyle($(".enf-copy")).paddingLeft);
    const middle = (W, H) => { const half = (Math.min(H * 0.84, W * 0.45) * byId.chakra.ar) / 2, end = $(".enf-copy").getBoundingClientRect().left + pad() + 6.45 * parseFloat(getComputedStyle($(".enf-copy h1")).fontSize); return Math.min(W - pad() - signW(W) - gapW(W) - half, Math.max(W * 0.675, end + W * 0.055 + half)); };
    const size = () => { const W = stage.clientWidth, H = stage.clientHeight, m = W <= 760; const fy = m ? Math.min(H * 0.8, H - 152) : H * 0.88; const under = m ? $(".enf-copy p").getBoundingClientRect().bottom - stage.getBoundingClientRect().top + 22 : 0; G = { W, H, m, dh: m ? Math.max(190, Math.min(H * 0.46, fy - under)) : Math.min(H * 0.76, W * 0.62), fy, cx: m ? W * 0.56 : middle(W, H) }; stage.style.setProperty("--px", (G.cx / W) * 100 + "%"); };
    const fit = (d) => { const h = d.leaf ? (G.m ? Math.min(G.dh * 1.06, (G.W * 0.9) / d.ar) : Math.min(G.H * 0.84, G.W * 0.45)) : G.dh; return { h, w: h * (d.leaf ? d.ar : d.ar * 0.97 + 0.06) }; };
    const sgn = $("[data-sgn]");
    const stand = (d) => {
      const { W, H, m, fy, cx } = G, g = pad(), sw = signW(W, m), right = cx + fit(d).w / 2, x = m ? W - g - sw / 2 : Math.min(right + gapW(W) + sw / 2, W - g - sw / 2), y = m ? H - 96 : fy + (H - fy) * 0.44, w = sw / 0.836;
      sgn.style.cssText = `left:${x - w * 0.494}px;top:${y - w * 0.606}px;width:${w}px;height:${w * 0.68125}px`;
    };
    let seen = false;
    const fill = () => { seen = true; $$("img[data-src]", stage).forEach((m) => { m.src = m.dataset.src; delete m.dataset.src; }); };
    const mk = (i, depth) => {
      const [id, col] = TOUR[i % TOUR.length], d = byId[id], { h: dh, w } = fit(d), l0 = G.cx - w / 2, t0 = G.fy - dh, o = d.leaf, x0 = o ? l0 + (w * o[0]) / 100 : l0, x1 = o ? l0 + (w * o[2]) / 100 : l0 + w, y0 = o ? t0 + (dh * o[1]) / 100 : t0, r = document.createElement("div");
      r.className = "room3"; r.style.cssText = `--rw:${col};transform:translateZ(${-depth * DEPTH}px)`;
      const L = Math.round(-G.W * 1.6), R = Math.round(G.W * 2.6), T = Math.round(-G.H), b = (cls, l, t, ww, h, x = "") => `<div class="${cls}" style="left:${l}px;top:${t}px;width:${ww}px;height:${h}px;${cls === "r3-w" ? `background-size:640px,100% ${G.fy - T}px;background-position:${-l}px ${-t}px,0 0;` : ""}${x}"></div>`;
      const sk = Math.max(10, G.dh * 0.036), hw = x1 - x0, e0 = l0 + 1, e1 = l0 + w - 1;
      r.innerHTML = b("r3-w", L, T, x0 - L + 1, G.fy - T) + b("r3-w", x1 - 1, T, R - x1, G.fy - T) + b("r3-w", x0, T, hw, y0 - T + 1) + b("r3-sk", L, G.fy - sk, e0 - L, sk) + b("r3-sk", e1, G.fy - sk, R - e1, sk) + b("r3-f", L, G.fy, R - L, DEPTH, "transform:rotateX(90deg)") + `<div class="r3-hang" style="left:${l0}px;top:${t0}px;width:${w}px;height:${dh}px;--DH:${dh}px"></div>`;
      const h = $(".r3-hang", r); r._hung = hang(h, d, { clear: true, tag: G.m ? (id === "chakra" ? "p" : "m") : matchMedia("(max-resolution: 1.4dppx)").matches ? "m" : "l", pri: i === k ? "high" : "low", later: !seen && i !== k }); r._d = d; h.style.cursor = "pointer"; h.setAttribute("role", "button"); h.setAttribute("aria-label", "Open the door"); h.addEventListener("click", next);
      h.addEventListener("mouseenter", () => { if (!busy && r === rooms[0]) r._hung.open(26); }); h.addEventListener("mouseleave", () => { if (!busy && r === rooms[0]) r._hung.open(13); });
      return r;
    };
    const tag = () => { const d = rooms[0]._d, t = $("[data-enf-tag]"); t.href = `door/${d.id}.html`; t.innerHTML = `${d.model ? `<span class="plate">${esc(d.model)}</span>` : ""}<b>${esc(d.name)}</b><span>${d.pair ? "Double-leaf main door" : d.price ? `₹${inr(d.price)} per sq ft*` : "Price on request"}</span>`; const { w } = fit(d); t.style.setProperty("--tx", G.m ? "" : G.W - (G.cx - w / 2 - Math.max(24, G.W * 0.022)) + "px"); if (G.m) t.style.removeProperty("--tx"); stand(d); };
    const build = () => { size(); stage.innerHTML = '<div class="enf-world"></div>'; world = stage.firstChild; rooms = [0, 1, 2].map((n) => mk(k + n, n)); rooms.slice().reverse().forEach((r) => world.append(r)); rooms[0]._hung.open(13); tag(); const imgs = $$("img", rooms[0]); ready(imgs[0]); if (!seen) Promise.all(imgs.map((m) => m.decode().catch(() => {}))).then(fill); };
    function next() {
      if (busy || !rooms.length) return; busy = true;
      const end = () => { rooms.shift().remove(); rooms.forEach((r, n) => (r.style.transform = `translateZ(${-n * DEPTH}px)`)); k++; const nr = mk(k + 2, 2); world.prepend(nr); rooms.push(nr); world.getAnimations().forEach((a) => a.cancel()); enf.classList.remove("go"); busy = false; tag(); rooms[0]._hung.open(13); };
      if (still) return end();
      enf.classList.add("go"); rooms[0]._hung.open(105);
      world.animate([{ transform: "translateZ(0)" }, { transform: `translateZ(${DEPTH}px)` }], { duration: 1900, delay: 480, easing: "cubic-bezier(.55,.02,.22,1)", fill: "forwards" }).onfinish = end;
      [...rooms[0].children].forEach((c) => c.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 420, delay: 480 + 820, fill: "forwards" }));
    }
    $("[data-enf-next]").addEventListener("click", next);
    let rt, was = null; new ResizeObserver(() => {
      const w = stage.clientWidth, h = stage.clientHeight; if (!h || getComputedStyle(stage).position !== "absolute") return;
      if (!was) { was = [w, h]; return build(); }
      if (was[0] === w && (was[1] === h || matchMedia("(hover: none)").matches)) return;
      was = [w, h]; clearTimeout(rt); rt = setTimeout(function go() { if (busy) rt = setTimeout(go, 400); else build(); }, 200);
    }).observe(stage);
  }
  const rack = $("[data-rack]");
  if (rack) {
    const s = $$(".slat", rack), wide = matchMedia("(hover: hover) and (min-width: 761px)"); let at = 4;
    const lay = () => { if (!wide.matches) return; const W = rack.clientWidth, H = rack.clientHeight, w = s.map((x) => H * parseFloat(x.style.getPropertyValue("--ar"))), c = (W - w[at]) / (s.length - 1); s.forEach((x, i) => { const on = i === at, cut = on ? 0 : (w[i] - c) / 2; x.classList.toggle("on", on); if (on) $("img", x).sizes = "320px"; x.style.setProperty("--x", `${i * c + (i > at ? w[at] - c : 0) - cut}px`); x.style.setProperty("--in", `${on ? 0 : cut + 1}px`); if (!on) x.style.setProperty("--in2", `${cut + 1}px`); }); };
    const to = (i) => { if (i !== at) { at = i; lay(); } };
    rack.addEventListener("pointermove", (e) => { if (e.pointerType !== "mouse") return; const r = rack.getBoundingClientRect(); to(Math.max(0, Math.min(s.length - 1, Math.floor(((e.clientX - r.left) / r.width) * s.length)))); });
    s.forEach((x, i) => x.addEventListener("focus", () => to(i))); addEventListener("resize", lay); lay();
  }
  const box = $("[data-try]");
  if (box && window.Warp) {
    const cv = $("canvas", box), w = new window.Warp(cv), picks = ["dsw-1228", "dsw-791", "dsw-1221", "haveli"], strip = $("[data-try-doors]");
    const load = (u) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = no; i.src = u; });
    const go = async (id) => { try { $$("button", strip).forEach((b) => b.setAttribute("aria-pressed", b.dataset.d === id)); w.door(await load(src(id, "l"))); w.render(); } catch { } };
    strip.innerHTML = picks.map((id) => `<button type="button" data-d="${id}" aria-label="${esc(byId[id].name)}"><img src="${src(id, "s")}" alt=""></button>`).join("");
    strip.addEventListener("click", (e) => { const b = e.target.closest("[data-d]"); if (b) go(b.dataset.d); });
    new IntersectionObserver(async (en, io) => { if (!en[0].isIntersecting) return; io.disconnect(); const p = await load(`${base}assets/images/rooms/hall-m.webp`); w.photo(p, 1440); w.corners = window.Warp.SAMPLES.hall.c; w.bright = window.Warp.SAMPLES.hall.b; w.warm = window.Warp.SAMPLES.hall.w; go(picks[0]); }, { rootMargin: "400px" }).observe(box);
  }
})();
