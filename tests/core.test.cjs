const test = require('node:test');
const assert = require('node:assert/strict');
const { keywords, rank, byAge, scan, parseNames } = require('../web/core.js');
const snapshot = require('../web/sample.json');

test('Chinese and English ideas yield editable search terms', () => {
  assert.equal(keywords('我想做一个 AI 会议转写工具'), 'AI meeting transcription');
  assert.equal(keywords('I want to build a screen recorder'), 'screen recorder');
  assert.equal(keywords('我想做一个录屏软件'), 'screen recorder');
  assert.ok(keywords('我想做一个古籍拓印工具').includes('古籍拓印'));
});
test('only explicit public repo name syntax is accepted', () => {
  assert.deepEqual(parseNames('A/a, https://github.com/B/b/, A/a'), ['A/a', 'B/b']);
  for (const bad of [
    'A/..',
    'a/b?token=test',
    'https://example.org/app',
    'a/b/c',
    'a/a b/b c/c d/d e/e f/f',
  ]) {
    assert.throws(() => parseNames(bad), /names/);
  }
});
test('a popular single-repo ticket cannot outrank repeated requests across repos', () => {
  const items = [
    ['a/a', 'Offline mode', 1],
    ['b/b', 'Offline use', 2],
    ['c/c', 'Sync', 1000],
  ].map(([repo, title, votes]) => ({ repo, title, votes, state: 'open' }));
  const list = rank([...items, { repo: 'c/c', title: 'Offline mode', state: 'closed', votes: 300 }]);
  assert.equal(list[0].id, 'offline');
  assert.equal(list[0].coverage, 2);
  assert.equal(list[0].votes, 3);
  assert.equal(list[0].closed.length, 1);
});
test('title grouping has multilingual rules and a conservative shared-term fallback', () => {
  const items = ['离线打开', 'Offline use', 'Support Graphviz', 'Graphviz output'].map((title, i) => ({
    repo: 'test/' + i,
    state: 'open',
    votes: 0,
    title,
  }));
  assert.deepEqual(
    rank(items).map((g) => g.id),
    ['offline', 'word-graphviz'],
  );
});
test('the filter counts calendar dates including the snapshot day', () => {
  const items = ['2026-09-01', '2026-09-02', '2026-09-03', '2026-09-04'].map((updated) => ({ updated }));
  assert.deepEqual(byAge(items, '2026-09-03', 2), items.slice(1, 3));
  assert.deepEqual(byAge(items, '2026-09-03', 0), items);
});
const repo = { full_name: 'a/a', stargazers_count: 5, pushed_at: '2026-05-01' };
const issue = {
  repository_url: 'https://api.github.com/repos/a/a',
  number: 2,
  title: 'Offline mode',
  state: 'open',
  updated_at: '2026-05-01',
  comments: 4,
};
test('scan deduplicates repeated results, excludes PRs and keeps closure reasons', async () => {
  const closed = { ...issue, number: 9, state: 'closed', state_reason: 'not_planned' };
  const result = await scan('test', [], async (path, params) => {
    if (path === 'search/repositories') return { items: [repo] };
    assert.match(params.q, /repo:a\/a is:issue/);
    return {
      items: params.q.endsWith('open') ? [issue, { ...issue, number: 7, pull_request: {} }] : [closed],
      total_count: 1,
    };
  });
  assert.equal(result.issues.length, 2);
  assert.equal(result.issues[1].reason, 'not_planned');
});
test('missing closed evidence is visible, failed discovery and aborts propagate', async () => {
  const call = async (path, params) => {
    if (path === 'repos/a/a') return repo;
    if (params.q.endsWith('open')) return { items: [issue], total_count: 1 };
    throw Error('rate');
  };
  const result = await scan('test', ['a/a'], call);
  assert.deepEqual(result.warnings, ['closed']);
  await assert.rejects(
    scan('none', [], async () => ({ items: [] })),
    /empty/,
  );
  await assert.rejects(
    scan('private', ['a/a'], async () => ({ ...repo, private: true })),
    /private/,
  );
  await assert.rejects(
    scan('test', ['a/a'], async (p, q) => {
      if (q.q?.endsWith('closed')) throw new DOMException('Cancelled', 'AbortError');
      return call(p, q);
    }),
    { name: 'AbortError' },
  );
});
test('README example is backed by the checked-in sample', () => {
  const g = rank(snapshot.issues, snapshot.query).find((t) => t.id === 'auto');
  assert.equal(g.coverage, 2);
  assert.equal(g.open.length, 4);
  assert.ok(
    g.closed.some((i) => i.repo === 'FrigadeHQ/yogurt' && i.number === 147 && i.reason === 'completed'),
  );
  assert.equal(new Set(snapshot.issues.map((i) => i.repo + '#' + i.number)).size, snapshot.issues.length);
});
test('the 90-day example retains one open request and both briefs link to the original issues', () => {
  const { readFileSync } = require('node:fs');
  const { join } = require('node:path');
  const sample = byAge(snapshot.issues, snapshot.date, 90);
  assert.equal(sample.length, 53);
  const topic = (rows) => rank(rows, snapshot.query).find((g) => g.id === 'auto');
  const [first, ...others] = topic(sample).open;
  assert.equal(others.length, 0);
  assert.equal(first.repo, 'silverstein/minutes');
  assert.equal(first.number, 867);

  const all = topic(snapshot.issues);
  for (const suffix of ['', '.zh-CN']) {
    const path = join(__dirname, '..', 'examples', 'automatic-recording' + suffix + '.md');
    const brief = readFileSync(path, 'utf8');
    for (const item of [...all.open, ...all.closed]) {
      assert.ok(brief.includes('https://github.com/' + item.repo + '/issues/' + item.number));
    }
  }
});
