/* ============================================================================
 * reveal_focus_patch.js  —  the deck-window half of the dual-screen layer
 * (key bridge (4) for keyboard navigation: without it, paging keys sent from the
 *  presenter view skip the interaction slide entirely instead of stepping the interaction)
 *
 *   (1) focus management on slide change — push focus INTO an interaction iframe so
 *       arrow keys drive it; pull focus back out on plain slides;
 *   (2) the self!==top GUARD — preview iframes in the presenter view must NOT touch focus;
 *   (3) {revealNav} → Reveal.next()/prev(), accepted ONLY from the iframe of the current
 *       interaction slide (stale / hidden / preview iframes cannot page the show);
 *   (4) key bridge: when the current slide is an interaction slide, paging keys that reach
 *       the deck window (deck focused, or forwarded from the presenter view via triggerKey)
 *       are routed to the interaction as a step request; the interaction pages the deck
 *       only at its own boundary. Plain slides keep normal paging.
 * ============================================================================ */
(function () {
  "use strict";
  if (typeof Reveal === "undefined") {
    if (typeof console !== "undefined") console.warn("[reveal_focus_patch] Reveal not found — load this AFTER Reveal.initialize().");
    return;
  }
  var MARKER_ATTR = "data-state";
  var MARKER_VALUE = (typeof window !== "undefined" && window.__INTERACTION_SLIDE_MARKER) || "iframe";

  function currentInteractionFrame() {
    var cur = Reveal.getCurrentSlide();
    if (!cur || cur.getAttribute(MARKER_ATTR) !== MARKER_VALUE) return null;
    return cur.querySelector("iframe");
  }

  Reveal.on("slidechanged", function (event) {
    if (window.self !== window.top) return;
    var cur = event.currentSlide;
    if (cur && cur.getAttribute(MARKER_ATTR) === MARKER_VALUE) {
      var f = cur.querySelector("iframe");
      if (f) { try { f.contentWindow.focus(); } catch (err) {} }
    } else {
      try { if (document.activeElement && document.activeElement.blur) document.activeElement.blur(); } catch (err) {}
      window.focus();
    }
  });

  // boundary paging forwarded from interaction iframes — only from the current slide's iframe
  window.addEventListener("message", function (e) {
    var nav = e.data && e.data.revealNav;
    if (nav !== "next" && nav !== "prev") return;
    var f = currentInteractionFrame();
    if (!f || e.source !== f.contentWindow) return;
    if (nav === "next") Reveal.next(); else Reveal.prev();
  });

  // key bridge — installed in every copy: the presenter view forwards its keys to its own
  // current-slide preview copy (triggerKey there), so that copy must route them into ITS
  // interaction iframe; the interaction broadcasts the step to every copy, and at its boundary
  // the copy pages itself, which the notes plugin mirrors to the main window.
  {
    function route(dir) {
      return function () {
        var f = currentInteractionFrame();
        if (f) { try { f.contentWindow.postMessage({ deckStep: dir }, "*"); return; } catch (err) {} }
        if (dir === "next") Reveal.next(); else Reveal.prev();
      };
    }
    var next = route("next"), prev = route("prev");
    // 39 → / 37 ← / 34 PageDown / 33 PageUp (clickers) / 40 ↓ / 38 ↑ / 32 Space
    Reveal.configure({ keyboard: { 39: next, 34: next, 40: next, 32: next, 37: prev, 33: prev, 38: prev } });
  }
})();
