/* screen_swap.js — 交互页（问卷、实验流程）的换屏动效，代码与数值照搬案例 F 终版 interactive/wave.html：
   旧屏 140 ms 向反方向退 16 px（缓入），新屏晚 40 ms、220 ms 从 24 px 处进（cubic-bezier(.23,1,.32,1)）；
   方向随前进 / 后退；同一屏重画（换语言、换条件）不动画；减少动态时直接换。

   用法：ScreenSwap(host, newScene, dir)。newScene 是 .scene 元素，dir = 1 前进 / −1 后退 / 0 原地重画。
   .scene 的 CSS 只管叠放与显隐（.on），不要再写 transition：CSS 过渡和脚本动画抢同一属性会闪。 */
(function (root) {
  "use strict";
  var reduced = false;
  try { reduced = root.matchMedia("(prefers-reduced-motion: reduce)").matches; } catch (e) {}
  root.ScreenSwap = function (host, sc, dir) {
    Array.prototype.forEach.call(host.querySelectorAll(".scene.leaving"), function (x) { if (x.__cleanup) x.__cleanup(); x.remove(); });
    var old = host.querySelector(".scene.on");
    host.appendChild(sc); sc.classList.add("on");
    if (!old) return;
    if (old.__cleanup) old.__cleanup();
    if (dir && !reduced && old.animate) {
      old.classList.add("leaving");
      var out = old.animate([{ opacity: 1, transform: "translateX(0)" }, { opacity: 0, transform: "translateX(" + (-dir * 16) + "px)" }],
                            { duration: 140, easing: "cubic-bezier(.4,0,1,1)", fill: "forwards" });
      out.onfinish = function () { old.remove(); };
      sc.animate([{ opacity: 0, transform: "translateX(" + (dir * 24) + "px)" }, { opacity: 1, transform: "translateX(0)" }],
                 { duration: 220, easing: "cubic-bezier(.23,1,.32,1)", delay: 40, fill: "backwards" });
    } else old.remove();
  };
})(window);
