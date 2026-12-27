'use strict';
const { chromium } = require('playwright-core');
const assert = require('node:assert/strict');
const { existsSync } = require('node:fs');
const { join } = require('node:path');
const [url, version] = process.argv.slice(2);
(async () => {
  const exe =
    process.env.GAPTRAIL_BROWSER ||
    [
      'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
      'C:/Program Files/Google/Chrome/Application/chrome.exe',
      '/usr/bin/chromium',
      '/usr/bin/google-chrome',
      '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    ].find(existsSync);
  const b = await chromium.launch({ executablePath: exe, headless: true, chromiumSandbox: true });
  try {
    const p = await b.newPage({
      locale: 'zh-CN',
      viewport: { width: 1366, height: 840 },
      reducedMotion: 'reduce',
    });
    const errors = [];
    p.on('pageerror', (e) => errors.push(e.message));
    await p.goto(url);
    await p.locator('#request').fill('Draft must survive');
    await p.click('#checkStudio');
    await p.waitForSelector('#finishCheck');
    assert.equal(await p.locator('#upgradeStudio').count(), 0);
    await p.click('#finishCheck');
    // A concurrent check can return "checking" until another window finishes.
    const endpoint = '**/api/studio-update';
    const busy = (route) => route.fulfill({ json: { phase: 'checking', current: '0.0.1' } });
    await p.route(endpoint, busy, { times: 1 });
    await p.click('#checkStudio');
    await p.waitForSelector('#finishCheck', { timeout: 5000 });
    await p.click('#finishCheck');
    await p.route(endpoint, busy, { times: 1 });
    await p.click('#checkStudio');
    await p.click('#dismiss');
    await p.waitForTimeout(950);
    assert.equal(await p.isVisible('#modal'), false);
    assert.equal(await p.inputValue('#request'), 'Draft must survive');
    await p.fill('#request', '');
    await p.click('#checkStudio');
    await p.waitForSelector('#upgradeStudio');
    const capture = async (name) => {
      assert.equal(await p.evaluate(() => document.documentElement.scrollWidth - innerWidth), 0);
      if (process.env.STUDIO_SHOTS)
        await p.screenshot({ path: join(process.env.STUDIO_SHOTS, name + '.png') });
    };
    assert.match(await p.innerText('#updatePanel'), /一键升级/);
    await capture('update');
    await p.setViewportSize({ width: 375, height: 812 });
    await capture('update-mobile');
    await p.setViewportSize({ width: 1366, height: 840 });
    await p.click('#upgradeStudio');
    await p.waitForURL((next) => next.origin !== new URL(url).origin, { timeout: 85000 });
    await p.waitForSelector('#checkStudio');
    assert.equal(new URL(p.url()).hostname, '127.0.0.1');
    assert.equal(await p.locator('meta[name=studio-version]').getAttribute('content'), version);
    await p.click('.rail a[href="#home"]');
    await p.waitForSelector('.project');
    assert.match(await p.innerText('main'), /Example/);
    assert.deepEqual(errors, []);
    console.log('Verified update UI, draft protection, automatic switch and migrated project.');
  } finally {
    await b.close();
  }
})().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
