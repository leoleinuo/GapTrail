// A fresh browser context per scenario. Only the in-memory document is served.
'use strict';
const { chromium } = require('playwright-core');
const fs = require('node:fs');
const { join } = require('node:path');

function browserPath() {
  const possible = [
    process.env.GAPTRAIL_BROWSER,
    ...['PROGRAMFILES(X86)', 'PROGRAMFILES', 'LOCALAPPDATA'].flatMap((k) =>
      ['Microsoft/Edge/Application/msedge.exe', 'Google/Chrome/Application/chrome.exe'].map(
        (file) => process.env[k] && join(process.env[k], file),
      ),
    ),
    '/usr/bin/google-chrome',
    '/usr/bin/chromium',
    '/usr/bin/chromium-browser',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
  ];
  return possible.find((p) => p && fs.existsSync(p));
}
// A small opt-in set of document checks, not a full accessibility audit.
async function checkDocument(page) {
  const problem = await page.evaluate(() => {
    if (!document.documentElement.lang.trim()) return 'Missing html lang';
    if (!document.title.trim()) return 'Missing document title';
    if (document.querySelector('img:not([alt])')) return 'Missing image alt attribute';
    const fields = document.querySelectorAll(
      'input:not([type]),input[type="text"],input[type="number"],select,textarea',
    );
    for (const el of fields) {
      if (!el.getClientRects().length) continue;
      const named =
        [...(el.labels || [])].some((label) => label.textContent.trim()) ||
        el.getAttribute('aria-label')?.trim() ||
        el
          .getAttribute('aria-labelledby')
          ?.split(/\s+/)
          .some((id) => document.getElementById(id)?.textContent.trim());
      if (!named) return 'Missing label on ' + el.tagName + (el.id ? ' #' + el.id : '');
    }
    return '';
  });
  if (problem) throw Error(problem);
}

async function execute(page, input) {
  for (const raw of input.split(/\r\n?|\n/)) {
    if (!raw.trim()) continue;
    const [, op, selector, value] = raw.trim().match(/^(\S+)\s+(\S+)(?:\s+(.*))?$/);
    const loc = page.locator('css=' + selector);
    try {
      if (op === 'fill') await loc.fill(value);
      else if (op === 'click') await loc.click();
      else if (op === 'press') await loc.press(value);
      else if (op === 'visible') await loc.waitFor({ state: 'visible' });
      else {
        let actual;
        for (let n = 0; n <= 10; n++) {
          if (op === 'count') actual = String(await loc.count());
          else if (op === 'value') actual = await loc.inputValue();
          else {
            await loc.waitFor({ state: 'visible' });
            actual = (await loc.innerText()).trim();
          }
          if (op === 'text' ? actual.includes(value) : actual === value) break;
          if (n === 10) throw Error('Received ' + JSON.stringify(actual).slice(0, 140));
          await new Promise((resolve) => setTimeout(resolve, 55));
        }
      }
    } catch (e) {
      throw Error(raw.trim() + ' → ' + e.message.split('\n')[0]);
    }
  }
}

// After recording the specified outcome, try the same action with a blank
// numeric field. Skip controls that have disappeared after a page transition.
async function checkUsability(page, steps) {
  const firstHeading = page.locator('h1').first();
  if (!(await firstHeading.isVisible()) || !(await firstHeading.innerText()).trim())
    throw Error('Add a visible h1 with the product title');
  const assertNumbers = async () => {
    if (/\b(?:NaN|[+-]?Infinity)\b/.test(await page.locator('body').innerText()))
      throw Error('Invalid number shown. Validate blank and non-finite numeric input.');
  };
  await assertNumbers();
  const click = steps.match(/^click\s+(\S+)$/m);
  const field = page.locator('input[type=number]:visible:enabled:not([readonly])').first();
  if (!click || !(await field.isVisible())) return;
  const action = page.locator('css=' + click[1]);
  if (!(await action.isVisible()) || !(await action.isEnabled())) return;
  await field.fill('');
  if (await action.isEnabled()) await action.click();
  await assertNumbers();
}

async function run(spec) {
  const executablePath = browserPath();
  if (!executablePath) throw Error('No browser found. Install Edge or Chrome, or set GAPTRAIL_BROWSER.');
  const browser = await chromium.launch({ executablePath, headless: true, chromiumSandbox: true });
  const out = [];
  try {
    for (const width of spec.policy.widths) {
      for (let passNo = 1; passNo <= spec.policy.repeat; passNo++) {
        for (const item of spec.cases) {
          const start = Date.now();
          const context = await browser.newContext({
            viewport: { width, height: width <= 480 ? 844 : 900 },
            acceptDownloads: false,
            serviceWorkers: 'block',
            offline: true,
            reducedMotion: 'reduce',
          });
          const page = await context.newPage();
          context.on('page', (extra) => {
            if (extra !== page) extra.close().catch(() => {});
          });
          const errors = [];
          page.setDefaultTimeout(1800);
          page.on('pageerror', (e) => errors.push(e.message));
          const entry = 'https://product.test/';
          let sent = false;
          await context.route('**/*', (route) => {
            if (sent || route.request().url() !== entry) return route.abort();
            sent = true;
            return route.fulfill({
              status: 200,
              contentType: 'text/html; charset=utf-8',
              body: spec.source,
              headers: {
                'Content-Security-Policy':
                  "default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; form-action 'none'; base-uri 'none'; object-src 'none'",
              },
            });
          });
          const row = { id: item.id, width, passNo, ok: false, error: '' };
          try {
            await page.goto(entry, { waitUntil: 'load', timeout: 3500 });
            await execute(page, item.steps);
            if (spec.policy.accessibility) await checkDocument(page);
            if (page.url().split('#')[0] !== entry) throw Error('Unexpected navigation');
            const overflow = await page.evaluate(
              () => document.documentElement.scrollWidth - window.innerWidth,
            );
            if (overflow > 1) throw Error('Horizontal overflow: ' + overflow + 'px');
            if (errors.length) throw Error('JavaScript: ' + errors[0]);
            if (spec.policy.observations) {
              row.observation = await page.evaluate(() =>
                document.body.innerText.replace(/\s+/g, ' ').slice(0, 420),
              );
            }
            if (spec.policy.usability) await checkUsability(page, item.steps);
            if (errors.length) throw Error('JavaScript: ' + errors[0]);
            row.ok = true;
          } catch (err) {
            row.error = err.message.slice(0, 520);
            if (!out.some((r) => r.image)) {
              try {
                row.image = (await page.screenshot({ type: 'jpeg', quality: 74, timeout: 1800 })).toString(
                  'base64',
                );
              } catch {}
            }
          } finally {
            await context.close();
          }
          row.ms = Date.now() - start;
          out.push(row);
        }
      }
    }
    return out;
  } finally {
    await browser.close();
  }
}
async function main() {
  if (process.argv.includes('--check')) {
    if (!browserPath()) throw Error('Install Edge or Chrome, or set GAPTRAIL_BROWSER.');
    console.log('Browser available');
    return;
  }
  let raw = '';
  process.stdin.setEncoding('utf8');
  for await (const part of process.stdin) raw += part;
  process.stdout.write(JSON.stringify(await run(JSON.parse(raw))));
}
main().catch((e) => {
  console.error(e.message);
  process.exitCode = 1;
});
