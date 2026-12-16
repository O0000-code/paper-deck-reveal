// motion_audit.mjs — 放一遍动效再判。静态截图与减少动态模式看不见的两类问题：
//  L 动效层：GSAP、SplitText、page_gsap.js（封面 / 分割页 / 结尾跟随翻页）与 NumberFlow（data-vals 与读数滚动）是否都已载入。
//    骨架默认全开；任何一个没载入，成片就低于用户认可的终版（案例 G：GSAP 与 NumberFlow 都关着）。
//  M 叠印：每一页每一步切换时，在过渡中段（60–360 ms）取样，找「位置相同、文字不同、两份都半透明」的文字对。
//    典型来源：几个面板就地交叉（data-swap="inplace"）、模型切换（data-model-switch）里同一位置的两组标注。
//    同一个对象只是数、字、线型在变，改用 data-vals（数逐位滚动、字轨道推移、虚线空隙合拢），见 scripts/model_to_vals.py。
//    轨道推移（新旧面板错开 40px 进出）不算：两份文字不在同一位置。
//  J 直接换：同一位置的文字改变时，检查元素或其容器是否有对应的过渡。

//  N 冗余动效：检查重复的进度指示和静态内容的入场动效。
//    包括 reveal 的 fade-* / zoom-in / grow 等
//    fragment 样式，参考 motion_runtime.md。
// 用法：node motion_audit.mjs <deck> [页号,…] [--playwright <node_modules 或其父目录>]；L、M、N、J 有任何一项返回 1，运行出错返回 2。
import { pathToFileURL } from 'node:url';
import { browserCheckArgs } from './check_cli.mjs';
const { argv, index: deckIndex, chromium } = browserCheckArgs();
const want = argv[0] ? argv[0].split(',').map((x) => x.trim()) : null;
const SAMPLES = [60, 120, 180, 240, 300, 360];

function textLeaves() {
  const S = Reveal.getCurrentSlide(), k = Reveal.getScale();
  const out = [], els = [];
  for (const el of S.querySelectorAll('*')) {
    if (el.closest('aside, .g-tabs-hl, .g-tabs-list, script, style, template, [data-audit-ignore]')) continue;
    const own = [...el.childNodes].filter((t) => t.nodeType === 3).map((t) => t.textContent).join('').trim();
    if (!own) continue;
    let op = 1, hidden = false;
    for (let a = el; a && a !== S.parentElement; a = a.parentElement) {
      const cs = getComputedStyle(a);
      if (cs.display === 'none' || cs.visibility === 'hidden') { hidden = true; break; }
      op *= parseFloat(cs.opacity);
    }
    if (hidden || op < 0.02) continue;
    // 只量这个元素自己的字（不含子元素），免得父元素的框把子元素的字也算进来
    const rg = document.createRange(); let r = null;
    for (const t of el.childNodes) {
      if (t.nodeType !== 3 || !t.textContent.trim()) continue;
      rg.selectNodeContents(t); const q = rg.getBoundingClientRect();
      if (!q.width || !q.height) continue;
      r = r ? { left: Math.min(r.left, q.left), top: Math.min(r.top, q.top), right: Math.max(r.right, q.right), bottom: Math.max(r.bottom, q.bottom) } : { left: q.left, top: q.top, right: q.right, bottom: q.bottom };
    }
    if (!r) continue;
    r.width = r.right - r.left; r.height = r.bottom - r.top;
    if (r.width < 1 || r.height < 1) continue;
    els.push(el);
    out.push({ t: own.slice(0, 24), op: +op.toFixed(2), x: r.left / k, y: r.top / k, w: r.width / k, h: r.height / k });
  }
  window.__leafEls = els;
  // 同一段文字里的父子（正文与它的引用、数字与它的星号）本来就叠在一起，不算
  out.forEach((o, i) => { o.anc = els.map((e, j) => (j !== i && e.contains(els[i]) ? j : -1)).filter((j) => j >= 0); });
  return out;
}

/* J：在页内跑。before 是按 → 之前的文字叶子；过渡期间记下所有被动画作用过的元素；落定之后逐个比。 */
function startWatch() {
  window.__animated = new Set(); const t0 = performance.now();
  const tick = () => {
    document.getAnimations().forEach((a) => { const t = a.effect && a.effect.target; if (t) window.__animated.add(t); });
    if (performance.now() - t0 < 1300) requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
function abrupt(before) {
  const beforeEls = window.__beforeEls, after = textLeaves(), els = window.__leafEls, hits = [];
  const covered = (el) => { for (const a of window.__animated) if (a === el || (a.contains && a.contains(el))) return true; return !!el.closest('number-flow'); };
  const num = (t) => { const m = String(t).replace(/−/g, '-').match(/-?\d*\.?\d+/); return m ? +m[0] : NaN; };
  const sameValue = (x, y) => { const a = num(x), b = num(y); return !isNaN(a) && a === b && x.replace(/[\d.−-]/g, '') === y.replace(/[\d.−-]/g, ''); };   // 只是位数变了（−0.1 → −0.10）
  after.forEach((a, i) => {
    const el = els[i]; let prev = null;
    const j = beforeEls.indexOf(el);
    if (j >= 0) prev = before[j];                         // 同一个元素：直接比它自己的字
    else prev = before.find((b, k) => !els.includes(beforeEls[k]) &&   // 新元素：只和已经不在的旧元素按位置配
      Math.abs((b.y + b.h / 2) - (a.y + a.h / 2)) <= 6 &&
      Math.min(Math.abs(b.x - a.x), Math.abs(b.x + b.w / 2 - a.x - a.w / 2), Math.abs(b.x + b.w - a.x - a.w)) <= 6);
    if (prev && prev.t !== a.t && !sameValue(prev.t, a.t) && !covered(el)) hits.push(`「${prev.t}」→「${a.t}」`);
  });
  return hits;
}

function ghosts(leaves) {
  const hits = [];
  for (let i = 0; i < leaves.length; i++) for (let j = i + 1; j < leaves.length; j++) {
    const a = leaves[i], b = leaves[j];
    if (a.t === b.t || a.anc.includes(j) || b.anc.includes(i)) continue;
    if (a.op < 0.2 || b.op < 0.2) continue;   // 一份已经淡到 0.2 以下，读不出叠印；另一份即使已全不透明，后面那份仍看得见
    const ix = Math.min(a.x + a.w, b.x + b.w) - Math.max(a.x, b.x), iy = Math.min(a.y + a.h, b.y + b.h) - Math.max(a.y, b.y);
    if (ix <= 0 || iy <= 0) continue;
    if (ix * iy < 0.5 * Math.min(a.w * a.h, b.w * b.h)) continue;
    // 同一位置：纵向中线差 ≤ 6px，横向左缘、中线或右缘之一差 ≤ 6px。错开 40px 进出的推移不算
    if (Math.abs((a.y + a.h / 2) - (b.y + b.h / 2)) > 6) continue;
    if (Math.min(Math.abs(a.x - b.x), Math.abs(a.x + a.w / 2 - b.x - b.w / 2), Math.abs(a.x + a.w - b.x - b.w)) > 6) continue;
    hits.push(`「${a.t}」${a.op} × 「${b.t}」${b.op}`);
  }
  return hits;
}

let b; try {
  b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
  await p.goto(pathToFileURL(deckIndex).href);
  await p.waitForFunction(() => window.Reveal && Reveal.isReady());
  await p.evaluate(() => document.fonts.ready);
  await p.addScriptTag({ content: textLeaves.toString() });   // abrupt() 在页内调用它
  const L = await p.evaluate(() => {
    const miss = [];
    if (!window.gsap) miss.push('GSAP');
    if (!window.SplitText) miss.push('SplitText');
    if (!document.querySelector('script[src*="page_gsap"]')) miss.push('page_gsap.js');
    if (!(window.customElements && customElements.get('number-flow'))) miss.push('NumberFlow');
    return miss;
  });
  const N = await p.evaluate(() => {
    const out = [];
    const ENTER = /\b(fade-(in|up|down|left|right|in-then-out|in-then-semi-out|in-up)|zoom-in|grow|shrink|strike|highlight-(red|green|blue)|semi-fade-out)\b/;
    document.querySelectorAll('.reveal .slides section').forEach((s, i) => {
      if (s.querySelector(':scope > section')) return;
      const label = (s.id || [...s.classList].filter((c) => c.startsWith('pg-')).at(-1) || '') + ` (p${[...document.querySelectorAll('.reveal .slides > section')].indexOf(s.closest('.slides > section')) + 1})`;
      const hit = [];
      if (s.querySelector('[data-tabs] .g-progress')) hit.push('Tab 旁的进度条');
      if (s.querySelector('[data-tab-count]')) hit.push('Tab 的「k / n」计数');
      const f = [...s.querySelectorAll('.fragment')].find((e) => ENTER.test(e.className) && !e.closest('.g-frag'));
      if (f) hit.push(`入场 fragment（${f.className.trim()}）`);
      if (hit.length) out.push(`${label}：${hit.join('、')}`);
    });
    return out;
  });
  if (N.length) console.log(`N 否掉过的做法 ${N.length} 页\n  ${N.join('\n  ')}`);
  const slides = await p.evaluate(() => [...document.querySelectorAll('.reveal .slides > section')].map((s, h) => ({
    h, label: String(h + 1), key: s.id || [...s.classList].filter((c) => c.startsWith('pg-')).at(-1) || '',
    steps: s.querySelectorAll('.g-frag > .fragment').length,
  })));
  let M = 0, J = 0;
  if (L.length) console.log(`L 动效层未载入：${L.join('、')}（骨架默认全开，见 motion_runtime.md）`);
  for (const s of slides) {
    if (!s.steps || (want && !want.includes(s.label) && !want.includes(s.key))) continue;
    const lines = [], jl = [];
    for (let k = 1; k <= s.steps; k++) {
      await p.evaluate(({ h, f }) => Reveal.slide(h, 0, f), { h: s.h, f: k - 2 });
      await p.waitForTimeout(k === 1 ? 1100 : 900);
      const before = await p.evaluate(() => { const r = textLeaves(); window.__beforeEls = window.__leafEls.slice(); return r; });
      await p.evaluate(startWatch);
      await p.evaluate(() => Reveal.nextFragment());
      const t0 = Date.now(); const seen = new Set();
      for (const at of SAMPLES) {
        const wait = at - (Date.now() - t0); if (wait > 0) await p.waitForTimeout(wait);
        for (const g of ghosts(await p.evaluate(textLeaves))) seen.add(g);
      }
      if (seen.size) lines.push(`  第 ${k} 步：${[...seen].slice(0, 6).join(' | ')}${seen.size > 6 ? ` 等 ${seen.size} 处` : ''}`);
      await p.waitForTimeout(1350 - (Date.now() - t0));
      const ab = await p.evaluate(abrupt, before);
      if (ab.length) jl.push(`  第 ${k} 步：${ab.slice(0, 6).join(' | ')}${ab.length > 6 ? ` 等 ${ab.length} 处` : ''}`);
    }
    if (lines.length || jl.length) {
      M += lines.length; J += jl.length;
      console.log(`p${s.label} ${s.key}` + (lines.length ? `\n  M 叠印\n${lines.join('\n')}` : '') + (jl.length ? `\n  J 直接换\n${jl.join('\n')}` : ''));
    }
  }
  console.log(`合计：L 动效层缺 ${L.length} · M 叠印的切换 ${M} · N 否掉过的做法 ${N.length} · J 直接换的切换 ${J}`);
  process.exitCode = L.length || M || N.length || J ? 1 : 0;
} catch (e) { console.error(`运行出错：${String((e && e.message) || e).split('\n')[0]}`); process.exitCode = 2; }
finally { if (b) await b.close().catch(() => {}); }
