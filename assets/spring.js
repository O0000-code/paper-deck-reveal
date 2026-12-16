/* spring.js — 把阻尼弹簧换算成 CSS / Web Animations 的 linear() 缓动，零依赖。
   用法：var s = DeckSpring.make({ stiffness: 260, damping: 26 });  el.animate(frames, { duration: s.duration, easing: s.easing });
   为什么不用库：入场、切屏这类单值插值，弹簧只决定时间曲线；把曲线采样成 linear() 后交给浏览器合成线程，
   和库的效果一致，且离线、无加载顺序问题。需要物理跟手（拖拽惯性）时再上库。 */
(function (root) {
  "use strict";
  var cache = {};
  function make(opt) {
    opt = opt || {};
    var k = opt.stiffness != null ? opt.stiffness : 260;   // 刚度
    var c = opt.damping != null ? opt.damping : 26;        // 阻尼
    var m = opt.mass != null ? opt.mass : 1;
    var key = k + "|" + c + "|" + m;
    if (cache[key]) return cache[key];
    var dt = 1 / 240, x = 0, v = 0, t = 0, pts = [0], still = 0;
    while (t < 3) {                        // 最多 3 秒
      var a = (-k * (x - 1) - c * v) / m;
      v += a * dt; x += v * dt; t += dt;
      pts.push(x);
      if (Math.abs(x - 1) < 0.0015 && Math.abs(v) < 0.01) { if (++still > 12) break; } else still = 0;
    }
    pts[pts.length - 1] = 1;
    var step = Math.max(1, Math.floor(pts.length / 64)), out = [];  // 采样约 64 点
    for (var i = 0; i < pts.length; i += step) out.push(+pts[i].toFixed(4));
    if (out[out.length - 1] !== 1) out.push(1);
    var res = { easing: "linear(" + out.join(", ") + ")", duration: Math.round(t * 1000) };
    cache[key] = res;
    return res;
  }
  var reduced = false;
  try { reduced = root.matchMedia && root.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) {}
  if (root.DECK_ROLE === "upcoming") reduced = true;   // 演讲者视图的「下一页」预览：只显示静态画面
  /* 简短缓动预设（按 emilkowalski/skills 的时长与缓动表）：
     入场 300 ms ease-out · 面板切换 200 ms · 位置迁移（Tab 选中底色）240 ms ease-in-out · 弹层 180 ms · 描线 320 ms。
     静态入场不要回弹：回弹只给有物理意义的跟手动作，用 make() 自己配。 */
  var OUT = "cubic-bezier(.23,1,.32,1)", INOUT = "cubic-bezier(.77,0,.175,1)";
  root.DeckSpring = {
    make: make,
    reduced: reduced,
    enter: function () { return { duration: 300, easing: OUT }; },
    swap: function () { return { duration: 200, easing: OUT }; },
    move: function () { return { duration: 240, easing: INOUT }; },
    micro: function () { return { duration: 180, easing: OUT }; },
    draw: function () { return { duration: 320, easing: "cubic-bezier(.33,0,.2,1)" }; }
  };
})(window);
