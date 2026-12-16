/* page_coef_demo.js — 示例页「滑块与量尺」：使用比平时高 k 档 → 下一波入睡困难比平时高 0.048k 分（虚构数据）。
   由案例 F 终版 assets/page_coef.js 原样复制，只改了常数一行（B、MEAN、LO、HI）与这段文件头；其余逐字相同，
   所以动效（number-flow 读数、量尺上的点与差距条的弹簧 170 · 22、从当前位置接续）与终版 p24 一致。
   滑块跨实例同步（data-sync）；读数用 number-flow；量尺上的点用弹簧挪位，从当前位置接续、可打断。 */
(function () {
  "use strict";
  if (!window.Reveal) return;
  var B = 0.048, MEAN = 2.2, LO = 1, HI = 4;             // 虚构示例：b 与 95% CI 见本页标题行；样本均值 2.2
  var SP = window.DeckSpring, reduced = !!(SP && SP.reduced) || /print-pdf/i.test(location.search);
  var ease = SP ? SP.make({ stiffness: 170, damping: 22 }) : { duration: 400, easing: "ease-out" };
  function pos(v) { return ((v - LO) / (HI - LO) * 100).toFixed(3) + "%"; }
  function flow(el, v, fmt) {
    if (!el) return;
    if (!el.update) { el.textContent = v; return; }
    if (!el._init) { el.format = fmt; el._init = true; }
    if (reduced) el.animated = false;
    el.update(v);
  }
  function paint(sec, animate) {
    var inp = sec.querySelector("input.coef-k"); if (!inp) return;
    var k = +inp.value, d = B * k;
    flow(sec.querySelector('[data-read="k"]'), k, { maximumFractionDigits: 0 });
    flow(sec.querySelector('[data-read="d"]'), d, { minimumFractionDigits: 3, maximumFractionDigits: 3 });
    flow(sec.querySelector('[data-read="p"]'), d / (HI - LO) * 100, { minimumFractionDigits: 1, maximumFractionDigits: 1 });
    var base = sec.querySelector(".iso-ruler .base"), shift = sec.querySelector(".iso-ruler .shift"), gap = sec.querySelector(".iso-ruler .gap");
    var tr = animate && !reduced ? "left " + ease.duration + "ms " + ease.easing + ", width " + ease.duration + "ms " + ease.easing : "none";
    [shift, gap].forEach(function (el) { if (el) el.style.transition = tr; });
    if (base) base.style.left = pos(MEAN);
    if (shift) shift.style.left = pos(MEAN + d);
    if (gap) { gap.style.left = pos(MEAN); gap.style.width = (d / (HI - LO) * 100).toFixed(3) + "%"; }
    sec.querySelectorAll(".coef-ticks [data-v]").forEach(function (b) { b.classList.toggle("on", +b.getAttribute("data-v") === k); });
  }
  function isCoef(s) { return s && s.classList && s.classList.contains("pg-coef"); }
  function onSlide(e) { var s = e.currentSlide; if (isCoef(s)) paint(s, false); }
  Reveal.on("ready", onSlide);
  Reveal.on("slidechanged", onSlide);
  document.addEventListener("input", function (e) {
    if (e.target.matches && e.target.matches("input.coef-k")) paint(e.target.closest("section"), true);
  });
  document.addEventListener("click", function (e) {
    var b = e.target.closest && e.target.closest(".coef-ticks [data-v]"); if (!b) return;
    var inp = b.closest("section").querySelector("input.coef-k");
    inp.value = b.getAttribute("data-v"); inp.dispatchEvent(new Event("input", { bubbles: true }));
  });
  document.querySelectorAll("section.pg-coef").forEach(function (s) { paint(s, false); });
})();
