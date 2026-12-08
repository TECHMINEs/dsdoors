"use strict";
(() => {
  const { $, $$, byId, inr, List, latch } = window.dsd;
  const art = $("[data-door]"), d = byId[art.dataset.door], el = $("[data-hang]"), btn = $("[data-open]");
  latch(el, btn);
  const f = $("[data-calc]"), out = $("[data-est]"), v = (n) => Math.max(0, +f.elements[n].value || 0), P = +f.dataset.price;
  const dims = () => ({ w: v("wf") * 12 + v("wi"), h: v("hf") * 12 + v("hi"), q: Math.max(1, v("q")) });
  const calc = () => { const { w, h, q } = dims(), a = (w * h) / 144; out.innerHTML = P ? `<b>₹${inr(a * P * q)}*</b><span>${a.toFixed(1)} sq ft${q > 1 ? ` × ${q}` : ""} at our list price of ₹${inr(P)}. *Approximate and subject to change. We confirm the price once we know the wood and finish.</span>` : `<b>Price on request</b><span>${a.toFixed(1)} sq ft${q > 1 ? ` × ${q}` : ""}. Add it to your list and we will quote.</span>`; };
  f.addEventListener("input", calc); $$("[data-q]", f).forEach((b) => b.addEventListener("click", () => { f.elements.q.value = Math.max(1, Math.min(500, v("q") + +b.dataset.q)); calc(); }));
  f.addEventListener("submit", (e) => { e.preventDefault(); const { w, h, q } = dims(); List.add({ id: d.id, name: d.name, model: d.model, w, h, qty: q, hand: f.elements.hand?.value || "", price: P }); });
  calc();
})();
