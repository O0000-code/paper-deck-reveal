// hue_scan.mjs — 无彩色检查（design_spec.md §3、§8）：每页可见元素的文字色、背景色（含渐变）、边框色、SVG 描边与填充、
// 伪元素，纸面（.slides）与交互页 iframe 里的元素，色度必须为 0（R = G = B，容差 2）。图片不判：原文图表的颜色属于论文。
// 任何颜色写法（hex / rgb / oklch / color()）都先经 canvas 换成 sRGB 再判。
// 用法：node hue_scan.mjs <deck 目录或 index.html> [--playwright <node_modules 或其父目录>]；有彩色返回 1，运行出错返回 2。
// 用户明确要机构色时（tokens.css 改了 --accent*），这一项按预期会报，交付说明里写明即可。
import { pathToFileURL } from 'node:url';
import { browserCheckArgs } from './check_cli.mjs';
const { index: deckIndex, chromium } = browserCheckArgs();

// 在页面（或 iframe）里执行的扫描：root 为 null 时扫整份文档，否则扫这一页 + 外壳
function scan(slideMode) {
  const cv = document.createElement('canvas'); cv.width = cv.height = 1; const cx = cv.getContext('2d', { willReadFrequently: true });
  const toRGB = c => { cx.clearRect(0, 0, 1, 1); cx.fillStyle = '#000'; cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); const d = cx.getImageData(0, 0, 1, 1).data; return [d[0], d[1], d[2], d[3]]; };
  const chromatic = c => { if (!c || c === 'none' || c === 'transparent') return false; const [r, g, b, a] = toRGB(c); if (a === 0) return false; return Math.max(r, g, b) - Math.min(r, g, b) > 2; };
  const colorsIn = s => (s || '').match(/(?:rgba?|hsla?|oklch|oklab|lch|lab|color)\([^()]*(?:\([^()]*\)[^()]*)*\)|#[0-9a-fA-F]{3,8}\b/g) || [];
  const out = new Set();
  const shown = el => (el.checkVisibility ? el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }) : true);   // 祖先 display:none / visibility:hidden / opacity:0 都算看不见
  const visible = (el, cs) => { if (cs.visibility === 'hidden' || cs.display === 'none' || parseFloat(cs.opacity) === 0 || !shown(el)) return false; const r = el.getBoundingClientRect(); return el instanceof SVGElement ? (r.width > 0 || r.height > 0) : (r.width > 0 && r.height > 0); };   // SVG 的水平 / 竖直线几何外框有一边是 0，描边照样看得见
  const name = el => `${el.tagName.toLowerCase()}.${String(el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className).split(' ')[0]}`;
  let els;
  if (slideMode) {
    const S = Reveal.getCurrentSlide();
    els = [S, ...S.querySelectorAll('*'), ...document.querySelectorAll('.reveal .progress, .reveal .progress span, .reveal .slide-number, .reveal .slide-number *')];
    for (let a = S.parentElement; a; a = a.parentElement) { els.push(a); if (a.classList.contains('reveal')) break; }   // 纵向栈的父页、.slides 纸面、.reveal
  } else els = [document.documentElement, document.body, ...document.querySelectorAll('body *')];
  for (const el of els) {
    if (el.closest('aside') || el.tagName === 'IMG' || el.tagName === 'IFRAME') continue;
    const base = getComputedStyle(el); if (!visible(el, base)) continue;
    for (const pseudo of [null, '::before', '::after']) {
      const cs = pseudo ? getComputedStyle(el, pseudo) : base; if (pseudo && (cs.content === 'none' || cs.content === '' || cs.display === 'none' || cs.visibility === 'hidden' || parseFloat(cs.opacity) === 0)) continue;
      for (const k of ['color', 'backgroundColor', 'borderTopColor', 'borderLeftColor', 'borderBottomColor', 'borderRightColor', 'stroke', 'fill', 'outlineColor']) {
        if (k.startsWith('border') && parseFloat(cs[k.replace('Color', 'Width')]) === 0) continue;
        if (k === 'outlineColor' && (cs.outlineStyle === 'none' || parseFloat(cs.outlineWidth) === 0)) continue;
        if (chromatic(cs[k])) out.add(`${name(el)}${pseudo || ''} ${k} ${cs[k]}`);
      }
      for (const c of colorsIn(cs.backgroundImage)) if (chromatic(c)) out.add(`${name(el)}${pseudo || ''} backgroundImage ${c}`);
    }
  }
  return [...out];
}

let bad = 0, errors = 0;
let b; try {
b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
await p.goto(pathToFileURL(deckIndex).href); await p.waitForFunction(() => window.Reveal && Reveal.isReady());
const slides = await p.evaluate(() => { const out = []; [...document.querySelectorAll('.reveal .slides > section')].forEach((s, h) => { const kids = s.querySelectorAll(':scope > section'); if (kids.length) kids.forEach((c, v) => out.push({ h, v, label: `${h + 1}.${v + 1}`, frame: !!c.querySelector('iframe') })); else out.push({ h, v: 0, label: `${h + 1}`, frame: !!s.querySelector('iframe') }); }); return out; });   // 按 DOM 枚举：Reveal.getSlides() 会漏掉 data-visibility="uncounted" 的页
if (!slides.length) throw new Error('没有找到任何幻灯页');
for (const [k, s] of slides.entries()) {
  await p.evaluate(({ h, v }) => Reveal.slide(h, v || 0), s); await p.waitForTimeout(80);
  const r = await p.evaluate(scan, true);
  if (r.length) { bad += r.length; console.log(`p${s.label}: ${r.length}`); r.slice(0, 6).forEach(x => console.log('   ', x)); }
  if (s.frame) {   // 交互页：等 iframe 载入，扫它里面的元素；扫不了算运行错误，不算通过
    await p.waitForTimeout(600);
    for (const fr of p.frames()) {
      if (fr === p.mainFrame()) continue;
      let mine = false;   // 只扫当前页里的 iframe——整份 deck 的 iframe 都在同一个文档里，不筛会把别页的问题记到这一页
      try { mine = await (await fr.frameElement()).evaluate(el => Reveal.getCurrentSlide().contains(el)); } catch (e) { mine = false; }
      if (!mine) continue;
      try { const fr2 = await fr.evaluate(scan, false); if (fr2.length) { bad += fr2.length; console.log(`p${s.label} 交互内: ${fr2.length}`); fr2.slice(0, 6).forEach(x => console.log('   ', x)); } }
      catch (e) { errors++; console.log(`p${s.label} 交互内扫描失败：${String(e).split('\n')[0]}`); }
    }
  }
}
console.log(`有色项总数 ${bad}${errors ? ` · 扫描失败 ${errors}` : ''}`);
process.exitCode = errors ? 2 : (bad ? 1 : 0);
} catch (e) { console.error(`运行出错：${String((e && e.message) || e).split('\n')[0]}`); process.exitCode = 2; }
finally { if (b) await b.close().catch(() => {}); }
