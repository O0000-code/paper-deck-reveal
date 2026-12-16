/* ============================================================================
 * deck_notes_editor.js  —  演讲者视图右下角 NOTES 可编辑 · 本机自动保存 · 导出讲稿 md
 *
 * WHAT : reveal 自带的演讲者视图（按 S）只能看讲稿，改不了。本层把那块 NOTES 面板变成可编辑：
 *          ① 直接在面板里改字 / 回车加条 → 立刻写回主放映窗口该页的 <aside class="notes">
 *             （翻走再翻回来、重开演讲者视图，看到的都是改后的）；
 *          ② 按 deckId 存 localStorage，刷新主窗口自动套回（file:// 下 Safari / Chrome 均可）；
 *          ③ 无工具条、无按钮（放映时面板要干净）：保存后 NOTES 标签旁淡出一个「已保存」；
 *             ⌘S / Ctrl+S（光标在面板里）导出整片讲稿 .md（格式与 replace_notes_from_md.py --split h2 一致，
 *             可直接回装成片）；⌘⇧R / Ctrl+Shift+R 恢复本页原稿；⌘⇧⌥R 恢复全部。
 * HOW  : 不改 reveal 的 notes 插件。插件用 window.open("about:blank","reveal.js - Notes") 开演讲者视图，
 *        about:blank 继承 opener 的源，主窗口可以直接操作弹窗 DOM——包一层 window.open 拿到弹窗，
 *        把 .speaker-controls-notes .value 设为 contenteditable；弹窗里的 input
 *        直接调用 opener.__deckNotesEditor.setCurrent(...)。弹窗里输入时截住 keydown 的冒泡，
 *        否则插件会把每个按键当翻页指令转发给主放映（空格 = 下一页）；截住之后 ⌘R / F5 的默认刷新
 *        也要自己 preventDefault（插件原本替你挡的）。
 * INPUT: 无。在 Reveal.initialize(...) 之后加载（放在 deck_edit_overlay.js 之后）。
 * OUTPUT: window.__deckNotesEditor = { setCurrent, resetCurrent, resetAll, exportMdText, getCurrentOriginal }
 * NOTE : 讲稿以「无序列表条目」为单位存取（<ul><li>…</li></ul>，支持一层嵌套）；
 *        contenteditable 产生的 div / br 结构在保存时归一化为条目。localStorage 不可用时只在本会话有效。
 * ============================================================================ */
(function () {
  "use strict";
  if (typeof Reveal === "undefined") {
    if (typeof console !== "undefined") console.warn("[deck_notes_editor] Reveal not found — load AFTER Reveal.initialize().");
    return;
  }
  if (window.self !== window.top) return;          // 演讲者视图里的预览 iframe 不装
  if (window.__deckNotesEditor) return;             // 只装一次

  var deckRoot = document.querySelector("[data-deck-id]") || document.querySelector(".reveal");
  var deckId = (deckRoot && deckRoot.getAttribute("data-deck-id")) || "deck";
  var KEY = "deckNotesEdits:" + deckId;
  var mem = null;                                    // localStorage 不可用时的内存兜底
  function load() { try { return JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { return mem || {}; } }
  function save(o) { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) { mem = o; } }

  /* ---------- 条目 <-> HTML ---------- */
  function esc(t) { return String(t).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function clean(t) { return String(t).replace(/\u00a0/g, " ").replace(/\s+/g, " ").trim(); }
  // 节点 → 文本；<strong>/<b>（提词的关键词）保成 **关键词**，这样导出的 md 与 replace_notes_from_md.py 的 ** 语法互通，改字也不丢粗体
  function txt(n) {
    if (n.nodeType === 3) return n.textContent;
    if (n.nodeType !== 1) return "";
    if (n.tagName === "BR") return "\n";
    var inner = ""; Array.prototype.forEach.call(n.childNodes, function (c) { inner += txt(c); });
    return (n.tagName === "STRONG" || n.tagName === "B") && inner.trim() ? "**" + inner + "**" : inner;
  }
  function bold(t) { return String(t).replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>"); }
  // 任意 HTML（含 contenteditable 改出来的 div / br）→ [{d:深度, t:文本}]
  function bulletsFromHtml(html) {
    var box = document.createElement("div"); box.innerHTML = html; var out = [];
    function pushText(t, d) { t = clean(t); if (t) out.push({ d: d, t: t }); }
    function walk(node, depth) {
      Array.prototype.forEach.call(node.childNodes, function (ch) {
        if (ch.nodeType === 3) { pushText(ch.textContent, depth); return; }
        if (ch.nodeType !== 1) return;
        var tag = ch.tagName;
        if (tag === "UL" || tag === "OL") { walk(ch, depth); return; }
        if (tag === "LI") {
          var own = ""; Array.prototype.forEach.call(ch.childNodes, function (n) {
            if (n.nodeType === 1 && (n.tagName === "UL" || n.tagName === "OL")) return;
            own += txt(n);
          });
          own.split("\n").forEach(function (line) { pushText(line, depth); });
          Array.prototype.forEach.call(ch.children, function (sub) { if (sub.tagName === "UL" || sub.tagName === "OL") walk(sub, depth + 1); });
          return;
        }
        if (tag === "BR") return;
        if (ch.querySelector("ul,ol,li,div,p")) { walk(ch, depth); return; }   // 容器：继续下钻
        ch.innerHTML.split(/<br\s*\/?>/i).forEach(function (piece) { var e = document.createElement("div"); e.innerHTML = piece; pushText(txt(e), depth); });
      });
    }
    walk(box, 0);
    return out;
  }
  // [{d,t}] → <ul><li>…（嵌套放在上一条 li 内）
  function htmlFromBullets(bs) {
    if (!bs || !bs.length) return "";
    var html = "", depth = 0, open = 0;
    bs.forEach(function (b, i) {
      var d = Math.max(0, Math.min(b.d || 0, depth + 1));
      if (i === 0) { html += "<ul>"; open = 1; d = 0; }
      else if (d > depth) { html = html.replace(/<\/li>$/, ""); html += "<ul>"; open++; }
      else { while (d < depth) { html += "</ul></li>"; open--; depth--; } }
      html += "<li>" + bold(esc(b.t)) + "</li>";
      depth = d;
    });
    while (open > 0) { html += (open > 1 ? "</ul></li>" : "</ul>"); open--; }
    return html;
  }

  /* ---------- 主窗口侧：页 → aside ---------- */
  function slides() { return Reveal.getSlides(); }
  function keyOf(slide) { var ix = Reveal.getIndices(slide); return ix.h + "." + (ix.v || 0); }
  function asideOf(slide) { var a = slide.querySelector("aside.notes"); if (!a) { a = document.createElement("aside"); a.className = "notes"; slide.appendChild(a); } return a; }
  var original = {};
  slides().forEach(function (s) { original[keyOf(s)] = (s.querySelector("aside.notes") || {}).innerHTML || ""; });
  (function applyStored() {
    var st = load(), n = 0;
    slides().forEach(function (s) { var k = keyOf(s); if (st[k] && st[k].length) { asideOf(s).innerHTML = htmlFromBullets(st[k]); n++; } });
    if (n && typeof console !== "undefined") console.info("[deck_notes_editor] 已套用本机改过的讲稿：" + n + " 页（导出 md 回装后可清除）");
  })();
  function titleOf(slide, i) {
    var ex = slide.querySelector("h2 .ex, h1 .ex"); if (ex) return clean(ex.textContent);
    if (slide.classList.contains("cover")) return "封面";
    if (slide.classList.contains("closing")) return "谢谢";
    var h = slide.querySelector("h2, h1"); var t = h ? clean(h.textContent) : ("第 " + (i + 1) + " 页");
    return slide.classList.contains("section-divider") ? "分割 · " + t : t;
  }
  var api = {
    setCurrent: function (html) {
      var s = Reveal.getCurrentSlide(); var bs = bulletsFromHtml(html); asideOf(s).innerHTML = htmlFromBullets(bs);
      var st = load(); st[keyOf(s)] = bs; save(st); return bs.length;
    },
    getCurrentOriginal: function () { return original[keyOf(Reveal.getCurrentSlide())] || ""; },
    resetCurrent: function () { var s = Reveal.getCurrentSlide(); var k = keyOf(s); asideOf(s).innerHTML = original[k] || ""; var st = load(); delete st[k]; save(st); return original[k] || ""; },
    resetAll: function () { slides().forEach(function (s) { asideOf(s).innerHTML = original[keyOf(s)] || ""; }); save({}); return original[keyOf(Reveal.getCurrentSlide())] || ""; },
    editedCount: function () { var st = load(); return Object.keys(st).length; },
    exportMdText: function () {
      var d = new Date(), stamp = d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0") + " " + String(d.getHours()).padStart(2, "0") + ":" + String(d.getMinutes()).padStart(2, "0");
      var lines = ["# 讲稿（演讲者视图导出 · " + stamp + " · " + deckId + "）", "", "> 按 `## ` 分页，顺序与成片 section 一一对应；`replace_notes_from_md.py --md 本文件 --deck index.html --split h2` 装入。", ""];
      slides().forEach(function (s, i) {
        lines.push("## " + (i + 1) + " · " + titleOf(s, i)); lines.push("");
        var a = s.querySelector("aside.notes"); (a ? bulletsFromHtml(a.innerHTML) : []).forEach(function (b) { lines.push(new Array((b.d || 0) + 1).join("  ") + "- " + b.t); });
        lines.push("");
      });
      return lines.join("\n");
    },
    deckId: deckId
  };
  window.__deckNotesEditor = api;

  /* ---------- 弹窗侧：面板可编辑 + 淡出的保存状态（无工具条） ---------- */
  var CSS = [
    "#dne-status{margin-left:.9em;font-size:.82em;color:#171717;opacity:0;transition:opacity .35s;text-transform:none;letter-spacing:0}",
    "#dne-status.on{opacity:1}",
    ".speaker-controls-notes .value[contenteditable]{outline:none;border:1px dashed transparent;border-radius:6px;padding:4px 6px;margin-left:-6px;cursor:text}",
    ".speaker-controls-notes .value[contenteditable]:hover{border-color:#e4e4e4}",
    ".speaker-controls-notes .value[contenteditable]:focus{border-color:#171717;background:#fff}",
    ".speaker-controls-notes .value strong{font-weight:700;color:#171717}"   /* 提词的关键词：一眼能抓 */
  ].join("\n");

  function inject(w, tries) {
    var doc; try { doc = w.document; } catch (e) { return; }
    if (!doc || w.closed) return;
    var val = doc.querySelector(".speaker-controls-notes .value"), panel = doc.querySelector(".speaker-controls-notes");
    if (!val || !panel) { if (tries < 60) setTimeout(function () { inject(w, tries + 1); }, 250); return; }
    if (doc.getElementById("dne-status")) return;

    var style = doc.createElement("style"); style.textContent = CSS; doc.head.appendChild(style);
    var label = panel.querySelector(".label");
    var status = doc.createElement("span"); status.id = "dne-status";
    if (label) { label.appendChild(status); label.title = "讲稿可直接改，自动保存在这台电脑。⌘S 导出整片讲稿 .md；⌘⇧R 恢复本页原稿；⌘⇧⌥R 恢复全部。"; }
    else panel.insertBefore(status, val);
    var hideTimer = null;
    function say(t, ms) { status.textContent = t; status.classList.add("on"); clearTimeout(hideTimer); hideTimer = setTimeout(function () { status.classList.remove("on"); }, ms || 1800); }
    var n0 = api.editedCount(); if (n0) say("本机有 " + n0 + " 页改过的讲稿", 3200);

    val.setAttribute("contenteditable", "true"); val.setAttribute("spellcheck", "false");
    var timer = null;
    val.addEventListener("input", function () {
      clearTimeout(timer); timer = setTimeout(function () {
        try { api.setCurrent(val.innerHTML); say("已保存"); }
        catch (e) { say("保存失败：主窗口已关闭？", 4000); }
      }, 350);
    });
    function inEditor(ev) { var t = ev.target; return !!(t && t.closest && t.closest(".speaker-controls-notes .value[contenteditable]")); }
    function exportMd() {
      var text = api.exportMdText(); var blob = new w.Blob([text], { type: "text/markdown;charset=utf-8" });
      var a = doc.createElement("a"); a.href = w.URL.createObjectURL(blob); a.download = "讲稿_演讲者视图导出_" + deckId + ".md"; doc.body.appendChild(a); a.click();
      setTimeout(function () { a.remove(); w.URL.revokeObjectURL(a.href); }, 3000); say("已导出讲稿 .md（看下载文件夹）", 3200);
    }
    // 编辑时截住按键，不让插件把它转发成翻页（空格 = 下一页）；快捷键在这里处理
    w.addEventListener("keydown", function (ev) {
      if (!inEditor(ev)) return;
      ev.stopPropagation();
      var mod = ev.metaKey || ev.ctrlKey, k = (ev.key || "").toLowerCase();
      if (ev.keyCode === 116) { ev.preventDefault(); return; }                      // F5：插件原本挡的刷新
      if (mod && k === "s") { ev.preventDefault(); exportMd(); return; }
      if (mod && k === "r") {
        ev.preventDefault();                                                          // ⌘R 在弹窗里 = 刷新，会断开演讲者视图
        if (ev.shiftKey && ev.altKey) { if (w.confirm("恢复全部 " + api.editedCount() + " 页为原稿？本机的修改会全部丢弃。")) { val.innerHTML = api.resetAll(); say("全部已恢复原稿", 2600); } }
        else if (ev.shiftKey) { if (w.confirm("恢复本页为原稿？本机对这一页的修改会丢弃。")) { val.innerHTML = api.resetCurrent(); say("本页已恢复原稿", 2600); } }
      }
    }, true);
    w.addEventListener("keyup", function (ev) { if (inEditor(ev)) ev.stopPropagation(); }, true);
    w.addEventListener("keypress", function (ev) { if (inEditor(ev)) ev.stopPropagation(); }, true);
  }

  var nativeOpen = window.open;
  window.open = function (url, name) {
    var w = nativeOpen.apply(window, arguments);
    if (w && name === "reveal.js - Notes") setTimeout(function () { inject(w, 0); }, 250);
    return w;
  };
})();
