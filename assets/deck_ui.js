/* deck_ui.js — 用 Reveal fragment 驱动组件；先载入 reveal.js 与 DeckSpring。
   分步只有一个时钟：每页放一组 .g-frag > .fragment。n 个 span 表示从第 0 步走到第 n 步；
   → / ← 与点选 .g-tab 都改变同一个 fragment 状态，演讲者预览也能跟上。
   [data-tabs] 有 n+1 个 .g-tab，每组 .g-panels 有 n+1 个直接子元素 .g-panel。
     .g-tabs-list 里放 .g-ind 才启用滑动药丸；.g-vsteps 可用同一时钟，只标亮当前项。
     .g-panels 默认轨道推移；.g-panels[data-swap="inplace"] 适合同位置对齐的图，原地交叉。
   [data-build] 内 [data-step="k"] 从第 k 步起可见。SVG 的 .draw 沿线描出，完成时恢复箭头；
     [data-arrow] 标出同一 d 里用大写 M 分段的箭头路径，第一段为杆，后面为箭头腿。
     [data-from="dx,dy"] 以 CSS px 指定节点从哪里弹回原位；[data-order="m"] 同一步内错开 m × 90 ms。
   [data-focus] 内用 data-part="a b" 标出部分，根元素上 data-focus-N="a c" 指第 N 步的高亮。
     未列入的部分变淡，空值或缺省时全亮；同一张图保留共同的位置。
   [data-model-switch="a b …"] 按顺序指定模型名，作用于内部 [data-model="a"] 等差异元素。
     根的 data-active 反映当前模型，越过末态保持末态；没有 data-model 的公共元素固定。
   可用 [data-tick] 标记核对条目，[data-tick-count] 显示当前已出现的总数。
   input[data-sync="键"] 跨窗口同步；同页按键区分控件，每页给唯一 id，避免重排时串值。
   [data-vals="a|b|c"] 与 [data-vals-<CSS 长度属性>]：同一位置按步换值，数字逐位滚动、长度弹簧过渡（见下方「同一位置按步换值」）。
   DeckUI.setNum(el, value, format?) 更新读数；已加载 NumberFlow 时用 update()（Intl 格式首次设置），
     否则写纯文本。滑块如何换算成实际读数由页面决定。 */
(function () {
  "use strict";
  var R = window.Reveal, SP = window.DeckSpring;
  if (!R || !SP) return;
  var printing = window.DECK_ROLE === "print" || /print-pdf/i.test(location.search);
  var reduced = !!(SP.reduced || printing);
  var OUT = "cubic-bezier(.23,1,.32,1)";

  function $all(root, sel) { return root ? Array.prototype.slice.call(root.querySelectorAll(sel)) : []; }

  function tabsOf(root) { return $all(root, ".g-tab").filter(function (t) { return !t.closest(".g-tabs-hl"); }); }

  /* ---------- 弹簧（Tab 选中块与内容推移共用）----------
     质量 1、刚度 260、阻尼 26（固有周期约 0.39 s、阻尼比 0.81，约 1.5% 回落；与此前 Tab 底色同一根）。
     可以带初速起步：中途被打断时，从当前呈现的位置和速度接着走，不重新从零速起步、也不跳回终点
     （做法与 zanwei/status-indicator-web-component 的 retarget 相同：状态是 位置 + 速度，打断只换目标）。 */
  var SPK = 260, SPC = 26, SDT = 1 / 120;
  function springPath(x0, x1, v0) {
    var xs = [x0], x = x0, v = v0 || 0;
    for (var i = 0; i < 360; i++) {
      for (var j = 0; j < 4; j++) { v += (-SPK * (x - x1) - SPC * v) * SDT / 4; x += v * SDT / 4; }
      xs.push(x);
      if (Math.abs(x - x1) < .05 && Math.abs(v) < 1) break;
    }
    xs[xs.length - 1] = x1;
    return xs;
  }
  /* 正在跑的弹簧此刻的位置与速度（按动画自己的 currentTime 读，和画面上的那一帧一致） */
  function springAt(rec, key) {
    var xs = rec.paths[key], t = Math.max(0, (rec.anim && rec.anim.currentTime) || 0) / 1000 / SDT, i = Math.floor(t), f = t - i;
    if (i >= xs.length - 1) return { x: xs[xs.length - 1], v: 0 };
    return { x: xs[i] + (xs[i + 1] - xs[i]) * f, v: (xs[i + 1] - xs[i]) / SDT };
  }
  function running(rec) { return rec && rec.anim && rec.anim.playState === "running"; }
  /* 接续起点对齐到当前这一帧：位置是按这一帧读的，新动画若从下一帧才开始计时，同一个位置会画两次（打断处原地停一帧） */
  function fromNow(a) { if (a && document.timeline && document.timeline.currentTime != null) a.startTime = document.timeline.currentTime; return a; }

  /* ---------- Tab 选中块：反色层同步平移 ----------
     整排标签复制一层白字盖在上面（.g-tabs-txt，clip-path 只露出选中那一格），白字下面垫一块真实的圆角黑块（.g-tabs-pill）：
     底色与白字由同一组弹簧帧驱动、从同一帧开始计时，黑块盖到哪里字就白到哪里（此前是底色走弹簧、文字另走 .28 s 变色，两套时间）。
     黑块用真实圆角元素而不是裁切出来：裁切边的抗锯齿比 border-radius 粗，直线与弧线交接处看得出台阶。
     覆盖层比标签栏向外多出 8 px（内边距补回，白字标签位置不变）：弹簧往左右过冲 1–2 px、黑块外扩的 0.5 px 都不会被层边界切平。
     四条边各自一根同参数的弹簧：静止起步时同步，连按时各自带着速度改道。 */
  function hlOf(list) {
    if (list._hl) return list._hl;
    var hl = document.createElement("div"); hl.className = "g-tabs-hl"; hl.setAttribute("aria-hidden", "true");
    var pill = document.createElement("span"); pill.className = "g-tabs-pill";
    var txt = document.createElement("div"); txt.className = "g-tabs-txt";
    $all(list, ".g-tab").forEach(function (t) { var c = t.cloneNode(true); c.classList.remove("on"); c.removeAttribute("aria-selected"); c.removeAttribute("role"); c.setAttribute("tabindex", "-1"); txt.appendChild(c); });
    hl.appendChild(pill); hl.appendChild(txt); list.appendChild(hl);
    list._hl = { el: hl, pill: pill, txt: txt }; return list._hl;
  }
  /* 选中格在覆盖层里的四边内距（取复制出来的那一格，已含 8 px 外扩）。黑块向外扩 0.5 px：底下那一格的 1 px 灰描边在圆角抗锯齿处会透出一圈细灰，扩半个像素正好盖住 */
  function insetOf(H, k) {
    var c = H.txt.children[k], W = H.txt.clientWidth, Hh = H.txt.clientHeight;
    return { t: c.offsetTop - .5, l: c.offsetLeft - .5, r: W - c.offsetLeft - c.offsetWidth - .5, b: Hh - c.offsetTop - c.offsetHeight - .5, rad: c.offsetHeight / 2 + .5, W: W, H: Hh };
  }
  function insetCss(b) { return "inset(" + b.t.toFixed(2) + "px " + b.r.toFixed(2) + "px " + b.b.toFixed(2) + "px " + b.l.toFixed(2) + "px round " + b.rad.toFixed(2) + "px)"; }
  function pillCss(b, W, H) { return { left: b.l.toFixed(2) + "px", top: b.t.toFixed(2) + "px", width: (W - b.l - b.r).toFixed(2) + "px", height: (H - b.t - b.b).toFixed(2) + "px" }; }
  var EDGES = ["t", "r", "b", "l"];
  function moveHL(root, k, animate) {
    var list = root.querySelector(".g-tabs-list"), t = tabsOf(root)[k];
    if (!list || !t || !list.querySelector(".g-ind")) return;
    var H = hlOf(list), to = insetOf(H, k), rec = H._sp, from = null, vel = {};
    if (animate && H._at && !reduced) {
      from = {}; EDGES.forEach(function (e) { var st = running(rec) ? springAt(rec, e) : { x: H._at[e], v: 0 }; from[e] = st.x; vel[e] = st.v; });
    }
    cancelAll(H.txt); cancelAll(H.pill);
    H.txt.style.clipPath = insetCss(to);
    var pc = pillCss(to, to.W, to.H); Object.keys(pc).forEach(function (kk) { H.pill.style[kk] = pc[kk]; });
    H._at = to; H._sp = null;
    if (!from || EDGES.every(function (e) { return Math.abs(from[e] - to[e]) < .5 && Math.abs(vel[e]) < 1; })) return;
    var paths = {}, n = 0;
    EDGES.forEach(function (e) { paths[e] = springPath(from[e], to[e], vel[e]); n = Math.max(n, paths[e].length); });
    var clipF = [], pillF = [];
    for (var i = 0; i < n; i++) {
      var f = { rad: to.rad }; EDGES.forEach(function (e) { var xs = paths[e]; f[e] = xs[Math.min(i, xs.length - 1)]; });
      clipF.push({ clipPath: insetCss(f) }); pillF.push(pillCss(f, to.W, to.H));
    }
    var dur = Math.round((n - 1) * SDT * 1000);
    var a = fromNow(anim(H.txt, clipF, { duration: dur, easing: "linear" }));
    var b2 = anim(H.pill, pillF, { duration: dur, easing: "linear" });
    if (a && b2) b2.startTime = a.startTime;   // 同一帧起跑：底色与白字逐帧同步
    H._sp = { anim: a, paths: paths };
  }

  function anim(el, frames, opt) { if (reduced || !el || !el.animate) return null; return el.animate(frames, opt); }
  function cancelAll(el) { if (el && el.getAnimations) el.getAnimations().forEach(function (a) { a.cancel(); }); }

  /* ---------- 当前步 ---------- */
  function fragsOf(slide) { return $all(slide, ".g-frag > .fragment"); }
  function stepOf(slide) { return fragsOf(slide).filter(function (f) { return f.classList.contains("visible"); }).length; }
  function goStep(slide, k) {
    var fr = fragsOf(slide);
    if (k <= 0) { R.navigateFragment(-1); return; }
    var f = fr[Math.min(k, fr.length) - 1];
    var idx = f ? +f.getAttribute("data-fragment-index") : -1;
    R.navigateFragment(isNaN(idx) ? k - 1 : idx);
  }

  /* ---------- 面板切换 ----------
     文字面板（默认）：轨道推移——新旧同时进出，没有空窗；与选中块同一根弹簧，往右切内容从右边来、往左切从左边来；
     容器在移动期间按自身边界横向裁切，像一扇窗。中途被打断时，每块面板从此刻的位置、速度、不透明度接着走。
     版式对齐的面板（data-swap="inplace"，同一张图的两态）：就地交叉，不位移。 */
  var TRACK = 40;
  function panelState(p) {
    var rec = p._sp, cs = getComputedStyle(p), o = parseFloat(cs.opacity);
    var shown = p.classList.contains("on") && cs.visibility !== "hidden" && o > .001;
    if (running(rec)) { var st = springAt(rec, "x"); return { x: st.x, v: st.v, o: o, shown: shown }; }
    var m = cs.transform, x = 0; if (m && m !== "none") x = +m.match(/-?[\d.]+/g)[4] || 0;
    return { x: x, v: 0, o: o, shown: shown };
  }
  function glide(p, x0, x1, v0, o0, o1, odur, odelay) {
    var xs = springPath(x0, x1, v0), dur = Math.round((xs.length - 1) * SDT * 1000);
    var a = fromNow(anim(p, xs.map(function (x) { return { transform: "translateX(" + x.toFixed(2) + "px)" }; }), { duration: dur, easing: "linear", fill: o1 === 0 ? "forwards" : "none" }));
    p._sp = { anim: a, paths: { x: xs } };
    var b = Math.abs(o1 - o0) > .001 ? fromNow(anim(p, [{ opacity: o0 }, { opacity: o1 }], { duration: odur, easing: OUT, delay: odelay || 0, fill: o1 === 0 ? "forwards" : "backwards" })) : null;
    return { a: a, b: b, dur: Math.max(dur, (odur || 0) + (odelay || 0)) };
  }
  function swapPanels(group, k, animate, dir) {
    var panels = Array.prototype.filter.call(group.children, function (c) { return c.classList.contains("g-panel"); });
    var next = panels[k], prev = panels.filter(function (p) { return p.classList.contains("on") && p !== next; });
    var inplace = group.getAttribute("data-swap") === "inplace";
    var track = animate && !reduced && !inplace && next;
    var stNext = track ? panelState(next) : null, stPrev = track ? prev.map(panelState) : null;   // 先读状态，再取消动画
    panels.forEach(function (p) { if (p !== next && prev.indexOf(p) < 0) { cancelAll(p); p._sp = null; p.classList.remove("on", "is-leaving"); p.style.zIndex = ""; } });
    if (!next) return;
    var already = next.classList.contains("on") && !next.classList.contains("is-leaving");
    cancelAll(next); next._sp = null; next.classList.remove("is-leaving"); next.classList.add("on"); next.style.zIndex = "2";
    if (!animate || reduced || (already && !track)) {
      prev.forEach(function (p) { cancelAll(p); p._sp = null; p.classList.remove("on", "is-leaving"); p.style.zIndex = ""; });
      next.style.zIndex = "";
      return;
    }
    if (track) {
      var longest = 0;
      prev.forEach(function (p, i) {
        var st = stPrev[i]; cancelAll(p); p.classList.add("is-leaving"); p.style.zIndex = "1";
        var g = glide(p, st.x, -dir * TRACK, st.v, st.o, 0, Math.round(200 * Math.max(.3, st.o)), 0); longest = Math.max(longest, g.dur);
        var done = function () { if (p.classList.contains("is-leaving")) { p.classList.remove("on", "is-leaving"); p.style.zIndex = ""; cancelAll(p); p._sp = null; } };
        var last = g.b || g.a; if (last) last.onfinish = done; else done();
      });
      /* 新面板：原本就在画面上（连按时被叫回来的）从它此刻的状态接着走；否则从轨道一侧进来 */
      var g2 = stNext.shown ? glide(next, stNext.x, 0, stNext.v, stNext.o, 1, Math.round(260 * (1 - stNext.o)), 0)
                            : glide(next, dir * TRACK, 0, 0, 0, 1, 260, 40);
      longest = Math.max(longest, g2.dur);
      group.style.clipPath = "inset(-12px 0 -12px 0)"; var tok = group._clipTok = {};
      setTimeout(function () { if (group._clipTok === tok) group.style.clipPath = ""; }, longest + 20);
      return;
    }
    /* 版式对齐的面板：就地交叉（数值与案例 F 终版一致）。只适合文字相同、图形不同的两态；
       两态只是数或长度不同时不要用它（两组数字会在同一位置同时半透明，案例 G 的中介页），改用 data-vals。 */
    anim(next, [{ opacity: 0 }, { opacity: 1 }], { duration: 300, easing: OUT, fill: "backwards" });
    prev.forEach(function (p) {
      cancelAll(p); p.classList.add("is-leaving"); p.style.zIndex = "1";
      var a = anim(p, [{ opacity: 1 }, { opacity: 0 }], { duration: 220, easing: "ease-in", delay: 120, fill: "forwards" });
      var done = function () { if (p.classList.contains("is-leaving")) { p.classList.remove("on", "is-leaving"); p.style.zIndex = ""; cancelAll(p); } };
      if (a) a.onfinish = done; else done();
    });
  }

  function paintTabs(slide, animate) {
    var k = stepOf(slide);
    $all(slide, "[data-tabs]").forEach(function (root) {
      var was = root._k, dir = (was == null || was === k) ? 1 : (k > was ? 1 : -1);
      root._k = k;
      tabsOf(root).forEach(function (t, i) { t.classList.toggle("on", i === k); t.setAttribute("aria-selected", i === k ? "true" : "false"); });
      /* 时间线矩阵（.g-tl）等按列着色的件：当前列号与每列的先后 */
      root.style.setProperty("--tab-k", k);
      $all(root, "[data-col]").forEach(function (c) { var i = +c.getAttribute("data-col"); c.classList.toggle("is-now", i === k); c.classList.toggle("is-future", i > k); });
      moveHL(root, k, animate);
      var groups = $all(root, ".g-panels");
      groups.forEach(function (g) { swapPanels(g, k, animate, dir); });
      var cnt = root.querySelector("[data-tab-count]");
      if (cnt) cnt.textContent = (k + 1) + " / " + tabsOf(root).length;
    });
  }

  /* ---------- 分步构建 ---------- */
  function drawLine(el, delay) {
    var me = el.getAttribute("marker-end"), ms = el.getAttribute("marker-start");
    if (me) el.removeAttribute("marker-end");
    if (ms) el.removeAttribute("marker-start");
    /* plotter 画法的箭头（data-arrow）：箭头腿与杆在同一条路径里、各是一段子路径，而虚线描边在每段子路径开头重新起算——
       不处理的话两条腿会和杆同时开始描、先描完。描线期间只留第一段（杆），描完再接回，和摘掉 marker 是同一个意思 */
    var full = el.hasAttribute("data-arrow") ? el.getAttribute("d") : null, shaft = full && full.match(/^M[^M]*/);
    if (shaft && shaft[0].length < full.length) el.setAttribute("d", shaft[0]); else full = null;
    var dash = el.style.strokeDasharray;
    el.setAttribute("pathLength", "1");
    el.style.strokeDasharray = "1";
    var a = el.animate([{ strokeDashoffset: 1 }, { strokeDashoffset: 0 }], { duration: 600, easing: OUT, delay: delay, fill: "backwards" });
    var done = function () { el.style.strokeDasharray = dash; el.removeAttribute("pathLength"); if (me) el.setAttribute("marker-end", me); if (ms) el.setAttribute("marker-start", ms); if (full) el.setAttribute("d", full); };
    a.onfinish = done; a.oncancel = done;
  }
  function emerge(el, delay) {
    var from = (el.getAttribute("data-from") || "0,0").split(",").map(Number);
    var sp = SP.make({ stiffness: 220, damping: 30 });   // 临界阻尼（2√220 ≈ 29.7）：拆出来的部件落位不回弹
    el.animate([{ transform: "translate(" + from[0] + "px," + from[1] + "px)" }, { transform: "translate(0,0)" }],
               { duration: sp.duration, easing: sp.easing, delay: delay, fill: "backwards" });
    el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 180, easing: "linear", delay: delay, fill: "backwards" });
  }
  function reveal(el) {
    if (reduced || !el.animate) return;
    var delay = (+(el.getAttribute("data-order") || 0)) * 90;
    if (el.classList.contains("draw") && el.getTotalLength) drawLine(el, delay);
    else if (el.hasAttribute("data-from")) emerge(el, delay);
    else el.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 260, easing: OUT, delay: delay, fill: "backwards" });
  }
  /* 公共元素留在原位，只有显式标记的模型差异需要切换。 */
  function paintModel(root, step) {
    var models = root.getAttribute("data-model-switch").trim().split(/\s+/);
    var active = models[Math.min(step, models.length - 1)];
    root.setAttribute("data-active", active);
    $all(root, "[data-model]").forEach(function (el) {
      el.classList.toggle("is-model-off", el.getAttribute("data-model") !== active);
    });
  }
  function paintBuild(slide, animate) {
    var k = stepOf(slide);
    $all(slide, "[data-build]").forEach(function (root) {
      var prev = root._k; root._k = k;
      $all(root, "[data-step]").forEach(function (el) {
        var s = +el.getAttribute("data-step"), on = s <= k;
        if (!on) cancelAll(el);
        el.classList.toggle("is-off", !on);
        if (on && animate && prev != null && s > prev) reveal(el);
      });
    });
    /* 核对清单的计数：[data-tick] 里已经出现的个数，用 number-flow 滚动 */
    $all(slide, "[data-tick-count]").forEach(function (el) {
      var n = $all(slide, "[data-tick]").filter(function (t) { return !t.classList.contains("is-off"); }).length;
      if (!animate) { el.animated = false; setNum(el, n); el.animated = !reduced; } else setNum(el, n);
    });
    $all(slide, "[data-model-switch]").forEach(function (root) { paintModel(root, k); });
    $all(slide, "[data-focus]").forEach(function (root) {
      var set = (root.getAttribute("data-focus-" + k) || "").trim();
      var parts = set ? set.split(/\s+/) : null;
      root.classList.toggle("is-focusing", !!parts);
      $all(root, "[data-part]").forEach(function (el) {
        var mine = el.getAttribute("data-part").split(/\s+/);
        var hit = !parts || mine.some(function (p) { return parts.indexOf(p) >= 0; });
        el.classList.toggle("is-dim", !hit);
        el.classList.toggle("is-hot", !!parts && hit);
      });
    });
  }

  /* ---------- 数字滚动（number-flow） ---------- */
  function setNum(el, value, fmt) {
    if (!el) return;
    if (el.tagName === "NUMBER-FLOW" && typeof el.update === "function") {
      if (fmt && !el._fmtSet) { el.format = fmt; el._fmtSet = true; }
      if (reduced) el.animated = false;
      el.update(value);
    } else el.textContent = String(value);
  }

  /* ---------- 同一位置按步换值（data-vals）----------
     判据：切换时屏上每一处变化都要有对应的动效，不能直接换、也不能原地交叉淡化。
     做法全部取自已认可的件，参数不另定：
       data-vals="−0.26|−0.54|−0.42"   数字：number-flow 逐位滚动（照 page_sim.js：trend = 0；符号与以点开头的小数写进前缀，
                                        小数位照写法固定）。显著性星号、† 写在数后面（「0.40***」），按上标显示，出现消失由 number-flow 处理。
                                        SVG 里的 <text> 也可以写：运行时在原位置放一个 foreignObject 承载 number-flow，原字隐藏（打印照旧）。
       data-vals="负性情绪|焦虑|压力"  不是数的文字：轨道推移，与 Tab 面板同一个函数、同一根弹簧（旧的向反方向退 40 px，
                                        新的从切换方向进来），HTML 与 SVG 都可以。
       data-vals-html="…"               含标记的文字：同上。
       data-vals-left / -width / -stroke-dasharray / -stroke-opacity / -fill-opacity …   CSS 属性：过渡，弹簧 170 · 22
                                        （照 page_coef.js 量尺上的点）。虚线变实线写成 "3 5" ↔ "8 0"（周期不变，空隙合拢），
                                        比两条线交叉淡化更像同一条线变了。
     第 k 步取第 k 个值，超出取最后一个。元素里原本写的内容要与第 0 个值相同（打印、无脚本时显示它）。
     data-model-switch 只留给某几步才有的元素（结构不同）；同一个对象的数、字、线型变化，用这里的写法。 */
  var SVGNS = "http://www.w3.org/2000/svg", XHTML = "http://www.w3.org/1999/xhtml";
  var NUM_RE = /^([^\d.]*?)((?:\d{1,3}(?:,\d{3})+|\d*)(?:\.\d+)?)([^\d]*)$/;
  function parseNum(s) {
    var m = String(s).trim().match(NUM_RE);
    if (!m || !/\d/.test(m[2])) return null;
    var core = m[2];
    if (core.charAt(0) === ".") return { pre: m[1] + ".", suf: m[3], n: +core.slice(1), kind: "lead" + (core.length - 1), fmt: { minimumIntegerDigits: core.length - 1, useGrouping: false } };
    var dec = (core.split(".")[1] || "").length;
    return { pre: m[1], suf: m[3], n: +core.replace(/,/g, ""), kind: "dec" + dec, fmt: { minimumFractionDigits: dec, maximumFractionDigits: dec, useGrouping: core.indexOf(",") >= 0 } };
  }
  function valsOf(el, attr) { var v = el.getAttribute(attr); return v == null ? null : v.split("|"); }
  function pick(list, k) { return list[Math.max(0, Math.min(k, list.length - 1))]; }
  function numsOf(el) {
    var vals = valsOf(el, "data-vals"), nums = vals && vals.map(parseNum);
    if (!nums || nums.some(function (x) { return !x; }) || nums.some(function (x) { return x.kind !== nums[0].kind; })) return null;
    return nums;
  }
  var canFlow = function () { return !printing && window.customElements && customElements.get("number-flow"); };
  var SUP = /^[*†‡]+$/;
  function asFlow(el) {
    if (el._vf !== undefined) return el._vf;
    var nums = numsOf(el);
    if (!nums || el.namespaceURI !== XHTML || !canFlow()) { el._vf = null; return null; }
    /* 各值共有的前缀（「= 」「r = 」「−」）写成静止文字，只让不同的那部分随数一起变；整段前缀交给 number-flow 时，
       相同的字符也会跟着错位交叉（实测「r = .18 → r = −.04」中途出现两个等号）。 */
    var lcp = nums.reduce(function (c, x) { var i = 0; while (i < c.length && i < x.pre.length && c[i] === x.pre[i]) i++; return c.slice(0, i); }, nums[0].pre);
    if (lcp) nums.forEach(function (x) { x.pre = x.pre.slice(lcp.length); });
    var nf = document.createElement("number-flow");
    nf.format = nums[0].fmt;
    if (el.getAttribute("data-vals-trend") !== "auto") nf.trend = 0;   // Tab 的几种情形没有先后：每位走最短的路（page_sim.js）；有先后的量（滑块档位）写 data-vals-trend="auto"，照 page_coef.js 用库默认
    if (nums.some(function (x) { return SUP.test(x.suf); })) nf.classList.add("is-sup");   // 星号按上标显示
    el.textContent = ""; if (lcp) el.appendChild(document.createTextNode(lcp)); el.appendChild(nf);
    el._vf = { nf: nf, nums: nums };
    return el._vf;
  }
  /* SVG 里的数：在原字的位置放一个 foreignObject，里面是一个带 data-vals 的 HTML span，交给上面的 asFlow。
     对齐照原字的 text-anchor，竖直居中在原字的外框中线；字号、字重、颜色、不透明度照原字。
     原字只隐藏不删：打印与没有脚本时仍显示它。data-vals-fill-opacity 改由外层 div 的 opacity 承担。 */
  function svgHost(text) {
    if (text._vHost) return text._vHost;
    if (!canFlow()) return null;
    var lead0 = text.firstElementChild, raw = text.getAttribute("data-vals");
    var probe = (lead0 && lead0.tagName.toLowerCase() === "tspan" && raw.indexOf(lead0.textContent) === 0)
      ? raw.split("|").map(function (v) { return v.slice(lead0.textContent.length); }).join("|") : raw;
    var tmp = document.createElement("span"); tmp.setAttribute("data-vals", probe);
    if (!numsOf(tmp)) return null;
    var box; try { box = text.getBBox(); } catch (e) { return null; }
    if (!box || !box.height) return null;   // 这一页还没显示：下次进页再放
    var cs = getComputedStyle(text), anchor = cs.textAnchor || "start";
    var x = parseFloat(text.getAttribute("x")) || box.x, cy = box.y + box.height / 2;
    var W = Math.max(box.width * 3, 160), H = Math.ceil(box.height * 2);
    var fo = document.createElementNS(SVGNS, "foreignObject");
    fo.setAttribute("x", anchor === "middle" ? x - W / 2 : anchor === "end" ? x - W : x);
    fo.setAttribute("y", cy - H / 2); fo.setAttribute("width", W); fo.setAttribute("height", H);
    fo.setAttribute("class", "g-svg-val"); fo.setAttribute("aria-hidden", "true");
    var div = document.createElementNS(XHTML, "div");
    div.style.cssText = "display:flex;align-items:center;height:100%;line-height:1;white-space:nowrap;justify-content:" +
      (anchor === "middle" ? "center" : anchor === "end" ? "flex-end" : "flex-start") +
      ";font-family:" + cs.fontFamily + ";font-size:" + cs.fontSize + ";font-weight:" + cs.fontWeight +
      ";color:" + cs.fill + ";opacity:" + cs.fillOpacity;
    var fop = text.getAttribute("data-vals-fill-opacity");
    if (fop) { div.setAttribute("data-vals-opacity", fop); text.removeAttribute("data-vals-fill-opacity"); }
    /* 统计符号是开头的斜体 tspan（APA：r、p、b……）：斜体留在外面，数值部分才交给 number-flow */
    var vals = text.getAttribute("data-vals"), lead = text.firstElementChild;
    if (lead && lead.tagName.toLowerCase() === "tspan" && getComputedStyle(lead).fontStyle === "italic" && text.textContent.indexOf(lead.textContent) === 0) {
      var rest = vals.split("|").map(function (v) { return v.indexOf(lead.textContent) === 0 ? v.slice(lead.textContent.length) : v; });
      var em = document.createElementNS(XHTML, "em");
      em.textContent = lead.textContent + (rest.every(function (v) { return /^\s/.test(v); }) ? "\u00a0" : "");   // 「r = .18」：符号与等号之间的空格留在斜体外
      div.appendChild(em);
      vals = rest.map(function (v) { return v.trim(); }).join("|");
    }
    var sp = document.createElementNS(XHTML, "span");
    sp.setAttribute("data-vals", vals);
    div.appendChild(sp); fo.appendChild(div);
    text.parentNode.insertBefore(fo, text.nextSibling);
    text.setAttribute("data-vals-src", text.getAttribute("data-vals")); text.removeAttribute("data-vals");
    text.style.visibility = "hidden";
    text._vHost = sp;
    return sp;
  }
  /* 不是数的文字：轨道推移（swapPanels 的 glide，同一根弹簧、同样的 40 px 与 200 / 260 ms）。
     旧的复制一份叠在原位向反方向退，新的从切换方向进来；没有方向（跳页、首次）时直接换。 */
  function setText(el, val, html) { if (html) el.innerHTML = val; else el.textContent = val; }
  function pushText(el, val, html, animate, dir) {
    if (el._vNow === undefined) el._vNow = html ? el.innerHTML : el.textContent;
    if (el._vNow === val) return;
    if (el._vOld) { el._vOld.remove(); el._vOld = null; }
    el._vNow = val;
    var svg = el.namespaceURI === SVGNS;
    if (!animate || !dir || reduced || !el.animate) {
      cancelAll(svg ? el : (el.firstElementChild || el)); setText(svg ? el : (el.querySelector(":scope > .g-vnew") || el), val, html);
      return;
    }
    var old;
    if (svg) {
      old = el.cloneNode(true); old.removeAttribute("data-vals"); old.removeAttribute("data-vals-html"); old.setAttribute("aria-hidden", "true");
      cancelAll(el); el.parentNode.insertBefore(old, el.nextSibling); setText(el, val, html);
      glide(el, dir * TRACK, 0, 0, 0, 1, 260, 40);
    } else {
      var k = R.getScale ? R.getScale() : 1, r0 = el.getBoundingClientRect();
      old = document.createElement("span"); old.className = "g-vold"; old.setAttribute("aria-hidden", "true");
      if (html) old.innerHTML = (el.querySelector(":scope > .g-vnew") || el).innerHTML; else old.textContent = (el.querySelector(":scope > .g-vnew") || el).textContent;
      var nw = document.createElement("span"); nw.className = "g-vnew"; setText(nw, val, html);
      el.textContent = ""; el.appendChild(nw);
      if (getComputedStyle(el).position === "static") el.style.position = "relative";
      el.appendChild(old);
      var r1 = el.getBoundingClientRect();
      old.style.left = ((r0.left - r1.left) / k) + "px"; old.style.top = ((r0.top - r1.top) / k) + "px";
      glide(nw, dir * TRACK, 0, 0, 0, 1, 260, 40);
    }
    el._vOld = old;
    var g = glide(old, 0, -dir * TRACK, 0, 1, 0, 200, 0), last = g.b || g.a;
    var done = function () { if (el._vOld === old) el._vOld = null; old.remove(); };
    if (last) last.onfinish = done; else done();
  }
  var RULER = SP.make({ stiffness: 170, damping: 22 });   // page_coef.js 量尺上的点
  function paintVals(slide, k, animate) {
    var dir = (slide._vk == null || slide._vk === k) ? 0 : (k > slide._vk ? 1 : -1);
    slide._vk = k;
    $all(slide, "svg text[data-vals]").forEach(svgHost);
    $all(slide, "[data-vals]").forEach(function (el) {
      var f = asFlow(el);
      if (f) {
        var x = pick(f.nums, k), nf = f.nf;
        nf.numberPrefix = x.pre; nf.numberSuffix = x.suf; el.setAttribute("data-vals-now", pick(valsOf(el, "data-vals"), k));
        if (!animate || reduced) { nf.animated = false; nf.update(x.n); nf.animated = !reduced; } else nf.update(x.n);
      } else pushText(el, pick(valsOf(el, "data-vals"), k), false, animate, dir);
    });
    $all(slide, "[data-vals-html]").forEach(function (el) { pushText(el, pick(valsOf(el, "data-vals-html"), k), true, animate, dir); });
    $all(slide, "*").forEach(function (el) {
      var props = [];
      for (var i = 0; i < el.attributes.length; i++) {
        var a = el.attributes[i].name;
        if (a.indexOf("data-vals-") === 0 && !/^data-vals-(html|now|src|trend)$/.test(a)) props.push([a.slice(10), el.attributes[i].value.split("|")]);
      }
      if (!props.length) return;
      var moving = animate && !reduced;
      var dash = null;
      props = props.filter(function (p) { if (p[0] === "stroke-dasharray") { dash = pick(p[1], k); return false; } return true; });
      if (dash !== null) {
        /* 实线停住时一律是 none：「8 0」这类空隙为 0 的写法配圆头端点，Chromium 会在每段交界叠出一串深点（案例 G v1.4 实测）。
           只在过渡期间借用与虚线同周期的「P 0」，让空隙能合拢 / 拉开；过渡结束再换回 none。 */
        var solid = /^\s*[\d.]+\s+0\s*$/.test(dash), cur = el.style.strokeDasharray || getComputedStyle(el).strokeDasharray;
        if (el._dashT) { clearTimeout(el._dashT); el._dashT = 0; }
        if (!moving) { el.style.transition = "none"; el.style.strokeDasharray = solid ? "none" : dash; }
        else {
          if (!cur || cur === "none") {   // 从实线出发：先无过渡地换成同周期的「P 0」，再过渡到虚线
            var period = dash.split(/[\s,]+/).filter(Boolean).reduce(function (t, x) { return t + (+x); }, 0);
            el.style.transition = "none"; el.style.strokeDasharray = period + " 0"; el.getBoundingClientRect();
          }
          props.push(["stroke-dasharray", [dash]]);
          if (solid) el._dashT = setTimeout(function () { el._dashT = 0; el.style.transition = "none"; el.style.strokeDasharray = "none"; }, RULER.duration + 40);
        }
      }
      if (!props.length) return;
      el.style.transition = moving ? props.map(function (p) { return p[0] + " " + RULER.duration + "ms " + RULER.easing; }).join(", ") : "none";
      props.forEach(function (p) { el.style.setProperty(p[0], pick(p[1], k)); });
    });
  }

  /* ---------- 同步控件 ---------- */
  var ch = null;
  try { ch = new BroadcastChannel("deck-ui-" + (document.title || "deck")); } catch (e) {}
  function keyOf(el) { var s = el.closest("section"); return (s && s.id ? s.id : ($all(document, ".slides > section").indexOf(s))) + "|" + el.getAttribute("data-sync"); }
  document.addEventListener("input", function (e) {
    var el = e.target;
    if (!el.matches || !el.matches("[data-sync]") || el._fromSync) return;
    if (ch) ch.postMessage({ key: keyOf(el), value: el.value });
  });
  function applySync(d) {
    $all(document, "[data-sync]").forEach(function (el) {
      if (keyOf(el) !== d.key || el.value === d.value) return;
      el._fromSync = true; el.value = d.value;
      el.dispatchEvent(new Event("input", { bubbles: true }));
      el._fromSync = false;
    });
  }
  /* 演讲者视图的两个预览：别处拖滑块时，每 100 ms 只按最新值重画一次（三个窗口共用一条主线程，主屏拖动时预览不跟着逐帧重画）。主屏照旧逐次响应 */
  var inPreview = window.DECK_ROLE === "current" || window.DECK_ROLE === "upcoming", pend = {}, pendT = 0;
  if (ch) ch.onmessage = function (m) {
    var d = m.data || {};
    if (!inPreview) { applySync(d); return; }
    pend[d.key] = d;
    if (!pendT) pendT = setTimeout(function () { pendT = 0; var p = pend; pend = {}; Object.keys(p).forEach(function (k) { applySync(p[k]); }); }, 100);
  };

  /* ---------- 点击 Tab = 跳到对应步 ---------- */
  document.addEventListener("click", function (e) {
    var t = e.target.closest && e.target.closest(".g-tab");
    if (!t) return;
    var root = t.closest("[data-tabs]"), slide = t.closest("section");
    if (!root || !slide) return;
    goStep(slide, tabsOf(root).indexOf(t));
  });

  /* ---------- 接线 ---------- */
  // 所有页先有第 0 态，打印或总览还没访问过的页也不会叠出几个模型。
  $all(document, ".reveal [data-model-switch]").forEach(function (root) { paintModel(root, 0); });
  function refresh(slide, animate) { paintTabs(slide, animate); paintBuild(slide, animate); paintVals(slide, stepOf(slide), animate); }
  function onChange(e) {
    var s = e.currentSlide || R.getCurrentSlide();
    refresh(s, false);
    if (e.previousSlide) refresh(e.previousSlide, false);
  }
  R.on("ready", onChange);
  R.on("slidechanged", onChange);
  R.on("fragmentshown", function (e) { refresh(e.fragment.closest("section"), true); });
  R.on("fragmenthidden", function (e) { refresh(e.fragment.closest("section"), true); });
  window.addEventListener("resize", function () { var s = R.getCurrentSlide(); $all(s, "[data-tabs]").forEach(function (r) { moveHL(r, r._k || 0, false); }); });
  if (R.isReady && R.isReady()) onChange({ currentSlide: R.getCurrentSlide() });
  window.DeckUI = { refresh: refresh, stepOf: stepOf, goStep: goStep, setNum: setNum, reduced: reduced };
})();
