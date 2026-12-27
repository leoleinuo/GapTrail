'use strict';
let job = null,
  autoTimer = 0,
  serviceNames = [],
  chosenEngine = '',
  stopping = false;
const labels = () => ({
  connect: t('连接模型', 'Connect'),
  product: t('梳理需求', 'Requirements'),
  strategy: t('评估方案', 'Strategy'),
  design: t('设计交互与结构', 'Design'),
  qa: t('制定验收标准', 'Test design'),
  build: t('制作产品', 'Build'),
  verify: t('执行真实检查', 'Run checks'),
  repair: t('修复与回归', 'Repair'),
  review: t('独立体验评审', 'AI review'),
  delivery: t('打包交付', 'Deliver'),
});
const kinds = () => ({
  app: t('网页应用', 'Web app'),
  table: t('数据表', 'Spreadsheet data'),
  report: t('专业文档', 'Document'),
  unsupported: t('需要其他能力', 'Outside current scope'),
});
const states = () => ({
  running: t('进行中', 'Running'),
  ready: t('已交付', 'Delivered'),
  failed: t('暂未交付', 'Needs attention'),
  interrupted: t('已中断', 'Interrupted'),
  stopped: t('已停止', 'Stopped'),
});
const roles = () => ({
  product: t('产品经理', 'Product manager'),
  strategy: t('解决方案架构师', 'Solution architect'),
  design: t('体验设计师', 'Designer'),
  qa: t('测试工程师', 'Test designer'),
  build: t('开发与制作', 'Maker'),
  verify: t('自动化验证', 'Verification'),
  review: t('独立评审', 'Independent reviewer'),
  delivery: t('交付经理', 'Release manager'),
});
const engineTitles = { ollama: 'Ollama', lmstudio: 'LM Studio', claude: 'Claude Code · CC Switch' };
const autoStatus = (j) =>
  badge(states()[j.status], j.status === 'ready' ? 'good' : j.status === 'failed' ? 'bad' : '');
function enginePanel() {
  return (
    '<div id="providerPanel" class="line"><div class="row"><span class="muted">' +
    icon('gear') +
    '</span><select id="engine" aria-label="' +
    t('AI 环境', 'AI provider') +
    '"><option>' +
    t('正在检测本机环境…', 'Checking this computer…') +
    '</option></select>' +
    btn('refreshEngines', t('重新检测', 'Refresh'), 'quiet') +
    '</div>' +
    btn(
      'make',
      job?.status === 'ready'
        ? t('制作下一版', 'Make next version')
        : job
          ? t('继续任务', 'Resume')
          : t('开始制作', 'Start building'),
      'primary',
      'go',
    ) +
    '</div><small id="privateInfo" role="status"></small>'
  );
}
function recentJobs() {
  if (!overview.jobs?.length) return '';
  return (
    '<div class="stack"><h2>' +
    t('自动交付记录', 'Automated deliveries') +
    '</h2><div class="two">' +
    overview.jobs
      .map(
        (x) =>
          '<a class="project" href="#job/' +
          x.id +
          '"><div class="line"><h3>' +
          esc(x.name) +
          '</h3>' +
          autoStatus(x) +
          '</div><div class="line"><small>' +
          date(x.updated) +
          ' · v' +
          esc(x.version) +
          '</small><span class="muted">' +
          (x.status === 'running' ? labels()[x.step] : '') +
          '</span>' +
          icon('go') +
          '</div></a>',
      )
      .join('') +
    '</div></div>'
  );
}
function launchView() {
  const examples = [
    [
      t('项目报价工具', 'Quote calculator'),
      t(
        '输入工时、时薪和折扣百分比，计算折后报价。负数给出错误提示。',
        'Build a project quote calculator with hours, hourly rate and percentage discount. Reject negative inputs.',
      ),
      'estimate',
    ],
    [
      t('交付检查清单', 'Release checklist'),
      t(
        '为独立开发者编写一份产品发布检查清单，写清发布前、发布中和发布后的检查与回退步骤。',
        'Write a practical release checklist for an independent developer with preparation, rollout and rollback steps.',
      ),
      'file',
    ],
    [
      t('客户跟进表', 'Customer tracker'),
      t(
        '做一个 CSV 客户跟进表，包含客户名称、负责人、下次联系日期和状态，附三行虚构示例。',
        'Create a CSV with customer, owner, next contact date and status. Include three fictional examples.',
      ),
      'grid',
    ],
  ];
  return (
    '<div class="stack autoPage"><div class="card hero launchHero">' +
    ridge +
    '<div><div class="k hot">GAPTRAIL / STUDIO</div><h1>' +
    t('你想做什么？', 'What do you want to build?') +
    '</h1><p>' +
    t(
      '描述你要的结果。AI 负责方案、制作、测试和修复。',
      'Describe the outcome. AI plans, builds, tests and fixes it.',
    ) +
    '</p></div></div>' +
    '<div class="card stack composer"><label class="plain">' +
    t('产品需求', 'Your request') +
    '<textarea rows="4" id="request" maxlength="4000" placeholder="' +
    esc(
      t(
        '例如，做一个摄影报价工具，按拍摄时长和精修张数算总价，手机上也能用。',
        'Example: A mobile-friendly photography quote calculator using hours and the number of retouched photos.',
      ),
    ) +
    '"></textarea></label>' +
    '<div class="row templates">' +
    examples
      .map(
        ([name, idea, symbol]) =>
          '<button class="sample" data-example="' + esc(idea) + '">' + icon(symbol) + esc(name) + '</button>',
      )
      .join('') +
    '</div><div class="rule"></div>' +
    enginePanel() +
    '</div>' +
    '<div class="line"><h2>' +
    t('交付流程', 'Delivery workflow') +
    '</h2><a href="#new">' +
    t('切换到手动工作流', 'Use guided workflow') +
    ' ↗</a></div>' +
    '<div class="stages">' +
    Object.entries(roles())
      .map(
        ([k, v], i) =>
          '<div><span class="k hot">0' +
          (i + 1) +
          '</span><b>' +
          labels()[k] +
          '</b><small>' +
          v +
          '</small></div>',
      )
      .join('') +
    '</div>' +
    '<small>' +
    t(
      '可交付单页应用、Markdown 文档和 CSV 表格。无法在本机完成的需求会说明限制。',
      'Delivers single-page apps, Markdown documents and CSV files. Requests outside local capabilities are flagged.',
    ) +
    '</small>' +
    recentJobs() +
    '</div>'
  );
}
async function engines() {
  const sel = $('engine');
  if (!sel) return;
  $('make').disabled = true;
  try {
    const data = await api('providers');
    if ($('engine') !== sel) return;
    const resume = job && job.status !== 'ready';
    serviceNames = resume ? data.available.filter((x) => x === job.provider) : data.available;
    sel.innerHTML = serviceNames.length
      ? serviceNames.map((x) => '<option value="' + x + '">' + engineTitles[x] + '</option>').join('')
      : '<option value="">' + t('未检测到模型', 'No provider') + '</option>';
    if (serviceNames.includes(job?.provider || chosenEngine)) sel.value = job?.provider || chosenEngine;
    const change = () => {
      chosenEngine = sel.value;
      $('make').disabled = !sel.value;
      const outside = sel.value === 'claude';
      if (resume && !sel.value) {
        $('privateInfo').textContent =
          t('恢复任务需要原来的服务，请启动 ', 'To resume, start the original provider ') +
          engineTitles[job.provider] +
          t('，然后重新检测。', ' and refresh.');
        return;
      }
      $('privateInfo').textContent = outside
        ? t(
            'Claude Code 会使用这台电脑当前配置的服务商，可能联网并计费。提交前会向你确认。',
            'Claude Code may send content to the configured provider and incur costs. You will be asked before sending.',
          )
        : sel.value
          ? t(
              '使用本机模型服务。无需填写密钥。请勿在需求中粘贴密钥或密码。',
              'Uses the local model server. No key required. Keep credentials out of the request.',
            )
          : t(
              '请安装有本地模型的 Ollama，启动 LM Studio 服务，或配置 Claude Code 后重新检测。',
              'Set up Ollama with a local model, run LM Studio’s server or configure Claude Code. Then refresh.',
            );
    };
    sel.onchange = change;
    change();
  } catch {
    if ($('engine') === sel) $('privateInfo').textContent = errors().network;
  }
}
const receipt = (j) => {
  const rolesByName = labels();
  const latest = j.runs.at(-1);
  const showChecks = (id, title, steps) => {
    const rows = latest?.results.filter((x) => x.id === id) || [];
    const count = rows.filter((x) => x.ok).length;
    return (
      '<details class="block"><summary>' +
      esc(id + ' · ' + title) +
      ' ' +
      (rows.length ? badge(count + '/' + rows.length, count === rows.length ? 'good' : 'bad') : '') +
      '</summary><pre>' +
      esc(steps) +
      '</pre>' +
      rows
        .map(
          (r) =>
            '<p>' +
            esc([r.width + 'px', r.ok ? '✓' : '×', r.error || r.observation || ''].join(' · ')) +
            '</p>',
        )
        .join('') +
      '</details>'
    );
  };
  const trace = j.qa?.cases
    ? '<div><h3>' +
      t('需求与验收', 'Acceptance scenarios') +
      '</h3>' +
      j.qa.cases.map((c, i) => showChecks('R' + (i + 1), j.product.criteria[i], c.steps)).join('') +
      (j.regressions || []).map((c) => showChecks(c.id, c.title, c.steps)).join('') +
      '</div>'
    : '';
  const structure = j.qa?.required
    ? '<div><h3>' +
      t('验收清单', 'Acceptance checklist') +
      '</h3>' +
      j.qa.required
        .map((term, i) => {
          const item = latest?.results.find((x) => x.label === 'Required: ' + term);
          const goal = j.qa.objectives?.[i];
          return (
            '<div class="block"><div class="line"><b>' +
            esc(term) +
            '</b>' +
            (item
              ? badge(
                  item.ok ? t('结构通过', 'Structure passed') : t('待修复', 'Needs repair'),
                  item.ok ? 'good' : 'bad',
                )
              : '') +
            '</div>' +
            (goal ? '<p>' + esc(goal) + '</p>' : '') +
            '</div>'
          );
        })
        .join('') +
      (j.qa.verify ? '<small>' + esc(j.qa.verify) + '</small>' : '') +
      '</div>'
    : '';
  const activities = j.sessions
    .map(
      (s) =>
        '<div class="line"><small>' +
        esc('#' + s.id + ' · ' + rolesByName[s.role]) +
        '</small>' +
        badge(t('已完成', 'Done'), 'good') +
        '</div>',
    )
    .join('');
  const results = j.runs
    .map(
      (r, i) =>
        '<details class="block"><summary>Build ' +
        (i + 1) +
        ' · ' +
        r.results.filter((x) => x.ok).length +
        '/' +
        r.results.length +
        ' · ' +
        r.hash.slice(0, 10) +
        '</summary>' +
        r.results
          .map(
            (x) =>
              '<p>' +
              esc(
                [
                  x.id,
                  x.width ? x.width + 'px' : '',
                  x.ok ? 'PASS' : 'FAIL',
                  x.error || x.label || x.observation || '',
                ].join(' '),
              ) +
              '</p>',
          )
          .join('') +
        '</details>',
    )
    .join('');
  return (
    '<details class="card" id="receipt"><summary>' +
    t('查看过程与验收证据', 'Process and verification') +
    '</summary><div class="stack traceAuto">' +
    '<p>' +
    esc(j.request) +
    '</p>' +
    (j.history || [])
      .map((change) => '<p>' + esc('v' + change.version + ' → ' + change.change) + '</p>')
      .join('') +
    (j.product
      ? '<h3>' +
        labels().product +
        '</h3><p>' +
        esc(j.product.outcome) +
        '</p><ol>' +
        j.product.criteria.map((c) => '<li>' + esc(c) + '</li>').join('') +
        '</ol><small>' +
        esc(j.product.limits) +
        '</small>'
      : '') +
    (j.strategy
      ? '<h3>' +
        labels().strategy +
        '</h3><p>' +
        esc(j.strategy.decision + ' · ' + j.strategy.rationale) +
        '</p><small>' +
        esc(j.strategy.risk) +
        '</small>'
      : '') +
    (j.design
      ? '<h3>' + labels().design + '</h3><p>' + esc(j.design.interaction + ' ' + j.design.edge_cases) + '</p>'
      : '') +
    trace +
    structure +
    activities +
    results +
    (j.review ? '<h3>' + labels().review + '</h3><p>' + esc(j.review.finding) + '</p>' : '') +
    '</div></details>'
  );
};
function jobView() {
  const j = job,
    ready = j.status === 'ready',
    running = j.status === 'running',
    status = j.step === 'repair' ? 'build' : j.step === 'connect' ? 'product' : j.step;
  const last = j.runs.at(-1),
    order = Object.keys(roles()),
    index = order.indexOf(status);
  const progress = order
    .map(
      (name, i) =>
        '<div class="milestone ' +
        (ready || i < index ? 'done' : i === index ? 'active' : '') +
        '"><span class="num">' +
        (ready || i < index ? icon('tick') : i + 1) +
        '</span><span>' +
        labels()[name] +
        '</span></div>',
    )
    .join('');
  const files = ready
    ? '<div class="row">' +
      btn(
        'getProduct',
        t('下载成品', 'Download') + ' · ' + j.filename.split('.').pop().toUpperCase(),
        'primary',
        'down',
      ) +
      btn('seeProduct', t('预览', 'Preview'), '', 'run') +
      btn('getBundle', t('交付资料 ZIP', 'Delivery ZIP'), 'quiet', 'file') +
      '</div>'
    : '';
  const header =
    '<div class="line"><span class="k hot">' +
    (j.product ? esc(kinds()[j.product.kind]) : 'STUDIO') +
    ' · v' +
    esc(j.version) +
    '</span>' +
    autoStatus(j) +
    '</div><h1>' +
    esc(j.name) +
    '</h1>';
  const active =
    '<div class="line"><div><h2>' +
    esc(labels()[j.step]) +
    '</h2><small>' +
    t('可离开本页，保持本地服务运行即可。', 'You can leave this page. Keep the local server running.') +
    '</small></div>' +
    btn('stopJob', stopping ? t('正在停止', 'Stopping') : t('停止', 'Stop'), 'quiet') +
    '</div>';
  const done = ready
    ? '<p>' +
      esc(j.handoff.instructions) +
      '</p>' +
      files +
      '<small>' +
      esc(j.handoff.limitations) +
      '</small>' +
      note(
        t(
          '已通过自动检查和 AI 评审。分发前请核对成品与交付资料。',
          'Automated checks and AI review passed. Inspect the product and records before sharing.',
        ),
        'ok',
      )
    : '';
  const fail =
    !running && !ready
      ? note(
          j.error === 'scope'
            ? j.product?.limits
            : errors()[j.error] || t('任务已暂停，可继续执行。', 'Paused. Resume when ready.'),
          'alert',
        ) +
        (j.error === 'scope' ? '<a href="#auto">' + t('调整需求', 'Revise request') + '</a>' : enginePanel())
      : '';
  return (
    '<div class="stack autoPage"><div class="card stack">' +
    header +
    (running ? active : done + fail) +
    '<div class="milestones">' +
    progress +
    '</div><div class="row">' +
    badge(j.sessions.length + t(' 次 AI 会话', ' AI sessions')) +
    badge(j.repairs.length + t(' 次修复', ' repairs')) +
    (last
      ? badge(
          last.results.filter((x) => x.ok).length +
            '/' +
            last.results.length +
            ' ' +
            t('检查通过', 'checks passed'),
          last.ok ? 'good' : 'bad',
        )
      : '') +
    '</div></div>' +
    (j.parent ? '<a href="#job/' + j.parent + '">← ' + t('查看上一版', 'Previous version') + '</a>' : '') +
    (ready
      ? '<div class="card stack">' +
        area(
          'request',
          t('继续改进（可选）', 'Next change (optional)'),
          '',
          '2',
          t('告诉我哪里需要改进，上个版本会保留。', 'What should change? This version stays available.'),
        ) +
        enginePanel() +
        '</div>'
      : '') +
    receipt(j) +
    '<a href="#auto">' +
    t('发起新需求', 'New request') +
    ' →</a></div>'
  );
}

function previewDocument(src) {
  const rows = src.split(/\r?\n/);
  const inline = (text) =>
    esc(text)
      .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
      .replace(/\x60([^\x60]+)\x60/g, '<code>$1</code>');
  const blocks = rows.map((line) => {
    const title = line.match(/^(#{1,4})\s+(.+)/);
    if (title) return '<h' + title[1].length + '>' + inline(title[2]) + '</h' + title[1].length + '>';
    return line.trim() ? '<p>' + inline(line.replace(/^[-*] /, '• ')) + '</p>' : '';
  });
  return '<article class="docPreview">' + blocks.join('') + '</article>';
}
function previewTable(rows) {
  const cells = (row, tag) =>
    '<tr>' + row.map((v) => '<' + tag + '>' + esc(v) + '</' + tag + '>').join('') + '</tr>';
  return (
    '<div class="tablePreview"><table><thead>' +
    cells(rows[0], 'th') +
    '</thead><tbody>' +
    rows
      .slice(1)
      .map((row) => cells(row, 'td'))
      .join('') +
    '</tbody></table></div>'
  );
}
async function fetchDelivery(full = false, show = false) {
  const current = job;
  await guard(async () => {
    const blob = await api('jobs/' + current.id + (full ? '/bundle' : '/product'), null, true);
    if (show) {
      const src = await blob.text();
      if (current.product.kind === 'app') {
        modal(
          current.name,
          '<iframe id="autoPreview" title="Application preview" class="preview" sandbox="allow-scripts allow-forms"></iframe>',
          true,
        );
        $('autoPreview').srcdoc = previewSource(src);
      } else
        modal(
          current.name,
          current.product.kind === 'table' ? previewTable(current.table) : previewDocument(src),
          true,
        );
      return;
    }
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download =
      'GapTrail-' +
      current.id.slice(0, 6) +
      '-v' +
      current.version +
      (full ? '.zip' : '-' + current.filename);
    a.click();
    setTimeout(() => URL.revokeObjectURL(a.href), 1500);
  });
}
function bindAuto() {
  bind('help', () =>
    modal(
      t('自动交付', 'Automated delivery'),
      '<div class="stack">' +
        note(
          t(
            '描述谁要使用、希望完成什么。可以补充必须达到的结果。AI 将独立规划、实施，并根据验证结果最多自动修复两次。',
            'Describe who needs what and the result you expect. AI plans and implements the product and gets up to two automatic repair attempts.',
          ),
        ) +
        note(
          t(
            '本机服务只连接回环地址。Claude Code 沿用你配置的服务商，可能通过网络发送需求和项目内容。不会自动切换服务商。',
            'Local adapters connect to loopback only. Claude Code can send project content to its configured provider. Providers never switch automatically.',
          ),
        ) +
        note(
          t(
            '工作台保留各版成品和验证记录。预览和分发前请确认代码和内容可信。',
            'Versions and run records stay local. Inspect generated code and content before use.',
          ),
        ) +
        '</div>',
    ),
  );
  if ($('engine')) engines();
  bind('refreshEngines', engines);
  if ($('request')) $('request').oninput = () => (dirty = !!val('request'));
  if (!job && sessionStorage.getItem('gaptrail-app-draft')) {
    $('request').value = sessionStorage.getItem('gaptrail-app-draft');
    sessionStorage.removeItem('gaptrail-app-draft');
    dirty = true;
    toast(
      t(
        '调研摘录已带入。核对来源和需求后再开始制作。',
        'Review the imported research and edit the request before starting.',
      ),
    );
  }
  document.querySelectorAll('[data-example]').forEach(
    (b) =>
      (b.onclick = () => {
        if (!val('request') || confirmed()) {
          $('request').value = b.dataset.example;
          dirty = true;
          $('request').focus();
        }
      }),
  );
  bind('make', () => {
    const provider = val('engine'),
      resume = job && job.status !== 'ready',
      request = val('request');
    if (!provider) return toast(errors().unavailable);
    if (!resume && !request) {
      $('request').focus();
      return toast(errors().idea);
    }
    if (
      provider === 'claude' &&
      !confirm(
        t(
          '将需求和项目内容交给 Claude Code 当前配置的服务商，可能联网并产生费用。确认继续？',
          'Send the request and project content through your configured Claude Code provider? Network use and charges may apply.',
        ),
      )
    )
      return;
    guard(async () => {
      const data = { provider, external: provider === 'claude', lang };
      const created = resume
        ? await api('jobs/' + job.id, { ...data, action: 'resume', revision: job.revision })
        : await api('jobs', { ...data, request, parent: job?.id || '' });
      dirty = false;
      stopping = false;
      if (resume) {
        job = created;
        render();
      } else location.hash = 'job/' + created.id;
    });
  });
  if (!job) return;
  bind('getProduct', () => fetchDelivery());
  bind('getBundle', () => fetchDelivery(true));
  bind('seeProduct', () => fetchDelivery(false, true));
  bind('stopJob', () =>
    guard(async () => {
      await api('jobs/' + job.id, { action: 'stop' });
      stopping = true;
      $('stopJob').textContent = t('当前步骤结束后停止', 'Stopping after this step');
      $('stopJob').disabled = true;
    }),
  );
  if (job.status === 'running') {
    const id = job.id;
    const poll = async () => {
      if (job?.id !== id || view !== 'job') return;
      try {
        const update = await api('jobs/' + id);
        if (job?.id !== id || view !== 'job') return;
        if (job.revision !== update.revision || job.status !== update.status) {
          const expanded = $('receipt')?.open;
          const opened = Array.from(document.querySelectorAll('#receipt details'), (node) => node.open);
          job = update;
          const item = overview.jobs.find((x) => x.id === id);
          if (item) item.name = job.name;
          if (update.status !== 'running') stopping = false;
          render();
          if (expanded) {
            $('receipt').open = true;
            document.querySelectorAll('#receipt details').forEach((node, i) => (node.open = !!opened[i]));
          }
          return;
        }
      } catch {
        toast(errors().network);
      }
      autoTimer = setTimeout(poll, 1900);
    };
    autoTimer = setTimeout(poll, 1500);
  }
}
