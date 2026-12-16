// node test_runtime.mjs [--playwright <directory containing node_modules>] [--single-process]
import assert from 'node:assert/strict';
import { createRequire } from 'node:module';
import { resolve, join } from 'node:path';
import { tmpdir } from 'node:os';
import { mkdtempSync, rmSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { execFileSync } from 'node:child_process';

const argv = process.argv.slice(2);
const pwIndex = argv.indexOf('--playwright');
const pwRoot = pwIndex >= 0 ? argv[pwIndex + 1] : process.env.PLAYWRIGHT_ROOT
  || process.cwd();
const require = createRequire(resolve(pwRoot, 'playwright-loader.cjs'));
const { chromium } = require('playwright');
const work = mkdtempSync(join(tmpdir(), 'paper-deck-runtime-'));
const url = pathToFileURL(join(work, 'index.html'));

async function checkBookend(page, selector) {
  const state = await page.evaluate(selector => {
    const slide = Reveal.getCurrentSlide();
    const style = getComputedStyle(slide);
    // The shared motion layer paints the canvas on .slides, behind transparent sections.
    const canvas = getComputedStyle(slide.parentElement);
    return {
      template: slide.matches(selector),
      visible: slide.querySelector('h1').getBoundingClientRect().width > 0,
      background: style.backgroundColor === 'rgba(0, 0, 0, 0)' ? canvas.backgroundColor : style.backgroundColor,
      canvasImage: canvas.backgroundImage,
      image: style.backgroundImage,
      media: slide.querySelectorAll('canvas, video, img').length,
      chrome: ['.slide-number', '.progress'].map(s => getComputedStyle(document.querySelector(s)).visibility),
    };
  }, selector);
  assert.deepEqual(state, {
    template: true, visible: true, background: 'rgb(255, 255, 255)', image: 'none', canvasImage: 'none', media: 0,
    chrome: ['hidden', 'hidden'],
  });
}

async function atStep(page, id, step) {
  await page.waitForFunction(({ id, step }) => {
    const slide = Reveal.getCurrentSlide();
    return slide.id === id && DeckUI.stepOf(slide) === step;
  }, { id, step });
}

async function tabAt(page, step) {
  await atStep(page, 'example-tabs', step);
  await page.waitForFunction((k) => {
    const slide = Reveal.getCurrentSlide();
    const tabs = [...slide.querySelectorAll('.g-tabs-list > .g-tab')];
    const panels = [...slide.querySelectorAll('.g-panel')];
    const visible = panels.filter(el => {
      const style = getComputedStyle(el);
      return style.visibility === 'visible' && Number(style.opacity) > 0;
    });
    const pill = slide.querySelector('.g-tabs-pill');
    const whiteText = slide.querySelector('.g-tabs-txt');
    if (!pill || !whiteText || pill.getAnimations().length || whiteText.getAnimations().length) return false;
    const base = tabs[k].getBoundingClientRect();
    const clone = whiteText.children[k].getBoundingClientRect();
    const selected = pill.getBoundingClientRect();
    return visible.length === 1 && visible[0] === panels[k]
      && tabs.every((tab, i) => tab.getAttribute('aria-selected') === String(i === k))
      && ['left', 'top', 'right', 'bottom'].every(edge => Math.abs(base[edge] - selected[edge]) < 1.5)
      && Math.abs(base.left - clone.left) < 1 && Math.abs(base.top - clone.top) < 1
      && getComputedStyle(whiteText).clipPath.startsWith('inset(');
  }, step);
}

async function buildAt(page, step) {
  await atStep(page, 'example-build', step);
  await page.waitForFunction((k) => {
    const nodes = [...Reveal.getCurrentSlide().querySelectorAll('[data-build] [data-step]')];
    return nodes.length === 3 && nodes.every(el => {
      const shown = Number(el.dataset.step) <= k;
      return el.classList.contains('is-off') === !shown && Number(getComputedStyle(el).opacity) === Number(shown);
    }) && !nodes[2].hasAttribute('pathLength') && nodes[2].getAttribute('d').match(/M/g).length === 3;
  }, step);
}

async function focusAt(page, step, hot) {
  await atStep(page, 'example-focus', step);
  await page.waitForFunction((name) => {
    const parts = [...Reveal.getCurrentSlide().querySelectorAll('[data-part]')];
    return parts.length === 2 && parts.every(el =>
      el.classList.contains('is-hot') === (name === el.dataset.part)
      && Number(getComputedStyle(el).opacity) === (name && name !== el.dataset.part ? .16 : 1));
  }, hot);
}

async function checkMotion(context, reducedMotion) {
  const page = await context.newPage();
  page.setDefaultTimeout(8000);
  await page.emulateMedia({ reducedMotion });
  const external = [], failed = [], consoleErrors = [], pageErrors = [];
  page.on('request', r => { if (/^(?:https?|wss?):/i.test(r.url())) external.push(r.url()); });
  page.on('requestfailed', r => failed.push(`${r.url()} ${r.failure()?.errorText}`));
  page.on('console', m => { if (m.type() === 'error') consoleErrors.push(m.text()); });
  page.on('pageerror', e => pageErrors.push(e.message));
  try {
    await page.goto(url.href);
    await page.waitForFunction(() => window.Reveal?.isReady() && window.DeckUI);
    await page.evaluate(() => document.fonts.ready);
    assert.equal(await page.evaluate(() => DeckUI.reduced), reducedMotion === 'reduce');

    await checkBookend(page, '.cover.pg-cover');
    await page.keyboard.press('ArrowRight');
    await tabAt(page, 0);
    assert.equal(await page.locator('.slide-number').evaluate(el => getComputedStyle(el).visibility), 'visible');
    await page.keyboard.press('ArrowRight');
    await tabAt(page, 1);
    await page.keyboard.press('ArrowRight');
    await tabAt(page, 2);
    await page.keyboard.press('ArrowLeft');
    await tabAt(page, 1);
    await page.locator('#example-tabs .g-tabs-list > .g-tab').nth(0).click();
    await tabAt(page, 0);
    if (reducedMotion === 'no-preference') {
      await page.keyboard.press('ArrowRight');
      await page.waitForFunction(() =>
        Reveal.getCurrentSlide().querySelector('.g-tabs-pill').getAnimations().some(a => a.playState === 'running'));
      await page.keyboard.press('ArrowRight');
      await tabAt(page, 2);
    } else {
      await page.keyboard.press('ArrowRight');
      await page.keyboard.press('ArrowRight');
      await tabAt(page, 2);
    }

    await page.keyboard.press('ArrowRight');
    await buildAt(page, 0);
    await page.keyboard.press('ArrowRight');
    await buildAt(page, 1);
    await page.keyboard.press('ArrowRight');
    await buildAt(page, 2);
    await page.keyboard.press('ArrowLeft');
    await buildAt(page, 1);
    await page.keyboard.press('ArrowRight');
    await buildAt(page, 2);

    await page.keyboard.press('ArrowRight');
    await focusAt(page, 0, null);
    await page.keyboard.press('ArrowRight');
    await focusAt(page, 1, 'a');
    await page.keyboard.press('ArrowRight');
    await focusAt(page, 2, 'b');

    await page.keyboard.press('ArrowRight');
    await atStep(page, 'example-fields', 0);
    const [question, method, conclusion] = await page.locator(
      '#example-fields dd, #example-fields .g-conclusion .d',
    ).evaluateAll(items => items.map(item => item.getBoundingClientRect().left));
    assert.ok(Math.abs(question - conclusion) < .01 && Math.abs(question - method) < .01);

    await page.keyboard.press('ArrowRight');
    for (let step = 0; step < 3; step++) {
      await atStep(page, 'example-steps', step);
      assert.equal(await page.locator('#example-steps .g-vsteps .on > .n').textContent(), String(step + 1));
      await page.keyboard.press('ArrowRight');
    }

    await atStep(page, 'example-slider', 0);
    await page.locator('#example-range').fill('68');
    await page.waitForFunction(() => {
      const readout = document.querySelector('#example-slider number-flow');
      return typeof readout.update === 'function' && readout.value === 68;
    });
    if (reducedMotion === 'reduce') {
      assert.equal(await page.locator('#example-slider number-flow').evaluate(el => el.animated), false);
    }
    await page.locator('#example-range').blur();
    await page.keyboard.press('ArrowRight');
    await atStep(page, 'example-chart', 0);
    await page.waitForFunction(() => document.querySelector('#example-chart [data-interval]'));
    await page.keyboard.press('ArrowRight');
    await page.waitForFunction(() => Reveal.getIndices().h === 8 && !document.querySelector('#example-chart .dc'));

    await checkBookend(page, '.closing');

    // The model names come from markup, including a third state and a persistent common node.
    await page.evaluate(() => {
      const svg = document.querySelector('#example-focus svg');
      const ns = 'http://www.w3.org/2000/svg';
      svg.dataset.modelSwitch = 'base middle final';
      for (const name of ['base', 'middle', 'final']) {
        const part = document.createElementNS(ns, 'path');
        part.dataset.model = name;
        svg.append(part);
      }
      Reveal.slide(3, 0, -1);
    });
    for (const [step, active] of ['base', 'middle', 'final'].entries()) {
      await atStep(page, 'example-focus', step);
      await page.waitForFunction(name => {
        const svg = document.querySelector('#example-focus svg');
        return svg.dataset.active === name && [...svg.querySelectorAll('[data-model]')].every(el =>
          Number(getComputedStyle(el).opacity) === Number(el.dataset.model === name));
      }, active);
      if (step < 2) await page.keyboard.press('ArrowRight');
    }

    assert.deepEqual(external, [], 'External requests from file://');
    assert.deepEqual(failed, [], 'Failed resource loads');
    assert.deepEqual(consoleErrors, [], 'Console errors');
    assert.deepEqual(pageErrors, [], 'Uncaught page errors');
    console.log(`${reducedMotion}: tabs, build, focus, fields, steps, NumberFlow, chart and model passed (HTTP(S)/WS requests 0; failed resources 0; console errors 0; pageerrors 0)`);
  } finally {
    await page.close();
  }
}

async function checkPreviews(context) {
  const page = await context.newPage();
  page.setDefaultTimeout(8000);
  try {
    await page.goto(new URL('?receiver&postMessageEvents=true', url).href);
    await page.waitForFunction(() => window.Reveal?.isReady());
    const current = await page.evaluate(async () => {
      const times = [];
      await new Promise(resolve => {
        function frame(now) {
          times.push(now);
          if (times.length < 5) requestAnimationFrame(frame);
          else resolve();
        }
        requestAnimationFrame(frame);
      });
      return { role: DECK_ROLE, reduced: DeckUI.reduced, gaps: times.slice(1).map((t, i) => t - times[i]) };
    });
    assert.equal(current.role, 'current');
    assert.equal(current.reduced, false);
    assert.ok(current.gaps.every(gap => gap > 30), String(current.gaps));

    await page.goto(new URL('?receiver&postMessage=true', url).href);
    await page.waitForFunction(() => window.Reveal?.isReady());
    const upcoming = await page.evaluate(() => ({
      role: DECK_ROLE, reduced: DeckUI.reduced,
      transition: getComputedStyle(Reveal.getCurrentSlide()).transitionDuration,
    }));
    assert.deepEqual(upcoming, { role: 'upcoming', reduced: true, transition: '0s' });
    await page.evaluate(() => {
      window.dispatchEvent(new MessageEvent('message', {
        data: JSON.stringify({ method: 'setState', args: [{ indexh: 1, indexv: 0, indexf: -1 }] }),
      }));
      window.dispatchEvent(new MessageEvent('message', {
        data: JSON.stringify({ method: 'setState', args: [{ indexh: 2, indexv: 0, indexf: -1 }] }),
      }));
    });
    assert.equal(await page.evaluate(() => Reveal.getIndices().h), 0);
    await page.waitForFunction(() => Reveal.getIndices().h === 2);
    console.log('speaker previews: current uses 30 fps scheduling; upcoming coalesces navigation and stays static');
  } finally {
    await page.close();
  }
}

const browser = await chromium.launch({ args: argv.includes('--single-process') ? ['--single-process'] : [] });
try {
  execFileSync('python3', [fileURLToPath(new URL('./assemble.py', import.meta.url)), work],
               { stdio: 'inherit' });
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  await checkMotion(context, 'no-preference');
  await checkMotion(context, 'reduce');
  await checkPreviews(context);
} finally {
  await browser.close();
  rmSync(work, { recursive: true, force: true });
}
