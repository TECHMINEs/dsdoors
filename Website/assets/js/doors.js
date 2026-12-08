"use strict";
(() => {
  const { $, $$, byId, D, esc, inr, src, plate, hang, toast } = window.dsd;
  const grid = $("[data-grid]"), cards = $$(".dc", grid), chips = $$("[data-kind]").filter((b) => b.matches(".chip")), find = $("[data-find]"), sort = $("[data-sort]");
  const kl = $("[data-kind-l]"), top = () => $("[data-tools]").parentElement.offsetTop - $(".top").offsetHeight - parseFloat(getComputedStyle($(".top")).top);
  let kind = "all";
  const n = (s) => s.toLowerCase().replace(/[\s-]+/g, "").replace(/dsw/g, "ds");
  const apply = () => { const q = n(find.value); let c = 0; cards.forEach((k) => { const on = (kind === "all" || k.dataset.kind === kind) && n(k.dataset.s).includes(q); k.hidden = !on; if (on) c++; }); $("[data-none]").hidden = c > 0; grid.hidden = c === 0; $("[data-count]").textContent = c ? "Showing " + (kind === "all" ? "every kind" : D.kinds[kind]) : "No doors match"; chips.forEach((b) => b.setAttribute("aria-pressed", b.dataset.kind === kind)); const ln = chips.find((b) => b.dataset.kind === kind)?.dataset.line || ""; kl.textContent = ln; kl.hidden = !ln; };
  const pick = (k) => { kind = k; apply(); history.replaceState(null, "", k === "all" ? location.pathname : "#" + k); };
  chips.forEach((b) => b.addEventListener("click", () => { pick(b.dataset.kind); const y = top(); if (scrollY > y) scrollTo({ top: y }); }));
  find.addEventListener("input", apply);
  sort.addEventListener("change", () => { const k = sort.value; cards.sort((a, b) => (k === "l" ? b.dataset.l - a.dataset.l : a.dataset[k] - b.dataset[k])).forEach((c) => grid.append(c)); });
  const hash = () => { const h = { laminate: "veneer", white: "panel" }[location.hash.slice(1)] || location.hash.slice(1); if (chips.some((b) => b.dataset.kind === h)) { kind = h; apply(); requestAnimationFrame(() => scrollTo({ top: top() })); } };
  addEventListener("hashchange", hash); hash();
  const want = new URLSearchParams(location.search).get("door"); if (want && byId[want]) location.replace(`door/${want}.html`);

  let cmp = []; const bar = $("[data-cbar]"), dlg = $("[data-cmp-d]");
  const show = () => { bar.hidden = !cmp.length; $("[data-cbar-i]").innerHTML = cmp.map((i) => `<img src="${src(i, "s")}" alt="${esc(byId[i].name)}">`).join(""); $("[data-cmp-go]").disabled = cmp.length < 2; $("[data-cmp-go]").textContent = cmp.length < 2 ? "Choose another" : "Compare them"; $$("[data-cmp]").forEach((b) => (b.checked = cmp.includes(b.dataset.cmp))); };
  grid.addEventListener("change", (e) => { const b = e.target.closest("[data-cmp]"); if (!b) return; if (b.checked) { if (cmp.length >= 3) { toast("Three at a time"); b.checked = false; return; } cmp.push(b.dataset.cmp); } else cmp = cmp.filter((x) => x !== b.dataset.cmp); show(); });
  $("[data-cmp-x]").addEventListener("click", () => { cmp = []; show(); });
  $("[data-cmp-go]").addEventListener("click", () => { if (cmp.length < 2) return; $("[data-cmp-b]").innerHTML = `<div class="cmp-g">${cmp.map((i) => { const d = byId[i]; return `<div><div class="cmp-d wallpaint" data-cd="${i}" style="--ar:${byId[i].ar}"></div><div class="cmp-t">${plate(d.model)}<b>${esc(d.name)}</b><p>${esc(d.line)}</p><p>${esc(D.kinds[d.kind])}</p><p>${d.price ? `₹${inr(d.price)} per sq ft*, about ₹${inr(d.price * (d.ar > 0.6 ? 40 : 24))}* for ${d.ar > 0.6 ? "8 ft by 5 ft" : "8 ft by 3 ft"}` : "Price on request"}</p><div class="acts"><a class="btn" href="door/${i}.html">Choose this one</a></div></div></div>`; }).join("")}</div>`; $$("[data-cd]", dlg).forEach((x) => hang(x, byId[x.dataset.cd], { tag: "m" })); dlg.showModal(); });
})();
