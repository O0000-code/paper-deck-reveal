// token_conformance.mjs — 每页可见文字的字号与颜色只取 tokens.css 的值（design_spec.md §2）。
// 允许值直接解析 tokens.css 文件（成片根目录的那份；没有就用 skill 自带的），不读运行时变量——页面里改写 --fs-* 骗不过它。
// 字号允许 --fs-xs…--fs-stat；颜色允许 --ink / --ink-2 / --ink-3 与白色。显示档不判：页标题、封面、分割页、结尾、交互内部、
// 示意聊天窗（插图件）、页码、上下标。::before / ::after 生成的文字（字符串、计数器）一样查。
// 内联 SVG 的 text / tspan 按屏幕变换折回画布：普通文字下限 16px，上标显著性标记下限 12px。
// 用法：node token_conformance.mjs <deck> [--verbose] [--playwright <node_modules 或其父目录>]；有越界返回 1，运行出错返回 2。
import path from 'node:path';
import fs from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { browserCheckArgs } from './check_cli.mjs';
const { argv, index: deckIndex, chromium } = browserCheckArgs();
const verbose = argv.includes('--verbose');

// 基准：解析 tokens.css 文本
const local = path.join(path.dirname(deckIndex), 'tokens.css');
const shipped = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', 'assets', 'tokens.css');
const hex = h => { const m = h.replace('#', ''); const n = m.length === 3 ? m.split('').map(c => c + c).join('') : m; return `rgb(${parseInt(n.slice(0, 2), 16)}, ${parseInt(n.slice(2, 4), 16)}, ${parseInt(n.slice(4, 6), 16)})`; };
const readBase = f => { const tok = fs.readFileSync(f, 'utf-8').replace(/\/\*[\s\S]*?\*\//g, '');
  const size = ['xs', 'sm', 'base', 'lg', 'xl', '2xl', 'stat'].map(k => { const m = tok.match(new RegExp(`--fs-${k}:\\s*([\\d.]+)px`)); return m ? parseFloat(m[1]) : null; });
  const col = ['--ink', '--ink-2', '--ink-3'].map(k => { const m = tok.match(new RegExp(`${k}:\\s*(#[0-9A-Fa-f]{3,6})\\b`)); return m ? hex(m[1]) : null; });
  return size.includes(null) || col.includes(null) ? null : { size, col: col.concat(['rgb(255, 255, 255)']) }; };
let tokPath = local, base = fs.existsSync(local) ? readBase(local) : null;
if (!base) { if (fs.existsSync(local)) console.log(`提示：${local} 不是 1.8.0 的 token 表（缺 --fs-* 或 --ink*），按 skill 自带的 tokens.css 判`); tokPath = shipped; base = readBase(shipped); }
if (!base) { console.error(`从 ${shipped} 读不全基准`); process.exit(2); }
const okSize = base.size, okCol = base.col;

let bad = 0, svgBad = 0, markerBad = 0, starMin = null;
const tally = {};
let b; try {
b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
await p.goto(pathToFileURL(deckIndex).href); await p.waitForFunction(() => window.Reveal && Reveal.isReady());
await p.evaluate(() => document.fonts.ready);
const slides = await p.evaluate(() => { const out = []; [...document.querySelectorAll('.reveal .slides > section')].forEach((s, h) => { const kids = s.querySelectorAll(':scope > section'); if (kids.length) kids.forEach((c, v) => out.push({ h, v, label: `${h + 1}.${v + 1}`, frame: !!c.querySelector('iframe') })); else out.push({ h, v: 0, label: `${h + 1}`, frame: !!s.querySelector('iframe') }); }); return out; });   // 按 DOM 枚举：Reveal.getSlides() 会漏掉 data-visibility="uncounted" 的页
if (!slides.length) throw new Error('没有找到任何幻灯页');
for (const [k, s] of slides.entries()) {
  await p.evaluate(({ h, v }) => Reveal.slide(h, v || 0), s); await p.waitForTimeout(100);
  const r = await p.evaluate(({ okSize, okCol }) => {
    const S = Reveal.getCurrentSlide();
    const skip = el => el.closest('h1, h2, .section-divider, .cover, .closing, .ending, aside, .slide-number, iframe, figure img, svg, sub, sup, .chatw');
    const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
    const norm = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return d[3] === 255 ? `rgb(${d[0]}, ${d[1]}, ${d[2]})` : `rgba(${d[0]}, ${d[1]}, ${d[2]}, ${d[3]})`; };   // 任何写法的颜色都归一成 sRGB 再比
    const okN = okCol.map(norm);
    const shown = el => (el.checkVisibility ? el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }) : true);   // 祖先 display:none / visibility:hidden / opacity:0 都算看不见
    const out = {}; const w = document.createTreeWalker(S, NodeFilter.SHOW_TEXT);
    let t; while ((t = w.nextNode())) {
      if (!t.textContent.trim()) continue; const el = t.parentElement; if (!el || skip(el)) continue;
      const cs = getComputedStyle(el); if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0 || !shown(el)) continue;
      const rr = el.getBoundingClientRect(); if (!rr.width) continue;
      const fs = Math.round(parseFloat(cs.fontSize) * 10) / 10; const col = norm(cs.color);
      const sizeOk = okSize.some(v => Math.abs(v - fs) < .6); const colOk = okN.includes(col);
      if (!sizeOk || !colOk) { const key = `${!sizeOk ? fs + 'px' : ''}${!sizeOk && !colOk ? ' ' : ''}${!colOk ? col : ''} ← ${el.tagName.toLowerCase()}.${String(el.className).trim().split(/\s+/).slice(0, 2).join('.')} 「${t.textContent.trim().slice(0, 12)}」`; out[key] = 1; }
    }
    // ::before / ::after 生成的可见文字（字符串或计数器）同样只许取 token
    for (const el of [S, ...S.querySelectorAll('*')]) {   // 页面自身的 ::before / ::after 也算
      if (skip(el) || !shown(el)) continue;
      for (const ps of ['::before', '::after']) {
        const c = getComputedStyle(el, ps); const ct = c.content;
        if (!ct || ct === 'none' || ct === 'normal' || c.display === 'none' || c.visibility === 'hidden' || parseFloat(c.opacity) === 0) continue;
        const shown = (ct.match(/"((?:[^"\\]|\\.)*)"/g) || []).some(q => q.slice(1, -1).trim()) || /counter/.test(ct);
        if (!shown) continue;
        const fs = Math.round(parseFloat(c.fontSize) * 10) / 10; const col = norm(c.color);
        const sizeOk = okSize.some(v => Math.abs(v - fs) < .6); const colOk = okN.includes(col);
        if (!sizeOk || !colOk) out[`${!sizeOk ? fs + 'px' : ''}${!sizeOk && !colOk ? ' ' : ''}${!colOk ? col : ''} ← ${el.tagName.toLowerCase()}.${String(el.className).trim().split(/\s+/).slice(0, 2).join('.')}${ps} 「${ct.slice(0, 12)}」`] = 1;
      }
    }
    const svg = [];
    let stars = Infinity;
    const revealScale = Reveal.getScale();
    for (const el of S.querySelectorAll('svg text, svg text tspan')) {
      if (!shown(el) || el.closest('aside, defs, symbol, clipPath, mask, pattern')) continue;
      const bounds = el.getBoundingClientRect();
      const matrix = el.getScreenCTM();
      // Text inside a tspan belongs to that run, not its parent text or tspan.
      const words = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, {
        acceptNode: node => node.parentElement.closest('text, tspan') === el && shown(node.parentElement)
          ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_REJECT,
      });
      let ownText = '';
      while (words.nextNode()) ownText += words.currentNode.textContent;
      const text = ownText.trim().replace(/\s+/g, ' ');
      if (!matrix || !text || !bounds.width || !bounds.height) continue;
      const style = getComputedStyle(el);
      const size = parseFloat(style.fontSize);
      // Use the transformed font-height axis, including nested transforms and the SVG viewBox.
      const effective = size * Math.hypot(matrix.c, matrix.d) / revealScale;
      const marker = el.localName === 'tspan' && /^(?:[*†‡]|ns)+$/.test(text)
        && (style.baselineShift === 'super' || (el.dy.baseVal.numberOfItems && el.dy.baseVal.getItem(0).value < 0));
      if (marker && text.includes('*')) stars = Math.min(stars, effective);
      // The 0.5px scaling allowance applies only to the 16px floor.
      if (effective < (marker ? 12 : 15.5) - 1e-6) {
        svg.push({ marker, message: `SVG 字号 ${effective.toFixed(2)}px < ${marker ? 12 : 16}px（原 ${size}px）「${text.slice(0, 40)}」` });
      }
    }
    return { tokens: Object.keys(out), svg, stars: Number.isFinite(stars) ? stars : null };
  }, { okSize, okCol });
  if (r.stars !== null && (starMin === null || r.stars < starMin.size)) starMin = { size: r.stars, page: s.label };
  if (r.tokens.length) {
    bad += r.tokens.length;
    console.log(`p${s.label}: ${r.tokens.length} 处`);
    if (verbose) r.tokens.slice(0, 12).forEach(x => console.log('   ', x));
    for (const x of r.tokens) {
      const key = x.split(' ← ')[0];
      tally[key] = (tally[key] || 0) + 1;
    }
  }
  if (r.svg.length) {
    console.log(`p${s.label}: SVG 字号 ${r.svg.length} 处`);
    for (const hit of r.svg) {
      if (hit.marker) markerBad++;
      else svgBad++;
      console.log('   ', hit.message);
    }
  }
}
console.log(`基准：${path.relative(process.cwd(), tokPath) || tokPath}（字号 ${okSize.join('/')}）`);
console.log('不合 token 的文字样式（去重）总数', bad);
console.log('按值汇总:', Object.entries(tally).sort((a, c) => c[1] - a[1]).slice(0, 20).map(([key, v]) => `${key}×${v}`).join('  '));
console.log('SVG 有效字号低于 16px 总数', svgBad);
console.log('SVG 上标显著性标记低于 12px 总数', markerBad);
if (verbose && starMin) console.log(`SVG 上标星号最小有效字号 ${starMin.size.toFixed(2)}px（p${starMin.page}）`);
process.exitCode = bad || svgBad || markerBad ? 1 : 0;
} catch (e) { console.error(`运行出错：${String((e && e.message) || e).split('\n')[0]}`); process.exitCode = 2; }
finally { if (b) await b.close().catch(() => {}); }
