// export_pdf.mjs — 成片 → PDF（一页一幻灯，矢量、文字可选中），给不看 HTML 的人（导师、存档）。
// 不用 reveal 自带的 ?print-pdf：它按打印媒体重排，本主题的绝对定位 / fill-y 版式会全部挤到页角（案例 C：28 页全错位）。
// 做法：按放映视图（emulateMedia screen，1280×720）逐页 page.pdf，再合并；与投影逐像素一致，交互页出的是它的开始屏。
// 用法：node export_pdf.mjs --deck <deck目录> --out <输出.pdf> [--playwright <含 node_modules/playwright 的目录>]
//       合并优先用 pdfunite（poppler）；没有则退回 pdf-lib（若 playwright 目录下装了它）；都没有则保留逐页 PDF 目录并报路径。
import { createRequire } from 'module'; import path from 'path'; import fs from 'fs'; import os from 'os'; import { execFileSync, spawnSync } from 'child_process';
const argv = process.argv.slice(2); const a = {};
for (let i = 0; i < argv.length; i += 1) { const k = argv[i]; if (k.startsWith('--')) a[k.slice(2)] = argv[i + 1] && !argv[i + 1].startsWith('--') ? argv[++i] : true; }
if (!a.deck || !a.out) { console.error('usage: node export_pdf.mjs --deck <dir> --out <file.pdf> [--playwright <root>]'); process.exit(2); }
const require = createRequire(a.playwright ? path.join(path.resolve(a.playwright), 'package.json') : import.meta.url);
const { chromium } = require('playwright');
const deck = path.resolve(a.deck), outPdf = path.resolve(a.out); const outdir = fs.mkdtempSync(path.join(os.tmpdir(), 'deckpdf-'));
const browser = await chromium.launch(); const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
await page.emulateMedia({ media: 'screen' });
await page.goto('file://' + path.join(deck, 'index.html')); await page.waitForFunction(() => window.Reveal && window.Reveal.isReady());
await page.evaluate(() => document.fonts.ready);
await page.addStyleTag({ content: '.reveal .controls, .reveal .progress{ display:none !important } .reveal .slides section{ transition:none !important }' });   // 页码保留
const n = await page.evaluate(() => Reveal.getTotalSlides());
for (let i = 0; i < n; i += 1) {
  await page.evaluate((k) => Reveal.slide(k), i); await page.waitForTimeout(700);
  await page.pdf({ path: path.join(outdir, `s${String(i + 1).padStart(3, '0')}.pdf`), width: '1280px', height: '720px', printBackground: true, margin: { top: 0, right: 0, bottom: 0, left: 0 }, pageRanges: '1' });
}
await browser.close();
const parts = fs.readdirSync(outdir).filter((f) => f.endsWith('.pdf')).sort().map((f) => path.join(outdir, f));
if (spawnSync('pdfunite', ['-v']).error === undefined) {
  execFileSync('pdfunite', [...parts, outPdf]); fs.rmSync(outdir, { recursive: true, force: true });
} else {
  let merged = false;
  try { const { PDFDocument } = require('pdf-lib'); const doc = await PDFDocument.create();
    for (const f of parts) { const src = await PDFDocument.load(fs.readFileSync(f)); const [pg] = await doc.copyPages(src, [0]); doc.addPage(pg); }
    fs.writeFileSync(outPdf, await doc.save()); fs.rmSync(outdir, { recursive: true, force: true }); merged = true; } catch (e) { /* no pdf-lib */ }
  if (!merged) { console.error(`没有 pdfunite（brew install poppler）也没有 pdf-lib：逐页 PDF 留在 ${outdir}，自行合并`); process.exit(1); }
}
console.log('pdf', outPdf, 'pages', n);
