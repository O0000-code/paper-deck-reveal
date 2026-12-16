#!/usr/bin/env node
/* render_qa.mjs — paper-deck-reveal 的 deck render-QA 脚本（reference: references/render_qa.md）
 *
 * 用途：对一份已装配的 reveal deck 做渲染验收，产出问题清单（不改码，喂 audit-then-execute 闭环）。
 *   A 逐页静态：零溢出 / 文字不被遮挡、不贴住色块 / 零控制台 error / 零断链 / 零坏图 / opt-in take-away DOM 契约
 *   B 离线纯净：无真实外链资源(src/href→http(s)) / 无外部 http 请求（注释里的 cdn 字样不算）
 *   C 交互各态：能推进（遇答题门先 autofill 必答控件）/ 点选答题控件不重建整屏 / 边界 {revealNav} 翻页协议 / 按 mode 分档查结果泄漏
 *      —— mode 由模板暴露到 DOM 的 body.dataset.mode 读取（不靠源码 grep）；faithful 是唯一现行模式，
 *         experiential 已废弃——其检查分支保留作防回退硬闸（命中即报 P0）
 *   D notes：speaker-view 分层 bullet 真渲染 / 一页一 aside / 两条去 AI 禁忌
 *   E 双屏+焦点：BroadcastChannel 双向镜像（频道名从 body.dataset.syncChannel 运行时取）/
 *      焦点守卫 self!==top（核 reveal_focus_patch.js 引入+存在，非 grep index.html）+ 按键断言主放映前进
 *   F 独立打开：每个交互单独 file:// 跑得起来 + 自身零溢出
 *
 * 输入（全部参数化——绝不写死某一篇的页数/选择器/频道名，见 references/render_qa.md「泛化」）：
 *   <deck>                 deck 目录或 index.html。旧写法 --deck <dir> 仍接受。
 *   --phase 1|2            QA 阶段：1=装配后(A/B/C/F)；2=装入后(全部含 notes/双屏/焦点)。默认 2。
 *   --out <dir>            截图+清单输出目录。默认 <deck>/_render_qa/
 *   --interaction-config <file.json>  覆盖 chrome 选择器契约 + 结果泄漏信号词（按篇填）。可选。
 *   --playwright <path>    node_modules 或其父目录，也读 PLAYWRIGHT_ROOT。默认从 deck 目录解析。
 *
 * 输出：<out>/slide_*.png、interaction_*_state*.png、speaker_*.png；render_qa_report.{md,json}。
 *   退出码：有 P0/P1 问题时非 0（便于 CI / audit 机器判停）。
 *
 * 为什么这样写：脱胎自案例成片的内部审计脚本（未随发布），但那份把 #btnNext/#progCap/.scene/sadart-deck-sync
 *   等 SadArt 专有选择器与频道名硬编码了——本脚本把它们全抽成「默认契约 + 可覆盖」，并用通用 DOM 快照 diff
 *   兜底「是否前进」，使同一脚本能跑 Grisanzio（单研究/choice-behavior/不同频道名）。
 */

import { pathToFileURL } from 'node:url';
import { deckIndex, loadChromium } from './check_cli.mjs';
import fs from 'fs';
import path from 'path';

// ---------- CLI ----------
function parseArgs(argv) {
  const a = { phase: 2 };
  for (let i = 0; i < argv.length; i += 1) {
    const k = argv[i];
    if (k === '--deck') a.deck = argv[++i];
    else if (k === '--phase') a.phase = parseInt(argv[++i], 10);
    else if (k === '--out') a.out = argv[++i];
    else if (k === '--interaction-config') a.config = argv[++i];
    else if (k === '--playwright') a.playwright = argv[++i];
    else if (!k.startsWith('--') && !a.deck) a.deck = k;
  }
  return a;
}
const args = parseArgs(process.argv.slice(2));
if (!args.deck) {
  console.error('usage: node render_qa.mjs <deck> [--phase 1|2] [--out <dir>] [--interaction-config <f>]');
  process.exit(2);
}
const indexHTML = deckIndex(args.deck);
const deckDir = path.dirname(indexHTML);
const interactiveDir = path.join(deckDir, 'interactive');
const outDir = args.out ? path.resolve(args.out) : path.join(deckDir, '_render_qa');
const indexURL = pathToFileURL(indexHTML).href;

// ---------- 默认 chrome 契约（interactive_template 约定）+ 可覆盖 ----------
// 这些是模板默认；任何不遵循默认契约的 deck 用 --interaction-config 覆盖。判「前进」时
// 优先用这些选择器，但最终靠 DOM 快照 diff 兜底，所以选择器对不上也不会假阴性。
const DEFAULT_CONFIG = {
  nextSelector: '#btnNext',          // 「下一步」控件
  prevSelector: '#btnPrev',          // 「上一步」控件
  advanceKey: null,                  // 也可用 ArrowRight 等按键推进，默认点击 next
  playbackSelector: '.player button', // 录音屏的播放控件，按篇可覆盖
  // 用于「是否前进」的状态指纹（可选；缺失则用整页 innerText 哈希兜底）
  stateSelectors: ['#progCap', '.scene.on', '[data-scene].on'],
  maxSteps: 12,                                  // 探针最多推进的步数；长程序（多 trial）按篇调大
  // 结果泄漏信号词（faithful 页任一命中即报）——按论文填，默认是通用统计信号
  resultSignals: ['M =', 'M=', 'p <', 'p<', 'p =', '显著', 'SD ='],
  // experiential 越线桥接句式（把听众输入回代成归类结论）——任一命中即报（experiential 模式已废弃；此表为防回退硬闸，勿删）
  bridgeSignals: ['你像', '你属于', '你的选择像', '匹配.{0,4}岁', '匹配.{0,4}组', 'Matches'],
  // 去 AI 两条硬禁忌（notes 层）
  voiceTaboos: ['不是.{0,12}而是', '[\\u4e00-\\u9fa5]{2,8}很[\\u4e00-\\u9fa5]：'],
  // 答题门 autofill：推进探针遇到 disabled 的 next 时，先点一个「未选中的必答控件」再推进。
  // 这些是 interactive_template 默认控件类（likert 量表点 / 选项 / radio）；按篇可覆盖。
  autofillSelectors: ['.scale button', '.opt', '[role="radio"]'],
  // 文字行盒与它不属于的有底色块（结论带 / 卡片）之间的最小间距（布局 px）；小于它报「贴住」
  hugMin: 3,
};
let CFG = { ...DEFAULT_CONFIG };
if (args.config) {
  try { CFG = { ...DEFAULT_CONFIG, ...JSON.parse(fs.readFileSync(path.resolve(args.config), 'utf8')) }; }
  catch (e) { console.error('bad --interaction-config:', e.message); process.exit(2); }
}

// ---------- playwright（从 deck 目录或显式根解析，零网络）----------
let chromium;
try {
  chromium = loadChromium(args.playwright, deckDir);
  fs.accessSync(indexHTML, fs.constants.R_OK);
  fs.mkdirSync(outDir, { recursive: true });
} catch (error) {
  console.error(error.message);
  process.exit(2);
}

// ---------- 问题清单累加器 ----------
const issues = [];            // {sev:'P0'|'P1'|'P2', area, where, msg}
function flag(sev, area, where, msg) { issues.push({ sev, area, where, msg }); }
const consoleErrors = [];     // 含来源标签
const failedRequests = [];
const externalRequests = [];  // 非 file:// 的资源加载

const pad = (n) => String(n).padStart(2, '0');
const hash = (s) => { let h = 0; for (let i = 0; i < s.length; i += 1) { h = (h * 31 + s.charCodeAt(i)) | 0; } return h; };

async function waitDeck(page) {
  await page.goto(indexURL, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => window.Reveal && window.Reveal.isReady(), null, { timeout: 20000 });
  await page.evaluate(async () => { if (document.fonts && document.fonts.ready) await document.fonts.ready; });
  await page.waitForTimeout(300);
}

// ===== A. 逐页静态 =====
async function perSlide(page) {
  const total = await page.evaluate(() => window.Reveal.getTotalSlides());
  const slides = [];
  for (let i = 0; i < total; i += 1) {
    await page.evaluate((idx) => window.Reveal.slide(idx), i);
    await page.waitForTimeout(750);                         // 等 fade 过渡落定
    const info = await page.evaluate(({ idx, hugMin }) => {
      const sec = document.querySelectorAll('.slides section')[idx];
      if (!sec) return null;
      const ov = {
        overY: Math.max(0, sec.scrollHeight - sec.clientHeight),  // 布局像素、不受 reveal 缩放影响
        overX: Math.max(0, sec.scrollWidth - sec.clientWidth),
      };
      // scrollHeight 测不到的三类重叠（案例 C 先后各漏一次，v1.0 带着其中一种交付）——
      // ① padOver：任一后代越过 section 的底部安全区；② sib：.slide-body 直接子块两两底缘 / 顶缘相压
      // （flex 收缩的兄弟块）；③ deep：相邻两块各取「最深文本元素 ∪ 容器盒」的底缘 / 顶缘相减
      // （flex:1;min-height:0;justify-content:center 的容器内容超高时向上下对称溢出，容器盒不变高，只有后代越界）。
      const sr = sec.getBoundingClientRect(); const cs = getComputedStyle(sec);
      const scale = sr.height / (sec.clientHeight || sr.height) || 1;
      const padB = parseFloat(cs.paddingBottom) * scale;
      let padOver = 0, padWorst = '';
      sec.querySelectorAll('*').forEach((e) => {
        if (e.closest('aside.notes')) return; const r = e.getBoundingClientRect(); if (!r.width && !r.height) return;
        const ob = (r.bottom - (sr.bottom - padB)) / scale;
        if (ob > padOver) { padOver = ob; padWorst = ((e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className) || e.tagName).toString().slice(0, 30); }
      });
      const host = sec.querySelector('.slide-body') || sec;
      const kids = Array.from(host.children).filter((e) => !e.matches('aside,script,hr') && e.getBoundingClientRect().height > 0);
      // sib / deep 只比文档流里的兄弟块：绝对 / 固定定位的覆盖层本来就叠在别的块上，逐页都会误报；它有没有盖住文字由 ④ occluded 判
      const flowKids = kids.filter((e) => !/^(absolute|fixed)$/.test(getComputedStyle(e).position));
      let sib = 0, sibWhere = '', deep = 0, deepWhere = '';
      const name = (e) => ((e.className && e.className.baseVal !== undefined ? e.className.baseVal : e.className) || e.tagName).toString().slice(0, 18);
      const leaves = (e) => { const out = []; e.querySelectorAll('*').forEach((x) => {
        if (x.children.length === 0 && (x.textContent || '').trim() && x.getBoundingClientRect().height > 0) out.push(x.getBoundingClientRect()); });
        out.push(e.getBoundingClientRect()); return out; };
      for (let k = 0; k + 1 < flowKids.length; k += 1) {
        const a = flowKids[k].getBoundingClientRect(), b = flowKids[k + 1].getBoundingClientRect();
        const ovs = Math.round((a.bottom - b.top) / scale);
        if (ovs > sib) { sib = ovs; sibWhere = `${name(flowKids[k])}>${name(flowKids[k + 1])}`; }
        const la = leaves(flowKids[k]), lb = leaves(flowKids[k + 1]);
        const ovd = Math.round((Math.max(...la.map((r) => r.bottom)) - Math.min(...lb.map((r) => r.top))) / scale);
        if (ovd > deep) { deep = ovd; deepWhere = `${name(flowKids[k])}>${name(flowKids[k + 1])}`; }
      }
      // ④ occluded：逐行取文字行盒的中心点，自上而下看这一点上叠着谁——先遇到这段文字自己（或其祖先 / 后代）= 没被盖；
      //    先遇到一个「真的画了东西」的无关元素（有底色 / 图片 / SVG 图形 / 另一段文字）= 被盖住。透明的覆盖层跳过。
      // ⑤ hug / onBand：文字行盒与一个它不在其中的有底色块上下相距 < hugMin = 贴住；行盒与色块相交 = 压在色块上。
      //    两者都发生在嵌套层里（图注对沉底的结论带），①–③ 只比相邻的直接子块，量不到（案例 D 交付时带着两处）。
      const short = (e) => ((e.className && e.className.toString ? e.className.toString() : '') || e.tagName).slice(0, 22);
      const textLines = [];
      const tw = document.createTreeWalker(sec, NodeFilter.SHOW_TEXT); let tn;
      while ((tn = tw.nextNode())) {
        if (!tn.nodeValue.trim()) continue;
        const owner = tn.parentElement;
        if (!owner || owner.closest('aside.notes,script,style,svg')) continue;
        if (owner.checkVisibility && !owner.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true })) continue;
        if (getComputedStyle(owner).pointerEvents === 'none') continue;
        const range = document.createRange(); range.selectNodeContents(tn);
        for (const r of range.getClientRects()) { if (r.width >= 4 && r.height >= 4) textLines.push({ owner, r, text: tn.nodeValue.trim().slice(0, 14) }); }
      }
      const alphaOf = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return 0; const q = m[1].split(',').map(Number); return q.length > 3 ? q[3] : 1; };
      const paintsAt = (el, x, y) => {
        if (el.ownerSVGElement) return true;                                   // 命中的是 SVG 图形本身（根 <svg> 的空白处不算）
        if (/^(IMG|CANVAS|VIDEO)$/.test(el.tagName)) return true;
        const c = getComputedStyle(el);
        if (alphaOf(c.backgroundColor) > 0.04 || c.backgroundImage !== 'none') return true;
        for (const node of el.childNodes) {                                    // 这一点上有它自己的字
          if (node.nodeType !== 3 || !node.nodeValue.trim()) continue;
          const rg = document.createRange(); rg.selectNodeContents(node);
          for (const r of rg.getClientRects()) if (x >= r.left && x <= r.right && y >= r.top && y <= r.bottom) return true;
        }
        return false;
      };
      const occ = [];
      for (const t of textLines) {
        const cx = t.r.left + t.r.width / 2, cy = t.r.top + t.r.height / 2;
        if (cx < 0 || cy < 0 || cx > innerWidth || cy > innerHeight) continue;
        for (const el of document.elementsFromPoint(cx, cy)) {
          if (!sec.contains(el)) continue;
          if (el === t.owner || t.owner.contains(el) || el.contains(t.owner)) break;
          if (paintsAt(el, cx, cy)) { occ.push(`「${t.text}」被 ${short(el)} 盖住`); break; }
        }
      }
      const secArea = sr.width * sr.height;
      const filledBoxes = Array.from(sec.querySelectorAll('*')).filter((e) => {
        if (e.closest('aside.notes,svg,table')) return false;                  // 表格行的底色不算
        const c = getComputedStyle(e); if (c.display.startsWith('inline') || c.visibility === 'hidden') return false;
        const m = c.backgroundColor.match(/rgba?\(([^)]+)\)/); if (!m) return false;
        const q = m[1].split(',').map(Number); const al = q.length > 3 ? q[3] : 1;
        if (al < 0.04 || (q[0] > 250 && q[1] > 250 && q[2] > 250)) return false;
        const r = e.getBoundingClientRect();
        return r.width > 80 * scale && r.height > 16 * scale && r.width * r.height < secArea * 0.6;
      });
      const hug = []; const onBand = []; const seenHug = new Set();
      for (const t of textLines) for (const f of filledBoxes) {
        if (f.contains(t.owner)) continue;
        // Tab 选中块（药丸与反色白字层）就是要垫在选中那格文字下面的，不算压字（motion_runtime.md §6）
        if (f.closest('.g-tabs-hl, .g-tabs-pill, [data-audit-ignore]')) continue;
        const fr = f.getBoundingClientRect();
        if (Math.min(t.r.right, fr.right) - Math.max(t.r.left, fr.left) < t.r.width * 0.4) continue;
        const vOv = Math.min(t.r.bottom, fr.bottom) - Math.max(t.r.top, fr.top);
        const gap = vOv > 0 ? -vOv / scale : (t.r.bottom <= fr.top ? fr.top - t.r.bottom : t.r.top - fr.bottom) / scale;
        const key = t.text + '|' + short(f); if (seenHug.has(key)) continue;
        if (gap < -1) { seenHug.add(key); onBand.push(`「${t.text}」压在 ${short(f)} 上 ${(-gap).toFixed(0)}px`); }
        else if (gap < hugMin) { seenHug.add(key); hug.push(`「${t.text}」距 ${short(f)} ${gap.toFixed(1)}px`); }
      }
      const lay = { padOver: Math.round(padOver), padWorst, sib, sibWhere, deep, deepWhere, occ, hug, onBand };
      // 模板体系两条可执行下限：① 稀疏内容不能只堆在上方留下单侧巨空；② 罗列型信息不能退化成等宽卡。
      // top/bottom gap 都相近时是有意 vcenter，不报；只报「下空显著大于上空」的单侧巨空。
      const hostR = host.getBoundingClientRect();
      const childRects = kids.map((e) => e.getBoundingClientRect());
      const contentTop = childRects.length ? Math.min(...childRects.map((r) => r.top)) : hostR.top;
      const contentBottom = childRects.length ? Math.max(...childRects.map((r) => r.bottom)) : hostR.top;
      const hostH = Math.max(1, hostR.height);
      const topGapRatio = Math.max(0, contentTop - hostR.top) / hostH;
      const bottomGapRatio = Math.max(0, hostR.bottom - contentBottom) / hostH;
      const equalCardAbuse = sec.dataset.contentShape === 'enumeration'
        && !!sec.querySelector('.compare,.mech-cards,.takeaway-grid,.reason-grid');
      const imgs = Array.from(sec.querySelectorAll('img')).map((im) => ({
        src: im.getAttribute('src'), broken: im.complete && im.naturalWidth === 0,
      }));
      const ifr = sec.querySelector('iframe');
      const asideCount = sec.querySelectorAll('aside.notes').length;
      const takeaway = sec.dataset.takeawayContract === 'v1' ? (() => {
        const groups = Array.from(sec.querySelectorAll('[data-takeaway-group]')).map((group) => ({
          name: group.dataset.takeawayGroup || '',
          heading: (group.querySelector('.h2sub')?.textContent || '').replace(/\s+/g, ' ').trim(),
          cards: Array.from(group.querySelectorAll('.takeaway')).map((card) => ({
            id: (card.dataset.takeawayId || '').trim(),
            evidence: (card.querySelector('[data-role="evidence"]')?.textContent || '').replace(/\s+/g, ' ').trim(),
            transfer: (card.querySelector('[data-role="transfer"]')?.textContent || '').replace(/\s+/g, ' ').trim(),
          })),
        }));
        return { groups, total: groups.reduce((sum, group) => sum + group.cards.length, 0) };
      })() : null;
      return {
        no: idx + 1,
        title: (sec.querySelector('h1,h2')?.textContent || '').replace(/\s+/g, ' ').trim().slice(0, 60),
        template: sec.getAttribute('data-template'),
        state: sec.getAttribute('data-state'),
        pageType: [...sec.classList].filter(name => name.startsWith('pg-')).at(-1),
        layout: sec.getAttribute('data-layout') || '',
        classes: [...sec.classList].filter(name => !['past', 'present', 'future'].includes(name)).sort(),
        titleFont: sec.querySelector('h1,h2') ? getComputedStyle(sec.querySelector('h1,h2')).fontSize : '',
        topGapRatio, bottomGapRatio, equalCardAbuse,
        iframeSrc: ifr ? ifr.getAttribute('src') : null,
        ov, lay, imgs, asideCount, takeaway,
      };
    }, { idx: i, hugMin: Number(CFG.hugMin) > 0 ? Number(CFG.hugMin) : 3 });
    if (!info) continue;
    await page.screenshot({ path: path.join(outDir, `slide_${pad(i)}.png`) });
    if (info.ov.overY > 2 || info.ov.overX > 2) {
      flag('P1', 'overflow', `第${info.no}页「${info.title}」`, `Y +${info.ov.overY}px X +${info.ov.overX}px`);
    }
    // 底部安全区 = section 的 padding-bottom；越过 30px 以上会贴到 .slide-number（bottom 22 + 字高），报 P1；20–30 只提醒
    if (info.lay.padOver > 30) flag('P1', 'overflow-pad', `第${info.no}页「${info.title}」`, `${info.lay.padWorst} 越过底部安全区 ${info.lay.padOver}px`);
    else if (info.lay.padOver > 20) flag('P2', 'overflow-pad', `第${info.no}页「${info.title}」`, `${info.lay.padWorst} 进入底部安全区 ${info.lay.padOver}px（未压页码，看一眼截图）`);
    if (info.lay.sib > 2) flag('P1', 'overlap-sibling', `第${info.no}页「${info.title}」`, `${info.lay.sibWhere} 相压 ${info.lay.sib}px`);
    if (info.lay.deep > 2) flag('P1', 'overlap-deep', `第${info.no}页「${info.title}」`, `${info.lay.deepWhere} 后代相压 ${info.lay.deep}px（容器盒未变高，scrollHeight 测不出）`);
    if (info.lay.occ.length) flag('P1', 'text-occluded', `第${info.no}页「${info.title}」`, `${info.lay.occ.length} 行文字被别的块盖住：${info.lay.occ.slice(0, 3).join('；')}`);
    if (info.lay.onBand.length) flag('P1', 'text-on-band', `第${info.no}页「${info.title}」`, `${info.lay.onBand.length} 行文字压在它不属于的色块上：${info.lay.onBand.slice(0, 3).join('；')}`);
    if (info.lay.hug.length) flag('P2', 'text-hug', `第${info.no}页「${info.title}」`, `${info.lay.hug.length} 行文字贴住色块（< ${CFG.hugMin}px，看原尺寸截图）：${info.lay.hug.slice(0, 3).join('；')}`);
    if (!['cover', 'section', 'closing', 'interactive'].includes(info.template)
        && info.bottomGapRatio > 0.18 && info.bottomGapRatio - info.topGapRatio > 0.10) {
      flag('P1', 'bottom-void', `第${info.no}页「${info.title}」`, `内容区上空 ${(info.topGapRatio * 100).toFixed(0)}%、下空 ${(info.bottomGapRatio * 100).toFixed(0)}%（单侧底部巨空）`);
    }
    if (info.equalCardAbuse) {
      flag('P1', 'equal-card-abuse', `第${info.no}页「${info.title}」`, 'data-content-shape="enumeration" 却使用并列等宽卡；改用 info-list / 小表');
    }
    if (info.takeaway) {
      const allowedGroups = new Set(['outside_structure', 'inside_structure']);
      if (info.takeaway.total < 2 || info.takeaway.total > 4) {
        flag('P1', 'takeaway-count', `第${info.no}页「${info.title}」`, `take-away 共 ${info.takeaway.total} 条；ready 页面应为 2–4 条`);
      }
      const seenGroups = new Set();
      for (const group of info.takeaway.groups) {
        if (!allowedGroups.has(group.name)) flag('P1', 'takeaway-group', `第${info.no}页`, `未知分组 ${group.name || '(empty)'}`);
        if (seenGroups.has(group.name)) flag('P1', 'takeaway-group', `第${info.no}页`, `重复分组 ${group.name}`);
        seenGroups.add(group.name);
        if (!group.heading) flag('P1', 'takeaway-heading', `第${info.no}页 ${group.name}`, '有内容的组缺 .h2sub 标题');
        if (group.cards.length === 0) flag('P1', 'takeaway-empty-group', `第${info.no}页 ${group.name}`, '空组不应渲染标题或容器');
        for (const card of group.cards) {
          if (!card.id) flag('P1', 'takeaway-id', `第${info.no}页 ${group.name}`, '条目缺 data-takeaway-id');
          if (!card.evidence) flag('P1', 'takeaway-evidence', `第${info.no}页 ${card.id || group.name}`, '条目缺非空 data-role="evidence"');
          if (!card.transfer) flag('P1', 'takeaway-transfer', `第${info.no}页 ${card.id || group.name}`, '条目缺非空 data-role="transfer"');
        }
      }
    }
    for (const im of info.imgs) if (im.broken) flag('P0', 'broken-image', `第${info.no}页`, im.src);
    if (args.phase >= 2 && info.asideCount > 1) {
      flag('P1', 'notes-dup', `第${info.no}页`, `aside.notes ×${info.asideCount}（应≤1，重复会显示两次）`);
    }
    slides.push(info);
  }
  // 最后一个 pg-* 是具体页型（如 pg-dots 在共享的 pg-result 之后）。
  // 封面、分割、结尾和交互的骨架独立，即使共用视觉类也不和其他骨架比。
  const groups = new Map();
  for (const s of slides) {
    const structural = ['cover', 'section', 'closing', 'interactive'].includes(s.template);
    const key = s.pageType && structural ? `${s.template}/${s.pageType}` : s.pageType || s.template;
    if (!key) continue;
    if (!groups.has(key)) groups.set(key, []);
    groups.get(key).push(s);
  }
  for (const [key, group] of groups) {
    if (group.length < 2) continue;
    const signatures = new Set(group.map((s) => `${s.classes.join(' ')}|${s.layout}|${s.titleFont}`));
    if (signatures.size > 1) {
      flag('P1', 'same-kind-drift', key, group.map((s) => `p${s.no}:${s.classes.join('.')}|${s.layout || '-'}|${s.titleFont}`).join(' ; '));
    }
  }
  return slides;
}

// ===== B. 离线纯净（扫真实外链资源 + 外部请求）=====
// 只匹配「真的会发起网络加载」的外链——src/href 指向 http(s):// 或协议相对 //host 的资源。
// 不再匹配注释里的裸字 "cdn"（模板自带 "no remote dependencies" 之类良性声明会被自伤误报）。
const EXTERNAL_RES = /(?:\bsrc|\bhref)\s*=\s*['"](?:https?:)?\/\/[^'"]+['"]/i;
function offlinePurity() {
  const files = [indexHTML, ...listInteractive()];
  for (const f of files) {
    const txt = fs.readFileSync(f, 'utf8');
    const lines = txt.split('\n');
    lines.forEach((ln, i) => {
      // 跳过 HTML 注释行（注释里出现 cdn/http 不会真正加载）
      const t = ln.trim();
      if (t.startsWith('<!--') || t.startsWith('*') || t.startsWith('//')) return;
      if (EXTERNAL_RES.test(ln)) flag('P2', 'external-res', `${path.basename(f)}:${i + 1}`, t.slice(0, 90));
    });
  }
  // 真正的运行期外链由 page.on('request') 收集（externalRequests），见 main()——那是权威判据。
}
function listInteractive() {
  if (!fs.existsSync(interactiveDir)) return [];
  return fs.readdirSync(interactiveDir)
    .filter((f) => f.endsWith('.html') && !/\.before-|_backup/.test(f))   // 排除备份/早期件
    .map((f) => path.join(interactiveDir, f));
}

// ===== C. 交互各态（进 iframe 逐态推进 + 边界协议 + 结果泄漏分档）=====
async function interactions(page, slides) {
  const targets = slides.filter((s) => s.state === 'iframe' && s.iframeSrc);
  const results = [];
  for (const s of targets) {
    await page.evaluate((no) => window.Reveal.slide(no - 1), s.no);
    await page.waitForTimeout(500);
    const fEl = await page.$('.slides section.present iframe');
    const frame = fEl ? await fEl.contentFrame() : null;   // 进 iframe 用 contentFrame，不 re-goto
    if (!frame) { flag('P0', 'interaction', `第${s.no}页`, 'iframe contentFrame 不可用'); continue; }

    // mode: read the template's DOM contract (body.dataset.mode), penetrating the iframe.
    // The interaction templates set `document.body.dataset.mode = DATA.meta.mode` at init —
    // this is the verification interface, NOT a source grep. Fall back to DECK_STIMULI.meta,
    // then 'faithful', so a non-conforming deck still gets a (conservative) bucket.
    const mode = await frame.evaluate(() =>
      (document.body && document.body.dataset && document.body.dataset.mode)
      || (window.DECK_STIMULI && window.DECK_STIMULI.meta && window.DECK_STIMULI.meta.mode)
      || 'faithful').catch(() => 'faithful');

    // 注入 revealNav 探针：监听 iframe→parent 的边界翻页消息
    await fEl.evaluate(iframe => {
      if (window.__revealNavProbe) window.removeEventListener('message', window.__revealNavProbe);
      window.__revealNavSeen = [];
      window.__revealNavProbe = event => {
        if (event.source === iframe.contentWindow && event.data?.revealNav) {
          window.__revealNavSeen.push(event.data.revealNav);
        }
      };
      window.addEventListener('message', window.__revealNavProbe);
    });
    const current = () => page.evaluate(() => Reveal.getIndices());
    const origin = await current();
    let handedOffTo = null, handedOffByArrow = false;
    async function checkHandoff(key) {
      const { h, v } = await current();
      if (h === origin.h && v === origin.v) return false;
      handedOffTo = v ? `${h + 1}.${v + 1}` : h + 1;
      handedOffByArrow = key === 'ArrowRight';
      return true;
    }

    // 逐态推进，最多 CFG.maxSteps 步（默认 12，防失控；21 题这类长程序用 --interaction-config 调大）；每态截图 + 抓状态指纹 + 扫泄漏
    const fingerprints = [];
    let advanced = 0;
    let clickRebuild = null;  // 点选答题控件后同一屏被整屏重建的那一步（重建 = 屏幕闪一下）
    let gatedStuck = false;   // 推进卡在答题门、且 autofill 也没能解锁（→ 标 gated，不假报 P0/P1）
    const maxSteps = Number(CFG.maxSteps) > 0 ? Number(CFG.maxSteps) : 12;
    let stepsUsed = 0;
    for (let step = 0; step < maxSteps; step += 1) {
      stepsUsed = step + 1;
      const fp = await frame.evaluate((cfg) => {
        const fromSel = cfg.stateSelectors.map((sel) => {
          const el = document.querySelector(sel); return el ? el.textContent : '';
        }).join('|');
        return fromSel || document.body.innerText.replace(/\s+/g, ' ').trim();   // 选择器缺失→整页文本兜底
      }, CFG);
      fingerprints.push(fp);
      await frame.evaluate(() => {}).catch(() => {});
      await page.screenshot({ path: path.join(outDir, `interaction_s${pad(s.no)}_step${pad(step)}.png`) });

      // 结果泄漏分档扫描
      const text = await frame.evaluate(() => document.body.innerText).catch(() => '');
      if (mode === 'faithful') {
        for (const sig of CFG.resultSignals) {
          if (new RegExp(sig).test(text)) {
            flag('P0', 'result-leak', `第${s.no}页 step${step} (faithful)`, `命中结果信号「${sig}」——faithful 不许展示结果`);
            break;
          }
        }
      } else {
        // experiential 已废弃——此分支为防回退闸，命中即 P0（勿删）
        for (const sig of CFG.bridgeSignals) {
          if (new RegExp(sig).test(text)) {
            flag('P0', 'bridge-leak', `第${s.no}页 step${step} (experiential)`, `命中越线桥接「${sig}」——不许把听众输入回代成归类结论`);
            break;
          }
        }
      }

      // 点选稳定性：同一屏内点一个答题控件，这一屏不应被重建。手写的交互若把每次作答都走一遍整屏 render()
      // （清空容器 → 重建 → 淡入），每点一下量表整屏闪一次（案例 D 交付时带着，自测只断言了状态同步）。
      // 判据：点之后被点的节点已不在文档里，而状态指纹没变（还在同一屏）→ 原地重建。指纹变了是正常推进，不报。
      if (!clickRebuild) {
        const handle = await frame.evaluateHandle((sels) => {
          for (const sel of sels) {
            const el = Array.from(document.querySelectorAll(sel)).find((e) => {
              const r = e.getBoundingClientRect();
              return r.width > 0 && r.height > 0 && !e.disabled && !e.classList.contains('sel')
                && e.getAttribute('aria-checked') !== 'true' && e.getAttribute('aria-pressed') !== 'true';
            });
            if (el) return el;
          }
          return null;
        }, CFG.autofillSelectors).catch(() => null);
        const ctrl = handle && handle.asElement ? handle.asElement() : null;
        if (ctrl) {
          await ctrl.click({ timeout: 1000 }).catch(() => {});
          await page.waitForTimeout(220);
          if (await checkHandoff()) break;
          const stillThere = await ctrl.evaluate((n) => n.isConnected).catch(() => false);
          const fpAfter = await frame.evaluate((cfg) => {
            const fromSel = cfg.stateSelectors.map((sel) => { const el = document.querySelector(sel); return el ? el.textContent : ''; }).join('|');
            return fromSel || document.body.innerText.replace(/\s+/g, ' ').trim();
          }, CFG).catch(() => '');
          if (!stillThere && hash(fpAfter) === hash(fp)) clickRebuild = step;
        }
      }

      // 点「下一步」。先看 next 是否被答题门禁用——禁用则尝试 autofill 一个未选中的必答控件再推进。
      const next = await frame.$(CFG.nextSelector);
      if (!next && !CFG.advanceKey) { if (step === 0) flag('P2', 'interaction', `第${s.no}页`, `未找到 next 控件 ${CFG.nextSelector}（用 --interaction-config 覆盖）`); break; }
      let nextDisabled = next && await next.evaluate((el) => el.disabled === true || el.getAttribute('disabled') !== null).catch(() => false);
      if (nextDisabled) {
        // 答题门：在 iframe 内点一个「可见、未选中」的必答控件（likert 点 / 选项 / radio），解锁后再推进。
        await frame.evaluate((sels) => {
          for (const sel of sels) {
            const cands = Array.from(document.querySelectorAll(sel)).filter((el) => {
              const r = el.getBoundingClientRect();
              const visible = r.width > 0 && r.height > 0;
              const chosen = el.classList.contains('sel') || el.getAttribute('aria-checked') === 'true';
              return visible && !chosen && !el.disabled;
            });
            // 量表多题：每个 .scale 容器各点一个，否则只解一题不够解锁
            const groups = new Map();
            cands.forEach((el) => {
              const grp = el.closest('.qitem') || el.closest('.scale') || el.closest('.choices') || document.body;
              if (!groups.has(grp)) groups.set(grp, el);
            });
            if (groups.size) { groups.forEach((el) => el.click()); return true; }
          }
          return false;
        }, CFG.autofillSelectors).catch(() => false);
        await page.waitForTimeout(250);
        if (await checkHandoff()) break;
        nextDisabled = await next.evaluate((el) => el.disabled === true || el.getAttribute('disabled') !== null).catch(() => false);
        if (nextDisabled) {
          // autofill 没能解锁这道门——优雅跳过，标 gated（需人工 / --interaction-config 提供 autofill 选择器），不假报。
          gatedStuck = true;
          flag('P2', 'interaction', `第${s.no}页 step${step}`, `答题门未解锁（autofill 未命中必答控件）→ gated，需人工或 --interaction-config 补 autofillSelectors`);
          break;
        }
      }
      const hiddenNext = next && !(await next.isVisible());
      if (hiddenNext && CFG.playbackSelector) {
        for (const playback of await frame.locator(CFG.playbackSelector).all()) {
          if (!(await playback.isVisible())) continue;
          await playback.click({ timeout: 1000 }).catch(() => {});
          break;
        }
        if (await checkHandoff()) break;
      }
      const advanceKey = CFG.advanceKey || (hiddenNext ? 'ArrowRight' : null);
      if (advanceKey) {
        await frame.locator('body').press(advanceKey, { timeout: 1000 });
      } else {
        await next.click({ timeout: 1000 }).catch(() => {});
      }
      await page.waitForTimeout(400);
      if (await checkHandoff(advanceKey)) break;
      const fp2 = await frame.evaluate((cfg) => {
        const fromSel = cfg.stateSelectors.map((sel) => { const el = document.querySelector(sel); return el ? el.textContent : ''; }).join('|');
        return fromSel || document.body.innerText.replace(/\s+/g, ' ').trim();
      }, CFG);
      if (hash(fp2) !== hash(fp)) advanced += 1;
    }
    if (advanced === 0 && !gatedStuck && handedOffTo === null) flag('P1', 'interaction', `第${s.no}页`, '点击 next 后状态无变化（交互可能坏了）');
    if (clickRebuild !== null) flag('P1', 'click-rebuild', `第${s.no}页 step${clickRebuild}`, '点选答题控件后这一屏被整屏重建（每点一下屏幕闪一次）——同一屏内的作答只就地更新选中状态，换屏才重建（interactive_components.md §3.1）');

    // 边界翻页：推到末态后再点 next，应发出 revealNav:next。
    // 只有「探针真正走到了末态」才有资格判定边界协议——若卡在答题门（gatedStuck），标 gated 而非假报 P1。
    const navSeen = await page.evaluate(() => window.__revealNavSeen || []);
    if (handedOffTo === null && !navSeen.includes('next')) {
      if (gatedStuck) {
        flag('P2', 'boundary-nav', `第${s.no}页`, 'gated—探针卡在答题门未达末态，边界翻页协议未测（需人工或 --interaction-config 补 autofillSelectors）');
      } else if (stepsUsed >= maxSteps) {
        // 步数用尽还没到末态：程序比探针长（21 题 + 问卷），不是边界协议坏了——报 P2，让人调大 maxSteps 或走跳到结束
        flag('P2', 'boundary-nav', `第${s.no}页`, `${maxSteps} 步内未走到末态，边界翻页协议未测（--interaction-config 里加 "maxSteps": N，或程序提供「跳到结束」）`);
      } else {
        flag('P1', 'boundary-nav', `第${s.no}页`, '到边界未发 postMessage{revealNav:"next"}——交互页方向键将翻不动整个 deck');
      }
    }
    results.push({ slide: s.no, mode, advanced, navSeen, gated: gatedStuck, clickRebuild, stepsUsed, maxSteps, handedOffTo,
      handedOffByArrow: handedOffByArrow && navSeen.includes('next') });
  }
  return results;
}

// ===== D. speaker-view notes 分层 + 去 AI 禁忌 =====
async function speakerNotes(browser) {
  // 真实渲染 notes：reveal notes 插件的 speaker-view 解析 aside.notes
  const sv = path.join(deckDir, 'reveal', 'plugin', 'notes', 'speaker-view.html');
  // 在主页面里断言每页 aside.notes 的 ul/li 结构 + 去 AI 禁忌（渲染态兜底）
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  await waitDeck(page);
  const layered = await page.evaluate(() => {
    const out = [];
    document.querySelectorAll('.slides section').forEach((sec, idx) => {
      const a = sec.querySelector('aside.notes');
      if (!a) return;
      const hasList = !!a.querySelector('ul li');
      const hasNested = !!a.querySelector('li ul li');
      out.push({ no: idx + 1, hasList, hasNested, text: a.innerText.replace(/\s+/g, ' ').trim() });
    });
    return out;
  });
  for (const n of layered) {
    if (!n.hasList) flag('P1', 'notes-flat', `第${n.no}页`, 'aside.notes 无 <ul><li> 分层结构（备注塌成纯文本）');
    for (const taboo of CFG.voiceTaboos) {
      if (new RegExp(taboo).test(n.text)) flag('P1', 'voice-taboo', `第${n.no}页 notes`, `命中去 AI 硬禁忌「${taboo}」`);
    }
  }
  await page.close();
  if (!fs.existsSync(sv)) {
    flag('P2', 'speaker-view', 'reveal/plugin/notes/speaker-view.html', '未找到 speaker-view.html，无法在真实演讲者视图复核分层（请确认 notes 插件已内置）');
  }
  return layered;
}

// ===== E. 双屏同步 + 焦点 =====
async function dualScreenAndFocus(browser, slides, ivResults) {
  // 焦点守卫核验：守卫按设计抽进外置 assets/reveal_focus_patch.js（D-④ 单一真源），
  // 不在 index.html 内联。所以核「index.html 引入了该 patch + patch 文件存在 + 含守卫」，
  // 而非 grep index.html 找字面量（那必然误报 P0）。真正的判据是下面的 ArrowRight 行为测试。
  const idxTxt = fs.readFileSync(indexHTML, 'utf8');
  const patchRef = /<script[^>]+src=['"][^'"]*reveal_focus_patch\.js['"]/i.test(idxTxt);
  const patchPath = path.join(deckDir, 'assets', 'reveal_focus_patch.js');
  const patchExists = fs.existsSync(patchPath);
  const guardInline = /self\s*!==\s*window\.top|window\.self\s*!==\s*window\.top|self\s*!==\s*top/.test(idxTxt);
  const guardInPatch = patchExists
    && /self\s*!==\s*window\.top|window\.self\s*!==\s*window\.top|self\s*!==\s*top/.test(fs.readFileSync(patchPath, 'utf8'));
  if (!guardInline && !(patchRef && guardInPatch)) {
    flag('P0', 'focus-guard', patchRef ? 'assets/reveal_focus_patch.js' : 'index.html',
      '缺焦点守卫 self!==window.top（index.html 未内联、外置 patch 也未引入/不含守卫）——演讲者视图预览实例会抢焦点、主放映方向键翻不动');
  }

  // 若边界探针已用右键完成交接，首屏按键只走交互内部步骤也属正常。
  const firstIv = slides.find((s) => s.state === 'iframe');
  if (firstIv && !ivResults.some(result => result.slide === firstIv.no && result.handedOffByArrow)) {
    const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
    await waitDeck(page);
    await page.evaluate((no) => window.Reveal.slide(no - 1), firstIv.no);
    await page.waitForTimeout(600);
    const before = await page.evaluate(() => window.Reveal.getIndices().h);
    await page.keyboard.press('ArrowRight');
    await page.waitForTimeout(500);
    const after = await page.evaluate(() => window.Reveal.getIndices().h);
    if (after <= before) {
      flag('P2', 'focus-nav', `第${firstIv.no}页`, `交互页按右键后主放映索引未前进(${before}→${after})——若交互已在末态则为焦点/边界问题`);
    }
    await page.close();
  }

  // 双屏同步：开两个独立 page 加载同一交互，A 推进 → B 应通过 BroadcastChannel 镜像。
  // 频道名「运行时从 DOM 取」——模板把它写到 body.dataset.syncChannel（不靠源码正则抓字面量，
  // 因为频道名是 DATA.meta.channel||(DECK_ID+"-sync") 运行时构造的，源码里根本没有字面量）。
  const ivFiles = listInteractive();
  if (ivFiles.length === 0) return;
  const url = 'file://' + ivFiles[0];
  const A = await browser.newPage({ viewport: { width: 1192, height: 600 } });
  const B = await browser.newPage({ viewport: { width: 1192, height: 600 } });
  await A.goto(url, { waitUntil: 'networkidle' });
  await B.goto(url, { waitUntil: 'networkidle' });
  await A.waitForTimeout(400); await B.waitForTimeout(400);

  // 运行时读频道名（仅用于报告/确认契约；镜像测试本身不依赖知道频道名）
  const channel = await A.evaluate(() =>
    (document.body && document.body.dataset && document.body.dataset.syncChannel)
    || (window.DECK_STIMULI && window.DECK_STIMULI.meta && window.DECK_STIMULI.meta.channel)
    || null).catch(() => null);
  // 探测 BroadcastChannel 是否可用：不可用则记 P2（该 deck 不支持双屏同步），不假报 P1。
  const bcAvailable = await A.evaluate(() => typeof window.BroadcastChannel === 'function').catch(() => false);
  if (!bcAvailable) {
    flag('P2', 'dual-sync', path.basename(ivFiles[0]), 'BroadcastChannel 不可用（环境不支持）——双屏同步无法验证');
    await A.close(); await B.close();
    return;
  }

  // 环境前置探测：raw BroadcastChannel 能否在「两个独立 page」之间传播。
  // 某些 headless Chromium 把每个顶层 page（尤其 file://）放进不同的 agent cluster，
  // BroadcastChannel 在 page 间根本不互通——此时即便 deck 同步代码完全正确，B 也收不到，
  // 会把环境局限误报成「双屏同步断裂」(REV_γ P0-2 的延伸坑)。所以先发一条裸 ping：
  //   能跨页 → 镜像测试可信，A 推进后 B 不跟 = 真 P1；
  //   不能跨页 → 该 harness 无法承载此信号，记 P2「环境不互通，未能验证」，不假报 P1。
  const probeCh = channel || 'deck-sync';
  await B.evaluate((ch) => { window.__bcProbe = null; const c = new BroadcastChannel(ch); c.onmessage = (e) => { if (e.data && e.data.__rqProbe) window.__bcProbe = 1; }; }, probeCh).catch(() => {});
  await A.evaluate((ch) => { const c = new BroadcastChannel(ch); c.postMessage({ __rqProbe: 1 }); }, probeCh).catch(() => {});
  await A.waitForTimeout(400);
  const bcCrossesPages = await B.evaluate(() => window.__bcProbe === 1).catch(() => false);
  if (!bcCrossesPages) {
    flag('P2', 'dual-sync', channel ? `channel=${channel}` : path.basename(ivFiles[0]),
      'BroadcastChannel 在本 headless 环境的两个独立 page 间不互通（agent-cluster 隔离）——双屏镜像无法在此验证；需有头/同 context iframe 复核');
    await A.close(); await B.close();
    return;
  }

  const snap = (p) => p.evaluate((cfg) => {
    return cfg.stateSelectors.map((s) => { const el = document.querySelector(s); return el ? el.textContent : ''; }).join('|')
      || document.body.innerText.replace(/\s+/g, ' ').trim().slice(0, 200);
  }, CFG);
  const bBefore = await snap(B);
  // A 推进一步（同样要过答题门——先 autofill 必答控件再点 next）
  await A.evaluate(({ sels, next }) => {
    const nx = document.querySelector(next);
    if (nx && (nx.disabled || nx.getAttribute('disabled') !== null)) {
      for (const sel of sels) {
        const cand = Array.from(document.querySelectorAll(sel)).find((el) => {
          const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0
            && !el.classList.contains('sel') && el.getAttribute('aria-checked') !== 'true' && !el.disabled;
        });
        if (cand) { cand.click(); break; }
      }
    }
  }, { sels: CFG.autofillSelectors, next: CFG.nextSelector }).catch(() => {});
  await A.waitForTimeout(200);
  const aNext = await A.$(CFG.nextSelector);
  if (aNext) {
    await aNext.click().catch(() => {});
    await A.waitForTimeout(600);   // 给 BroadcastChannel 传播
    const bAfter = await snap(B);
    if (hash(bAfter) === hash(bBefore)) {
      flag('P1', 'dual-sync', channel ? `channel=${channel}` : path.basename(ivFiles[0]),
        'A 窗口推进后 B 窗口未镜像（双屏同步断裂或 applyingRemote 回环防护误伤）');
    }
  }
  await A.close(); await B.close();
}

// ===== F. 独立打开 =====
async function standalone(browser) {
  const files = listInteractive();
  for (const f of files) {
    const page = await browser.newPage({ viewport: { width: 1192, height: 600 } });
    const name = path.basename(f);
    page.on('console', (m) => { if (m.type() === 'error') { consoleErrors.push(`[standalone:${name}] ${m.text()}`); flag('P1', 'console-error', name, m.text().slice(0, 100)); } });
    page.on('requestfailed', (r) => { failedRequests.push(`[${name}] ${r.url()}`); flag('P0', 'broken-link', name, r.url()); });
    page.on('request', (r) => { if (/^https?:/.test(r.url())) externalRequests.push(`[${name}] ${r.url()}`); });
    await page.goto('file://' + f, { waitUntil: 'networkidle' });
    await page.evaluate(async () => { if (document.fonts && document.fonts.ready) await document.fonts.ready; });
    const ov = await page.evaluate(() => ({
      overY: Math.max(0, document.documentElement.scrollHeight - window.innerHeight),
      overX: Math.max(0, document.documentElement.scrollWidth - window.innerWidth),
    }));
    if (ov.overY > 2 || ov.overX > 2) flag('P1', 'overflow', name, `独立打开溢出 Y +${ov.overY}px X +${ov.overX}px`);
    await page.screenshot({ path: path.join(outDir, `interaction_standalone_${name.replace('.html', '')}.png`) });
    await page.close();
  }
}

// ---------- 报告 ----------
function writeReport(meta) {
  const bySev = (s) => issues.filter((i) => i.sev === s);
  const L = [];
  L.push('# deck render-QA 报告');
  L.push('');
  L.push(`- deck：\`${deckDir}\``);
  L.push(`- phase：${args.phase}（${args.phase === 1 ? '装配后' : '装入后'}）｜ 生成：${new Date().toISOString()}`);
  L.push(`- 总页数：${meta.totalSlides}｜交互页：${meta.interactiveCount}`);
  L.push(`- 问题：P0 ${bySev('P0').length}｜P1 ${bySev('P1').length}｜P2 ${bySev('P2').length}`);
  L.push('');
  for (const iv of meta.interactions) {
    const outcome = iv.handedOffTo === null ? '未观察到主放映翻页' : `已走到末态并交回 → p${iv.handedOffTo}`;
    L.push(`- 交互 p${iv.slide}：${iv.stepsUsed}/${iv.maxSteps} 步 · ${outcome}`);
  }
  if (meta.interactions.length) L.push('');
  for (const sev of ['P0', 'P1', 'P2']) {
    const list = bySev(sev);
    L.push(`## ${sev}（${list.length}）`);
    if (list.length === 0) L.push('- 无。');
    for (const it of list) L.push(`- [${it.area}] ${it.where}：${it.msg}`);
    L.push('');
  }
  if (externalRequests.length) {
    L.push('## 外部请求（应为空——离线纯净）');
    for (const r of externalRequests) L.push(`- ${r}`);
    L.push('');
  }
  fs.writeFileSync(path.join(outDir, 'render_qa_report.md'), L.join('\n'));
  fs.writeFileSync(path.join(outDir, 'render_qa_report.json'),
    JSON.stringify({ meta, issues, consoleErrors, failedRequests, externalRequests }, null, 2));
}

// ---------- main ----------
(async () => {
  offlinePurity();
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  page.on('console', (m) => { if (m.type() === 'error') { consoleErrors.push(`[deck] ${m.text()}`); flag('P1', 'console-error', 'index.html', m.text().slice(0, 100)); } });
  page.on('requestfailed', (r) => { failedRequests.push(r.url()); flag('P0', 'broken-link', 'index.html', r.url()); });
  page.on('request', (r) => { if (/^https?:/.test(r.url())) externalRequests.push(r.url()); });

  await waitDeck(page);
  const slides = await perSlide(page);
  const ivResults = await interactions(page, slides);
  await page.close();

  await standalone(browser);

  if (args.phase >= 2) {
    await speakerNotes(browser);
    await dualScreenAndFocus(browser, slides, ivResults);
  }

  await browser.close();
  writeReport({
    totalSlides: slides.length,
    interactiveCount: slides.filter((s) => s.state === 'iframe').length,
    interactions: ivResults,
  });

  const p0 = issues.filter((i) => i.sev === 'P0').length;
  const p1 = issues.filter((i) => i.sev === 'P1').length;
  console.log(`render-QA done → ${outDir}/render_qa_report.md`);
  console.log(`P0 ${p0} | P1 ${p1} | P2 ${issues.filter((i) => i.sev === 'P2').length}`);
  process.exit(p0 + p1 > 0 ? 1 : 0);   // 有 P0/P1 非 0 退出，便于 audit 机器判停
})().catch((e) => { console.error('render-QA 失败：', e); process.exit(2); });
