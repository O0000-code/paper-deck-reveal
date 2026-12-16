// Browser half of css_collision.py. The Python entry point sends candidate rules on stdin.
import fs from 'node:fs';
import path from 'node:path';
import { pathToFileURL } from 'node:url';
import { loadChromium } from './check_cli.mjs';

const [, , input, playwright] = process.argv;
let browser;
try {
  const index = path.resolve(input);
  const rules = JSON.parse(fs.readFileSync(0, 'utf8'));
  browser = await loadChromium(playwright, path.dirname(index)).launch();
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  await page.goto(pathToFileURL(index).href);
  await page.waitForFunction(() => window.Reveal?.isReady());
  await page.evaluate(() => Reveal.configure({ transition: 'none' }));
  const hits = await page.evaluate(rules => {
    // Preserve escapes and attribute selectors. Match the originating element of a pseudo-element.
    const tokens = /\\.|\[(?:\\.|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|[^\]"'\\])*\]|::[-\w]+(?:\((?:[^()]|\([^()]*\))*\))?|:(?:before|after|first-line|first-letter)\b(?![-\w])/gi;
    const queries = rules.map(({ selector, groups }) => ({
      selector: selector.replace(tokens, part => part[0] === ':' ? '' : part) || '*',
      active: groups.every(group => {
        if (group.startsWith('@media ')) return matchMedia(group.slice(7)).matches;
        if (group.startsWith('@supports ')) return CSS.supports(group.slice(10));
        return true;
      }),
    }));
    const results = rules.map(() => []);
    const slides = [...document.querySelectorAll('.reveal .slides > section')];
    if (!slides.length) throw new Error('没有找到任何幻灯页');
    for (const [h, section] of slides.entries()) {
      const children = [...section.querySelectorAll(':scope > section')];
      for (const [v, slide] of (children.length ? children : [section]).entries()) {
        Reveal.slide(h, v);
        const label = children.length ? (h + 1) + '.' + (v + 1) : String(h + 1);
        for (const [i, query] of queries.entries()) {
          if (!query.active) continue;
          let matches;
          try {
            matches = document.querySelectorAll(query.selector);
          } catch (error) {
            if (error.name !== 'SyntaxError') throw error;
            continue;  // A selector Chromium doesn't support cannot style this deck.
          }
          for (const el of matches) {
            if (!slide.contains(el) || el.closest('aside.notes')) continue;
            const identity = el.id ? '#' + el.id : '';
            const classes = [...el.classList].map(name => '.' + name).join('');
            const edit = el.dataset.editId ? ' [data-edit-id="' + el.dataset.editId + '"]' : '';
            const content = el.textContent.replace(/\s+/g, ' ').trim().slice(0, 45);
            results[i].push({ page: label, element: el.localName + identity + classes + edit
              + (content ? ' 「' + content + '」' : '') });
          }
        }
      }
    }
    return results;
  }, rules);
  console.log(JSON.stringify(hits));
} catch (error) {
  console.error('CSS 撞名检查失败：' + String(error.message).split('\n')[0]);
  process.exitCode = 2;
} finally {
  if (browser) await browser.close();
}
