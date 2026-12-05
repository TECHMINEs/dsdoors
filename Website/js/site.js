/* D.S. Doors India Ltd. - site behaviour.
   Theme, navigation, catalogue, door studio, quote list, and the
   How-we-make page. The 3D door lives in door3d.mjs. */
"use strict";

const root = document.documentElement;
root.classList.add("js");
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches || /[?&]static\b/.test(location.search);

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

function setupDialog(dialog, closeSelector) {
  const closeControls = $$(closeSelector, dialog);
  let opener;
  closeControls.forEach((el) => el.addEventListener("click", () => dialog.close()));
  dialog.addEventListener("close", () => {
    if (dialog.returnValue === "navigate") return;
    if (opener?.isConnected && !opener.hidden) opener.focus({ preventScroll: true });
    else $("#main").focus({ preventScroll: true });
  });
  return (from) => {
    if (dialog.open) return;
    opener = from || document.activeElement;
    dialog.returnValue = "";
    dialog.showModal();
    closeControls.find((el) => el.tagName === "BUTTON").focus({ preventScroll: true });
  };
}

function setupMenu() {
  const menu = $("#menu");
  const buttons = $$("[data-menu-open]");
  const open = setupDialog(menu, ".menu-close");
  buttons.forEach((b) => b.addEventListener("click", () => {
    menu.scrollTop = 0;
    open(b);
    buttons.forEach((button) => button.setAttribute("aria-expanded", "true"));
  }));
  menu.addEventListener("close", () => buttons.forEach((b) => b.setAttribute("aria-expanded", "false")));
  $$("a", menu).forEach((a) => a.addEventListener("click", () => menu.close()));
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
  wall.addEventListener("pointerdown", (e) => { if (e.pointerType !== "mouse" || e.button !== 0) return; down = true; moved = v = 0; sx = lastX = e.clientX; sl = wall.scrollLeft; cancelAnimationFrame(raf); wall.classList.add("dragging"); });
  window.addEventListener("pointermove", (e) => { if (!down) return; const dx = e.clientX - sx; moved = Math.max(moved, Math.abs(dx)); v = e.clientX - lastX; lastX = e.clientX; wall.scrollLeft = sl - dx; });
  window.addEventListener("pointerup", () => {
    if (!down) return; down = false; wall.classList.remove("dragging");
    const glide = () => { v *= 0.94; wall.scrollLeft -= v; if (Math.abs(v) > 0.4) raf = requestAnimationFrame(glide); };
    if (!reduceMotion) raf = requestAnimationFrame(glide);
  });
  wall.addEventListener("click", (e) => { if (e.detail && moved > 6) { e.preventDefault(); e.stopPropagation(); } }, true);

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
  items() {
    const saved = store.get(this.key, this.memory || []);
    if (!Array.isArray(saved)) return [];
    return saved.filter((item) => typeof item?.id === "string" && item.id.trim() &&
      typeof item.name === "string" && item.name.trim()).map((item) => {
      const quantity = typeof item.qty === "number" || typeof item.qty === "string" ? Number(item.qty) : 1;
      const record = { ...item, qty: Math.max(1, Math.min(999, Math.trunc(quantity) || 1)) };
      for (const key of ["sub", "img", "wood", "size"]) {
        if (typeof record[key] !== "string") delete record[key];
      }
      return record;
    });
  },
  save(items) { this.memory = items; store.set(this.key, items); this.refresh(); },
  refresh() { this.render(); document.dispatchEvent(new CustomEvent("quotechange")); },
  add(item) {
    const items = this.items();
    const found = items.find((i) => i.id === item.id);
    if (found) Object.assign(found, item, { qty: Math.min(999, found.qty + 1) }); else items.push({ qty: 1, ...item });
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
  const open = setupDialog(drawer, "[data-quote-close]");
  $(".q-foot a", drawer).addEventListener("click", (event) => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    drawer.close("navigate");
  });
  $$("[data-quote-open]").forEach((b) => b.addEventListener("click", () => open(b)));
  document.addEventListener("click", (e) => {
    const button = e.target.closest("[data-q-inc], [data-q-dec], [data-q-rm]");
    const row = button?.closest("[data-qid]");
    if (!row) return;
    const list = row.parentElement;
    const { qid } = row.dataset;
    const item = Quote.items().find((entry) => entry.id === qid);
    if (!item) return;
    const next = row.nextElementSibling || row.previousElementSibling;
    const action = ["data-q-inc", "data-q-dec", "data-q-rm"].find((attr) => button.hasAttribute(attr));
    const remove = action === "data-q-rm";
    if (remove) Quote.remove(qid); else Quote.setQty(qid, item.qty + (action === "data-q-inc" ? 1 : -1));
    const targetId = remove ? next?.dataset.qid : qid;
    const target = targetId ? $(`[data-qid="${CSS.escape(targetId)}"] [${action}]`, list) : null;
    (target || $("[data-quote-close]", list.parentElement) || $("[data-qp-form] input")).focus({ preventScroll: true });
  });
  window.addEventListener("storage", (e) => { if (e.key === Quote.key || e.key === null) { Quote.memory = null; Quote.refresh(); } });
  window.addEventListener("pageshow", (e) => { if (e.persisted) Quote.refresh(); });
}

/* ---------------- Catalogue: filters and search ---------------- */
function setupCatalogue() {
  const grid = $("[data-door-grid]");
  if (!grid) return;
  const chips = $$("[data-filter]"), input = $("[data-cat-search]"), empty = $("[data-cat-empty]");
  const clear = $("[data-cat-clear]"), count = $("[data-cat-count]");
  const cards = $$(".door", grid);
  let family = "all";
  const normalize = (value) => value.toLowerCase().replace(/[\s-]+/g, "");
  const apply = () => {
    const query = normalize(input.value);
    let matches = 0;
    cards.forEach((card) => {
      const show = (family === "all" || card.dataset.family === family) && normalize(card.dataset.search).includes(query);
      card.hidden = !show;
      if (show) matches++;
    });
    empty.hidden = matches > 0;
    count.textContent = `${matches} ${matches === 1 ? "door" : "doors"}`;
    clear.disabled = family === "all" && !input.value;
    chips.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.filter === family)));
    $$("[data-line]").forEach((p) => (p.hidden = p.dataset.line !== family));
  };
  const select = (value) => {
    family = value;
    const url = new URL(location.href);
    url.hash = value === "all" ? "" : value;
    history.replaceState(history.state, "", url);
    apply();
  };
  chips.forEach((b) => b.addEventListener("click", () => select(b.dataset.filter)));
  clear.addEventListener("click", () => { input.value = ""; select("all"); input.focus(); });
  input.addEventListener("input", apply);
  const fromHash = () => {
    const hash = location.hash.slice(1);
    family = chips.some((b) => b.dataset.filter === hash) ? hash : "all";
    apply();
  };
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
  const show = setupDialog(panel, "[data-panel-close]");
  const details = $(".panel-text", panel);
  let list = [], idx = 0;
  const visibleIds = (fromEl) => {
    const scope = fromEl.closest("[data-door-grid], .rooms, .featured-doors") || document;
    return $$("[data-product]", scope).filter((el) => !el.hidden).map((el) => el.dataset.product);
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
    details.scrollTop = 0;
  };
  const open = (id, fromEl) => {
    if (!Object.hasOwn(P, id)) return;
    list = fromEl ? visibleIds(fromEl) : [id];
    if (!list.includes(id)) list = [id];
    idx = list.indexOf(id);
    fill(id);
    show(fromEl || $("#main"));
  };
  const step = (direction) => {
    if (list.length < 2) return;
    idx = (idx + direction + list.length) % list.length;
    fill(list[idx]);
    if (!panel.contains(document.activeElement)) $(".panel-x", panel).focus({ preventScroll: true });
  };
  document.addEventListener("click", (e) => {
    const button = e.target.closest("[data-product]");
    if (button) { e.preventDefault(); open(button.dataset.product, button); }
  });
  $$("[data-pt-step]", panel).forEach((b) => b.addEventListener("click", () => step(+b.dataset.ptStep)));
  panel.addEventListener("keydown", (e) => {
    if (e.key !== "ArrowRight" && e.key !== "ArrowLeft") return;
    e.preventDefault();
    step(e.key === "ArrowRight" ? 1 : -1);
  });
  $("[data-pt-add]", panel).addEventListener("click", (e) => {
    const id = panel.dataset.current, p = P[id];
    Quote.add({ id, name: p.n, sub: [p.m, F[p.f] ? F[p.f][1] : ""].filter(Boolean).join(" · "), img: p.i[0][1], size: p.s.Size || p.s.Sizes || p.s.Dimensions });
    e.currentTarget.textContent = "Added · add one more";
    e.currentTarget.classList.add("added");
  });
  // a door chosen on Home or in the studio opens straight away
  const want = new URLSearchParams(location.search).get("door");
  if (want && Object.hasOwn(P, want)) {
    const el = $(`[data-door-grid] [data-product="${CSS.escape(want)}"], .rooms [data-product="${CSS.escape(want)}"]`);
    open(want, el);
  }
}

/* ---------------- Contact: build the message ---------------- */
function setupQuotePage() {
  const form = $("[data-qp-form]");
  if (!form) return;
  const preview = $("[data-qp-preview]"), status = $("[data-qp-status]");
  const email = form.dataset.email || "";
  const draftKey = "dsd-form";
  const restore = () => {
    const saved = store.get(draftKey, {}) || {};
    for (const name of ["name", "city", "phone", "email", "position", "wood", "finish", "notes"]) {
      const field = form.elements[name];
      if (field instanceof RadioNodeList) [...field].forEach((radio) => { radio.checked = radio.value === saved[name]; });
      else field.value = saved[name] || "";
    }
  };
  restore();
  const text = () => {
    const fd = new FormData(form);
    const items = Quote.items();
    const lines = ["Hello D.S. Doors,", "", "Please quote for the following."];
    if (items.length) {
      lines.push("");
      items.forEach((i, k) => {
        lines.push(`${k + 1}. ${i.name}${i.sub ? ` (${i.sub})` : ""} × ${i.qty}`);
        if (i.size) lines.push(`   Size: ${i.size}`);
      });
    }
    const pos = fd.get("position"), wood = fd.get("wood"), fin = fd.get("finish"), notes = (fd.get("notes") || "").trim();
    if (pos || wood || fin) lines.push("");
    if (pos) lines.push(`Where: ${pos}`);
    if (wood) lines.push(`Wood: ${wood}`);
    if (fin) lines.push(`Finish: ${fin}`);
    if (notes) lines.push("", "Requested sizes and notes:", notes);
    const name = (fd.get("name") || "").trim(), city = (fd.get("city") || "").trim(), phone = (fd.get("phone") || "").trim(), mail = (fd.get("email") || "").trim();
    lines.push("", "Thank you,");
    lines.push([name || "[your name]", city].filter(Boolean).join(", "));
    if (phone) lines.push(phone);
    if (mail) lines.push(mail);
    return lines.join("\n");
  };
  const update = () => {
    preview.textContent = text();
    const em = $("[data-qp-email]");
    if (email) { em.hidden = false; em.href = `mailto:${email}?subject=${encodeURIComponent("Quote request")}&body=${encodeURIComponent(text())}`; }
  };
  form.addEventListener("input", () => {
    store.set(draftKey, Object.fromEntries(new FormData(form)));
    update();
  });
  window.addEventListener("pageshow", (e) => { if (e.persisted) { restore(); update(); } });
  document.addEventListener("quotechange", update);
  $("[data-qp-copy]").addEventListener("click", async () => {
    status.textContent = await copyText(text()) ? "Brief copied." : "Select and copy the brief above.";
  });
  $("[data-qp-download]").addEventListener("click", () => {
    const url = URL.createObjectURL(new Blob([text()], { type: "text/plain;charset=utf-8" }));
    const link = Object.assign(document.createElement("a"), { href: url, download: "ds-doors-quote-brief.txt" });
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
    status.textContent = "Quote brief downloaded.";
  });
  form.addEventListener("submit", (e) => e.preventDefault());
  update();
}

async function copyText(text) {
  try {
    await navigator.clipboard.writeText(text);
    return true;
  } catch {
    const active = document.activeElement;
    const target = Object.assign(document.createElement("textarea"), { value: text, readOnly: true });
    Object.assign(target.style, { position: "fixed", opacity: "0" });
    document.body.append(target);
    target.select();
    let copied = false;
    try { copied = document.execCommand("copy"); } catch { /* Clipboard unavailable. */ }
    target.remove();
    active.focus({ preventScroll: true });
    return copied;
  }
}

/* ---------------- Studio and optional 3D preview ---------------- */
function setupDoorPreview(readSelection = () => ({})) {
  const host = $("[data-door3d]");
  if (!host) return null;
  const load = $("[data-d3-load]", host), status = $("[data-d3-status]", host);
  let scene, pending = Promise.resolve();
  const fail = () => {
    if (scene) { scene.disposed = true; scene.renderer.dispose(); }
    host.classList.remove("d3-ready");
    $("canvas", host)?.remove();
    $$("[data-d3-controls]", host).forEach((el) => { el.hidden = true; });
    scene = null;
    load.hidden = true;
    status.textContent = "3D is unavailable on this device.";
  };
  const sync = (changes) => {
    const active = scene;
    if (!active) return pending;
    pending = pending.then(() => {
      if (scene === active) return active.set(changes);
    }).catch(fail);
    return pending;
  };
  load.hidden = false;
  load.addEventListener("click", async () => {
    load.disabled = true;
    status.textContent = "Loading the 3D preview…";
    try {
      const { createDoorPreview } = await import("./door3d.mjs");
      scene = await createDoorPreview(host, readSelection());
      await sync(readSelection());
      if (!scene) return;
      $$("[data-d3-controls]", host).forEach((el) => { el.hidden = false; });
      if (document.activeElement === load || document.activeElement === document.body) {
        $("[data-d3-open]", host).focus({ preventScroll: true });
      }
      load.hidden = true;
      status.textContent = "";
    } catch {
      fail();
    }
  });
  $("[data-d3-open]", host).addEventListener("click", (e) => {
    if (scene) e.currentTarget.setAttribute("aria-pressed", String(scene.toggleOpen()));
  });
  $$("[data-d3-wood]", host).forEach((button) => button.addEventListener("click", () => {
    $$("[data-d3-wood]", host).forEach((swatch) => swatch.setAttribute("aria-pressed", String(swatch === button)));
    sync({ wood: button.dataset.d3Wood });
  }));
  const light = $("[data-d3-light]", host);
  if (light) {
    light.addEventListener("click", () => {
      if (!scene) return;
      const night = !scene.state.night;
      scene.setNight(night, true);
      light.setAttribute("aria-pressed", String(night));
    });
    document.addEventListener("themechange", (e) => {
      if (!scene?.lightLocked) light.setAttribute("aria-pressed", String(e.detail.dark));
    });
    light.setAttribute("aria-pressed", String(root.dataset.theme === "dark"));
  }
  $("[data-d3-reset]", host)?.addEventListener("click", () => scene?.resetView(false));
  return sync;
}

function setupStudio() {
  const studio = $("[data-studio]");
  if (!studio) { setupDoorPreview(); return; }
  const options = Object.fromEntries(["design", "wood", "finish", "metal"].map((key) =>
    [key, $$(`[role="radio"][data-${key}]`, studio)]));
  const params = new URLSearchParams(location.search);
  const selected = Object.fromEntries(Object.entries(options).map(([key, buttons]) =>
    [key, buttons.find((b) => b.dataset[key] === params.get(key)) || buttons.find((b) => b.getAttribute("aria-checked") === "true")]));
  const readSelection = () => Object.fromEntries(Object.entries(selected).map(([key, button]) => [key, button.dataset[key]]));
  const sync = setupDoorPreview(readSelection);
  const models = JSON.parse($("#studio-models").textContent);
  const elevation = $("[data-st-elevation] svg", studio), leaf = $("[data-st-leaf]", elevation);
  const status = $("[data-st-status]", studio), add = $("[data-st-add]", studio);
  const addLabel = add.textContent;
  let addedTimer;

  const render = (updateModels) => {
    const { design, wood, finish, metal } = readSelection();
    const designName = selected.design.dataset.name;
    const woodName = selected.wood.textContent.trim();
    const double = design === "double";
    Object.entries(options).forEach(([key, buttons]) => buttons.forEach((button) => {
      const checked = button === selected[key];
      button.setAttribute("aria-checked", String(checked));
      button.tabIndex = checked ? 0 : -1;
    }));
    $("[data-st-title]", studio).textContent = `${designName} in ${woodName}`;
    $(".st-dims", studio).textContent = `2134 × ${double ? "1372" : "914"} × 42 mm · ${double ? "double" : "single"} leaf`;
    $("[data-st-wood-name]", studio).textContent = woodName;
    $("title", elevation).textContent = `${designName} in ${woodName}, ${finish} finish, ${metal} handle. Front elevation.`;
    $("image", elevation).setAttribute("href", `assets/wood/${wood}-sw.jpg`);
    const detail = $("[data-st-detail]", elevation);
    detail.replaceChildren(...[...$("svg", selected.design).children].slice(1).map((shape) => shape.cloneNode(true)));
    leaf.dataset.design = design;
    leaf.setAttribute("transform", double ? "scale(1.5 1)" : "");
    elevation.setAttribute("viewBox", double ? "0 0 45 60" : "0 0 30 60");
    $("[data-st-second-handle]", elevation).toggleAttribute("hidden", !double);
    $("[data-st-sheen]", elevation).setAttribute("opacity", { matt: .06, satin: .22, gloss: .5 }[finish]);
    $("[data-st-hardware]", elevation).setAttribute("fill", { brass: "#c9a25e", steel: "#c9ccd0", black: "#252323" }[metal]);
    if (updateModels) {
      const model = models[selected.design.dataset.family];
      const price = (value) => value.toLocaleString("en-IN");
      $("[data-st-price]", studio).textContent = model.lo ?
        `${model.name}: ₹${price(model.lo)} to ₹${price(model.hi)} per sq ft in our catalogue.` : model.name;
      $("[data-st-models]", studio).innerHTML = model.m.slice(0, 4).map(([id, name, number, img]) =>
        `<a href="doors.html?door=${encodeURIComponent(id)}"><span><img src="${esc(img)}" alt="" loading="lazy"></span><span class="mono">${esc(number || name)}</span></a>`).join("");
    }
    const url = new URL(location.href);
    Object.entries(readSelection()).forEach(([key, value]) => url.searchParams.set(key, value));
    history.replaceState(history.state, "", url);
  };

  Object.entries(options).forEach(([key, buttons]) => buttons.forEach((button, index) => {
    const select = (choice) => {
      if (selected[key] === choice) return;
      selected[key] = choice;
      render(key === "design");
      sync({ [key]: choice.dataset[key] });
      clearTimeout(addedTimer);
      add.textContent = addLabel;
      status.textContent = "";
    };
    button.addEventListener("click", () => select(button));
    button.addEventListener("keydown", (e) => {
      const offset = { ArrowLeft: -1, ArrowUp: -1, ArrowRight: 1, ArrowDown: 1 }[e.key];
      if (!offset) return;
      e.preventDefault();
      const choice = buttons[(index + offset + buttons.length) % buttons.length];
      select(choice);
      choice.focus();
    });
  }));
  add.addEventListener("click", () => {
    const { design, wood, finish, metal } = readSelection();
    Quote.add({
      id: `studio-${design}-${wood}-${finish}-${metal}`,
      name: `${selected.design.dataset.name}, ${selected.wood.textContent.trim()}`,
      sub: `Door studio · ${finish} finish · ${metal} handle`,
      size: `2134 × ${design === "double" ? "1372" : "914"} × 42 mm (preview)`,
      wood,
    });
    add.textContent = "Added to your quote list";
    status.textContent = "Design added to your quote list.";
    clearTimeout(addedTimer);
    addedTimer = setTimeout(() => { add.textContent = addLabel; }, 2200);
  });
  $("[data-st-share]", studio).addEventListener("click", async () => {
    status.textContent = await copyText(location.href) ? "Design link copied." : "Copy the design link from your address bar.";
  });
  render(true);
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
    img.src = `assets/wood/${s}-sw.jpg`;
    img.alt = `${b.dataset.name} grain on a full door face`;
    pre.onload = () => {
      if (b.getAttribute("aria-pressed") === "true") img.src = pre.src;
    };
    pre.src = `assets/wood/${s}.jpg`;
    nm.textContent = b.dataset.name; org.textContent = b.dataset.origin;
    link.href = `studio.html?wood=${s}`;
  };
  btns.forEach((b) => b.addEventListener("click", () => pick(b)));
  btns.forEach((b, i) => b.setAttribute("aria-pressed", String(i === 0)));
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
  setupMasthead();
  setupMenu();
  setupReveals();
  setupStatement();
  setupCounters();
  setupWall();
  setupQuote();
  setupCatalogue();
  setupPanel();
  setupQuotePage();
  setupStudio();
  setupProcess();
  setupAnatomy();
  setupWoods();
  setupYear();
  setupStale();
}
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init); else init();
