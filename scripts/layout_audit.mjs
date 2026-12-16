// layout_audit.mjs — 版面判据（design_spec.md §5）逐页量：
//  A 游离横线：不在任何容器（四边有边框的盒子、表格）里的横向分隔线——边框画的、::before/::after 画的、1–2px 色块画的都算；封面、分割页、结尾页同样查；
//  B 上挤下空：正文区（标题下 24px 到版心底 656px）内容上方空白小、下方空白大（参考文献页不判：条目不跨页拆）；
//  C 并排不齐：同一行左右并排的列，小节标题上缘差、容器（最外层卡片 / 表格外框 / 示意窗 / 提示框）上缘或下缘差超过 3px；图居中不比；
//  D 卡内空隙：可见卡片内最大的纵向空隙同时超过 110px 和卡片高度的 35%；
//  E 盒内裁切：内容（元素与每一行文字）越过容器四个内边，或被容器里会裁切的块沿它裁切的轴裁掉——整页不溢出时也会发生。
//  F 同排卡片文字顶不齐；G 同列相邻文字起点近似对齐。D/F/G 支持 data-audit-ignore。
//  H 块间空洞：正文顶层相邻块之间的竖向空白超过 64px。
//  I 分配出来的空隙：纵向容器用 space-between / around / evenly 在声明间距之外多分出 32px 以上（用内容或形式撑满，不靠分）。
// 用法：node layout_audit.mjs <deck> [页号或 key,…] [--playwright <node_modules 或其父目录>]；A–H 有任何一项返回 1，运行出错返回 2。
import { pathToFileURL } from 'node:url';
import { browserCheckArgs } from './check_cli.mjs';
const { argv, index: deckIndex, chromium } = browserCheckArgs();
const only = argv[0]; const want = only ? only.split(',').map(x => x.trim()) : null;   // 页号写法同报告：12 或纵向子页 7.2

function audit(tabOnly = false) {
  const S = Reveal.getCurrentSlide(); const sb = S.getBoundingClientRect(); const k = sb.width / 1280;
  const Y = v => Math.round((v - sb.top) / k);
  const name = el => `${el.tagName.toLowerCase()}.${String(el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className).trim().split(/\s+/).slice(0, 2).join('.')}`;
  const vis = el => { const cs = getComputedStyle(el); const rr = el.getBoundingClientRect(); return cs.display !== 'none' && cs.visibility !== 'hidden' && parseFloat(cs.opacity) !== 0 && rr.width > 0 && rr.height > 0; };
  const solid = c => { const m = c.match(/rgba?\(([^)]+)\)/); return m ? Number(m[1].split(',')[3] ?? 1) > 0 : c !== 'transparent'; };
  const boxed = el => { const cs = getComputedStyle(el); return ['Top', 'Right', 'Bottom', 'Left'].every(s => parseFloat(cs['border' + s + 'Width']) > 0 && cs['border' + s + 'Style'] !== 'none'); };
  const inContainer = el => { for (let a = el.parentElement; a && a !== S; a = a.parentElement) { if (boxed(a) || a.tagName === 'TABLE' || a.tagName === 'IFRAME') return true; } return false; };
  const out = { A: [], B: null, C: [], D: [], E: [], F: [], G: [], H: [], I: [] };
  const skip = el => el.closest('aside, iframe, svg, .section-divider, .closing, .refs');
  // F/G use the first line of text, even when a leading icon or a child span changes the box.
  const scale = Reveal.getScale();
  const textSkip = 'aside, iframe, svg, script, style, template, [data-audit-ignore], [role="tablist"], .g-tabs-hl';
  const ignored = el => {
    if (el.closest(textSkip)) return true;
    for (let a = el; a && a !== S; a = a.parentElement) {
      const cs = getComputedStyle(a);
      if (cs.display === 'none' || cs.visibility !== 'visible' || +cs.opacity === 0
          || ['absolute', 'fixed'].includes(cs.position)) return true;
    }
    return !vis(el);
  };
  const flowOwner = el => {
    while (el !== S && /^(inline|contents)$/.test(getComputedStyle(el).display)) el = el.parentElement;
    return el;
  };
  const firstLines = new Map();
  const canvas = document.createElement('canvas').getContext('2d');
  function glyphTop({ line, style, text }) {
    canvas.font = `${style.fontStyle} ${style.fontWeight} ${style.fontSize} ${style.fontFamily}`;
    const ink = canvas.measureText(text);
    return line.top + (ink.fontBoundingBoxAscent - ink.actualBoundingBoxAscent) * scale;
  }
  const walker = document.createTreeWalker(S, NodeFilter.SHOW_TEXT);
  const range = document.createRange();
  for (let t; (t = walker.nextNode());) {
    if (!t.textContent.trim() || ignored(t.parentElement)) continue;
    const owner = flowOwner(t.parentElement);
    if (firstLines.has(owner)) continue;
    range.setStart(t, t.textContent.search(/\S/u));
    range.setEnd(t, t.length);
    const line = [...range.getClientRects()].find(r => r.width && r.height);
    if (!line) continue;
    const style = getComputedStyle(t.parentElement);
    // Use only glyphs actually on the first line, even if the text node wraps.
    let end = range.startOffset;
    while (end < t.length && end - range.startOffset < 24) {
      range.setEnd(t, end + 1);
      if (range.getClientRects().length > 1) break;
      end++;
    }
    firstLines.set(owner, { owner, line, style, text: t.textContent.slice(range.startOffset, end).trim() });
  }
  const first = box => [...firstLines.values()].find(({ owner }) => box.contains(owner));
  const card = (el, cs) => el.matches('.ui-card, .ui-alert, .g-card, .card, article, [data-audit-card]')
    || (['DIV', 'ARTICLE', 'LI', 'ASIDE'].includes(el.tagName)
        && !el.matches('.ui-node, .chatw')
        && (boxed(el) || solid(cs.backgroundColor) || cs.boxShadow !== 'none'));
  const overlap = (a, b) => Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
  for (const parent of [S, ...S.querySelectorAll('*')]) {
    if (parent.children.length < 2 || ignored(parent)) continue;
    const siblings = [...parent.children].filter(el => !ignored(el))
      .map(el => ({ el, box: el.getBoundingClientRect() })).sort((a, b) => a.box.left - b.box.left);
    for (const [i, a] of siblings.entries()) {
      if (!card(a.el, getComputedStyle(a.el))) continue;
      const b = siblings.slice(i + 1).find(b =>
        (b.box.left - a.box.right) / scale >= -1 && overlap(a.box, b.box) > 0.5 * Math.min(a.box.height, b.box.height));
      if (!b || !card(b.el, getComputedStyle(b.el))) continue;
      const left = first(a.el), right = first(b.el);
      if (!left || !right) continue;
      const sizes = [left, right].map(entry => parseFloat(entry.style.fontSize));
      const mixedDisplay = Math.max(...sizes) >= 36 && sizes[0] !== sizes[1];
      const top = entry => mixedDisplay ? glyphTop(entry) : entry.line.top;
      const delta = Math.abs(top(left) - top(right)) / scale;
      if (delta > 4) out.F.push(`${name(a.el)}「${left.text}」↔ ${name(b.el)}「${right.text}」 首行顶差 ${delta.toFixed(1)}px`);
    }
  }
  const cells = 'th, td, [role="columnheader"], [role="rowheader"], [role="cell"]';
  const inset = 'figure, table, [role="table"], ul, ol, dl, .ui-card, .ui-alert, .g-card, .card, article, [data-audit-card]';
  const compactLabel = '[class*="-chip"], [class*="-badge"], .ui-cite, .gloss, span.num, .ui-num, .ui-step > .node';
  const columnStarts = new Map();
  for (const entry of firstLines.values()) {
    const { owner } = entry;
    if (owner.closest('.chatw, .ui-node')) continue;
    const cell = owner.closest(cells);
    const label = owner.closest('.ui-section, .ui-label');
    const block = cell || label || owner;
    if (columnStarts.has(block)) continue;
    const csOwner = getComputedStyle(owner);
    const pill = owner.tagName === 'SPAN' && parseFloat(csOwner.borderTopLeftRadius) > 0
      && parseFloat(csOwner.paddingLeft) > 0;
    const compact = pill || !!owner.closest(compactLabel);
    if (!cell && (compact || owner.matches('em, strong, b, i, small, sup, sub, code, a'))) continue;
    const { textAlign } = csOwner;
    if (!['start', 'left', 'justify', 'match-parent'].includes(textAlign)
        || owner.matches('button, [role="tab"]')) continue;
    const box = block.getBoundingClientRect();
    const cs = getComputedStyle(block);
    const innerX = box.left + (parseFloat(cs.borderLeftWidth) + parseFloat(cs.paddingLeft)) * scale;
    // Icon-led labels align by the start of the label, including its icon.
    const icon = label?.firstElementChild;
    const x = icon?.matches('svg.ic, i.ic') && vis(icon) && !icon.closest('[data-audit-ignore]')
      && icon.getBoundingClientRect().left < entry.line.left
      ? icon.getBoundingClientRect().left : entry.line.left;
    columnStarts.set(block, { ...entry, block, box, innerX, cell, compact, x,
      scope: block.closest(inset) || S });
  }
  const columns = [...columnStarts.values()].sort((a, b) => a.line.top - b.line.top);
  for (const [i, a] of columns.entries()) {
    // Compare only stacked text in the same region and overlapping visual column.
    const b = columns.slice(i + 1).find(b =>
      a.scope === b.scope && overlap(a.line, b.line) <= 0 && !a.block.contains(b.block)
      && Math.min(a.box.right, b.box.right) - Math.max(a.box.left, b.box.left) >=
        0.5 * Math.min(a.box.width, b.box.width)
      && Math.abs(a.x - b.x) / scale <= 12);
    if (!b) continue;
    const delta = Math.abs(a.x - b.x) / scale;
    // In a table an inset badge can start after the already aligned cell content edge.
    if (a.cell && b.cell && (a.compact || b.compact) && Math.abs(a.innerX - b.innerX) / scale <= 1) continue;
    if (delta >= 1.5) out.G.push(`「${a.text}」↔「${b.text}」 起点差 ${delta.toFixed(1)}px`);
  }
  const shown = el => vis(el) && el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true });
  const atomicContent = 'figure, table, [role="figure"], [role="img"], [role="table"], [role="grid"], img, svg, iframe, canvas, video, audio, object, embed, input, select, textarea, progress';
  // D 将表格、图和媒体视为整体，普通容器只取自己的文字与可见叶子。
  const cards = [...S.querySelectorAll('.ui-card, .ui-table-wrap, .g-card, .g-study, .card, [data-audit-card]')];
  const gapIgnore = 'aside, script, style, template, [data-audit-ignore]';
  for (const [index, box] of cards.entries()) {
    if (!shown(box) || skip(box) || box.closest(gapIgnore) || box.matches(atomicContent)
        || box.parentElement.closest(atomicContent)) continue;
    const rect = box.getBoundingClientRect();
    if (rect.height / scale <= 110) continue;
    const spans = [];
    const add = r => {
      const top = Math.max(rect.top, r.top), bottom = Math.min(rect.bottom, r.bottom);
      if (r.width > 0 && bottom > top) spans.push({ top, bottom });
    };
    const visit = el => {
      if (el.matches(gapIgnore)) return;
      if (el !== box && el.matches(atomicContent)) {
        if (shown(el)) add(el.getBoundingClientRect());
        return;
      }
      const words = [...el.childNodes].filter(n => n.nodeType === Node.TEXT_NODE && n.textContent.trim());
      if (shown(el)) {
        const cs = getComputedStyle(el);
        const paintedLeaf = !el.children.length && (solid(cs.backgroundColor) || cs.backgroundImage !== 'none' || boxed(el));
        if (el !== box && !el.children.length && (words.length || paintedLeaf)) add(el.getBoundingClientRect());
        else for (const word of words) {
          range.selectNodeContents(word);
          for (const r of range.getClientRects()) add(r);
        }
      }
      for (const child of el.children) visit(child);
    };
    visit(box);
    if (!spans.length) continue;
    spans.sort((a, b) => a.top - b.top);
    let cursor = rect.top;
    let gap = 0, where = '卡顶';
    for (const [i, span] of spans.entries()) {
      if (span.top - cursor > gap) {
        gap = span.top - cursor;
        where = i ? '中间' : '卡顶';
      }
      cursor = Math.max(cursor, span.bottom);
    }
    if (rect.bottom - cursor > gap) {
      gap = rect.bottom - cursor;
      where = '卡底';
    }
    const ratio = gap / rect.height;
    if (gap / scale > 110 && ratio > .35) {
      const tab = box.closest('[role="tabpanel"]')?.getAttribute('aria-labelledby');
      const active = box.closest('.g-panel')?.closest('[data-tabs]')?.querySelector('[role="tab"][aria-selected="true"]');
      const label = (tab ? document.getElementById(tab) : active)?.textContent.trim();
      out.D.push({ index, label, message: `${name(box)} 卡内空隙（${where}） ${(gap / scale).toFixed(1)}px / ${(ratio * 100).toFixed(1)}%` });
    }
  }

  // H 只比正文的直接块。并排、上下重叠时用较低的底缘继续向下量。
  const body = S.querySelector(':scope > .slide-body');
  if (body && !S.matches('.cover, .section-divider, .closing, .ending, [data-template="cover"], [data-template="section"], [data-template="closing"]')) {
    const blocks = [...body.children].filter(el => shown(el) && !el.matches('aside')
      && !['absolute', 'fixed'].includes(getComputedStyle(el).position))
      .map(el => ({ el, rect: el.getBoundingClientRect() })).sort((a, b) => a.rect.top - b.rect.top);
    let above;
    for (const block of blocks) {
      if (above) {
        const gap = (block.rect.top - above.rect.bottom) / scale;
        if (gap > 64) out.H.push(`${name(above.el)} ↔ ${name(block.el)} 块间空洞 ${gap.toFixed(1)}px`);
      }
      if (!above || block.rect.bottom > above.rect.bottom) above = block;
    }
  }

  // I 分配出来的空隙：纵向排列的容器用 space-between / around / evenly 把剩余高度分给条目之间（或首尾），
  //   在声明的 row-gap 之外多出 32px 以上。内容少时这样撑满，每个空隙都低于 D、H 的阈值，读起来却是空的（案例 G 的作者页、基本信息）。
  //   用户认可的终版（案例 F）全片 0 处。修法是加承重内容、换形式或收小容器，不是换一种分法。
  if (!S.matches('.cover, .section-divider, .closing, .ending, .refs, [data-template="cover"], [data-template="section"], [data-template="closing"]')) {
    for (const el of S.querySelectorAll('*')) {
      if (el.closest('aside, svg, iframe, table, [data-audit-ignore], .g-tabs-list, .g-tabs-hl, .g-frag') || !shown(el)) continue;
      const cs = getComputedStyle(el);
      if (!(cs.display.includes('flex') && cs.flexDirection.startsWith('column') && /space-(between|around|evenly)/.test(cs.justifyContent))) continue;
      const kids = [...el.children].filter(c => shown(c) && !['absolute', 'fixed'].includes(getComputedStyle(c).position));
      if (!kids.length) continue;
      const r = el.getBoundingClientRect(), g = parseFloat(cs.rowGap) || 0;
      const top = r.top + (parseFloat(cs.paddingTop) + parseFloat(cs.borderTopWidth)) * scale;
      const bot = r.bottom - (parseFloat(cs.paddingBottom) + parseFloat(cs.borderBottomWidth)) * scale;
      const edges = [top, ...kids.flatMap(c => { const cr = c.getBoundingClientRect(); return [cr.top, cr.bottom]; }), bot];
      let worst = 0;
      for (let i = 0; i < edges.length; i += 2) {
        const inner = i > 0 && i < edges.length - 2;
        worst = Math.max(worst, (edges[i + 1] - edges[i]) / scale - (inner ? g : 0));
      }
      if (worst > 32) out.I.push(`${name(el)}（${cs.justifyContent}）多分出 ${Math.round(worst)}px`);
    }
  }
  if (tabOnly) return out;
  // A 游离横线
  for (const el of S.querySelectorAll('*')) {
    if (el.closest('aside, iframe, svg') || !vis(el) || el.closest('table')) continue;   // A 不豁免封面、分割页、结尾页
    const cs = getComputedStyle(el); if (boxed(el)) continue;
    const hasT = parseFloat(cs.borderTopWidth) > 0 && cs.borderTopStyle !== 'none', hasB = parseFloat(cs.borderBottomWidth) > 0 && cs.borderBottomStyle !== 'none';
    if ((hasT || hasB) && !inContainer(el)) out.A.push(`${name(el)} border-${hasT ? 'top' : 'bottom'} @y${Y(el.getBoundingClientRect().top)}`);
    const r = el.getBoundingClientRect();
    if (r.height / k <= 2.5 && r.width / k > 24 && solid(cs.backgroundColor) && !el.textContent.trim() && !inContainer(el)) out.A.push(`${name(el)} 色块线 ${Math.round(r.width / k)}px @y${Y(r.top)}`);
    for (const ps of ['::before', '::after']) {
      const c = getComputedStyle(el, ps); if (c.content === 'none' || c.content === '' || c.display === 'none') continue;
      const h = parseFloat(c.height), w = parseFloat(c.width);
      if (h > 0 && h <= 2 && w > 24 && solid(c.backgroundColor) && !inContainer(el) && !el.matches('.ui-step, .ui-timeline li')) out.A.push(`${name(el)}${ps} 线 ${Math.round(w)}px`);
    }
  }
  // B 上下均衡
  if (body && !S.classList.contains('refs-page')) {
    const kids = [...body.children].filter(vis); const h2 = S.querySelector(':scope > h2');
    if (kids.length && h2) {
      const top = Math.min(...kids.map(e => e.getBoundingClientRect().top)), bot = Math.max(...kids.map(e => e.getBoundingClientRect().bottom));
      const areaTop = Y(h2.getBoundingClientRect().bottom) + 24, areaBot = 656;
      out.B = { top: Y(top) - areaTop, bottom: areaBot - Y(bot) };
    }
  }
  // C 并排不齐（design_spec §5.3：每栏 = 小节标题 + 容器；标题在同一基线，容器顶边、底边对齐）。每列分别取：
  //   小节标题（不在容器里的 .ui-section）的上缘；容器（卡片、表格外框、示意窗、提示框、刻度，只取每列最外层）的上缘与下缘。
  //   两列都有标题才比标题，两列都有容器才比容器。图（.ui-figure）按规范在剩余空间里居中，不算容器。
  //   只比同一行：两格在纵向上重叠超过较矮那格的一半（多行网格不跨行比）；图标 + 文字那种行内横排不比。
  const CBOX = '.ui-card, .ui-table-wrap, .chatw, .ui-alert, .ui-scale';
  const inBoxWithin = (e, c) => { for (let a = e.parentElement; a && a !== c.parentElement; a = a.parentElement) if (a.matches(CBOX)) return true; return false; };
  const rows = [...S.querySelectorAll('.slide-body *')].filter(e => { if (!vis(e) || skip(e) || e.children.length < 2) return false; const cs = getComputedStyle(e); return cs.display === 'grid' || cs.display === 'inline-grid' || (cs.display === 'flex' && cs.flexDirection.startsWith('row')); });
  for (const g of rows) {
    const items = [...g.children].filter(vis).filter(c => !c.classList.contains('ui-arrow') && c.matches(`${CBOX}, .ui-figure`) || c.querySelector(`${CBOX}, .ui-figure`)).map(c => {
      const boxes = c.matches(CBOX) ? [c] : [...c.querySelectorAll(CBOX)].filter(e => vis(e) && !e.closest('.ui-figure') && !inBoxWithin(e, c));
      const heads = [...c.querySelectorAll('.ui-section')].filter(h => vis(h) && !inBoxWithin(h, c) && !c.matches(CBOX));
      const R = e => e.getBoundingClientRect();
      return { c, cell: R(c), bt: boxes.length ? Math.min(...boxes.map(e => R(e).top)) : null, bb: boxes.length ? Math.max(...boxes.map(e => R(e).bottom)) : null,
               ht: heads.length ? Math.min(...heads.map(h => R(h).top)) : null };
    });
    for (let a = 0; a < items.length; a++) for (let z = a + 1; z < items.length; z++) {
      const A = items[a], Z = items[z];
      const ov = Math.min(A.cell.bottom, Z.cell.bottom) - Math.max(A.cell.top, Z.cell.top);
      if (ov <= 0.5 * Math.min(A.cell.height, Z.cell.height) || A.cell.right > Z.cell.left + 2) continue;   // 不同行，或不是左右并排
      const msg = [];
      if (A.ht != null && Z.ht != null) { const d = Math.round(Math.abs(A.ht - Z.ht) / k); if (d > 3) msg.push(`标题顶差 ${d}`); }
      if (A.bt != null && Z.bt != null) { const dt = Math.round(Math.abs(A.bt - Z.bt) / k), db = Math.round(Math.abs(A.bb - Z.bb) / k); if (dt > 3) msg.push(`容器顶差 ${dt}`); if (db > 3) msg.push(`容器底差 ${db}`); }
      if (msg.length) out.C.push(`${name(A.c)} ↔ ${name(Z.c)} ${msg.join(' ')}`);
    }
  }
  out.C = [...new Set(out.C)];
  // E 盒内裁切：元素外框与每一行文字，对照容器四个内边；再对照它与容器之间每一个会裁切的块——只看那个块实际裁切的轴
  const innerOf = el => { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    return { l: r.left + parseFloat(cs.borderLeftWidth), t: r.top + parseFloat(cs.borderTopWidth), r: r.right - parseFloat(cs.borderRightWidth), b: r.bottom - parseFloat(cs.borderBottomWidth) }; };
  const overAx = (r, i, ax) => Math.max(ax.x ? Math.max(r.right - i.r, i.l - r.left) : -Infinity, ax.y ? Math.max(r.bottom - i.b, i.t - r.top) : -Infinity);
  const ALL = { x: true, y: true };
  const clipAx = el => { const cs = getComputedStyle(el); return { x: cs.overflowX !== 'visible', y: cs.overflowY !== 'visible' }; };
  for (const bx of S.querySelectorAll('.ui-card, .ui-table-wrap, .chatw, .ui-figure .frame, .ui-alert')) {
    if (!vis(bx) || skip(bx)) continue;
    const ib = innerOf(bx); let worst = 0, who = '';
    const consider = (rect, label, from) => {
      const o = overAx(rect, ib, ALL); if (o > worst + 0.5) { worst = o; who = label; }
      for (let a = from; a && a !== bx; a = a.parentElement) {
        const ax = clipAx(a); if (!ax.x && !ax.y) continue;
        const o2 = overAx(rect, innerOf(a), ax); if (o2 > worst + 0.5) { worst = o2; who = `${label} 被 ${name(a)} 裁切`; }
      }
    };
    for (const e of bx.querySelectorAll('*')) { if (!vis(e) || e.closest('svg')) continue; consider(e.getBoundingClientRect(), name(e), e.parentElement); }
    const tw = document.createTreeWalker(bx, NodeFilter.SHOW_TEXT); let t;
    while ((t = tw.nextNode())) {
      if (!t.textContent.trim() || !t.parentElement || !vis(t.parentElement)) continue;
      const rg = document.createRange(); rg.selectNodeContents(t);
      for (const lr of rg.getClientRects()) if (lr.width) consider(lr, `文字「${t.textContent.trim().slice(0, 10)}」`, t.parentElement);
    }
    if (worst / k > 1) out.E.push(`${name(bx)} 内 ${who} 越界 ${Math.round(worst / k)}px`);
  }
  return out;
}

let b; try {
b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 720 } });
await p.goto(pathToFileURL(deckIndex).href); await p.waitForFunction(() => window.Reveal && Reveal.isReady());
await p.evaluate(() => document.fonts.ready); await p.evaluate(() => Reveal.configure({ transition: 'none' }));
const slides = await p.evaluate(() => {
  const out = [];
  const key = s => s.id || [...s.classList].filter(c => c.startsWith('pg-')).at(-1) || '';
  [...document.querySelectorAll('.reveal .slides > section')].forEach((s, h) => {
    const kids = s.querySelectorAll(':scope > section');
    if (kids.length) kids.forEach((c, v) => out.push({ h, v, label: `${h + 1}.${v + 1}`, key: key(c) }));
    else out.push({ h, v: 0, label: `${h + 1}`, key: key(s) });
  });
  return out;
}); // Reveal.getSlides() 会漏掉 data-visibility="uncounted" 的页
if (!slides.length) throw new Error('没有找到任何幻灯页');
const tot = { A: 0, B: 0, C: 0, D: 0, E: 0, F: 0, G: 0, H: 0, I: 0 };
if (want && want.some(label => !slides.some(s => s.label === label || s.key === label))) {
  throw new Error('找不到指定页');
}
for (const s of slides) {
  if (want && !want.includes(s.label) && !want.includes(s.key)) continue;
  await p.evaluate(({ h, v }) => Reveal.slide(h, v || 0), s); await p.waitForTimeout(120);
  const r = await p.evaluate(audit);
  const tabChecks = ['D', 'F', 'G', 'H', 'I'];
  const identity = hit => typeof hit === 'string' ? hit : `${hit.index}:${hit.label || ''}:${hit.message}`;
  const seen = Object.fromEntries(tabChecks.map(id => [id, new Set(r[id].map(identity))]));
  const tabs = await p.evaluate(() => [...Reveal.getCurrentSlide().querySelectorAll('[role="tab"]')]
    .map((el, i) => ({ i, label: el.textContent.trim(), active: el.getAttribute('aria-selected') === 'true',
      visible: el.getClientRects().length > 0 })));
  for (const { i, label, active, visible } of tabs) {
    if (active || !visible) continue;
    await p.evaluate(i => Reveal.getCurrentSlide().querySelectorAll('[role="tab"]')[i]?.click(), i);
    await p.waitForTimeout(420);
    const state = await p.evaluate(audit, true);
    for (const id of tabChecks) {
      for (const hit of state[id]) {
        const key = identity(hit);
        if (seen[id].has(key)) continue;
        seen[id].add(key);
        r[id].push(id === 'D' ? { ...hit, label: hit.label || label } : `Tab「${label}」 ${hit}`);
      }
    }
  }
  const flagB = r.B && (r.B.bottom > 32 && r.B.bottom - r.B.top > 24);
  const lines = [];
  if (r.A.length) { tot.A += r.A.length; lines.push(`  A 游离横线 ${r.A.length}: ${r.A.slice(0, 6).join(' | ')}`); }
  if (r.B) { if (flagB) tot.B++; lines.push(`  B 上空 ${r.B.top} / 下空 ${r.B.bottom}${flagB ? '  ← 上挤下空' : ''}`); }
  if (r.E.length) { tot.E += r.E.length; lines.push(`  E ${r.E.slice(0, 5).join(' | ')}`); }
  if (r.D.length) {
    tot.D += r.D.length;
    lines.push(`  D ${r.D.map(({ message, label }) => label ? `Tab「${label}」 ${message}` : message).join(' | ')}`);
  }
  if (r.C.length) { tot.C += r.C.length; lines.push(`  C 并排不齐 ${r.C.length}: ${r.C.slice(0, 5).join(' | ')}`); }
  for (const [id, label] of [['F', '同排首行顶不齐'], ['G', '同列起点近似对齐']]) {
    if (r[id].length) {
      tot[id] += r[id].length;
      lines.push(`  ${id} ${label} ${r[id].length}: ${r[id].join(' | ')}`);
    }
  }
  if (r.H.length) { tot.H += r.H.length; lines.push(`  H ${r.H.join(' | ')}`); }
  if (r.I.length) { tot.I += r.I.length; lines.push(`  I 分配出来的空隙 ${r.I.length}: ${r.I.join(' | ')}`); }
  if (lines.length) console.log(`p${s.label}${s.key ? ' ' + s.key : ''}\n` + lines.join('\n'));
}
console.log(`合计：A 游离横线 ${tot.A} · B 上挤下空的页 ${tot.B} · C 并排不齐 ${tot.C} · D 卡内空隙 ${tot.D} · E 盒内裁切 ${tot.E} · F 同排首行顶不齐 ${tot.F} · G 同列起点近似对齐 ${tot.G} · H 块间空洞 ${tot.H} · I 分配出来的空隙 ${tot.I}`);
process.exitCode = Object.values(tot).some(Boolean) ? 1 : 0;
} catch (e) { console.error(`运行出错：${String((e && e.message) || e).split('\n')[0]}`); process.exitCode = 2; }
finally { if (b) await b.close().catch(() => {}); }
