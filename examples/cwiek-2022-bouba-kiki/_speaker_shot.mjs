// Standalone: open the REAL reveal speaker view and screenshot layered notes.
// Run: PLAYWRIGHT_BROWSERS_PATH=~/Library/Caches/ms-playwright node _speaker_shot.mjs
import path from 'path';
import { pathToFileURL } from 'url';
import { createRequire } from 'module';
const require = createRequire('/Users/bo/Documents/Claude Code/Skills/Enhancement/paper-deck-reveal/01_working/swatch_preview/package.json');
const { chromium } = require('playwright');

const deck = '/Users/bo/Documents/Claude Code/Skills/Enhancement/paper-deck-reveal/repo/examples/cwiek-2022-bouba-kiki';
const idxURL = pathToFileURL(path.join(deck, 'index.html')).href;
const outDir = path.join(deck, '_render_qa_p2');
const targets = [
  { idx: 14, name: 'speaker_p15_nested' },   // page 15: nested bullets
  { idx: 11, name: 'speaker_p12_increment' },// page 12: increment last-bullet
  { idx: 17, name: 'speaker_p18_increment' },// page 18: increment
];

const browser = await chromium.launch({ headless: true });
const ctx = await browser.newContext({ viewport: { width: 1440, height: 860 } });
const main = await ctx.newPage();
await main.goto(idxURL, { waitUntil: 'load' });
await main.waitForFunction(() => window.Reveal && Reveal.isReady && Reveal.isReady());

// open the real speaker view popup via the notes plugin
const popupP = ctx.waitForEvent('page', { timeout: 15000 });
await main.evaluate(() => {
  const p = Reveal.getPlugin && Reveal.getPlugin('notes');
  if (p && p.open) p.open();
});
let popup;
try { popup = await popupP; } catch (e) { console.log('popup did not open via plugin, trying key S'); }
if (!popup) {
  const popupP2 = ctx.waitForEvent('page', { timeout: 15000 });
  await main.keyboard.press('S');
  popup = await popupP2;
}
await popup.waitForLoadState('load');
await popup.waitForTimeout(2500); // handshake

const results = [];
for (const t of targets) {
  await main.evaluate((i) => Reveal.slide(i, 0), t.idx);
  await main.waitForTimeout(1600); // let notes plugin push state to speaker view
  // read what the speaker view is showing in its notes pane
  const info = await popup.evaluate(() => {
    const v = document.querySelector('.speaker-controls-notes .value');
    return {
      html: v ? v.innerHTML.slice(0, 400) : null,
      liCount: v ? v.querySelectorAll('li').length : 0,
      nestedLi: v ? v.querySelectorAll('li ul li').length : 0,
      text: v ? v.innerText.replace(/\s+/g, ' ').trim().slice(0, 220) : null,
      connStatus: (document.querySelector('#connection-status') || {}).textContent || '',
    };
  });
  const file = path.join(outDir, t.name + '.png');
  await popup.screenshot({ path: file, fullPage: false });
  results.push({ ...t, ...info, file });
}
console.log(JSON.stringify(results, null, 2));
await browser.close();
