"use strict";
(() => {
  const { $, $$, List } = window.dsd;
  document.addEventListener("click", (e) => { const b = e.target.closest("[data-room]"); if (!b) return; const { room, t, m, pr } = b.dataset; List.add({ id: "r-" + room, name: t, model: m, room: 1, pr, pic: room }); b.classList.add("in"); $("span", b).textContent = "On my list"; });
  $$("[data-anat]").forEach((a) => { const bs = $$("button", a), pick = (b) => { bs.forEach((x) => x.setAttribute("aria-pressed", x === b)); $("[data-anat-n]", a).textContent = b.dataset.n; $("[data-anat-t]", a).textContent = b.dataset.t; }; bs.forEach((b) => { b.setAttribute("aria-label", b.dataset.n); ["mouseenter", "focus", "click"].forEach((n) => b.addEventListener(n, () => pick(b))); }); pick(bs[1]); });
})();
