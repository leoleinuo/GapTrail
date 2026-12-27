const { chromium } = require('playwright-core');
const { spawn } = require('node:child_process');
const assert = require('node:assert/strict');
const { mkdtempSync, existsSync } = require('node:fs');
const { tmpdir } = require('node:os');
const { join, resolve } = require('node:path');
const { createInterface } = require('node:readline');

async function main() {
  const root = resolve(__dirname, '..');
  const folder = mkdtempSync(join(tmpdir(), 'gaptrail-suite-'));
  const cp = spawn(
    process.env.PYTHON || 'python',
    ['-u', 'tests/fixture_studio.py', '--no-open', '--data', folder],
    {
      cwd: root,
      windowsHide: true,
    },
  );
  const exe =
    process.env.GAPTRAIL_BROWSER ||
    [
      'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
      'C:/Program Files/Google/Chrome/Application/chrome.exe',
      '/usr/bin/chromium',
      '/usr/bin/google-chrome',
      '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    ].find(existsSync);
  let b, p;
  cp.stderr.on('data', (s) => {
    if (!String(s).includes('HTTP/1.1')) process.stderr.write(s);
  });
  const errs = [];
  try {
    let url;
    for await (const line of createInterface({ input: cp.stdout })) {
      url = line.match(/http:\/\/127\.0\.0\.1:\d+\//)?.[0];
      if (url) break;
    }
    assert.ok(url, 'Studio exited before reporting its local address');
    console.log('Studio', url);
    b = await chromium.launch({ executablePath: exe, headless: true, chromiumSandbox: true });
    p = await b.newPage({
      locale: 'zh-CN',
      viewport: { width: 1440, height: 1024 },
      reducedMotion: 'reduce',
      acceptDownloads: true,
    });
    p.setDefaultTimeout(12000);
    p.on('console', (m) => {
      if (m.type() === 'error') console.log(m.text().slice(0, 140));
    });
    p.on('pageerror', (e) => errs.push(e.message));
    p.on('dialog', (d) => d.accept('Rollback to first release'));
    const click = async (id) => {
      await p.locator('#' + id).click();
      await p.locator('#busy').waitFor({ state: 'hidden', timeout: 130000 });
    };
    const wait = async (id) => p.locator('#' + id).waitFor({ state: 'visible' });
    const fill = (id, s) => p.locator('#' + id).fill(s);
    const capture = async (name) => {
      if (process.env.STUDIO_SHOTS)
        await p.screenshot({
          path: join(process.env.STUDIO_SHOTS, name + '.png'),
          style: '#toast { visibility:hidden; }',
        });
      const overflow = await p.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      assert.equal(overflow, 0, name);
    };
    await p.goto(url);
    await wait('request');
    await p.waitForFunction(() => document.querySelector('#engine')?.value === 'ollama');
    await p.locator('[data-example]').first().click();
    await p.locator('#request').blur();
    await capture('automatic');
    await click('lang');
    await p.waitForFunction(() => document.querySelector('#engine')?.value === 'ollama');
    await p.locator('[data-example]').first().click();
    await p.locator('#request').blur();
    await capture('automatic-en');
    await click('lang');
    await p.waitForFunction(() => document.querySelector('#engine')?.value === 'ollama');
    await p.setViewportSize({ width: 375, height: 812 });
    await capture('automatic-mobile');
    await p.setViewportSize({ width: 1440, height: 1024 });
    // Only the model responses are synthetic. Run, repair, review and download via the real API.
    await fill('request', 'Create a click counter with an Add button');
    await click('make');
    await wait('stopJob');
    await p.reload();
    await p.locator('#getProduct').waitFor({ timeout: 110000 });
    assert.match(await p.innerText('.autoPage'), /1 次修复/);
    assert.match(await p.innerText('.autoPage'), /4\/4/);
    await click('seeProduct');
    const frame = p.frameLocator('#autoPreview');
    await frame.locator('#inc').click();
    assert.equal(await frame.locator('#number').innerText(), '1');
    await click('dismiss');
    await p.locator('#receipt summary').first().click();
    assert.match(await p.innerText('#receipt'), /R1/);
    for (const id of ['getProduct', 'getBundle']) {
      const [f] = await Promise.all([p.waitForEvent('download'), click(id)]);
      await f.saveAs(join(folder, f.suggestedFilename()));
    }
    await p.setViewportSize({ width: 375, height: 812 });
    await capture('delivery-mobile');
    await p.setViewportSize({ width: 1440, height: 1024 });
    console.log('Automated browser repair, review, preview and downloads passed');
    await p.goto(url + '#new');
    await wait('create');
    await capture('new');
    const version = require('../package.json').version;
    assert.ok((await p.locator('.rail .status').innerText()).includes('v' + version));
    await click('lang');
    await capture('new-en');
    await click('lang');
    const unauth = await p.request.get(url + 'api/overview');
    assert.equal(unauth.status(), 403);
    const key = await p.locator('meta[name="studio-key"]').getAttribute('content');
    const badOrigin = await p.request.post(url + 'api/projects', {
      headers: { 'X-Studio-Key': key, Origin: 'https://example.org' },
      data: {},
    });
    assert.equal(badOrigin.status(), 403);
    await p.setViewportSize({ width: 375, height: 812 });
    await capture('mobile');
    await p.setViewportSize({ width: 1440, height: 1024 });
    await p.locator('[data-kind="estimate"]').click();
    await click('create');
    await wait('addReq');
    await capture('requirements');
    // Simulate a computer with no installed model. The form must remain usable.
    await p.route('**/api/models', (route) => route.fulfill({ json: { models: [] } }), { times: 1 });
    await click('assistant');
    assert.match(await p.innerText('#toast'), /Ollama/);
    assert.equal(await p.locator('#modal').isVisible(), false);
    console.log('Created project', p.url());
    await click('advance');
    await wait('owner');
    await fill('owner', 'QA');
    await fill('budget', '10');
    await click('advance');
    assert.ok(await p.locator('#owner').isVisible());
    await fill('budget', '1000');
    await click('advance');
    await wait('flow');
    await click('advance');
    await wait('src');
    const original = await p.inputValue('#src');
    assert.ok(original.includes('Math.ceil(h/d)'));
    const submit = async (src, notes) => {
      await fill('src', src);
      await fill('notes', notes);
      for (const c of await p.locator('.task').all()) await c.check();
      await click('advance');
      await wait('runTests');
      await click('runTests');
    };
    await submit(original.replace('Math.ceil', 'Math.floor'), 'Exercise a rounding defect');
    await wait('src');
    await capture('defect');
    assert.match(await p.innerText('#form'), /Received/);
    console.log('Automatic rejection with screenshot');
    await submit(original, 'Round partial days upward');
    await wait('trial');
    await p.frameLocator('#trial').locator('#calc').click();
    assert.equal(await p.frameLocator('#trial').locator('#days').innerText(), '4');
    await capture('trial');
    await fill('detail', 'Add a label in the heading to make the estimate clear.');
    await p.locator('#bug summary').first().click();
    await fill('regression', 'text h1 ETA');
    await click('reject');
    await wait('src');
    const fixed = original.replace('<h1>', '<h1>ETA · ');
    await submit(fixed, 'Add the ETA label');
    await wait('trial');
    await p.frameLocator('#trial').locator('#calc').click();
    await capture('verified');
    assert.match(await p.textContent('#form'), /8\/8/);
    await fill('detail', 'Verified the label and 4-day calculation.');
    await click('accept');
    await wait('version');
    await fill('rollback', 'Stop distribution on incorrect totals.');
    await click('release');
    await wait('feedback');
    await capture('live');
    const dl = p.waitForEvent('download');
    await p.locator('[data-zip]').first().click();
    await (await dl).saveAs(join(folder, 'release.zip'));
    console.log('Released after UX rejection and regression', join(folder, 'release.zip'));
    await p.reload();
    await wait('feedback');
    await fill('detail', 'Check a new price point.');
    await fill('actual', '12');
    await fill('outcome', '4 of 5');
    await click('feedback');
    await wait('addReq');
    assert.match(await p.innerText('#form'), /1200 \/ 1000/);
    await p.locator('a[href="#methods"]').first().click();
    await wait('repeat');
    await fill('widths', '375, 768, 1366');
    await p.locator('#accessibility').check();
    await fill('note', 'Exercise tablet layouts and document checks');
    await click('applyMethod');
    await capture('methods');
    await p.goto(url + 'research');
    await p.locator('#researchApp').click();
    await wait('request');
    assert.match(await p.inputValue('#request'), /调研摘录|Unverified research/);
    await fill('request', '');
    await p.goto(url + 'research');
    await p.locator('#copy + button').click();
    await wait('create');
    await wait('clearSeed');
    await click('create');
    await wait('addReq');
    assert.ok((await p.locator('.proof').textContent()).includes('https://github.com/'));
    await p.locator('a[href="#home"]').first().click();
    await p.locator('.project').first().waitFor();
    await capture('portfolio');
    await click('lang');
    await capture('portfolio-en');
    await p.locator('a[href="#new"].primary').click();
    await wait('create');
    await p.locator('[data-kind="custom"]').click();
    await fill('name', 'Decision log');
    await fill('idea', 'Show current status');
    await click('create');
    await wait('req0');
    // A proposed model result only fills the editor after explicit approval.
    await p.route('**/api/models', (route) => route.fulfill({ json: { models: ['fixture'] } }), { times: 1 });
    await p.route(
      '**/api/p/*',
      async (route) => {
        assert.equal(route.request().postDataJSON().action, 'suggest');
        await route.fulfill({
          json: {
            actor: 'Trial reviewer',
            goal: 'Record decisions',
            metric: 'One click',
            scope: 'Single device',
            cases: [{ title: 'Save a decision' }],
          },
        });
      },
      { times: 1 },
    );
    await click('assistant');
    await click('draftNow');
    await wait('useDraft');
    assert.equal(await p.inputValue('#actor'), '');
    await click('useDraft');
    assert.equal(await p.inputValue('#actor'), 'Trial reviewer');
    const persisted = await p.request.get(url + 'api/' + p.url().split('#')[1], {
      headers: { 'X-Studio-Key': key },
    });
    const saved = await persisted.json();
    assert.equal(saved.stage, 0);
    assert.equal(saved.fields.requirements.actor, '');
    for (const k of ['actor', 'goal', 'metric', 'scope', 'req0']) await fill(k, 'Criterion ' + k);
    await click('advance');
    await wait('owner');
    for (const k of ['owner', 'reason', 'risk']) await fill(k, 'Reviewed ' + k);
    await click('advance');
    await wait('flow');
    for (const k of ['flow', 'model', 'errors', 'task0']) await fill(k, 'Design ' + k);
    await fill('steps0', 'click #save\nequals #status Ready');
    await click('advance');
    await wait('src');
    await p.locator('#file').setInputFiles({
      name: 'index.html',
      mimeType: 'text/html',
      buffer: Buffer.from(
        '<main><button id="save" onclick="document.querySelector(\'#status\').textContent=\'Ready\'">Save</button><p id="status">Pending</p></main>',
      ),
    });
    await p.waitForFunction(() => document.querySelector('#src').value.includes('Pending'));
    await submit(await p.inputValue('#src'), 'Implement decision status');
    await wait('src');
    assert.match(await p.innerText('#form'), /Missing html lang/);
    await submit(
      '<html lang="en"><title>Decision log</title>' + (await p.inputValue('#src')) + '</html>',
      'Add document language and title',
    );
    await wait('trial');
    assert.match(await p.textContent('#form'), /3\/3/);
    console.log('Custom HTML import passed');

    assert.deepEqual(errs, []);
    console.log('Full user journey passed');
  } catch (e) {
    if (p) {
      console.error('Problems', errs, (await p.locator('body').innerText()).slice(0, 2000));
      if (process.env.STUDIO_SHOTS)
        await p.screenshot({ path: join(process.env.STUDIO_SHOTS, 'failure.png') });
    }
    throw e;
  } finally {
    if (b) await b.close();
    cp.kill();
  }
}
main().catch((e) => {
  console.error(e);
  process.exitCode = 1;
});
