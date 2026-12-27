'use strict';
const $ = (id) => document.getElementById(id);
const esc = (v) =>
  String(v ?? '').replace(
    /[&<>"']/g,
    (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c],
  );
const secret = document.querySelector('meta[name=studio-key]').content;
let lang = localStorage.getItem('studio.lang') || (navigator.language.startsWith('zh') ? 'zh' : 'en');
const t = (zh, en) => (lang === 'zh' ? zh : en);
let overview,
  p,
  view,
  screen,
  group = 'inbox',
  dirty = false,
  noticeTimer,
  lastPath = '',
  lookup = null;
const names = () => [
  t('需求定义', 'Requirements'),
  t('方案决策', 'Solution'),
  t('交互与设计', 'Design'),
  t('开发与修复', 'Development'),
  t('自动化测试', 'Testing'),
  t('体验验收', 'User review'),
  t('打包交付', 'Release'),
  t('运营与反馈', 'Feedback'),
];
const descriptions = () => [
  t(
    '说清楚为谁解决什么问题，写下可验证的验收条件。',
    'Define the user, the problem and observable acceptance criteria.',
  ),
  t(
    '比较实现路径，评估工期和成本，记录选择依据。',
    'Compare options, estimate cost and record the decision.',
  ),
  t(
    '把每条需求拆成任务和可重复的浏览器检查。',
    'Connect each requirement to a task and executable browser checks.',
  ),
  t(
    '实现功能，预览实际运行效果，逐项确认开发任务。',
    'Implement the product, preview the build and confirm the tasks.',
  ),
  t(
    '用独立的浏览器环境检查每条需求，失败时返回开发。',
    'Test each requirement in fresh browser contexts. Failures return to development.',
  ),
  t(
    '亲自试用这个构建，复核修复，决定是否可以交付。',
    'Try this exact build and verify repairs before accepting it.',
  ),
  t(
    '记录发布说明、监测指标和回退步骤，归档当前构建。',
    'Record release notes, monitoring and rollback instructions.',
  ),
  t(
    '下载已验证的版本，记录实际反馈或回退到之前的版本。',
    'Download verified builds, record field feedback or restore an earlier release.',
  ),
];
const ids = ['requirements', 'plan', 'design', 'build', 'test', 'experience', 'release', 'live'];
const actions = () => ({
  create: t('创建项目', 'Created'),
  save: t('保存草稿', 'Saved'),
  advance: t('阶段确认', 'Approved'),
  reopen: t('重新打开', 'Reopened'),
  passed: t('测试通过', 'Tests passed'),
  failed: t('测试失败', 'Tests failed'),
  defect: t('登记缺陷', 'Defect logged'),
  reject: t('体验退回', 'Review rejected'),
  accept: t('体验通过', 'Review accepted'),
  release: t('完成交付', 'Released'),
  rollback: t('回退版本', 'Restored'),
  feedback: t('开始新迭代', 'New iteration'),
});
const glyphs = {
  update: 'M3 11a9 9 0 0 1 15-6l3 3m0-6v6h-6M21 13a9 9 0 0 1-15 6l-3-3m0 6v-6h6',
  grid: 'M3 3h7v7H3zM14 3h7v7h-7zM3 14h7v7H3zM14 14h7v7h-7z',
  scan: 'M18 10a8 8 0 1 1-16 0 8 8 0 1 1 16 0M16 16l6 6',
  gear: 'M4 5h5m4 0h7M4 12h10m4 0h2M4 19h3m4 0h9M9 3v4h4V3zm5 7v4h4v-4zM7 17v4h4v-4z',
  add: 'M12 4v16M4 12h16',
  go: 'M4 12h16m-6-6 6 6-6 6',
  back: 'M20 12H4m6-6-6 6 6 6',
  tick: 'M4 13l5 5L20 6',
  down: 'M12 3v12m-5-5 5 5 5-5M3 16v5h18v-5',
  run: 'M6 3l15 9-15 9Z',
  menu: 'M3 5h18M3 12h18M3 19h18',
  file: 'M4 3h11l5 5v13H4zM14 3v6h6M8 13h8M8 17h6',
  code: 'M8 6l-6 6 6 6m8-12 6 6-6 6m-2-15-4 18',
  inbox: 'M3 5h18v13H9l-5 4V5M8 10h8M8 14h4',
  estimate: 'M4 2h16v20H4zM7 6h10M8 11h.1m4 0h.1m4 0h.1M8 16h.1m4 0h.1m4 0h.1',
  books: 'M3 4h7v16H3zM13 4h5l3 15-5 1z',
  alert: 'M12 3 2 21h20ZM12 9v5m0 3v.1',
};
const icon = (k) =>
  '<svg aria-hidden="true" viewBox="0 0 24 24" class="ico"><path d="' + glyphs[k] + '"/></svg>';
const btn = (id, label, style = '', symbol = '') =>
  '<button type="button" id="' +
  id +
  '" class="' +
  style +
  '">' +
  (symbol ? icon(symbol) : '') +
  esc(label) +
  '</button>';
const input = (id, label, value = '', hint = '', type = 'text') =>
  '<label>' +
  esc(label) +
  '<input id="' +
  id +
  '" type="' +
  type +
  '" value="' +
  esc(value) +
  '" placeholder="' +
  esc(hint) +
  '" ' +
  (type === 'number' ? 'min="0" step="any"' : '') +
  '></label>';
const area = (id, label, value = '', rows = 3, hint = '', cls = '') =>
  '<label>' +
  esc(label) +
  '<textarea class="' +
  cls +
  '" id="' +
  id +
  '" rows="' +
  rows +
  '" spellcheck="false" placeholder="' +
  esc(hint) +
  '">' +
  esc(value) +
  '</textarea></label>';
const fact = (a, b) => '<div class="fact"><span>' + esc(a) + '</span><b>' + esc(b) + '</b></div>';
const badge = (a, c = '') => '<span class="pill ' + c + '">' + esc(a) + '</span>';
const cap = (a) => '<span class="cap">' + esc(a) + '</span>';
const note = (s, c = '') => '<div class="notebox ' + c + '">' + esc(s) + '</div>';
const val = (id) => $(id)?.value.trim() || '';
const date = (v) =>
  new Date(v).toLocaleString(lang === 'zh' ? 'zh-CN' : 'en-GB', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
const bind = (id, fn) => {
  if ($(id)) $(id).onclick = fn;
};
const applied = () => p.issues.filter((d) => d.state !== 'closed');
const lastRun = () =>
  p.stage === 7
    ? p.runs.find((r) => r.build === p.releases.find((v) => v.version === p.active)?.build)
    : p.runs.at(-1);
const ruler = (stage) =>
  '<div class="ruler">' +
  Array.from(
    { length: 8 },
    (_, i) => '<i class="' + (i < stage ? 'ok' : i === stage ? 'here' : '') + '"></i>',
  ).join('') +
  '</div>';
function toast(s) {
  clearTimeout(noticeTimer);
  $('toast').hidden = false;
  $('toast').textContent = s;
  noticeTimer = setTimeout(() => ($('toast').hidden = true), 5200);
}
function modal(title, body, large = false) {
  $('modalHead').textContent = title;
  $('inside').innerHTML = body;
  $('modal').className = large ? 'large' : '';
  if (!$('modal').open) $('modal').showModal();
}
bind('dismiss', () => $('modal').close());
$('modal').onclose = () => {
  $('inside').innerHTML = '';
};
const errors = () => ({
  upgrading: t('升级进行中，请让其他窗口完成更新。', 'An update is in progress in another window.'),
  update_busy: t(
    '还有任务或测试在运行，请等它完成后再升级。',
    'A job or test is active. Try again after it finishes.',
  ),
  update_expired: t('更新信息已过期，请重新检查。', 'The offer has expired. Check for updates again.'),
  idea: t('请写下产品需求，最多 4000 字。', 'Describe the outcome in up to 4,000 characters.'),
  unavailable: t(
    '未检测到可用模型，请检查本机服务或客户端。',
    'No model available. Check the local service or client.',
  ),
  credential: t(
    '可能包含密钥或凭据，已拦截。请移除敏感信息。',
    'Potential credentials detected. Remove sensitive data before retrying.',
  ),
  external: t('请先确认客户端的服务商。', 'Confirm provider access first.'),
  inference: t(
    '模型未完成本次请求，请核对服务是否可用后继续。',
    'Inference could not finish. Check the selected service and resume.',
  ),
  output: t(
    '模型返回的内容不完整，未交付。可以重试此阶段。',
    'The response was incomplete. Resume to retry this stage.',
  ),
  repair_limit: t(
    '已达到自动修复上限，未交付。查看检查证据，继续可再修复一次。',
    'Repair limit reached. Review the evidence, then resume for one more attempt.',
  ),
  job_busy: t(
    '本机正在执行其他任务。请稍后重试。',
    'Another job is running on this computer. Try again after it finishes.',
  ),
  inactive: t('任务已结束，请刷新。', 'This job already ended. Refresh the page.'),
  interrupted: t('本次执行中断，已保存完成的步骤。', 'Interrupted. Completed stages are saved.'),
  ollama: t(
    '未连接本地模型。请启动 Ollama 并准备本地模型，或直接编辑和导出工作包。',
    'No local model. Start Ollama with an installed model, or edit manually and export your workspace.',
  ),
  proposal: t(
    '模型返回的草稿结构或步骤无效，已保留原始内容。',
    'The proposal was invalid. Your content is unchanged.',
  ),
  budget: t(
    '预计成本超出预算，请调整方案、投入或预算。',
    'Estimate exceeds budget. Revise the plan or budget.',
  ),
  stage: t('当前阶段不允许此操作，请刷新。', 'This action is unavailable at this stage. Refresh the page.'),
  steps: t('检查步骤格式有误，展开步骤说明查看可用命令。', 'Invalid steps. Expand the command reference.'),
  assertions: t('每组步骤都需要至少一条结果断言。', 'Every scenario needs at least one assertion.'),
  duplicate: t('请给每个验收条件一个不同的描述。', 'Each acceptance criterion must be unique.'),
  capacity: t('工时需大于零，每日投入不能超过 24 小时。', 'Use positive hours and daily capacity up to 24.'),
  completed: t('请先确认全部开发任务。', 'Confirm all development tasks first.'),
  unchanged: t(
    '仍是产生缺陷的版本。先修改实现，再提交复测。',
    'This build still matches a failed version. Make a repair before retesting.',
  ),
  runner: t(
    '浏览器未启动或测试超时。检查 Node、Edge 或 Chrome，并执行 npm ci。',
    'Runner missing or timed out. Check Node, Edge or Chrome, and run npm ci.',
  ),
  busy: t('有一组测试正在运行，请稍后重试。', 'Another test run is active. Try again shortly.'),
  conflict: t(
    '项目已被其他窗口更新。先复制未保存内容，再刷新。',
    'Changed in another tab. Copy unsaved work and reload.',
  ),
  version: t('请填写未使用的版本，例如 1.0.0。', 'Enter an unused version, e.g. 1.0.0.'),
  widths: t(
    '设定 2–4 个不同宽度，包含手机与桌面，范围 320–1920。',
    'Use 2–4 unique widths (320–1920) including phone and desktop.',
  ),
  retained: t('已构建的验收条件必须保留编号。', 'Keep previously built criteria in place.'),
  actual: t('实际工时需为非负数。', 'Enter nonnegative hours.'),
  cases: t('请设置 1 至 16 个验收条件。', 'Define 1–16 acceptance criteria.'),
  key: t('服务已重启，请刷新。', 'Service restarted. Reload the page.'),
  source: t(
    '需要一份包含 HTML 结构的单文件源码，最多 35 万字符。',
    'Supply a single HTML document under 350,000 characters.',
  ),
  owner: t('请指定本次交付负责人。', 'Enter a delivery owner.'),
  criteria: t('请补充可验证的验收条件。', 'Fill in acceptance criteria.'),
  reviewer: t('请填写验收人。', 'Enter a reviewer.'),
  notes: t('请写下本次变更或修复内容。', 'Describe the changes or repairs.'),
  detail: t('请记录体验结果或复现步骤。', 'Record a review outcome or reproduction steps.'),
  task: t('每个验收条件都需要一项开发任务。', 'Add a task to each requirement.'),
  missing: t('找不到该记录。', 'Record not found.'),
  network: t('本地服务不可用，请重新启动。', 'Studio is offline. Restart the local server.'),
  invalid: t('请检查输入格式。', 'Check the input format.'),
});
async function api(path, data, binary = false) {
  const headers = { 'X-Studio-Key': secret };
  if (data) headers['Content-Type'] = 'application/json';
  const r = await fetch('/api/' + path, {
    method: data ? 'POST' : 'GET',
    headers,
    body: data ? JSON.stringify(data) : undefined,
  });
  if (!r.ok) {
    const key = (await r.json()).error;
    const label = $(key)?.closest('label')?.firstChild?.textContent;
    throw Error(errors()[key] || t('请检查必填项 · ', 'Check required value · ') + (label || key));
  }
  return binary ? r.blob() : r.json();
}
async function guard(fn, message = '') {
  if (!$('busy').hidden) return;
  $('progress').textContent = message || t('正在处理…', 'Working…');
  $('busy').hidden = false;
  try {
    await fn();
  } catch (err) {
    toast(err instanceof TypeError ? errors().network : err.message);
  } finally {
    $('busy').hidden = true;
  }
}
async function act(action, data = {}) {
  await guard(
    async () => {
      p = await api('p/' + p.id, { revision: p.revision, action, data });
      dirty = false;
      screen = p.stage;
      overview = await api('overview');
      render();
      if (action !== 'save') window.scrollTo(0, 0);
      toast(
        action === 'test'
          ? lastRun().ok
            ? t('全部检查通过，等待体验验收。', 'All checks passed. Ready for review.')
            : t(
                '测试未通过，已登记缺陷并退回开发。',
                'Tests failed. Defects logged and returned to development.',
              )
          : actions()[action],
      );
    },
    action === 'test' ? t('正在启动浏览器并逐项验收…', 'Running isolated browser tests…') : '',
  );
}
function download(tag = '') {
  guard(async () => {
    const blob = await api('p/' + p.id + (tag ? '/release/' + tag : '/package'), null, true);
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = 'GapTrail-' + p.id.slice(0, 6) + '-' + (tag || 'workspace') + '.zip';
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1200);
  });
}
function href(section) {
  return '#' + section;
}
function confirmed() {
  return !dirty || confirm(t('放弃未保存的修改？', 'Discard unsaved changes?'));
}
async function route() {
  if (!confirmed()) {
    history.replaceState(null, '', lastPath || '#auto');
    return;
  }
  guard(async () => {
    dirty = false;
    overview = await api('overview');
    const dest = location.hash.slice(1);
    p = null;
    job = null;
    stopping = false;
    clearTimeout(autoTimer);
    if (/^job\/[a-f0-9]{16}$/.test(dest)) {
      job = await api('jobs/' + dest.slice(4));
      view = 'job';
    } else if (!dest || dest === 'auto') {
      view = 'auto';
    } else if (/^p\/[a-f0-9]{16}$/.test(dest)) {
      p = await api(dest);
      screen = p.stage;
      view = 'project';
    } else {
      view = dest === 'methods' ? 'methods' : dest === 'new' ? 'new' : 'home';
      group = sessionStorage.getItem('gaptrail-research') ? 'custom' : 'inbox';
    }
    if (view === 'methods' && overview.methods[0].watch) {
      lookup = await api('updates', { automatic: true });
    }
    render();
    if (overview.upgrade && !updateInFlight) await observeUpdate(overview.upgrade);
    lastPath = location.hash;
    window.scrollTo(0, 0);
  });
}
window.addEventListener('hashchange', route);
window.addEventListener('beforeunload', (e) => {
  if (dirty) {
    e.preventDefault();
    e.returnValue = '';
  }
});
function shell(content) {
  const nav = (dest, id, tit, selected = false) =>
    '<a href="' + dest + '" class="nav ' + (selected ? 'selected' : '') + '">' + icon(id) + tit + '</a>';
  const items = p
    ? names()
        .map(
          (name, i) =>
            '<button data-stage="' +
            i +
            '" class="step ' +
            (i < p.stage ? 'done ' : '') +
            (i === screen ? 'selected' : '') +
            '" ' +
            (i > p.stage ? 'disabled' : '') +
            '><span class="num">' +
            (i < p.stage ? icon('tick') : i + 1) +
            '</span>' +
            name +
            '</button>',
        )
        .join('')
    : '';
  const links =
    nav('#auto', 'run', t('AI 自动交付', 'AI delivery'), view === 'auto' || view === 'job') +
    nav('#home', 'grid', t('项目空间', 'Projects'), view === 'home') +
    nav('/research', 'scan', t('创意侦察', 'Research')) +
    nav('#methods', 'gear', t('研发方法', 'Methods'), view === 'methods');
  const title =
    view === 'auto' || view === 'job'
      ? t('自动交付', 'AI delivery')
      : p
        ? esc(p.name)
        : view === 'methods'
          ? t('研发方法', 'Methods')
          : view === 'new'
            ? t('新建项目', 'New project')
            : t('全部项目', 'All projects');
  return (
    '<div class="shell"><aside class="rail" id="rail"><a class="brand" href="#auto"><svg viewBox="0 0 40 32" fill="none" stroke="currentColor" stroke-width="4.5" stroke-linejoin="round"><path d="M2 28 16 4l5 8m-7 16L27 5l11 22H24"/></svg>GapTrail<span>Studio</span></a>' +
    btn('closeNav', t('收起菜单', 'Close menu'), 'mobile quiet', 'back') +
    links +
    '<hr><div class="k">' +
    (p ? t('交付流程', 'Delivery') : t('工作区', 'Workspace')) +
    '</div>' +
    (items ||
      nav('#new', 'add', t('手动工作流', 'Guided workflow'), view === 'new') +
        (overview.jobs || [])
          .slice(0, 4)
          .map((x) => nav('#job/' + x.id, 'file', esc(x.name.slice(0, 26)), job?.id === x.id))
          .join('') +
        overview.projects
          .slice(0, 4)
          .map((x) => nav('#p/' + x.id, 'file', esc(x.name)))
          .join('')) +
    '<div class="spacer"></div>' +
    btn('checkStudio', t('检查更新', 'Check for updates'), 'nav', 'update') +
    '<div class="status">' +
    t('本地服务', 'Local service') +
    ' · v' +
    esc(document.querySelector('meta[name=studio-version]').content) +
    '</div></aside><div><header class="line"><div class="row">' +
    btn('openNav', '', 'mobile quiet', 'menu') +
    '<span class="desk">Studio &nbsp; /</span> ' +
    title +
    '</div><div class="tools">' +
    (p ? btn('export', t('导出工作包', 'Export workspace'), 'desk', 'down') : '') +
    btn('help', t('指南', 'Guide'), 'quiet', 'books') +
    btn('lang', t('EN', '中文'), 'quiet') +
    '</div></header><main>' +
    content +
    '</main></div></div>'
  );
}
const ridge =
  '<svg class="ridge" aria-hidden="true" viewBox="0 0 530 200">' +
  Array.from(
    { length: 30 },
    (_, z) =>
      '<path d="M0 ' +
      (150 + z * 2) +
      ' Q 55 165 110 ' +
      (112 + z * 3) +
      ' T 215 ' +
      (100 + z * 3) +
      ' T ' +
      (346 - z * 2) +
      ' ' +
      (64 + z * 2) +
      ' T 545 ' +
      (88 + z * 3) +
      '" fill="none" stroke="#ff994f" opacity="' +
      (0.75 - z * 0.019) +
      '"/>',
  ).join('') +
  '</svg>';
function home() {
  const stats = [
    overview.projects.length,
    overview.projects.filter((r) => r.stage === 5).length,
    overview.projects.reduce((s, r) => s + r.pending, 0),
    overview.projects.reduce((s, r) => s + r.released, 0),
  ];
  return (
    '<div class="stack"><div class="card hero">' +
    ridge +
    '<div><div class="k hot">GAPTRAIL / DELIVERY</div><h1>' +
    t('研发工作台', 'Delivery workspace') +
    '</h1><p>' +
    t(
      '从用户需求开始，追踪每项改动的验证结果。',
      'Follow a user need from a first draft to a verified build.',
    ) +
    '</p><div class="row"><a class="btn primary" href="#new">' +
    icon('add') +
    t('新建项目', 'New project') +
    '</a><a href="/research" class="btn">' +
    icon('scan') +
    t('从调研开始', 'Start with research') +
    '</a></div></div></div><div class="four">' +
    [
      t('手动项目', 'Guided projects'),
      t('待体验', 'In review'),
      t('待验证缺陷', 'Open defects'),
      t('交付版本', 'Releases'),
    ]
      .map((x, i) => '<div class="card"><p>' + x + '</p><div class="stat">' + stats[i] + '</div></div>')
      .join('') +
    '</div>' +
    recentJobs() +
    (stats[0]
      ? '<h2>' +
        t('我的项目', 'My projects') +
        '</h2><div class="two">' +
        overview.projects
          .map(
            (x) =>
              '<a class="project" href="#p/' +
              x.id +
              '"><div class="line"><h3>' +
              esc(x.name) +
              '</h3>' +
              badge(names()[x.stage], x.stage === 7 ? 'good' : '') +
              '</div>' +
              ruler(x.stage) +
              '<div class="line"><small>' +
              t('迭代 ', 'Cycle ') +
              x.cycle +
              ' · ' +
              date(x.updated) +
              '</small>' +
              (x.pending
                ? badge(x.pending + t(' 个待验证', ' pending'), 'bad')
                : x.active
                  ? badge('v' + x.active, 'good')
                  : icon('go')) +
              '</div></a>',
          )
          .join('') +
        '</div>'
      : note(
          t(
            '创建第一个项目，或从 GitHub 调研挑选一个真实问题。',
            'Create a first project or pick a real issue in Research.',
          ),
        )) +
    '</div>'
  );
}
function seed() {
  return JSON.parse(sessionStorage.getItem('gaptrail-research') || 'null');
}
const templates = () => ({
  inbox: [
    t('反馈收集台', 'Feedback inbox'),
    t('录入、校验、处理三条路径', 'Capture, validate and resolve feedback'),
    'inbox',
    t(
      '收集试用者遇到的问题，并跟进每一条反馈。',
      'Capture feedback during a product trial and resolve it in one place.',
    ),
  ],
  estimate: [
    t('工期估算器', 'Delivery estimator'),
    t('估算天数、成本与输入校验', 'Estimate days and cost with input validation'),
    'estimate',
    t(
      '输入工时、每日投入和单价，估算工期和成本。',
      'Calculate required days and labor cost from hours, capacity and rate.',
    ),
  ],
  custom: [
    t('自定义产品', 'Custom product'),
    t('编写或导入单文件 HTML', 'Write or import a single HTML file'),
    'code',
    '',
  ],
});
function createView() {
  const from = seed(),
    tmp = templates()[group];
  return (
    '<div class="stack"><div class="card hero">' +
    ridge +
    '<div><div class="k hot">GAPTRAIL / STUDIO</div><h1>' +
    t('你想交付什么产品？', 'What will you ship?') +
    '</h1><p>' +
    t(
      '选一个能运行的起点，从需求一路验证到交付。',
      'Start with a working example and verify it through release.',
    ) +
    '</p></div></div><div class="cols"><div class="card stack"><h2>' +
    t('选择起点', 'Starting point') +
    '</h2><div class="three">' +
    Object.entries(templates())
      .map(
        ([k, r]) =>
          '<button type="button" class="tile" data-kind="' +
          k +
          '" aria-pressed="' +
          (group === k) +
          '">' +
          icon(r[2]) +
          '<strong>' +
          r[0] +
          '</strong><span>' +
          r[1] +
          '</span></button>',
      )
      .join('') +
    '</div>' +
    (from
      ? '<div class="block"><div class="line">' +
        badge(t('已带入调研简报', 'Research attached'), 'good') +
        btn('clearSeed', t('移除', 'Remove'), 'quiet') +
        '</div><details><summary>' +
        esc(from.idea) +
        '</summary><pre class="proof">' +
        esc(from.brief) +
        '</pre></details></div>'
      : '') +
    input(
      'name',
      t('项目名称', 'Project name'),
      (from?.idea || (group === 'custom' ? '' : tmp[0])).slice(0, 90),
      t('例如，团队反馈工具', 'e.g. Team feedback'),
    ) +
    area(
      'idea',
      t('产品目标', 'Product idea'),
      from?.idea || tmp[3],
      3,
      t('谁遇到了什么问题？', 'Who needs what?'),
    ) +
    '<div class="line"><a class="btn quiet" href="/research">' +
    icon('scan') +
    t('从调研带入', 'Bring in research') +
    '</a>' +
    btn('create', t('创建并定义需求', 'Create project'), 'primary', 'go') +
    '</div></div>' +
    '<aside class="card stack"><div class="line"><h3>' +
    t('交付路径', 'Delivery path') +
    '</h3>' +
    cap('v' + overview.methods[0].version) +
    '</div>' +
    names()
      .map((n, i) => '<div class="row"><span class="num">' + (i + 1) + '</span>' + n + '</div>')
      .join('') +
    '<div class="rule"></div><small>' +
    t(
      '本地项目 · 草稿需本人确认。模板提供起始代码，自定义项目需编写或导入实现。',
      'Local workspace. Review all suggestions. Custom apps need your own code or an import.',
    ) +
    '</small></aside></div></div>'
  );
}
const annotation = () =>
  '<details class="block"><summary>' +
  t('浏览器测试步骤怎么写？', 'How to write browser steps') +
  '</summary><p>' +
  t(
    '每行一条。使用无空格的 CSS 选择器。测试从新页面开始，每组至少一条断言，最多 25 行。',
    'One command per line with a single-token CSS selector. Each scenario starts fresh. Include an assertion, up to 25 lines.',
  ) +
  '</p><pre>fill #name Ada\nclick #save\ntext #list Ada\ncount .item 1\nvisible #status\nequals #status OK\nvalue #name Ada\npress #name Enter</pre><p>' +
  t(
    'text 检查包含关系，equals 检查完整文字，value 验证输入值，count 验证匹配数量。以上为语法示例，请换成实际页面的元素。',
    'text matches a substring, equals checks all text, value checks a field, count checks the number of matches. Replace these examples with real selectors.',
  ) +
  '</p></details>';
const issueBox = (issue) =>
  '<div class="block"><div class="line">' +
  cap(issue.id + ' · ' + issue.ref) +
  badge(issue.kind === 'ux' ? t('体验反馈', 'Review') : t('测试失败', 'Failed test'), 'bad') +
  '</div><p style="margin-top:10px">' +
  esc(issue.detail) +
  '</p>' +
  (issue.fix ? '<small>' + esc(issue.fix) + '</small>' : '') +
  '</div>';
function criterion(c, i) {
  return (
    '<div class="block criterion stack"><div class="line">' +
    cap('R' + (i + 1)) +
    (!locked() ? '<button type="button" class="quiet remove">' + t('移除', 'Remove') + '</button>' : '') +
    '</div>' +
    area(
      'req' + i,
      t('验收条件', 'Acceptance criterion'),
      c.title,
      2,
      t('输入什么，应该得到什么结果？', 'Given an input, what result should appear?'),
    ) +
    '</div>'
  );
}
const locked = () => p.stage !== screen;
function outcome(f) {
  if (!f) return '';
  return (
    '<div class="block stack"><h3>' +
    esc(t('上一版反馈 · v', 'Feedback · v') + f.version) +
    '</h3><p>' +
    esc(f.detail) +
    '</p>' +
    (f.outcome ? fact(t('原定指标', 'Target'), f.target) + fact(t('实测结果', 'Observed'), f.outcome) : '') +
    (f.actual != null
      ? fact(t('实际 / 预计工时', 'Actual / planned hours'), f.actual + ' / ' + f.planned) +
        note(
          t('实际成本 / 预算 · ', 'Cost / budget · ') + f.cost + ' / ' + f.budget,
          f.cost > f.budget ? 'alert' : 'ok',
        )
      : '') +
    '</div>'
  );
}
function define() {
  const s = p.fields.requirements;
  return (
    outcome(p.feedback.at(-1)) +
    (p.research
      ? '<details class="block"><summary>' +
        t('调研证据与原帖', 'Research evidence') +
        '</summary><pre class="proof">' +
        esc(p.research) +
        '</pre></details>'
      : '') +
    area('idea', t('问题与背景', 'Problem and context'), s.idea, 2) +
    input('actor', t('目标用户', 'Target user'), s.actor) +
    area('goal', t('期望结果', 'Intended outcome'), s.goal, 2) +
    area('metric', t('成功指标', 'Success metric'), s.metric, 2) +
    area('scope', t('本轮不做什么', 'Out of scope'), s.scope, 2) +
    '<div class="line"><h3>' +
    t('可验收需求', 'Acceptance criteria') +
    '</h3>' +
    (!locked() ? btn('addReq', t('添加一条', 'Add criterion'), 'quiet', 'add') : '') +
    '</div><div id="criteria">' +
    s.cases.map(criterion).join('') +
    '</div>'
  );
}
function plan() {
  const s = p.fields.plan;
  return (
    '<div class="two">' +
    area('a', t('方案 A', 'Option A'), s.a, 4) +
    area('b', t('方案 B', 'Option B'), s.b, 4) +
    '</div><div class="two"><label>' +
    t('采用方案', 'Decision') +
    '<select id="choice"><option>A</option><option ' +
    (s.choice === 'B' ? 'selected' : '') +
    '>B</option></select></label>' +
    input('owner', t('交付负责人', 'Owner'), s.owner, t('姓名或代号', 'Name or handle')) +
    '</div>' +
    area('reason', t('为什么选择它', 'Decision rationale'), s.reason, 2) +
    area('risk', t('风险及缓解方案', 'Risks and mitigations'), s.risk, 2) +
    '<div class="rule"></div><h3>' +
    t('资源与预算', 'Capacity and budget') +
    '</h3><div class="four">' +
    ['hours', 'capacity', 'rate', 'budget']
      .map((k, i) =>
        input(
          k,
          [
            t('预计工时', 'Hours'),
            t('每日工时', 'Hours/day'),
            t('每小时费用', 'Hourly cost'),
            t('预算上限', 'Budget'),
          ][i],
          s[k],
          '',
          'number',
        ),
      )
      .join('') +
    '</div><div id="estimate" aria-live="polite"></div><small>' +
    t(
      '使用同一币种。计算值来自你的输入，超出预算时需修改计划。',
      'Use one currency. Review assumptions before approval. Over-budget plans cannot advance.',
    ) +
    '</small>'
  );
}
function estimate() {
  if (!$('estimate')) return;
  const days = Math.ceil(Number(val('hours')) / Number(val('capacity'))),
    cost = Number(val('hours')) * Number(val('rate')),
    delta = Number(val('budget')) - cost;
  $('estimate').innerHTML = note(
    (Number.isFinite(days) ? days : '—') +
      t(' 个工作日 · 成本 ', ' working days · cost ') +
      cost.toFixed(2) +
      t(' · 预算余额 ', ' · remaining ') +
      delta.toFixed(2),
    delta < 0 ? 'alert' : 'ok',
  );
}
function design() {
  const s = p.fields.design;
  return (
    area('flow', t('关键交互路径', 'Critical path'), s.flow, 2) +
    area('model', t('架构、数据与接口', 'Architecture, data and interfaces'), s.model, 3) +
    area('errors', t('异常、无障碍与隐私约束', 'Errors, accessibility and privacy'), s.errors, 2) +
    annotation() +
    s.cases
      .map(
        (c, i) =>
          '<div class="block stack"><div class="row">' +
          cap('R' + (i + 1)) +
          '<strong>' +
          esc(c.title) +
          '</strong></div>' +
          input('task' + i, t('实现任务', 'Task'), c.task) +
          area(
            'steps' + i,
            t('可执行验收步骤', 'Executable steps'),
            c.steps,
            4,
            'click #action\nequals #result OK',
            'mono',
          ) +
          '</div>',
      )
      .join('')
  );
}
function results(run) {
  if (!run) return '';
  const n = run.results.filter((x) => x.ok).length;
  return (
    '<div class="block"><div class="line"><h3>Build ' +
    run.build +
    ' · ' +
    n +
    '/' +
    run.results.length +
    '</h3>' +
    badge(run.ok ? t('通过', 'Passed') : t('失败', 'Failed'), run.ok ? 'good' : 'bad') +
    '</div><small>' +
    date(run.time) +
    ' · ' +
    run.hash.slice(0, 12) +
    ' · ' +
    t('方法', 'Policy') +
    ' v' +
    run.policy +
    '</small>' +
    (run.suite
      ? '<details><summary>' +
        t('本次验收条件与步骤', 'Criteria and steps for this run') +
        '</summary>' +
        run.suite
          .map((c) => '<p>' + cap(c.id) + ' ' + esc(c.title) + '</p><pre>' + esc(c.steps) + '</pre>')
          .join('') +
        '</details>'
      : '') +
    run.results
      .map(
        (r) =>
          '<div class="testline">' +
          cap(r.id) +
          '<span class="mono">' +
          r.width +
          'px · #' +
          r.passNo +
          ' · ' +
          r.ms +
          'ms</span>' +
          badge(r.ok ? 'PASS' : 'FAIL', r.ok ? 'good' : 'bad') +
          (r.error ? '<div class="error">' + esc(r.error) + '</div>' : '') +
          '</div>' +
          (r.image
            ? '<details open><summary>' +
              t('失败截图', 'Failure screenshot') +
              '</summary><img class="shot" alt="Failed browser check" src="data:image/jpeg;base64,' +
              esc(r.image) +
              '"></details>'
            : ''),
      )
      .join('') +
    '</div>'
  );
}
function build() {
  const s = p.fields.build,
    all = p.fields.design.cases;
  return (
    (applied().length ? '<div>' + applied().map(issueBox).join('') + '</div>' : '') +
    (lastRun() && !lastRun().ok
      ? '<details><summary>' +
        t('查看失败步骤与截图', 'Inspect failed checks') +
        '</summary>' +
        results(lastRun()) +
        '</details>'
      : '') +
    '<h3>' +
    t('实现任务', 'Implementation tasks') +
    '</h3><div class="block stack">' +
    all
      .map(
        (c, i) =>
          '<div><label class="check"><input class="task" type="checkbox" value="' +
          i +
          '" ' +
          (s.completed.includes(i) ? 'checked' : '') +
          '>' +
          cap('R' + (i + 1)) +
          esc(c.task) +
          '</label><details><summary class="muted">' +
          esc(c.title) +
          '</summary><pre>' +
          esc(c.steps) +
          '</pre></details></div>',
      )
      .join('') +
    '</div>' +
    '<div class="line"><h3>index.html</h3>' +
    (!locked()
      ? '<div class="row">' +
        btn('import', t('导入 HTML', 'Import HTML'), 'quiet', 'file') +
        '<input hidden id="file" type="file" accept=".html,.htm">' +
        btn('preview', t('预览', 'Preview'), '', 'run') +
        '</div>'
      : '') +
    '</div>' +
    '<small>' +
    t(
      '使用内联 CSS 和 JavaScript，测试不允许外部依赖。仅预览和运行可信代码。',
      'Use inline CSS and JavaScript. Tests block external dependencies. Run only trusted code.',
    ) +
    '</small>' +
    '<textarea id="src" aria-label="index.html" spellcheck="false">' +
    esc(s.source) +
    '</textarea>' +
    (p.buildNo && !locked()
      ? '<div class="row"><select aria-label="Build" id="revision" style="width:auto">' +
        Array.from(
          { length: p.buildNo },
          (_, i) => '<option value="' + (p.buildNo - i) + '">Build ' + (p.buildNo - i) + '</option>',
        ).join('') +
        '</select>' +
        btn('restore', t('载入旧版源码', 'Load previous source'), 'quiet', 'back') +
        '</div>'
      : '') +
    area(
      'notes',
      applied().length ? t('修复内容与原因', 'Root cause and fix') : t('提交说明', 'Build notes'),
      s.notes,
      2,
    )
  );
}
function test() {
  const s = p.fields.design;
  return (
    note(
      t(
        '每条场景在独立浏览器环境运行，额外检查脚本错误和页面横向溢出。执行前请确认源码可信。',
        'Each case runs in a clean browser context with JavaScript error and horizontal overflow checks. Only run trusted source.',
      ),
    ) +
    '<div class="row">' +
    p.policy.widths.map((w) => cap(w + 'px')).join('') +
    badge('× ' + p.policy.repeat) +
    '</div>' +
    (p.policy.accessibility
      ? note(
          t(
            '另检查页面语言、标题、图片 alt 和常用表单标签。',
            'Also checks language, title, image alt and common form labels.',
          ),
        )
      : '') +
    s.cases
      .map(
        (c, i) =>
          '<details class="block"><summary>' +
          cap('R' + (i + 1)) +
          ' ' +
          esc(c.title) +
          '</summary><pre>' +
          esc(c.steps) +
          '</pre></details>',
      )
      .join('') +
    p.issues
      .filter((i) => i.steps)
      .map(
        (i) =>
          '<details class="block"><summary>' +
          cap(i.id) +
          ' ' +
          esc(i.detail) +
          '</summary><pre>' +
          esc(i.steps) +
          '</pre></details>',
      )
      .join('') +
    (locked()
      ? results(lastRun())
      : btn('runTests', t('运行全部浏览器测试', 'Run all browser tests'), 'primary', 'run'))
  );
}
function experience() {
  const result = p.review;
  if (locked()) return note(result?.reviewer + ' · ' + result?.detail, 'ok') + results(lastRun());
  return (
    note(
      t(
        '自动化已通过。请试用下方产品，确认功能以及每个待验证的修复。',
        'Automation passed. Try the build and verify every outstanding fix.',
      ),
      'ok',
    ) +
    (applied().length ? '<div>' + applied().map(issueBox).join('') + '</div>' : '') +
    '<div class="line"><h3>' +
    t('试用当前构建', 'Try this build') +
    '</h3><div class="row">' +
    btn('phone', t('切换手机宽度', 'Toggle mobile'), 'quiet') +
    btn('preview', t('放大', 'Expand'), '', 'run') +
    '</div></div><iframe id="trial" sandbox="allow-scripts allow-forms" title="Product" class="preview"></iframe>' +
    '<details><summary>' +
    t('查看自动化报告', 'View automation results') +
    '</summary>' +
    results(lastRun()) +
    '</details>' +
    input('reviewer', t('验收人', 'Reviewer'), p.fields.plan.owner) +
    area(
      'detail',
      t('体验结果或缺陷复现步骤', 'Review notes or reproduction steps'),
      '',
      '3',
      t('记录实际操作、预期与结果。', 'Record the steps, expectation and outcome.'),
    ) +
    '<details id="bug"><summary>' +
    t('发现问题？关联需求并补充回归测试', 'Report a defect and add a regression test') +
    '</summary><div class="stack"><label>' +
    t('关联需求', 'Requirement') +
    '<select id="ref">' +
    p.fields.design.cases
      .map((c, i) => '<option value="R' + (i + 1) + '">R' + (i + 1) + ' · ' + esc(c.title) + '</option>')
      .join('') +
    '</select></label>' +
    annotation() +
    area(
      'regression',
      t('回归步骤（可选，加入后续每次复测）', 'Optional steps to run on every future build'),
      '',
      '3',
      '',
      'mono',
    ) +
    btn('reject', t('登记缺陷并退回开发', 'Report defect and reopen development'), 'danger', 'back') +
    '</div></details>' +
    '<div class="end">' +
    btn('accept', t('确认体验及修复通过', 'Accept build and fixes'), 'primary', 'tick') +
    '</div>'
  );
}
function release() {
  if (locked()) return deliveries();
  const v = (p.releases.at(-1)?.version || '0.0.0').split('.');
  v[2] = String(Number(v[2]) + 1);
  return (
    note(
      t(
        '当前源码已通过自动化与体验验收。交付会创建不可覆盖的本地归档，不会部署到公网。',
        'The build passed automated and user review. This creates a fixed local release, without public deployment.',
      ),
      'ok',
    ) +
    input('version', t('版本号', 'Version'), p.releases.length ? v.join('.') : '1.0.0') +
    area('notes', t('用户可见的改动', 'Release notes'), p.fields.build.notes, 3) +
    area(
      'monitor',
      t('上线后观察什么，何时复查', 'Monitoring metric and review date'),
      p.fields.requirements.metric,
      2,
    ) +
    area(
      'rollback',
      t('回退条件和步骤', 'Rollback conditions and steps'),
      '',
      '2',
      t(
        '例如，主流程不可用时暂停分发并恢复上一版。',
        'If the primary flow breaks, stop distribution and restore the last release.',
      ),
    ) +
    '<div class="end">' +
    btn('release', t('确认本地交付', 'Create local release'), 'primary', 'tick') +
    '</div>'
  );
}
function deliveries() {
  return [...p.releases]
    .reverse()
    .map(
      (r) =>
        '<div class="block stack"><div class="line"><h3>v' +
        esc(r.version) +
        ' · Build ' +
        r.build +
        '</h3>' +
        (r.version === p.active ? badge(t('当前版本', 'Active'), 'good') : '') +
        '</div><p>' +
        esc(r.notes) +
        '</p><small>' +
        esc(r.monitor) +
        ' · ' +
        date(r.time) +
        '</small><div class="row"><button data-zip="' +
        esc(r.version) +
        '">' +
        icon('down') +
        t('下载产品包', 'Download ZIP') +
        '</button>' +
        (p.stage === 7 && r.version !== p.active
          ? '<button data-restore="' +
            esc(r.version) +
            '">' +
            t('回退至此版本', 'Restore release') +
            '</button>'
          : '') +
        '</div></div>',
    )
    .join('');
}
function live() {
  return (
    '<div class="line">' +
    badge('v' + p.active, 'good') +
    btn('preview', t('试用当前版本', 'Open release'), '', 'run') +
    '</div>' +
    '<p>' +
    t(
      '下载后解压，打开 index.html 试用产品。包内还包含需求、测试、截图与验收记录，公开分享前请检查。',
      'Unzip and open index.html. Check the included requirements, evidence and review notes before sharing.',
    ) +
    '</p><div>' +
    deliveries() +
    '</div>' +
    '<div class="rule"></div><h3>' +
    t('复盘本次交付', 'Review this delivery') +
    '</h3>' +
    note(p.fields.requirements.metric) +
    input('actual', t('实际工时（可选）', 'Actual hours (optional)'), '', '', 'number') +
    area(
      'outcome',
      t('实测结果（可选）', 'Observed outcome (optional)'),
      '',
      '2',
      t('例如，5 位试用者中 4 位在 1 分钟内完成。', 'e.g. 4 of 5 users finished within a minute.'),
    ) +
    area('detail', t('实际使用反馈与下一轮目标', 'Field feedback and next objective'), '', '3') +
    (p.policy.version !== overview.methods[0].version
      ? note(t('下一轮将采用方法版本 ', 'Next cycle adopts policy ') + overview.methods[0].version)
      : '') +
    btn('feedback', t('记录反馈并开始下一轮', 'Record feedback and start next cycle'), 'primary', 'go')
  );
}
function sidebar() {
  const plan = p.fields.plan;
  const history = p.events
    .slice()
    .reverse()
    .map(
      (e) =>
        '<div class="note"><div>' +
        esc(actions()[e.action] || e.action) +
        '</div><small>' +
        date(e.time) +
        ' · #' +
        e.cycle +
        '</small><p>' +
        esc(ids.includes(e.detail) ? names()[ids.indexOf(e.detail)] : e.detail) +
        '</p></div>',
    )
    .join('');
  const active = p.releases.find((r) => r.version === p.active);
  const build = p.stage === 7 ? active?.build : p.buildNo;
  return (
    '<aside class="stack side"><div class="card stack"><div class="line"><h3>' +
    t('交付状态', 'Delivery status') +
    '</h3>' +
    cap('v' + p.policy.version) +
    '</div>' +
    fact(t('当前进度', 'Stage'), p.stage + 1 + ' / 8') +
    fact(t('验收条件', 'Criteria'), p.fields.requirements.cases.length) +
    fact(t('待验证缺陷', 'Open defects'), applied().length) +
    fact(t('交付版本', 'Active release'), p.active ? 'v' + p.active : '—') +
    (p.stage >= 2
      ? '<div class="rule"></div>' +
        fact(t('负责人', 'Owner'), plan.owner) +
        fact(t('预计工作日', 'Planned days'), Math.ceil(plan.hours / plan.capacity)) +
        fact(t('预计成本', 'Cost'), (plan.hours * plan.rate).toFixed(2))
      : '') +
    '<div class="rule"></div>' +
    fact(t('构建', 'Build'), build ? '#' + build : '—') +
    fact(t('测试宽度', 'Viewports'), p.policy.widths.join(' / ')) +
    (p.candidate ? '<small class="mono">SHA256 · ' + p.candidate.slice(0, 12) + '</small>' : '') +
    btn('trace', t('需求追踪与测试记录', 'Trace and test history'), '', 'file') +
    btn('bundle', t('导出工作包', 'Export workspace'), '', 'down') +
    '</div><div class="card stack"><h3>' +
    t('活动记录', 'Activity') +
    '</h3><div class="timeline">' +
    history +
    '</div></div></aside>'
  );
}
function project() {
  const open = !locked();
  const buttons = [
    t('确认需求', 'Approve scope'),
    t('确认方案', 'Approve plan'),
    t('确认设计', 'Approve design'),
    t('提交构建', 'Submit build'),
  ];
  return (
    '<div class="pagehead"><div class="line"><h1>' +
    esc(p.name) +
    '</h1><div class="pills">' +
    badge(t('迭代 ', 'Cycle ') + p.cycle) +
    badge(names()[p.stage], 'good') +
    '</div></div>' +
    ruler(p.stage) +
    '<div class="line"><div class="row"><span class="k hot">0' +
    (screen + 1) +
    ' / 08</span><span class="muted">' +
    descriptions()[screen] +
    '</span></div>' +
    btn('switch', t('查看全流程', 'All stages'), 'quiet', 'grid') +
    '</div></div>' +
    '<div class="cols"><article class="card"><div class="line stageTitle"><h2>' +
    names()[screen] +
    '</h2>' +
    (open && screen <= 3
      ? btn('assistant', t('本机 AI 起草', 'Draft with AI'), 'quiet', 'code')
      : !open
        ? badge(t('已确认', 'Approved'), 'good')
        : '') +
    '</div>' +
    (!open
      ? '<div class="line" style="margin-bottom:18px">' +
        btn('current', t('回到当前阶段', 'Current stage'), '', 'go') +
        (screen <= 3 && p.stage < 7 ? btn('reopen', t('重新编辑', 'Reopen'), 'quiet', 'back') : '') +
        '</div>'
      : '') +
    '<div id="form" class="stack">' +
    [define, plan, design, build, test, experience, release, live][screen]() +
    '</div>' +
    (open && screen <= 3
      ? '<div class="end">' +
        btn('save', t('保存草稿', 'Save draft')) +
        btn('advance', buttons[screen], 'primary', 'go') +
        '</div>'
      : '') +
    '</article>' +
    sidebar() +
    '</div>'
  );
}
function methods() {
  const current = overview.methods[0],
    failureCount = Object.values(overview.failures).reduce((a, b) => a + b, 0);
  const proposed = failureCount > 0;
  return (
    '<div class="pagehead"><h1>' +
    t('研发方法与演进', 'Engineering methods') +
    '</h1><p>' +
    t(
      '已启动的迭代锁定当时的规则。新规则只对新项目和下一轮迭代生效。',
      'Existing cycles keep their policy. Adopt changes in new projects and future iterations.',
    ) +
    '</p></div><div class="cols"><div class="stack"><div class="card stack"><div class="line"><h2>' +
    t('质量规则', 'Quality policy') +
    '</h2>' +
    cap('v' + current.version) +
    '</div>' +
    '<p>' +
    t(
      '每个验收条件对应一个开发任务和一组浏览器断言。代码变化后重新测试，缺陷经复测和体验验收后关闭。',
      'Each criterion has a task and browser assertions. A changed build must pass automation and user review again.',
    ) +
    '</p>' +
    note(
      proposed && current.repeat === 3
        ? t(
            '已达到 3 轮上限。请对照各轮失败的步骤与屏宽，区分稳定复现和偶发问题。',
            'The policy already runs three passes. Compare failed steps and widths to identify inconsistent results.',
          )
        : proposed
          ? t(
              '当前规则下最近的测试有 ' + failureCount + ' 项失败。建议增加复测轮次，排查不稳定结果。',
              'Recent runs under this policy include ' +
                failureCount +
                ' failed checks. Consider a second pass to find unstable behavior.',
            )
          : t(
              '最近的记录中没有当前规则下的失败项。用户提交的回归步骤将自动加入后续测试。',
              'No recent failures under this policy. Regression steps from field reviews carry into the next cycle.',
            ),
    ) +
    input(
      'widths',
      t('测试屏宽，逗号分隔（像素）', 'Viewport widths, comma separated'),
      current.widths.join(', '),
    ) +
    input('repeat', t('每组场景重复轮次（1–3）', 'Passes per scenario (1–3)'), current.repeat, '', 'number') +
    '<label class="check"><input type="checkbox" id="accessibility" ' +
    (current.accessibility ? 'checked' : '') +
    '>' +
    t(
      '手动项目检查语言、标题、图片 alt 和常用表单标签（自动项目始终开启）',
      'Check language, title, alt text and labels in guided projects. Always on for AI delivery.',
    ) +
    '</label>' +
    (proposed && current.repeat < 3
      ? btn('suggest', t('填入建议值', 'Apply suggestion to draft'), 'quiet')
      : '') +
    area('note', t('变更依据与预期效果', 'Reason and expected benefit'), '', '2') +
    btn('applyMethod', t('发布新方法版本', 'Publish policy version'), 'primary', 'tick') +
    '</div>' +
    '<div class="card stack"><h2>' +
    t('工具与方法更新', 'Upstream changes') +
    '</h2><p>' +
    t(
      '从 GitHub 官方仓库检查版本。阅读发布说明并评估影响，再更新方法。不会直接替换运行依赖。',
      'Check public GitHub releases. Review the impact before adopting a reference. The runner dependency stays pinned.',
    ) +
    '</p>' +
    Object.entries(current.upstream)
      .map(
        ([repo, tag]) =>
          '<div class="block"><a target="_blank" rel="noopener noreferrer" href="https://github.com/' +
          repo +
          '/releases">' +
          repo +
          ' ↗</a><div class="row">' +
          cap(tag) +
          (lookup
            ? lookup[repo]
              ? badge(
                  (lookup[repo] === tag ? t('一致 ', 'Same ') : t('发现版本 ', 'Available ')) + lookup[repo],
                  'good',
                )
              : badge(t('未获取', 'Unavailable'), 'bad')
            : '') +
          '</div></div>',
      )
      .join('') +
    '<label class="check"><input type="checkbox" id="watch" ' +
    (current.watch ? 'checked' : '') +
    '>' +
    t(
      '发布规则后，每天首次进入本页时自动核对版本',
      'After publishing this policy, check once a day when opening Methods',
    ) +
    '</label>' +
    btn('checkUpdates', t('检查上游发布', 'Check upstream releases'), '', 'scan') +
    (lookup && Object.keys(lookup).length
      ? '<label class="check"><input id="adopt" type="checkbox">' +
        t('新规则中记录本次核对过的参考版本', 'Record reviewed releases in the next policy') +
        '</label>'
      : '') +
    '</div></div><aside class="card stack"><h3>' +
    t('规则版本记录', 'Policy history') +
    '</h3>' +
    overview.methods
      .map(
        (m) =>
          '<div class="note"><b>v' +
          m.version +
          ' · ' +
          m.widths.join(' / ') +
          ' × ' +
          m.repeat +
          (m.accessibility ? t(' · 页面检查', ' · Document checks') : '') +
          '</b><p>' +
          esc(m.note) +
          '</p></div>',
      )
      .join('') +
    '</aside></div>'
  );
}
function readDraft() {
  if (screen === 0)
    return {
      idea: val('idea'),
      actor: val('actor'),
      goal: val('goal'),
      metric: val('metric'),
      scope: val('scope'),
      cases: [...document.querySelectorAll('#criteria textarea')].map((a) => ({ title: a.value.trim() })),
    };
  if (screen === 1)
    return Object.fromEntries(
      Object.keys(p.fields.plan).map((k) => [k, $(k).type === 'number' ? Number(val(k)) : val(k)]),
    );
  if (screen === 2)
    return {
      flow: val('flow'),
      model: val('model'),
      errors: val('errors'),
      cases: p.fields.design.cases.map((c, i) => ({ task: val('task' + i), steps: val('steps' + i) })),
    };
  if (screen === 3)
    return {
      source: $('src').value,
      notes: val('notes'),
      completed: [...document.querySelectorAll('.task:checked')].map((a) => Number(a.value)),
    };
}
function previewSource(src) {
  return (
    "<!doctype html><meta charset=\"utf-8\"><meta http-equiv=\"Content-Security-Policy\" content=\"default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'; img-src data:; form-action 'none'; base-uri 'none'\">" +
    src.replace(/^\s*<!doctype[^>]*>/i, '')
  );
}
function changeStage(i) {
  if (!confirmed()) return;
  dirty = false;
  screen = i;
  render();
  window.scrollTo(0, 0);
}
function trace() {
  const list = p.fields.requirements.cases
    .map((c, i) => {
      const id = 'R' + (i + 1),
        refs = p.issues.filter((d) => d.ref === id),
        latest = lastRun()?.results.filter((r) => r.id === id) || [];
      return (
        '<div class="block stack"><h3>' +
        cap(id) +
        ' ' +
        esc(c.title) +
        '</h3><p>' +
        esc(p.fields.design.cases[i]?.task || '—') +
        '</p><div class="row">' +
        (latest.length && lastRun().hash === p.candidate
          ? badge(
              latest.filter((r) => r.ok).length + '/' + latest.length + ' PASS',
              latest.every((r) => r.ok) ? 'good' : 'bad',
            )
          : badge(t('当前无有效结果', 'No current run'))) +
        refs.map((d) => badge(d.id + ' · ' + d.state, d.state === 'closed' ? 'good' : 'bad')).join('') +
        '</div></div>'
      );
    })
    .join('');
  modal(
    t('需求与结果追踪', 'Traceability'),
    '<div class="stack">' +
      list +
      '<h3>' +
      t('全部测试', 'All runs') +
      '</h3>' +
      p.runs
        .slice()
        .reverse()
        .map(
          (r) =>
            '<details><summary>Build ' +
            r.build +
            ' · ' +
            date(r.time) +
            ' · ' +
            (r.ok ? 'PASS' : 'FAIL') +
            '</summary>' +
            results(r) +
            '</details>',
        )
        .join('') +
      (p.issues.length
        ? '<h3>' +
          t('缺陷记录', 'Defects') +
          '</h3>' +
          p.issues
            .map(
              (d) =>
                '<div class="block">' +
                badge(d.id + ' · ' + d.state) +
                '<p>' +
                esc(d.detail) +
                '</p><p>' +
                esc(d.fix) +
                '</p></div>',
            )
            .join('')
        : '') +
      (p.releases.length
        ? '<h3>' +
          t('已归档版本', 'Archived builds') +
          '</h3>' +
          p.releases
            .map(
              (r) =>
                '<button data-zip="' +
                r.version +
                '">v' +
                r.version +
                ' · ' +
                t('下载', 'Download') +
                '</button>',
            )
            .join('')
        : '') +
      '</div>',
  );
  document.querySelectorAll('#inside [data-zip]').forEach(
    (b) =>
      (b.onclick = () => {
        $('modal').close();
        download(b.dataset.zip);
      }),
  );
}
function bindProject() {
  bind('assistant', openAssistant);
  document
    .querySelectorAll('[data-stage]')
    .forEach((b) => (b.onclick = () => changeStage(Number(b.dataset.stage))));
  if (locked())
    document.querySelectorAll('#form input,#form textarea,#form select').forEach((a) => (a.disabled = true));
  if (screen === 1) {
    estimate();
    $('form').addEventListener('input', estimate);
  }
  $('form').addEventListener('input', () => {
    dirty = true;
  });
  bind('current', () => changeStage(p.stage));
  bind('switch', () => {
    modal(
      t('交付流程', 'Delivery stages'),
      '<div class="stack">' +
        names()
          .map(
            (x, i) =>
              '<button data-jump="' +
              i +
              '" ' +
              (i > p.stage ? 'disabled' : '') +
              '>' +
              cap(i + 1) +
              ' ' +
              x +
              '</button>',
          )
          .join('') +
        '</div>',
    );
    document.querySelectorAll('[data-jump]').forEach(
      (b) =>
        (b.onclick = () => {
          $('modal').close();
          changeStage(Number(b.dataset.jump));
        }),
    );
  });
  bind('reopen', () => {
    if (
      confirm(
        t(
          '重新编辑这一阶段？后续确认和验收将失效。',
          'Reopen this stage and invalidate downstream approval?',
        ),
      )
    )
      act('reopen', { target: screen });
  });
  bind('trace', trace);
  for (const k of ['bundle', 'export'])
    bind(k, () => {
      if (
        !dirty ||
        confirm(t('工作包只包含已保存的记录，继续下载？', 'Only saved work is included. Download?'))
      )
        download();
    });
  bind('addReq', () => {
    const count = $('criteria').children.length;
    if (count >= 16) return toast(errors().cases);
    $('criteria').insertAdjacentHTML('beforeend', criterion({ title: '' }, count));
    dirty = true;
    $('req' + count).focus();
  });
  if ($('criteria'))
    $('criteria').onclick = (e) => {
      const b = e.target.closest('.remove');
      if (!b) return;
      const idx = [...$('criteria').children].indexOf(b.closest('.criterion'));
      if ($('criteria').children.length < 2) return toast(errors().cases);
      if (idx !== $('criteria').children.length - 1)
        return toast(
          t('为保留追踪编号，只允许从最后一条移除。', 'Remove from the end to preserve trace IDs.'),
        );
      if (idx < (p.builtCriteria || 0))
        return toast(
          t(
            '已记录的需求需保留编号。请修改内容或添加新条件。',
            'Keep existing IDs after a build. Revise or append criteria.',
          ),
        );
      b.closest('.criterion').remove();
      dirty = true;
    };
  for (const k of ['save', 'advance']) bind(k, () => act(k, readDraft()));
  bind('import', () => $('file').click());
  if ($('file'))
    $('file').onchange = async () => {
      const file = $('file').files[0];
      if (!file) return;
      if (file.size > 1500000) return toast(errors().source);
      if (confirm(t('用导入的文件替换编辑器内容？', 'Replace the editor content with this file?'))) {
        $('src').value = await file.text();
        dirty = true;
      }
    };
  bind('restore', () => {
    if (confirm(t('替换当前编辑器内容？', 'Replace editor content?')))
      guard(async () => {
        $('src').value = (await api('p/' + p.id + '/source/' + val('revision'))).source;
        dirty = true;
      });
  });
  bind('preview', () => {
    modal(
      t('隔离预览', 'Isolated preview'),
      '<iframe id="full" class="preview" title="Build preview" sandbox="allow-scripts allow-forms"></iframe>',
      true,
    );
    $('full').srcdoc = previewSource($('src')?.value ?? p.fields.build.source);
  });
  bind('runTests', () => act('test'));
  if ($('trial')) $('trial').srcdoc = previewSource(p.fields.build.source);
  bind('phone', () => $('trial').classList.toggle('phone'));
  bind('reject', () =>
    act('reject', {
      reviewer: val('reviewer'),
      ref: val('ref'),
      detail: val('detail'),
      steps: val('regression'),
    }),
  );
  bind('accept', () => {
    if ($('bug').open)
      return toast(
        t(
          '请先处理发现的问题，或收起缺陷栏再通过。',
          'Submit the defect or close its panel before accepting.',
        ),
      );
    act('accept', { reviewer: val('reviewer'), detail: val('detail') });
  });
  bind('release', () =>
    act('release', {
      version: val('version'),
      notes: val('notes'),
      monitor: val('monitor'),
      rollback: val('rollback'),
    }),
  );
  document.querySelectorAll('[data-zip]').forEach((b) => (b.onclick = () => download(b.dataset.zip)));
  document.querySelectorAll('[data-restore]').forEach(
    (b) =>
      (b.onclick = () => {
        const reason = prompt(
          t(
            '记录回退原因。不会覆盖已归档的版本。',
            'Reason for restoring this build. Archives are preserved.',
          ),
        );
        if (reason) act('rollback', { version: b.dataset.restore, reason });
      }),
  );
  bind('feedback', () =>
    act('feedback', {
      detail: val('detail'),
      actual: val('actual') ? Number(val('actual')) : null,
      outcome: val('outcome'),
    }),
  );
}
function render() {
  clearTimeout(autoTimer);
  document.documentElement.lang = lang === 'zh' ? 'zh-CN' : 'en';
  document.title = (job?.name || p?.name ? (job?.name || p.name) + ' · ' : '') + 'GapTrail Studio';
  $('app').innerHTML = shell(
    view === 'auto'
      ? launchView()
      : view === 'job'
        ? jobView()
        : p
          ? project()
          : view === 'methods'
            ? methods()
            : view === 'new'
              ? createView()
              : home(),
  );
  $('openNav').setAttribute('aria-label', t('打开菜单', 'Open menu'));
  bind('openNav', () => $('rail').classList.add('visible'));
  bind('checkStudio', () => openUpdates());
  bind('closeNav', () => $('rail').classList.remove('visible'));
  document
    .querySelectorAll('.nav')
    .forEach((b) => b.addEventListener('click', () => $('rail').classList.remove('visible')));
  bind('lang', () => {
    const draft = $('request')?.value;
    if (draft === undefined && !confirmed()) return;
    dirty = !!draft;
    lang = lang === 'zh' ? 'en' : 'zh';
    localStorage.setItem('studio.lang', lang);
    render();
    if (draft !== undefined && $('request')) $('request').value = draft;
  });
  bind('help', () =>
    modal(
      t('如何使用', 'How to use'),
      '<div class="stack">' +
        names()
          .map((n, i) => '<div><b>' + cap(i + 1) + ' ' + n + '</b><p>' + descriptions()[i] + '</p></div>')
          .join('') +
        note(
          t(
            '工作包包含开发任务、源码与验证记录。可交给编程工具修改 index.html，再从开发阶段导入。请仅运行可信代码。',
            'Export the workspace to edit index.html with your coding tool. Import the result in Development. Run only trusted code.',
          ),
        ) +
        '</div>',
    ),
  );
  if (view === 'auto' || view === 'job') {
    bindAuto();
    return;
  }
  if (p) {
    bindProject();
    return;
  }
  if (view === 'new') {
    document.querySelectorAll('[data-kind]').forEach(
      (b) =>
        (b.onclick = () => {
          if (confirmed()) {
            dirty = false;
            group = b.dataset.kind;
            render();
          }
        }),
    );
    for (const k of ['name', 'idea']) $(k).oninput = () => (dirty = true);
    bind('clearSeed', () => {
      sessionStorage.removeItem('gaptrail-research');
      dirty = false;
      render();
    });
    bind('create', () =>
      guard(async () => {
        const created = await api('projects', {
          kind: group,
          name: val('name'),
          idea: val('idea'),
          research: seed()?.brief || '',
          lang,
        });
        sessionStorage.removeItem('gaptrail-research');
        dirty = false;
        location.hash = 'p/' + created.id;
      }),
    );
  }
  if (view === 'methods') {
    const current = overview.methods[0];
    bind('suggest', () => {
      $('repeat').value = Math.min(3, current.repeat + 1);
      $('note').value = t(
        '针对最近失败，重复运行各场景以识别不稳定结果。',
        'Repeat scenarios to check for instability after recent failures.',
      );
    });
    bind('checkUpdates', () =>
      guard(
        async () => {
          const previous = [val('widths'), val('repeat'), val('note')];
          const flags = [$('accessibility').checked, $('watch').checked];
          lookup = await api('updates', {});
          render();
          ['widths', 'repeat', 'note'].forEach((id, i) => ($(id).value = previous[i]));
          ['accessibility', 'watch'].forEach((id, i) => ($(id).checked = flags[i]));
          if (!Object.keys(lookup).length)
            toast(t('上游不可用，保持原有版本。', 'Sources unavailable. Current versions retained.'));
        },
        t('正在核对 GitHub 发布记录…', 'Checking GitHub releases…'),
      ),
    );
    bind('applyMethod', () =>
      guard(async () => {
        const item = {
          version: current.version,
          repeat: Number(val('repeat')),
          accessibility: $('accessibility').checked,
          watch: $('watch').checked,
          widths: val('widths')
            .split(/[\s,，]+/)
            .map(Number),
          note: val('note'),
        };
        if ($('adopt')?.checked) item.upstream = { ...current.upstream, ...lookup };
        await api('method', item);
        overview = await api('overview');
        lookup = null;
        render();
        toast(t('方法已更新。当前迭代不变。', 'Policy published. Existing cycles are unchanged.'));
      }),
    );
  }
}
document.addEventListener('keydown', (ev) => {
  if (ev.key === 'Escape') $('rail')?.classList.remove('visible');
});
route();
async function openAssistant() {
  if (dirty) {
    toast(t('请先保存当前草稿。', 'Save your draft first.'));
    return;
  }
  await guard(
    async () => {
      const { models } = await api('models');
      if (!models.length) throw Error(errors().ollama);
      modal(
        t('用 Ollama 起草', 'Draft with Ollama'),
        '<div class="stack">' +
          note(
            t(
              '将当前阶段及此前的文档、调研摘录、反馈和待修复项发到本机 Ollama。开发阶段包含源码。请使用已下载并信任的本地模型。',
              'Current and earlier artifacts, research excerpts, feedback and pending defects go to Ollama on this machine. Includes source during development. Select a trusted local model.',
            ),
          ) +
          '<label>' +
          t('本机模型', 'Local model') +
          '<select id="modelName">' +
          models.map((m) => '<option>' + esc(m) + '</option>').join('') +
          '</select></label>' +
          area('hint', t('补充要求（可选）', 'Instructions (optional)'), '') +
          btn('draftNow', t('生成候选草稿', 'Generate proposal'), 'primary') +
          '</div>',
      );
      bind('draftNow', () => {
        const request = {
          action: 'suggest',
          revision: p.revision,
          data: { model: val('modelName'), hint: val('hint') },
        };
        $('modal').close();
        guard(
          async () => {
            const draft = await api('p/' + p.id, request);
            modal(
              t('检查草稿后再采用', 'Review before applying'),
              '<div class="stack">' +
                note(
                  t(
                    '采用后只会改写编辑器，仍需手动保存、提交和测试。先检查生成的代码。',
                    'Applying only fills the editor. Inspect the content before saving, submitting or running it.',
                  ),
                ) +
                '<pre>' +
                esc(draft.source || JSON.stringify(draft, null, 2)) +
                '</pre>' +
                btn('useDraft', t('填入编辑器', 'Apply to editor'), 'primary') +
                '</div>',
            );
            bind('useDraft', () => {
              $('modal').close();
              if (screen === 0) $('criteria').innerHTML = draft.cases.map(criterion).join('');
              if (screen === 2)
                draft.cases.forEach((c, i) => {
                  $('task' + i).value = c.task;
                  $('steps' + i).value = c.steps;
                });
              for (const [k, v] of Object.entries(draft))
                if (k !== 'cases') $(k === 'source' ? 'src' : k).value = v;
              dirty = true;
            });
          },
          t('本机模型正在起草…', 'Generating a local proposal…'),
        );
      });
    },
    t('正在连接本机 Ollama…', 'Connecting to Ollama…'),
  );
}
