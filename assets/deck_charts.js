/* deck_charts.js — 把 DeckCharts（shadcn/ui Chart，Recharts）挂到页面上，按 Tab / 分步切换数据。
   逻辑照搬案例 F 终版的 page_results.js（「稳健性 · 区间图」，汇报人原话「非常的极致」）：
     · 翻进这一页时重新挂载（Recharts 要在容器显示后量尺寸）；
     · 页内切步只调 update：点、区间、条从旧位置移到新位置；区间图的刻度与零线用同一时长、同一缓动一起平移；
     · 区间图 560 ms（page_results.js）；其余图型用图表包默认 700 ms（page_sim.js 没传时长）；缓动 cubic-bezier(.23,1,.32,1)；
       翻进页时 Recharts 自带一次入场（区间横线展开、点就位），终版保留了它；减少动态、打印、下一页预览时不动画。
     · 区间图每一步的 domain 要盖住这一步所有区间，grid 要盖住所有步的 domain（终版由脚本离线算出并断言）；
       不满足时在控制台报错（render_qa 会收到）。
   写法（不用写页面脚本）：
     <div class="deck-chart" data-chart="forest">
       <script type="application/json">{ "common": { …每步都一样的 props… }, "steps": [ {…第 0 步…}, {…第 1 步…} ] }</script>
     </div>
   第 k 步取 steps[k]，超出取最后一个；common 与 steps[k] 浅合并后传给 DeckCharts。
   各 kind 需要的 props 见 assets/charts_src/BUILD.md。容器要有确定的宽高（通常 flex: 1 1 auto; min-height: 0）。
   依赖：reveal.js、deck_ui.js（DeckUI.stepOf）、assets/vendor/deck-charts-*.iife.js，按这个顺序载入，本文件最后。 */
(function () {
  "use strict";
  if (!window.Reveal || !window.DeckCharts) return;
  var reduced = !!(window.DeckSpring && window.DeckSpring.reduced) || window.DECK_ROLE === "print" || /print-pdf/i.test(location.search);
  function step(sec) { return window.DeckUI ? window.DeckUI.stepOf(sec) : 0; }
  function specOf(el) {
    if (el._spec) return el._spec;
    var s = el.querySelector('script[type="application/json"]'), spec = { common: {}, steps: [{}] };
    if (s) { try { var j = JSON.parse(s.textContent); spec.common = j.common || {}; spec.steps = j.steps && j.steps.length ? j.steps : [{}]; } catch (e) { console.error("deck_charts.js：数据不是合法 JSON", el, e); } }
    el._spec = spec; return spec;
  }
  function propsOf(el, k) {
    var spec = specOf(el), p = {}, src = spec.steps[Math.max(0, Math.min(k, spec.steps.length - 1))], key;
    for (key in spec.common) p[key] = spec.common[key];
    for (key in src) p[key] = src[key];
    p.animate = !reduced;
    var dur = el.getAttribute("data-chart-duration") || (el.getAttribute("data-chart") === "forest" ? 560 : null);
    if (dur) p.animationDuration = +dur;
    return p;
  }
  function checkForest(el) {
    var spec = specOf(el), grid = spec.common.grid || [-0.6, 0.3, 0.05], eps = 1e-9;
    spec.steps.forEach(function (st, k) {
      var d = st.domain || spec.common.domain, rows = st.rows || spec.common.rows || [];
      if (!d) return;
      if (d[0] < grid[0] - eps || d[1] > grid[1] + eps) console.error("deck_charts.js：第 " + k + " 步的 domain 超出 grid，刻度会缺", el);
      rows.forEach(function (r) { if (r.lower < d[0] - eps || r.upper > d[1] + eps) console.error("deck_charts.js：第 " + k + " 步「" + r.method + "」的区间超出 domain，会被裁掉", el); });
    });
  }
  /* 宿主是最外层的 [data-chart]：shadcn 的 ChartContainer 在图里也写了一个 data-chart（值形如 chart-_r_0_），
     不能把它当成第二张图去挂（会报 Unknown chart kind）。终版用类名选择器，没撞上这一点。 */
  function charts(sec) {
    return sec ? Array.prototype.slice.call(sec.querySelectorAll("[data-chart]")).filter(function (el) {
      return !(el.parentElement && el.parentElement.closest("[data-chart]"));
    }) : [];
  }
  function render(sec, fresh) {
    var k = step(sec);
    charts(sec).forEach(function (el) {
      if (!el._spec) { specOf(el); if (el.getAttribute("data-chart") === "forest") checkForest(el); }   // 先读数据：挂载会清掉容器里的 <script>
      var props = propsOf(el, k);
      if (fresh && el._mounted) { window.DeckCharts.unmount(el); el._mounted = false; }
      if (!el._mounted) { window.DeckCharts.mount(el, el.getAttribute("data-chart"), props); el._mounted = true; }
      else window.DeckCharts.update(el, props);
    });
  }
  function onSlide(e) { if (charts(e.currentSlide).length) render(e.currentSlide, true); }
  Reveal.on("ready", onSlide);
  Reveal.on("slidechanged", onSlide);
  ["fragmentshown", "fragmenthidden"].forEach(function (ev) {
    Reveal.on(ev, function (e) { var s = e.fragment.closest("section"); if (charts(s).length) render(s, false); });
  });
  if (Reveal.isReady && Reveal.isReady()) onSlide({ currentSlide: Reveal.getCurrentSlide() });
})();
