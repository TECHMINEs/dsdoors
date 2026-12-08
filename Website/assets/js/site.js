"use strict";
(() => {
  const root = document.documentElement, base = root.dataset.base || "";
  const $ = (s, e = document) => e.querySelector(s), $$ = (s, e = document) => [...e.querySelectorAll(s)];
  const D = window.DSD, byId = Object.fromEntries(D.doors.map((d) => [d.id, d]));
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
  const inr = (n) => Math.round(n).toLocaleString("en-IN");
  const src = (id, t) => { const z = "smlx", m = byId[id]?.top || "x"; return `${base}assets/images/doors/${id}-${z.indexOf(t) > z.indexOf(m) ? m : t}.webp`; };
  const plate = (m) => (m ? `<span class="plate">${esc(m)}</span>` : "");
  const get = (k, d) => { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch { return d; } };
  const put = (k, v) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { } };

  const ld = $("[data-ld]"); let ready = () => {};
  if (ld && root.classList.contains("ld-on")) {
    const end = () => { ld.style.display = "none"; root.classList.remove("ld-on"); };
    const done = () => { if (ld.classList.contains("off")) return; ld.addEventListener("transitionend", end, { once: true }); requestAnimationFrame(() => ld.classList.add("off")); };
    if (document.readyState === "complete") done(); else addEventListener("load", done, { once: true });
    ready = (im) => im?.decode().then(done, () => {});
    addEventListener("DOMContentLoaded", () => ready($("main img[fetchpriority]")));
  }

  let tt;
  const toast = (html) => { const t = $("[data-toast]"); t.innerHTML = html; t.classList.add("on"); clearTimeout(tt); tt = setTimeout(() => t.classList.remove("on"), 3600); };

  {
    const mq = matchMedia("(prefers-color-scheme: dark)"); let pref = root.dataset.themePref || "system";
    const apply = () => { const dark = pref === "dark" || (pref === "system" && mq.matches); root.dataset.themePref = pref; if (dark) root.dataset.theme = "dark"; else delete root.dataset.theme; $$("[data-theme-set]").forEach((b) => b.setAttribute("aria-pressed", b.dataset.themeSet === pref)); };
    $$("[data-theme-set]").forEach((b) => b.addEventListener("click", () => { pref = b.dataset.themeSet; try { localStorage.setItem("ds-theme", pref); } catch { } apply(); }));
    mq.addEventListener("change", apply);
    addEventListener("pageshow", () => { try { pref = localStorage.getItem("ds-theme") || "system"; } catch { } apply(); });
    apply();
  }

  const setWall = (w) => { root.dataset.wall = w; try { localStorage.setItem("dsd-wall", w); } catch { } $$("[data-paint] button").forEach((b) => b.setAttribute("aria-pressed", b.dataset.w === w)); document.dispatchEvent(new CustomEvent("wall", { detail: w })); };
  $$("[data-paint]").forEach((el) => { el.innerHTML = D.walls.map(([k, n, h]) => `<button type="button" data-w="${k}" style="--p:${h}" aria-label="${n}" title="${n}" aria-pressed="${k === root.dataset.wall}"></button>`).join(""); el.addEventListener("click", (e) => { const b = e.target.closest("[data-w]"); if (b) setWall(b.dataset.w); }); });

  $$("dialog").forEach((d) => { d.addEventListener("click", (e) => { if (e.target === d || e.target.closest("[data-close]")) d.close(); }); });
  const menu = $("#menu"); $("[data-menu]")?.addEventListener("click", () => menu.showModal());
  menu?.addEventListener("click", (e) => { if (e.target.closest("a")) menu.close(); });

  const KEY = "dsd-list";
  const List = {
    all: () => { const v = get(KEY, null); return Array.isArray(v) ? v.filter((x) => x && x.id).map((x) => ({ ...x, model: String(x.model || "").replace("DSW-", "DS-") })) : []; },
    save(v) { put(KEY, v); this.paint(); document.dispatchEvent(new CustomEvent("list")); },
    add(item, quiet) { const v = this.all(); v.push({ uid: Date.now().toString(36) + Math.random().toString(36).slice(2, 6), qty: 1, ...item }); this.save(v); $$(".mylist").forEach((m) => { m.classList.remove("bump"); void m.offsetWidth; m.classList.add("bump"); }); if (!quiet) toast(`${esc(item.name)} is on your list <a href="${base}contact.html">See it</a>`); },
    paint() { const n = this.all().reduce((a, x) => a + (+x.qty || 1), 0); $$("[data-list-n]").forEach((b) => { b.textContent = n; b.hidden = !n; }); },
  };
  if (get(KEY, null) === null) { const old = get("dsd-quote", []); if (Array.isArray(old) && old.length) put(KEY, old.filter((o) => o && o.name).map((o, i) => ({ uid: "o" + i, id: byId[o.id] ? o.id : "x-" + o.id, name: byId[o.id]?.name || o.name, model: byId[o.id]?.model || "", qty: +o.qty || 1, w: 36, h: 84, price: byId[o.id]?.price || 0 }))); }
  List.paint(); addEventListener("pageshow", () => List.paint()); addEventListener("storage", (e) => { if (e.key === KEY) { List.paint(); document.dispatchEvent(new CustomEvent("list")); } });

  function hang(el, d, o = {}) {
    const at = o.later ? "data-src" : "src", s = o.src || src(d.id, o.tag || "l"), pri = o.pri ? ` fetchpriority="${o.pri}"` : "", img = () => `<img ${at}="${s}" alt="" draggable="false"${pri}>`, pc = (n) => n.toFixed(2) + "%", st = `--ar:${d.ar}${d.arch ? "" : `;--c:${d.hex}`}`;
    const wrap = (c, h) => `<span class="dr${c}${o.clear ? " clear" : ""}" style="${st}">${h}</span>`; let h;
    if (d.still) h = wrap(" still", `<span class="dr-o"><span class="dr-l">${img()}</span></span>`);
    else if (d.leaf) {
      const [x0, y0, x1, sp, y1] = d.leaf, pos = `left:${pc(x0)};top:${pc(y0)};width:${pc(x1 - x0)};height:${pc(y1 - y0)}`, rise = pc(((sp - y0) / (y1 - y0)) * 100), t = o.tag || "l", [v, f] = Array.isArray(o.src) ? o.src : [src(d.id + "-v", t), src(d.id + "-f", t)], l = `<img ${at}="${v}" alt="" draggable="false"${pri}>`;
      h = wrap(d.pair ? " own two" : " own", `<span class="dr-v" style="${pos};border-radius:50% 50% 0 0 / ${rise} ${rise} 0 0"></span><span class="dr-o" style="${pos};--rise:${rise}">${d.pair ? `<span class="dr-l">${l}</span><span class="dr-l r">${l}</span>` : `<span class="dr-l${d.right ? " r" : ""}">${l}</span>`}</span><img class="dr-b" ${at}="${f}" alt="" draggable="false"${pri}>`);
    } else if (d.pair) h = wrap(" two", `<span class="dr-o"><span class="dr-l">${img()}</span><span class="dr-l r">${img()}</span></span>`);
    else h = wrap("", `<span class="dr-o"><span class="dr-l${d.right ? " r" : ""}">${img()}</span></span>`);
    el.innerHTML = h; const box = el.firstElementChild;
    return { box, can: !d.still, open(deg) { box.classList.add("sw"); box.style.setProperty("--open", deg); } };
  }
  const held = (e) => { if (e.propertyName === "transform" && e.target.classList?.contains("dr-l")) e.target.style.willChange = e.type === "transitionrun" ? "transform" : ""; };
  ["transitionrun", "transitionend", "transitioncancel"].forEach((n) => document.addEventListener(n, held));
  function latch(el, btn) {
    const set = (on) => { const box = $(".dr", el); if (!box || box.classList.contains("still")) return; box.classList.toggle("open", on); btn?.setAttribute("aria-pressed", on); }, is = () => !!$(".dr.open", el);
    el.addEventListener("click", () => set(!is())); btn?.addEventListener("click", () => set(!is()));
    return { set, is };
  }

  const bar = $("[data-top]");
  if (bar) {
    const stud = $(".stud", bar), pans = $$("[data-pan]", bar), links = $$("[data-m]", bar); let cur = null, over = null, t, ready = false;
    const mid = (el) => { const r = el.getBoundingClientRect(); return r.left + r.width / 2; };
    const run = (el) => { if (!stud) return; const dx = el ? Math.round(mid(el) - mid(stud.parentElement)) : 0; stud.style.setProperty("--dx", dx + "px"); stud.style.setProperty("--rot", Math.round(dx / 50) * 45 + "deg"); };
    const fill = () => { if (ready) return; ready = true; $$("img[data-src]", bar).forEach((i) => { i.src = i.dataset.src; }); };
    const set = (k) => { clearTimeout(t); if (k === cur) return; fill(); bar.classList.toggle("swap", !!(k && cur)); cur = k; pans.forEach((p) => { const on = p.dataset.pan === k; p.classList.toggle("on", on); p.inert = !on; }); links.forEach((a) => a.setAttribute("aria-expanded", a.dataset.m === k)); run(k ? links.find((a) => a.dataset.m === k) : over); };
    const soon = (k) => { clearTimeout(t); t = setTimeout(() => set(k), k ? (cur ? 70 : 150) : 260); };
    const mouse = (f) => (e) => { if (e.pointerType === "mouse") f(e); };
    bar.addEventListener("pointerenter", mouse(() => setTimeout(fill, 60)), { once: true });
    $$(".nav li", bar).forEach((li) => { const a = $("a", li); li.addEventListener("pointerenter", mouse(() => { over = li; run(li); soon(a.dataset.m || null); })); });
    bar.addEventListener("pointerleave", mouse(() => { over = null; soon(null); run(cur ? links.find((a) => a.dataset.m === cur) : null); }));
    const mast = $(".mast", bar), stick = () => bar.classList.toggle("stuck", scrollY >= mast.offsetHeight - 2); stick(); addEventListener("scroll", stick, { passive: true }); addEventListener("resize", stick);
    [mast, $(".nav-e", bar)].forEach((x) => x.addEventListener("pointerenter", mouse(() => { over = null; soon(null); run(null); })));
    pans.forEach((p) => p.addEventListener("pointerenter", mouse(() => { over = null; clearTimeout(t); run(links.find((a) => a.dataset.m === cur)); })));
    bar.addEventListener("keydown", (e) => { const a = e.target.closest("[data-m]"); if (a && e.key === "ArrowDown") { e.preventDefault(); set(a.dataset.m); $(`#pan-${a.dataset.m} a`).focus(); } else if (e.key === "Escape" && cur) { const l = links.find((x) => x.dataset.m === cur), inside = e.target.closest("[data-pan]"); set(null); if (inside) l.focus(); } });
    bar.addEventListener("focusout", (e) => { if (cur && e.relatedTarget && !bar.contains(e.relatedTarget)) set(null); });
    bar.addEventListener("click", (e) => { if (e.target.closest(".pan a")) setTimeout(() => set(null), 80); });
    addEventListener("scroll", () => { if (cur) set(null); }, { passive: true }); addEventListener("pageshow", (e) => { if (e.persisted) set(null); });
  }

  const Z = $("[data-zoom]"), st = $("[data-zoom-st]"); let look = () => {};
  if (Z) {
    let s = 1, x = 0, y = 0, min = 1, w = 1, h = 1, im = null; const pts = new Map(); let pd = 0;
    const draw = () => { if (im) im.style.transform = `translate(${x}px,${y}px) scale(${s})`; };
    const clamp = () => { const W = st.clientWidth, H = st.clientHeight, iw = w * s, ih = h * s; x = iw < W ? (W - iw) / 2 : Math.min(0, Math.max(W - iw, x)); y = ih < H ? (H - ih) / 2 : Math.min(0, Math.max(H - ih, y)); draw(); };
    const zoomAt = (cx, cy, f) => { const n = Math.max(min, Math.min(1.6, s * f)); x = cx - ((cx - x) * n) / s; y = cy - ((cy - y) * n) / s; s = n; clamp(); };
    const fit = () => { min = Math.min(st.clientWidth / w, st.clientHeight / h); s = min; clamp(); };
    look = (url, title, low) => { st.innerHTML = ""; $("[data-zoom-t]").textContent = title; Z.showModal(); im = new Image(); im.alt = title; im.draggable = false; const place = () => { w = im.naturalWidth || 1; h = im.naturalHeight || 1; if (low && h > w) { w = (3840 * w) / h; h = 3840; } im.style.width = w + "px"; im.style.height = h + "px"; fit(); setTimeout(() => zoomAt(st.clientWidth / 2, st.clientHeight * 0.36, still ? 1 : 1), 0); }; im.onload = () => { place(); if (low) { const big = new Image(); big.onload = () => { im.onload = null; im.src = big.src; }; big.src = url; } }; im.src = low || url; st.append(im); };
    st.addEventListener("wheel", (e) => { e.preventDefault(); zoomAt(e.clientX, e.clientY, Math.exp(-e.deltaY * 0.0022)); }, { passive: false });
    st.addEventListener("pointerdown", (e) => { pts.set(e.pointerId, [e.clientX, e.clientY]); st.setPointerCapture(e.pointerId); });
    st.addEventListener("pointermove", (e) => { const p = pts.get(e.pointerId); if (!p) return; if (pts.size === 1) { x += e.clientX - p[0]; y += e.clientY - p[1]; clamp(); } pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pd) zoomAt((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, d / pd); pd = d; } });
    ["pointerup", "pointercancel"].forEach((n) => st.addEventListener(n, (e) => { pts.delete(e.pointerId); pd = 0; }));
    st.addEventListener("dblclick", (e) => zoomAt(e.clientX, e.clientY, s > min * 1.6 ? 0.01 : 3));
    $("[data-zoom-in]").addEventListener("click", () => zoomAt(st.clientWidth / 2, st.clientHeight / 2, 1.6)); $("[data-zoom-out]").addEventListener("click", () => zoomAt(st.clientWidth / 2, st.clientHeight / 2, 1 / 1.6));
    Z.addEventListener("keydown", (e) => { const k = { "+": 1.4, "=": 1.4, "-": 1 / 1.4 }[e.key]; if (k) zoomAt(st.clientWidth / 2, st.clientHeight / 2, k); const m = { ArrowLeft: [80, 0], ArrowRight: [-80, 0], ArrowUp: [0, 80], ArrowDown: [0, -80] }[e.key]; if (m) { x += m[0]; y += m[1]; clamp(); e.preventDefault(); } });
    addEventListener("resize", () => { if (Z.open) fit(); });
    document.addEventListener("click", (e) => { const b = e.target.closest("[data-look]"); if (b) { const u = b.dataset.look; look(base + u, b.dataset.lookT || "", b.dataset.low ? base + b.dataset.low : ""); } });
  }

  const film = $("[data-film]");
  document.addEventListener("click", (e) => { const b = e.target.closest("[data-yt]"); if (!b) return; $("[data-film-st]").innerHTML = `<iframe src="https://www.youtube-nocookie.com/embed/${encodeURIComponent(b.dataset.yt)}?autoplay=1&rel=0" title="Video" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" referrerpolicy="strict-origin-when-cross-origin"></iframe>`; film.showModal(); });
  film?.addEventListener("close", () => ($("[data-film-st]").innerHTML = ""));

  $$("[data-tone]").forEach((a) => { const d = byId[a.dataset.tone], n = a.closest(".tones-w")?.querySelector("[data-tone-n]"); const show = () => { if (n) n.textContent = [d.name, d.model, d.price ? `₹${inr(d.price)} per sq ft*` : ""].filter(Boolean).join(", "); }; a.addEventListener("mouseenter", show); a.addEventListener("focus", show); });

  $$("[data-year]").forEach((y) => (y.textContent = new Date().getFullYear()));
  const copy = async (t) => { try { await navigator.clipboard.writeText(t); return true; } catch { const a = document.createElement("textarea"); a.value = t; a.style.cssText = "position:fixed;opacity:0"; document.body.append(a); a.select(); let ok = false; try { ok = document.execCommand("copy"); } catch { } a.remove(); return ok; } };
  window.dsd = { $, $$, D, byId, base, esc, inr, src, plate, get, put, toast, List, hang, latch, setWall, copy, still, look, ready };
})();
