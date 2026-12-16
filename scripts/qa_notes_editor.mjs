// qa_notes_editor.mjs — 验「演讲者视图讲稿可编辑层」（assets/deck_notes_editor.js）真的能用：
//   开演讲者视图 → 状态位注入、面板可编辑（无工具条） → 打字（含空格）写回主窗口 aside、主放映不翻页、localStorage 有记录
//   → 刷新主窗口仍套回 → 重开演讲者视图显示改后讲稿 + 徽标 → ⌘/Ctrl+S 导出 md（28 段、含改动）→ ⌘/Ctrl+⇧R 恢复本页回原稿。
// 用法：node qa_notes_editor.mjs <deck目录> [chromium|webkit] --playwright <playwright 解析根>
import { createRequire } from 'module'; import path from 'path'; import fs from 'fs';
const argv = process.argv.slice(2); let pwRoot = null; const pos = [];
for (let i = 0; i < argv.length; i++) { if (argv[i] === '--playwright') pwRoot = argv[++i]; else pos.push(argv[i]); }
const deck = path.resolve(pos[0]), engine = pos[1] || 'chromium';
const require = createRequire(pwRoot ? path.join(path.resolve(pwRoot), 'package.json') : path.join(deck, 'package.json'));
let pw; try { pw = require('playwright'); } catch (e) { console.error('playwright 未找到：用 --playwright 指定含 node_modules/playwright 的目录'); process.exit(2); }
const browser = await pw[engine].launch(); const ctx = await browser.newContext({ viewport:{width:1280,height:720}, acceptDownloads: true });
const page = await ctx.newPage(); const errors=[]; page.on('pageerror', e => errors.push('main: '+e.message));
const url = 'file://' + path.join(deck,'index.html');
await page.goto(url); await page.waitForFunction(() => window.Reveal && window.Reveal.isReady());
await page.evaluate(() => Reveal.slide(15)); await page.waitForTimeout(400);
const before = await page.evaluate(() => document.querySelectorAll('.slides > section')[15].querySelector('aside.notes').innerHTML);
// 1. open speaker view
const [popup] = await Promise.all([ ctx.waitForEvent('page'), page.keyboard.press('s') ]);
popup.on('pageerror', e => errors.push('popup: '+e.message));
await popup.waitForLoadState(); await popup.setViewportSize({ width: 1400, height: 800 });
await popup.waitForSelector('#dne-status', { state: 'attached', timeout: 15000 }); await popup.waitForTimeout(1500);
const editable = await popup.$eval('.speaker-controls-notes .value', v => v.getAttribute('contenteditable'));
console.log('1 status slot injected (no toolbar), contenteditable =', editable);
// 2. type at the end of the last bullet (includes a space — must NOT page the deck)
await popup.click('.speaker-controls-notes .value li:last-child');
await popup.evaluate(() => { const li = document.querySelector('.speaker-controls-notes .value li:last-child'); const r = document.createRange(); r.selectNodeContents(li); r.collapse(false); const s = window.getSelection(); s.removeAllRanges(); s.addRange(r); });
await popup.keyboard.type(' 测试 追加', { delay: 30 }); await popup.waitForTimeout(900);
const after = await page.evaluate(() => document.querySelectorAll('.slides > section')[15].querySelector('aside.notes').innerHTML);
const idx = await page.evaluate(() => Reveal.getIndices().h);
const stored = await page.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('deckNotesEdits:' + document.querySelector('[data-deck-id]').getAttribute('data-deck-id')) || '{}')));
console.log('2 aside updated =', after.includes('测试 追加'), '| deck still at', idx + 1, '| stored keys', JSON.stringify(stored), '| status:', await popup.$eval('#dne-status', s => s.textContent));
// 3. reload main → edit persists
await popup.close(); await page.reload(); await page.waitForFunction(() => window.Reveal && window.Reveal.isReady());
const persisted = await page.evaluate(() => document.querySelectorAll('.slides > section')[15].querySelector('aside.notes').innerHTML.includes('测试 追加'));
console.log('3 persisted after reload =', persisted);
// 4. reopen speaker view: shows edited notes + badge; export md
await page.evaluate(() => Reveal.slide(15)); await page.waitForTimeout(300);
const [popup2] = await Promise.all([ ctx.waitForEvent('page'), page.keyboard.press('s') ]);
await popup2.waitForLoadState(); await popup2.waitForSelector('#dne-status', { state: 'attached', timeout: 15000 }); await popup2.waitForTimeout(1500);
const shown = await popup2.$eval('.speaker-controls-notes .value', v => v.innerText.includes('测试 追加'));
const badge = await popup2.$eval('#dne-status', s => s.textContent);
const bar = await popup2.$('#dne-bar'); console.log('   no toolbar =', bar === null);
const [dl] = await Promise.all([ popup2.waitForEvent('download', { timeout: 15000 }), (async () => { await popup2.click('.speaker-controls-notes .value li:last-child'); await popup2.keyboard.press('Control+s'); })() ]);
const p = await dl.path(); const md = fs.readFileSync(p, 'utf8');
console.log('4 speaker shows edit =', shown, '| badge:', badge, '| download:', dl.suggestedFilename(), '| md has ## 16 & edit =', md.includes('## 16 ·') && md.includes('测试 追加'), '| sections in md =', (md.match(/^## /gm)||[]).length);
// 5. reset page
popup2.on('dialog', d => d.accept());
await popup2.click('.speaker-controls-notes .value li:last-child'); await popup2.keyboard.press('Control+Shift+r'); await popup2.waitForTimeout(600);
const restored = await page.evaluate(() => document.querySelectorAll('.slides > section')[15].querySelector('aside.notes').innerHTML);
const storedAfter = await page.evaluate(() => Object.keys(JSON.parse(localStorage.getItem('deckNotesEdits:' + document.querySelector('[data-deck-id]').getAttribute('data-deck-id')) || '{}')).length);
console.log('5 restored to original =', restored === before, '| stored keys after reset =', storedAfter);
console.log('errors:', errors.length ? errors : 'none');
const ok = editable === 'true' && after.includes('测试 追加') && idx === 15 && persisted && shown && md.includes('测试 追加') && restored === before && storedAfter === 0 && !errors.length;
console.log(ok ? 'PASS' : 'FAIL'); process.exitCode = ok ? 0 : 1;
await browser.close();
