"use strict";
(() => {
  const { $, $$, still, base } = window.dsd;
  const sec = $("[data-ws]"); if (!sec) return;
  const cv = $("[data-ws-c]", sec), cx = cv.getContext("2d"), say = $("[data-ws-n]", sec), btns = $$("[data-way]", sec), run = (p, n, w = 1) => Array.from({ length: n }, (_, i) => p + String(i + 1).padStart(w, "0"));
  const turn = ["a0", ...run("h", 5)], PATH = { shut: ["a0"], open: [...turn, ...run("o", 14, 2)], tilt: [...turn, ...run("u", 5), ...run("t", 7)] };
  const all = [...new Set(Object.values(PATH).flat())], dir = `${base}assets/images/windows/${innerWidth * devicePixelRatio < 1300 ? "s" : "l"}/`, pics = {};
  const from = {}; Object.values(PATH).forEach((p) => p.forEach((k, i) => { if (i) from[k] = p[i - 1]; }));
  let at = "a0", want = "shut", busy = false, loading = null, mine = false;
  const show = (k) => { at = k; cx.drawImage(pics[k], 0, 0); };
  const load = () => (loading ||= Promise.all(all.map(async (k) => { const im = new Image(); im.src = `${dir}${k}.webp`; await im.decode(); pics[k] = im; })).then(() => { cv.width = pics.a0.naturalWidth; cv.height = pics.a0.naturalHeight; show("a0"); cv.hidden = false; }));
  async function walk() {
    if (busy) return; busy = true; try { await load(); } catch { loading = null; busy = false; return; }
    while (at !== PATH[want].at(-1)) {
      const p = PATH[want], i = p.indexOf(at); show(still ? p.at(-1) : i < 0 ? from[at] : p[i + 1]);
      const left = i < 0 ? 9 : p.length - 2 - i; await new Promise((r) => setTimeout(r, left < 5 && p.length > 1 ? 40 + (5 - left) * 10 : 40));
    }
    busy = false;
  }
  const go = (to) => { want = to; btns.forEach((b) => b.setAttribute("aria-pressed", b.dataset.way === to)); say.textContent = btns.find((b) => b.dataset.way === to).dataset.say; walk(); };
  btns.forEach((b) => b.addEventListener("click", () => { mine = true; go(b.dataset.way); }));
  const next = { shut: "open", open: "tilt", tilt: "shut" };
  $(".ws-v", sec).addEventListener("click", () => { mine = true; go(next[want]); });
  const save = navigator.connection?.saveData;
  addEventListener("load", () => { if (!save) load().catch(() => { loading = null; }).then(() => { if (loading && !still && !mine && scrollY < 200) setTimeout(() => { if (!mine) go("open"); }, 500); }); });
})();
