/* page_gsap.js — 封面、章节分割页、Thank you 的入场（只这三类页用 GSAP，正文页不用）。
   动效的来源是翻页本身：整页推进来时，标题这几行像有一点惯性，比纸面慢半拍、随后跟上停稳
   （先快后慢，不透明度不变，不是淡入）。往后翻从右边跟上来，往前翻从左边。
   只在主投影、相邻翻页时播：演讲者视图的预览（?receiver）、打印、减少动态、跳页都直接是完成态。 */
(function () {
  "use strict";
  if (!window.Reveal || !window.gsap) return;
  var skip = /receiver|print-pdf|view=print/i.test(location.search) || window.self !== window.top ||
             (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);
  if (window.SplitText) gsap.registerPlugin(SplitText);
  var tl = null, split = null;
  function settle() {
    if (tl) { tl.kill(); tl = null; }
    if (split) { split.revert(); split = null; }
    document.querySelectorAll(".reveal [data-gsap-moved]").forEach(function (el) { gsap.set(el, { clearProps: "transform" }); el.removeAttribute("data-gsap-moved"); });
  }
  function lagIn(targets, dir, opt) {
    targets = gsap.utils.toArray(targets).filter(Boolean);
    if (!targets.length) return;
    targets.forEach(function (el) { el.setAttribute("data-gsap-moved", ""); });
    tl.fromTo(targets, { x: dir * opt.lag }, { x: 0, duration: opt.dur, ease: "power3.out", stagger: opt.stagger || 0 }, opt.at || 0);
  }
  function play(slide, dir) {
    settle();
    if (skip || !slide) return;
    var kind = slide.classList.contains("cover") ? "cover" : slide.classList.contains("section-divider") ? "divider" : slide.classList.contains("closing") ? "closing" : null;
    if (!kind) return;
    tl = gsap.timeline({ onComplete: settle });
    if (kind === "cover") {
      var h1 = slide.querySelector("h1"), lines = h1;
      if (window.SplitText && h1) { split = SplitText.create(h1, { type: "lines", aria: "auto" }); lines = split.lines; }
      lagIn(slide.querySelector(".cv-badge"), dir, { lag: 28, dur: .62 });
      lagIn(lines, dir, { lag: 44, dur: .72, stagger: .06, at: .03 });
      lagIn(slide.querySelector(".cv-who"), dir, { lag: 60, dur: .8, at: .12 });
    } else if (kind === "divider") {
      lagIn(slide.querySelector(".dv-title, h2"), dir, { lag: 40, dur: .7 });
      lagIn(slide.querySelectorAll(".ui-badges > .ui-badge"), dir, { lag: 56, dur: .74, stagger: .035, at: .06 });
    } else {
      lagIn(slide.querySelector(".th-big, h1"), dir, { lag: 40, dur: .74, at: .03 });
    }
  }
  Reveal.on("slidechanged", function (e) {
    var from = e.previousSlide ? Reveal.getIndices(e.previousSlide).h : e.indexh;
    var step = e.indexh - from;
    if (Math.abs(step) !== 1) { settle(); return; }   /* 跳页没有「隔壁」，直接到位 */
    play(e.currentSlide, step > 0 ? 1 : -1);
  });
  Reveal.on("overviewshown", settle);
  window.addEventListener("beforeprint", settle);
})();
