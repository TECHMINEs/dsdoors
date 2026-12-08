"use strict";
(() => {
  const { $, $$, base, look, still } = window.dsd;
  const st = $("[data-bk-st]"), list = $("[data-bk-l]"), pages = $$(".bk-p", list), N = pages.length, S = N / 2;
  const label = $("[data-bk-n]"), thumbs = $$("[data-go]"), prev = $("[data-bk-prev]"), next = $("[data-bk-next]"), strip = $("[data-bk-th]");
  const wide = matchMedia("(min-width: 901px)");
  let sheets = [], at = 0, cur = 1, over = 0;
  const load = (p) => { const im = p && $("img", p); if (im && im.dataset.src) { im.srcset = im.dataset.set; im.src = im.dataset.src; im.removeAttribute("data-src"); } };
  const seen = () => (wide.matches ? [at > 0 ? at * 2 : 0, at < S ? at * 2 + 1 : 0].filter(Boolean) : [cur]);
  const keep = () => history.replaceState(null, "", `#page-${seen()[0]}`);

  function paint() {
    const v = seen(), a = pages[v[0] - 1], b = v[1] && pages[v[1] - 1];
    const sec = [...new Set(v.map((n) => pages[n - 1].dataset.sec))].filter((s) => s !== "Cover").join(", ");
    label.textContent = (b ? `Pages ${v[0] - 1} and ${v[1] - 1}` : a.dataset.name) + (sec ? `: ${sec}` : "");
    thumbs.forEach((t) => { if (v.includes(+t.dataset.go)) t.setAttribute("aria-current", "true"); else t.removeAttribute("aria-current"); });
    const t = thumbs[v[0] - 1]; strip.scrollTo({ left: t.offsetLeft - strip.clientWidth / 2 + t.offsetWidth, behavior: still ? "auto" : "smooth" });
    prev.disabled = v[0] === 1; next.disabled = v.at(-1) === N;
    for (let n = v[0] - 2; n <= v.at(-1) + 2; n++) load(pages[n - 1]);
    if (wide.matches) pages.forEach((p, i) => (p.inert = !v.includes(i + 1)));
  }
  const pose = (from = at) => sheets.forEach((s, i) => {
    const turned = i < at, moving = turned !== i < from, k = at > from ? i - from : from - 1 - i;
    s.style.transitionDelay = moving ? Math.min(k * 70, 420) + "ms" : "0ms";
    s.style.transform = turned ? `translateZ(${i * 0.4}px) rotateY(-180deg)` : `translateZ(${(S - i) * 0.4}px)`;
  });
  const shift = () => list.style.setProperty("--shift", at === 0 ? "-25%" : at === S ? "25%" : "0%");
  function turn(n) {
    n = Math.max(0, Math.min(S, n)); if (n === at) return;
    const from = at; at = n; load(pages[n * 2 - 1]); load(pages[n * 2]); shift(); pose(from); paint(); keep();
  }
  function go(n, quiet) {
    n = Math.max(1, Math.min(N, n));
    if (wide.matches) return turn(Math.floor(n / 2));
    cur = n; const p = pages[n - 1]; load(p);
    st.scrollTo({ left: p.offsetLeft - (st.clientWidth - p.offsetWidth) / 2, behavior: quiet || still ? "auto" : "smooth" }); paint();
  }
  const step = (d) => (wide.matches ? turn(at + d) : go(cur + d));
  function lay() {
    pages.forEach((p) => { p.inert = false; }); list.classList.toggle("book", wide.matches);
    const made = [];
    if (wide.matches) for (let i = 0; i < S; i++) { const s = document.createElement("div"); s.className = "bk-s"; s.append(pages[i * 2], pages[i * 2 + 1]); made.push(s); }
    list.replaceChildren(...(wide.matches ? made : pages)); sheets = made;
    if (wide.matches) { shift(); pose(); }
    paint();
  }

  prev.addEventListener("click", () => step(-1)); next.addEventListener("click", () => step(1));
  thumbs.forEach((t) => t.addEventListener("click", () => { go(+t.dataset.go); const y = st.getBoundingClientRect().top; if (y < 0) scrollBy({ top: y - 90, behavior: still ? "auto" : "smooth" }); }));
  addEventListener("keydown", (e) => { if (e.target.closest("input,select,textarea,dialog")) return; if (e.key === "ArrowRight") step(1); else if (e.key === "ArrowLeft") step(-1); });
  const zoom = (n) => look(`${base}assets/images/catalogue/${String(n).padStart(2, "0")}-l.webp`, `${pages[n - 1].dataset.name}: ${pages[n - 1].dataset.sec}`);
  list.addEventListener("pointermove", (e) => { const p = e.target.closest(".bk-p"); over = p ? +p.dataset.p : 0; });
  let x0 = null, slid = false;
  st.addEventListener("pointerdown", (e) => { x0 = e.clientX; slid = false; });
  st.addEventListener("pointerup", (e) => { if (wide.matches && x0 !== null && Math.abs(e.clientX - x0) > 50) { slid = true; step(e.clientX < x0 ? 1 : -1); } x0 = null; });
  list.addEventListener("dragstart", (e) => e.preventDefault());
  list.addEventListener("click", (e) => {
    if (slid) { e.preventDefault(); slid = false; return; }
    const p = e.target.closest(".bk-p"); if (!p || e.target.closest("a")) return;
    const n = +p.dataset.p; if (wide.matches) step(n % 2 ? 1 : -1); else zoom(n);
  });
  $("[data-bk-zoom]").addEventListener("click", () => { const v = seen(); zoom(v.includes(over) ? over : v.at(-1)); });
  let tick;
  st.addEventListener("scroll", () => {
    if (wide.matches) return;
    clearTimeout(tick); tick = setTimeout(() => {
      const m = st.scrollLeft + st.clientWidth / 2, far = (p) => Math.abs(p.offsetLeft + p.offsetWidth / 2 - m);
      const n = pages.reduce((b, p, i) => (far(p) < far(pages[b]) ? i : b), 0) + 1;
      if (n !== cur) { cur = n; paint(); keep(); }
    }, 90);
  }, { passive: true });

  const hash = () => +(location.hash.match(/^#page-(\d+)$/) || [])[1] || 0;
  wide.addEventListener("change", () => { if (wide.matches) at = Math.floor(cur / 2); else cur = Math.max(1, at * 2); lay(); if (!wide.matches) go(cur, true); });
  addEventListener("hashchange", () => { if (hash()) go(hash()); });
  const h = hash(); if (h) { at = Math.floor(h / 2); cur = h; }
  lay();
  if (h) { if (!wide.matches) go(h, true); requestAnimationFrame(() => scrollTo({ top: 0 })); }
})();
