/* D.S. Doors India Ltd. - site behaviour.
   Theme, banner and compact bar, menu, smooth scrolling, the door-leaf page transition,
   reveals, the catalogue (filters, search, side panel), the quote list, and the
   How-we-make page. The 3D door lives in door3d.mjs. */
"use strict";

const root = document.documentElement;
root.classList.add("js");
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches || /[?&]static\b/.test(location.search);
const finePointer = window.matchMedia("(hover: hover) and (pointer: fine)").matches;
const hasGSAP = () => typeof window.gsap !== "undefined";
let lenis = null;

const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* storage blocked */ } },
};
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

/* ---------------- Day and night ---------------- */
function setupTheme() {
  const mq = window.matchMedia("(prefers-color-scheme: dark)");
  let pref = root.dataset.themePref || "system";
  const apply = () => {
    const dark = pref === "dark" || (pref === "system" && mq.matches);
    root.dataset.themePref = pref;
    if (dark) root.dataset.theme = "dark"; else delete root.dataset.theme;
    $$("[data-theme-set]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.themeSet === pref)));
    document.dispatchEvent(new CustomEvent("themechange", { detail: { dark } }));
  };
  $$("[data-theme-set]").forEach((b) => b.addEventListener("click", () => {
    pref = b.dataset.themeSet;
    try { localStorage.setItem("ds-theme", pref); } catch (e) { /* storage blocked */ }
    apply();
  }));
  mq.addEventListener("change", () => { if (pref === "system") apply(); });
  const reread = () => { let p = "system"; try { p = localStorage.getItem("ds-theme") || "system"; } catch (e) { /* */ } if (p !== pref) { pref = p; apply(); } };
  window.addEventListener("pageshow", reread);
  window.addEventListener("storage", (e) => { if (e.key === "ds-theme") reread(); });
  apply();
}

/* ---------------- Banner, compact bar, menu ---------------- */
function setupMasthead() {
  const mast = $(".masthead"), bar = $(".minibar");
  if (!mast || !bar) return;
  const update = () => {
    const show = mast.getBoundingClientRect().bottom < 0;
    bar.classList.toggle("show", show);
    bar.setAttribute("aria-hidden", String(!show));
    $$("a, button", bar).forEach((el) => (el.tabIndex = show ? 0 : -1));
  };
  update();
  window.addEventListener("scroll", update, { passive: true });
}

function trapFocus(container, e) {
  if (e.key !== "Tab") return;
  const f = $$("a[href], button:not([disabled]), input, select, textarea", container).filter((el) => el.offsetParent !== null);
  if (!f.length) return;
  const first = f[0], last = f[f.length - 1];
  if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
  else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
}

function setupMenu() {
  const menu = $("#menu");
  if (!menu) return;
  let last = null;
  const open = () => { last = document.activeElement; menu.classList.add("open"); menu.setAttribute("aria-hidden", "false"); $$("[data-menu-open]").forEach((b) => b.setAttribute("aria-expanded", "true")); if (lenis) lenis.stop(); document.body.style.overflow = "hidden"; setTimeout(() => $(".menu-close", menu).focus(), 60); };
  const close = () => { menu.classList.remove("open"); menu.setAttribute("aria-hidden", "true"); $$("[data-menu-open]").forEach((b) => b.setAttribute("aria-expanded", "false")); if (lenis) lenis.start(); document.body.style.overflow = ""; if (last) last.focus(); };
  $$("[data-menu-open]").forEach((b) => b.addEventListener("click", open));
  $(".menu-close", menu).addEventListener("click", close);
  menu.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); trapFocus(menu, e); });
  $$("a", menu).forEach((a) => a.addEventListener("click", () => setTimeout(close, 50)));
}

/* ---------------- Smooth scrolling ---------------- */
function setupSmoothScroll() {
  if (reduceMotion || typeof window.Lenis === "undefined" || !finePointer) return;
  lenis = new window.Lenis({ lerp: 0.11, wheelMultiplier: 1, smoothWheel: true });
  const raf = (t) => { lenis.raf(t); requestAnimationFrame(raf); };
  requestAnimationFrame(raf);
  if (hasGSAP() && window.ScrollTrigger) lenis.on("scroll", window.ScrollTrigger.update);
  window.__lenis = lenis;
  document.addEventListener("click", (e) => {
    const a = e.target.closest('a[href^="#"]');
    if (!a || a.getAttribute("href") === "#") return;
    const t = document.getElementById(a.getAttribute("href").slice(1));
    if (!t) return;
    e.preventDefault();
    lenis.scrollTo(t, { offset: -70 });
    history.replaceState(null, "", a.getAttribute("href"));
  });
}

/* ---------------- Loader (Home, once a visit) ---------------- */
function setupLoader() {
  const loader = $(".loader");
  if (!loader) return;
  let seen = false;
  try { seen = sessionStorage.getItem("dsd-loaded") === "1"; sessionStorage.setItem("dsd-loaded", "1"); } catch (e) { /* */ }
  if (seen || reduceMotion || root.classList.contains("wipe-in")) { root.classList.add("no-loader"); return; }
  const b = $(".loader-year b", loader);
  // the year runs back from today to the year it all began
  const t0 = performance.now(), from = new Date().getFullYear(), to = 1977;
  const tick = (now) => {
    const k = Math.min(1, (now - t0) / 1100);
    b.textContent = Math.round(from + (to - from) * (1 - Math.pow(1 - k, 3)));
    if (k < 1) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
  setTimeout(() => {
    loader.style.transition = "opacity .7s cubic-bezier(.22,1,.36,1), transform .9s cubic-bezier(.22,1,.36,1)";
    loader.style.opacity = "0";
    setTimeout(() => root.classList.add("loaded"), 750);
  }, 1500);
}

/* ---------------- Page transition: two door leaves close, and open on the next page ---------------- */
function setupPageTransitions() {
  const wipe = $(".wipe");
  let stored = null;
  try { stored = sessionStorage.getItem("dsd-wipe"); sessionStorage.removeItem("dsd-wipe"); } catch (e) { /* */ }
  if (!wipe || !hasGSAP() || reduceMotion) { root.classList.remove("wipe-in"); return; }
  const under = $(".wipe-under", wipe), L = $(".leaf-l", wipe), R = $(".leaf-r", wipe), plate = $(".wipe-plate", wipe), label = $(".wipe-label", wipe);
  const NAMES = { "": "Home", index: "Home", doors: "Doors", interiors: "Interiors", making: "How we make", studio: "Door studio", company: "Company", contact: "Contact" };
  const nameFor = (u) => NAMES[u.pathname.split("/").pop().replace(/\.html$/, "")] || "";
  gsap.set(L, { rotationY: stored ? 0 : -100 }); gsap.set(R, { rotationY: stored ? 0 : 100 });
  if (stored) {
    label.textContent = nameFor(location) || stored;
    wipe.classList.add("active");
    gsap.set(under, { opacity: .85 }); gsap.set(plate, { opacity: 1 });
    root.classList.remove("wipe-in");
    gsap.timeline({ delay: 0.12, onComplete: () => wipe.classList.remove("active") })
      .to(plate, { opacity: 0, duration: 0.25, ease: "power1.in" }, 0)
      .to(L, { rotationY: -100, duration: 1.05, ease: "power3.inOut" }, 0.12)
      .to(R, { rotationY: 100, duration: 1.05, ease: "power3.inOut" }, 0.16)
      .to(under, { opacity: 0, duration: 0.8, ease: "power2.out" }, 0.35);
  }
  const internal = (a) => {
    if (a.hasAttribute("data-sister") || a.target === "_blank" || a.hasAttribute("download")) return null;
    const u = new URL(a.href, location.href);
    const base = location.pathname.replace(/[^/]*$/, "");
    if (u.origin !== location.origin || !u.pathname.startsWith(base) || u.pathname.slice(base.length).includes("/")) return null;
    if (u.pathname === location.pathname && u.hash) return null;
    return /\.html$|\/$/.test(u.pathname) ? u : null;
  };
  const seen = new Set();
  const prefetch = (e) => {
    const a = e.target.closest && e.target.closest("a[href]");
    const u = a && internal(a);
    if (!u || seen.has(u.pathname)) return;
    seen.add(u.pathname);
    document.head.appendChild(Object.assign(document.createElement("link"), { rel: "prefetch", href: u.href }));
  };
  document.addEventListener("pointerover", prefetch, { passive: true });
  let leaving = false;
  document.addEventListener("click", (e) => {
    const a = e.target.closest("a[href]");
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
    const u = internal(a);
    if (!u || u.href === location.href) return;
    e.preventDefault();
    if (leaving) return;
    leaving = true;
    const name = nameFor(u);
    try { sessionStorage.setItem("dsd-wipe", name || "1"); } catch (err) { /* */ }
    label.textContent = name || " ";
    wipe.classList.add("active");
    let gone = false;
    const go = () => { if (!gone) { gone = true; location.href = u.href; } };
    gsap.timeline({ onComplete: go })
      .to(under, { opacity: .85, duration: 0.5, ease: "power2.out" }, 0)
      .fromTo(L, { rotationY: -100 }, { rotationY: 0, duration: 0.75, ease: "power3.inOut" }, 0)
      .fromTo(R, { rotationY: 100 }, { rotationY: 0, duration: 0.75, ease: "power3.inOut" }, 0.05)
      .fromTo(plate, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out" }, 0.62);
    setTimeout(go, 1500);
  });
  window.addEventListener("pageshow", (e) => {
    if (!e.persisted) return;
    leaving = false;
    gsap.killTweensOf([under, L, R, plate]);
    gsap.set(L, { rotationY: -100 }); gsap.set(R, { rotationY: 100 }); gsap.set([under, plate], { opacity: 0 });
    wipe.classList.remove("active");
  });
}

/* ---------------- Reveals, statement, counters ---------------- */
function setupReveals() {
  const els = [...$$("[data-reveal], [data-reveal-img]"), ...$$("[data-reveal-group] > *")];
  if (reduceMotion || !("IntersectionObserver" in window)) { els.forEach((el) => el.classList.add("in")); return; }
  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (!en.isIntersecting) return;
      const el = en.target;
      const group = el.parentElement && el.parentElement.hasAttribute("data-reveal-group") ? el.parentElement : null;
      const i = group ? [...group.children].indexOf(el) : 0;
      el.style.transitionDelay = `${Math.min(i, 8) * 70}ms`;
      el.classList.add("in");
      io.unobserve(el);
    });
  }, { rootMargin: "0px 0px -8% 0px", threshold: 0.08 });
  els.forEach((el) => io.observe(el));
}

function setupStatement() {
  const st = $("[data-statement]");
  if (!st) return;
  const wrapWords = (node) => {
    [...node.childNodes].forEach((n) => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach((w) => {
          if (!w) return;
          if (/^\s+$/.test(w)) frag.appendChild(document.createTextNode(w));
          else { const s = document.createElement("span"); s.className = "w"; s.textContent = w; frag.appendChild(s); }
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1) wrapWords(n);
    });
  };
  wrapWords(st);
  const words = $$(".w", st);
  if (reduceMotion) { words.forEach((w) => w.classList.add("on")); return; }
  const update = () => {
    const r = st.getBoundingClientRect(), vh = window.innerHeight;
    const p = Math.min(1, Math.max(0, (vh * 0.85 - r.top) / (r.height + vh * 0.35)));
    const n = Math.round(p * words.length);
    words.forEach((w, i) => w.classList.toggle("on", i < n));
  };
  update();
  window.addEventListener("scroll", update, { passive: true });
}

function setupCounters() {
  const els = $$("[data-count]");
  if (!els.length || reduceMotion) return;
  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => {
      if (!en.isIntersecting) return;
      const el = en.target, to = +el.dataset.count, from = to > 1900 && to < 2100 ? 1900 : 0;
      const t0 = performance.now();
      const fmt = (v) => (to >= 1000 && to < 1900 || to >= 2100 ? v.toLocaleString("en-IN") : String(v));
      const tick = (now) => { const k = Math.min(1, (now - t0) / 1400); el.textContent = fmt(Math.round(from + (to - from) * (1 - Math.pow(1 - k, 3)))); if (k < 1) requestAnimationFrame(tick); };
      requestAnimationFrame(tick);
      io.unobserve(el);
    });
  }, { threshold: 0.6 });
  els.forEach((el) => io.observe(el));
}

/* ---------------- Corridor of doors: drag sideways ---------------- */
function setupWall() {
  const wall = $("[data-wall]");
  if (!wall) return;
  let down = false, sx = 0, sl = 0, moved = 0, v = 0, lastX = 0, raf = 0;
  wall.addEventListener("pointerdown", (e) => { if (e.pointerType !== "mouse") return; down = true; moved = 0; sx = lastX = e.clientX; sl = wall.scrollLeft; cancelAnimationFrame(raf); wall.classList.add("dragging"); });
  window.addEventListener("pointermove", (e) => { if (!down) return; const dx = e.clientX - sx; moved = Math.max(moved, Math.abs(dx)); v = e.clientX - lastX; lastX = e.clientX; wall.scrollLeft = sl - dx; });
  window.addEventListener("pointerup", () => {
    if (!down) return; down = false; wall.classList.remove("dragging");
    const glide = () => { v *= 0.94; wall.scrollLeft -= v; if (Math.abs(v) > 0.4) raf = requestAnimationFrame(glide); };
    if (!reduceMotion) raf = requestAnimationFrame(glide);
  });
  wall.addEventListener("click", (e) => { if (moved > 6) { e.preventDefault(); e.stopPropagation(); } }, true);
  // a vertical wheel over the corridor moves it sideways until it reaches an end
  wall.addEventListener("wheel", (e) => {
    if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
    const max = wall.scrollWidth - wall.clientWidth;
    if ((e.deltaY > 0 && wall.scrollLeft >= max - 1) || (e.deltaY < 0 && wall.scrollLeft <= 0)) return;
    e.preventDefault(); e.stopPropagation();
    wall.scrollLeft += e.deltaY;
  }, { passive: false });
}

/* ---------------- Catalogue data ---------------- */
let CAT = null;
function catalogue() {
  if (CAT) return CAT;
  const el = $("#catalogue");
  try { CAT = el ? JSON.parse(el.textContent) : null; } catch (e) { CAT = null; }
  return CAT;
}

/* ---------------- Quote list ---------------- */
const Quote = {
  key: "dsd-quote",
  items() { return store.get(this.key, []); },
  save(items) { store.set(this.key, items); this.render(); document.dispatchEvent(new CustomEvent("quotechange")); },
  add(item) {
    const items = this.items();
    const found = items.find((i) => i.id === item.id);
    if (found) found.qty += 1; else items.push({ qty: 1, ...item });
    this.save(items);
    const fab = $(".q-fab");
    if (fab) { fab.classList.remove("bump"); void fab.offsetWidth; fab.classList.add("bump"); }
  },
  has(id) { return this.items().some((i) => i.id === id); },
  setQty(id, q) { const items = this.items(); const it = items.find((i) => i.id === id); if (!it) return; it.qty = Math.max(1, Math.min(999, q)); this.save(items); },
  remove(id) { this.save(this.items().filter((i) => i.id !== id)); },
  row(it) {
    const thumb = it.img ? `<span class="q-thumb"><img src="${esc(it.img)}" alt=""></span>` : `<span class="q-thumb wood" style="background-image:url(assets/wood/${esc(it.wood || "nagpur-teak")}-sw.jpg)"></span>`;
    return `<li data-qid="${esc(it.id)}">${thumb}<span class="q-info"><strong>${esc(it.name)}</strong><span>${esc(it.sub || "")}</span></span>
      <span class="q-ctl"><span class="q-qty"><button type="button" data-q-dec aria-label="One fewer">−</button><output aria-label="Quantity">${it.qty}</output><button type="button" data-q-inc aria-label="One more">+</button></span><button type="button" class="q-rm" data-q-rm>Remove</button></span></li>`;
  },
  render() {
    const items = this.items();
    const count = items.reduce((n, i) => n + i.qty, 0);
    const fab = $(".q-fab");
    if (fab) { fab.hidden = count === 0; $("[data-quote-count]", fab).textContent = count; }
    const list = $("[data-quote-items]"), empty = $("[data-quote-empty]");
    if (list) list.innerHTML = items.map((i) => this.row(i)).join("");
    if (empty) empty.hidden = items.length > 0;
    const pl = $("[data-qp-items]"), pe = $("[data-qp-empty]");
    if (pl) pl.innerHTML = items.map((i) => this.row(i)).join("");
    if (pe) pe.hidden = items.length > 0;
  },
};
function setupQuote() {
  Quote.render();
  const drawer = $("[data-quote-drawer]");
  let last = null;
  const open = () => { last = document.activeElement; drawer.classList.add("open"); drawer.setAttribute("aria-hidden", "false"); setTimeout(() => $("[data-quote-close]", drawer).focus(), 50); };
  const close = () => { drawer.classList.remove("open"); drawer.setAttribute("aria-hidden", "true"); if (last) last.focus(); };
  $$("[data-quote-open]").forEach((b) => b.addEventListener("click", open));
  $("[data-quote-close]", drawer).addEventListener("click", close);
  drawer.addEventListener("keydown", (e) => { if (e.key === "Escape") close(); trapFocus(drawer, e); });
  document.addEventListener("click", (e) => {
    const li = e.target.closest("[data-qid]");
    if (!li) return;
    const id = li.dataset.qid, it = Quote.items().find((i) => i.id === id);
    if (!it) return;
    if (e.target.closest("[data-q-inc]")) Quote.setQty(id, it.qty + 1);
    else if (e.target.closest("[data-q-dec]")) Quote.setQty(id, it.qty - 1);
    else if (e.target.closest("[data-q-rm]")) Quote.remove(id);
  });
  window.addEventListener("storage", (e) => { if (e.key === Quote.key) Quote.render(); });
  window.DSDQuote = Quote;
}

/* ---------------- Catalogue: filters and search ---------------- */
function setupCatalogue() {
  const grid = $("[data-door-grid]");
  if (!grid) return;
  const chips = $$("[data-filter]"), input = $("[data-cat-search]"), empty = $("[data-cat-empty]");
  const cards = $$(".door", grid);
  let fam = "all";
  const apply = () => {
    const q = (input.value || "").trim().toLowerCase().replace(/\s+/g, "");
    let n = 0;
    cards.forEach((c) => {
      const okF = fam === "all" || c.dataset.family === fam;
      const okQ = !q || c.dataset.search.replace(/[\s-]/g, "").includes(q.replace(/-/g, ""));
      const show = okF && okQ;
      c.classList.toggle("is-hidden", !show);
      if (show) n++;
    });
    empty.hidden = n > 0;
    chips.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.filter === fam)));
    $$("[data-line]").forEach((p) => (p.hidden = p.dataset.line !== fam));
    if (window.ScrollTrigger) window.ScrollTrigger.refresh();
  };
  const setFam = (f, scroll) => {
    fam = f;
    apply();
    if (f !== "all") history.replaceState(null, "", "#" + f); else history.replaceState(null, "", location.pathname);
    if (scroll) { const t = $("[data-cat-tools]"); const y = t.getBoundingClientRect().top + window.scrollY - 60; if (lenis) lenis.scrollTo(y); else window.scrollTo({ top: y, behavior: "smooth" }); }
  };
  chips.forEach((b) => b.addEventListener("click", (e) => { e.preventDefault(); setFam(b.dataset.filter, false); }));
  input.addEventListener("input", apply);
  const fromHash = () => { const h = location.hash.slice(1); if (h && chips.some((b) => b.dataset.filter === h)) setFam(h, true); };
  fromHash();
  window.addEventListener("hashchange", fromHash);
}

/* ---------------- Product side panel ---------------- */
function setupPanel() {
  const data = catalogue();
  const panel = $("[data-panel]");
  if (!data || !panel) return;
  const P = data.p, F = data.f;
  const stage = $("[data-pm-stage]", panel), thumbs = $("[data-pm-thumbs]", panel);
  const STUDIO = { designer: "wave", carved: "arch", entrance: "double", panel: "sixpanel", glass: "glass", flush: "flush" };
  let list = [], idx = 0, lastFocus = null;
  const visibleIds = (fromEl) => {
    const scope = fromEl.closest("[data-door-grid], .rooms") || document;
    return $$("[data-product]", scope).filter((el) => !el.classList.contains("is-hidden")).map((el) => el.dataset.product);
  };
  const showImg = (p, i) => {
    const im = p.i[i];
    stage.innerHTML = `<img src="${esc(im[0])}" alt="${esc(p.n)}" class="${im[4] ? "" : "photo"}" width="${im[2]}" height="${im[3]}">`;
    $$("button", thumbs).forEach((b, k) => b.setAttribute("aria-pressed", String(k === i)));
  };
  const fill = (id) => {
    const p = P[id];
    if (!p) return;
    $("[data-pt-family]", panel).textContent = F[p.f] ? F[p.f][0] : "";
    $("[data-pt-name]", panel).textContent = p.n;
    $("[data-pt-model]", panel).textContent = p.m ? `Model ${p.m}` : "";
    $("[data-pt-desc]", panel).textContent = p.d || "";
    $("[data-pt-desc]", panel).hidden = !p.d;
    const specs = Object.entries(p.s).filter(([k]) => k !== "Model");
    $("[data-pt-specs]", panel).innerHTML = specs.map(([k, v]) => `<dt>${esc(k)}</dt><dd>${esc(v)}</dd>`).join("");
    $("[data-pt-specs]", panel).hidden = !specs.length;
    $("[data-pt-price]", panel).innerHTML = p.p ? `Indicative ${esc(p.p)}<small>Final price depends on wood, size, finish and quantity.</small>` : "";
    thumbs.innerHTML = p.i.length > 1 ? p.i.map((im, k) => `<button type="button" aria-label="Photo ${k + 1}"><img src="${esc(im[1])}" alt=""></button>`).join("") : "";
    $$("button", thumbs).forEach((b, k) => b.addEventListener("click", () => showImg(p, k)));
    showImg(p, 0);
    const add = $("[data-pt-add]", panel);
    const inList = Quote.has(id);
    add.textContent = inList ? "Added · add one more" : "Add to quote list";
    add.classList.toggle("added", inList);
    const st = $("[data-pt-studio]", panel);
    st.hidden = !STUDIO[p.f];
    if (STUDIO[p.f]) st.href = `studio.html?design=${STUDIO[p.f]}`;
    $("[data-pt-pos]", panel).textContent = list.length > 1 ? `${idx + 1} / ${list.length}` : "";
    $$("[data-pt-step]", panel).forEach((b) => (b.hidden = list.length < 2));
    panel.dataset.current = id;
  };
  const open = (id, fromEl) => {
    list = fromEl ? visibleIds(fromEl) : [id];
    idx = Math.max(0, list.indexOf(id));
    lastFocus = document.activeElement;
    fill(id);
    panel.classList.add("open");
    panel.setAttribute("aria-hidden", "false");
    document.body.style.overflow = "hidden";
    if (lenis) lenis.stop();
    setTimeout(() => $(".panel-x", panel).focus(), 60);
  };
  const close = () => {
    panel.classList.remove("open");
    panel.setAttribute("aria-hidden", "true");
    document.body.style.overflow = "";
    if (lenis) lenis.start();
    if (lastFocus) lastFocus.focus();
  };
  const step = (d) => { if (list.length < 2) return; idx = (idx + d + list.length) % list.length; fill(list[idx]); };
  document.addEventListener("click", (e) => {
    const b = e.target.closest("[data-product]");
    if (b && !b.closest("[data-panel]")) { e.preventDefault(); open(b.dataset.product, b); }
  });
  $$("[data-panel-close]", panel).forEach((b) => b.addEventListener("click", close));
  $$("[data-pt-step]", panel).forEach((b) => b.addEventListener("click", () => step(+b.dataset.ptStep)));
  panel.addEventListener("keydown", (e) => {
    if (e.key === "Escape") close();
    else if (e.key === "ArrowRight") step(1);
    else if (e.key === "ArrowLeft") step(-1);
    trapFocus(panel, e);
  });
  $("[data-pt-add]", panel).addEventListener("click", (e) => {
    const id = panel.dataset.current, p = P[id];
    Quote.add({ id, name: p.n, sub: [p.m, F[p.f] ? F[p.f][1] : ""].filter(Boolean).join(" · "), img: p.i[0][1] });
    e.currentTarget.textContent = "Added · add one more";
    e.currentTarget.classList.add("added");
  });
  // a door chosen on Home or in the studio opens straight away
  const want = new URLSearchParams(location.search).get("door");
  if (want && P[want]) { const el = $(`[data-product="${CSS.escape(want)}"]`); open(want, el); }
}

/* ---------------- Contact: build the message ---------------- */
function setupQuotePage() {
  const form = $("[data-qp-form]");
  if (!form) return;
  const preview = $("[data-qp-preview]"), status = $("[data-qp-status]");
  const email = form.dataset.email || "";
  const saved = store.get("dsd-form", {});
  Object.entries(saved).forEach(([k, v]) => {
    const f = form.elements[k];
    if (!f) return;
    if (f instanceof RadioNodeList) [...f].forEach((r) => (r.checked = r.value === v)); else f.value = v;
  });
  const text = () => {
    const fd = new FormData(form);
    const items = Quote.items();
    const lines = ["Hello D.S. Doors,", "", "Please quote for the following."];
    if (items.length) {
      lines.push("");
      items.forEach((i, k) => lines.push(`${k + 1}. ${i.name}${i.sub ? ` (${i.sub})` : ""} × ${i.qty}`));
    }
    const pos = fd.get("position"), wood = fd.get("wood"), fin = fd.get("finish"), notes = (fd.get("notes") || "").trim();
    if (pos || wood || fin) lines.push("");
    if (pos) lines.push(`Where: ${pos}`);
    if (wood) lines.push(`Wood: ${wood}`);
    if (fin) lines.push(`Finish: ${fin}`);
    if (notes) lines.push("", notes);
    const name = (fd.get("name") || "").trim(), city = (fd.get("city") || "").trim(), phone = (fd.get("phone") || "").trim(), mail = (fd.get("email") || "").trim();
    lines.push("", "Thank you,");
    lines.push([name || "[your name]", city].filter(Boolean).join(", "));
    if (phone) lines.push(phone);
    if (mail) lines.push(mail);
    return lines.join("\n");
  };
  const update = () => {
    preview.textContent = text();
    const fd = Object.fromEntries(new FormData(form));
    store.set("dsd-form", fd);
    const em = $("[data-qp-email]");
    if (email) { em.hidden = false; em.href = `mailto:${email}?subject=${encodeURIComponent("Quote request")}&body=${encodeURIComponent(text())}`; }
  };
  form.addEventListener("input", update);
  form.addEventListener("change", update);
  document.addEventListener("quotechange", update);
  const copy = async () => {
    const t = text();
    try { await navigator.clipboard.writeText(t); return true; }
    catch (e) {
      const ta = Object.assign(document.createElement("textarea"), { value: t });
      ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select();
      let ok = false; try { ok = document.execCommand("copy"); } catch (err) { /* */ }
      ta.remove(); return ok;
    }
  };
  $("[data-qp-copy]").addEventListener("click", async () => { status.textContent = (await copy()) ? "Copied. Paste it into a message, a WhatsApp chat or an email to us." : "Select the message above and copy it."; });
  $("[data-qp-enquiry]").addEventListener("click", async () => { status.textContent = (await copy()) ? "Copied. Paste it into the description box on our enquiry form." : "Select the message above, copy it, then paste it into the form."; });
  update();
}

/* ---------------- How we make ---------------- */
function setupProcess() {
  const sec = $("[data-process]");
  if (!sec) return;
  const items = $$(".ps-item", sec), steps = $$("[data-step]", sec), no = $("[data-ps-no]", sec);
  const set = (i) => {
    items.forEach((it) => it.classList.toggle("on", +it.dataset.ps === i));
    steps.forEach((s) => s.classList.toggle("on", +s.dataset.step === i));
    if (no) no.textContent = i + 1;
  };
  set(0);
  const io = new IntersectionObserver((entries) => {
    entries.forEach((en) => { if (en.isIntersecting) set(+en.target.dataset.step); });
  }, { rootMargin: "-45% 0px -45% 0px" });
  steps.forEach((s) => io.observe(s));
}

function setupAnatomy() {
  const svg = $("[data-anatomy]"), note = $("[data-anat-note]");
  if (!svg || !note) return;
  const parts = $$("[data-part]", svg);
  const pick = (g) => { parts.forEach((p) => p.classList.toggle("on", p === g)); note.innerHTML = g.dataset.note; };
  parts.forEach((g) => {
    g.setAttribute("tabindex", "0");
    g.setAttribute("role", "button");
    g.setAttribute("aria-label", g.dataset.part);
    g.addEventListener("mouseenter", () => pick(g));
    g.addEventListener("focus", () => pick(g));
    g.addEventListener("click", () => pick(g));
  });
  pick(parts.find((p) => p.dataset.part === "stile"));
}

function setupWoods() {
  const woods = $("[data-woods]"), view = $("[data-wood-view]");
  if (!woods || !view) return;
  const img = $("[data-wv-img]", view), nm = $("[data-wv-name]", view), org = $("[data-wv-origin]", view), link = $("[data-wv-link]", view);
  const btns = $$(".wood", woods);
  const pick = (b) => {
    btns.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
    const s = b.dataset.wood;
    const pre = new Image();
    pre.onload = () => { img.src = pre.src; img.alt = `${b.dataset.name} grain on a full door face`; };
    pre.src = `assets/wood/${s}.jpg`;
    nm.textContent = b.dataset.name; org.textContent = b.dataset.origin;
    link.href = `studio.html?wood=${s}`;
  };
  btns.forEach((b) => b.addEventListener("click", () => pick(b)));
  pick(btns[0]);
}

/* ---------------- Cursor ---------------- */
function setupCursor() {
  const c = $(".cursor");
  if (!c || !finePointer || reduceMotion) return;
  root.classList.add("has-cursor");
  const ring = $(".cursor-ring", c), dot = $(".cursor-dot", c);
  let x = innerWidth / 2, y = innerHeight / 2, rx = x, ry = y, shown = false;
  window.addEventListener("pointermove", (e) => {
    if (e.pointerType !== "mouse") return;
    x = e.clientX; y = e.clientY;
    if (!shown) { rx = x; ry = y; shown = true; c.classList.remove("is-hidden"); }
    const t = e.target;
    c.classList.toggle("is-link", !!t.closest("a, button, [role=button], label, summary, [data-product]"));
    c.classList.toggle("is-text", !!t.closest("input, textarea, select, canvas"));
  }, { passive: true });
  document.addEventListener("pointerleave", () => c.classList.add("is-hidden"));
  const tick = () => {
    rx += (x - rx) * 0.2; ry += (y - ry) * 0.2;
    ring.style.transform = `translate3d(${rx}px,${ry}px,0)`;
    dot.style.transform = `translate3d(${x}px,${y}px,0)`;
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}

/* ---------------- Misc ---------------- */
function setupYear() { $$("[data-year]").forEach((el) => (el.textContent = new Date().getFullYear())); }
function setupStale() {
  // a page the browser kept from before an update reloads itself once
  const m = document.querySelector('meta[name="dsd-build"]');
  if (!m) return;
  const mine = +m.content;
  try {
    const seen = +(localStorage.getItem("dsd-build") || 0);
    if (seen > mine && !sessionStorage.getItem("dsd-reloaded")) { sessionStorage.setItem("dsd-reloaded", "1"); location.reload(); return; }
    if (mine > seen) localStorage.setItem("dsd-build", String(mine));
  } catch (e) { /* */ }
}

function init() {
  setupTheme();
  setupLoader();
  setupPageTransitions();
  setupMasthead();
  setupMenu();
  setupSmoothScroll();
  setupReveals();
  setupStatement();
  setupCounters();
  setupWall();
  setupQuote();
  setupCatalogue();
  setupPanel();
  setupQuotePage();
  setupProcess();
  setupAnatomy();
  setupWoods();
  setupCursor();
  setupYear();
  setupStale();
}
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
