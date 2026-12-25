/* Pure functions shared by the portable app and node --test. */
const Trail = (() => {
  'use strict';
  const vocabulary = [
    [/会议|开会|会[议議]纪要/, 'meeting'],
    [/转写|转录|转文|听写/, 'transcription'],
    [/录屏|屏幕录制|屏幕录像/, 'screen recorder'],
    [/截图|截屏/, 'screenshot'],
    [/笔记|知识库/, 'note taking'],
    [/待办|任务管理/, 'task manager'],
    [/时间管理|时间追踪/, 'time tracking'],
    [/习惯|打卡/, 'habit tracker'],
    [/记账|理财|账本/, 'expense tracker'],
    [/书签|收藏夹/, 'bookmark manager'],
    [/剪[贴切]板/, 'clipboard manager'],
    [/翻译/, 'translator'],
    [/语音识别/, 'speech recognition'],
    [/语音合成|文本转语音/, 'text to speech'],
    [/字幕/, 'subtitle'],
    [/播客/, 'podcast'],
    [/对话|聊天/, 'chat'],
    [/智能体/, 'agent'],
    [/助手|助理|贾维斯/, 'assistant'],
    [/简历/, 'resume builder'],
    [/邮件|邮箱/, 'email'],
    [/日历|日程/, 'calendar'],
    [/下载/, 'downloader'],
    [/图片|图像/, 'image'],
    [/视频|影片/, 'video'],
    [/剪辑|编辑/, 'editor'],
    [/文件管理/, 'file manager'],
    [/阅读器|电子书/, 'reader'],
    [/音乐/, 'music'],
    [/相册/, 'photo gallery'],
    [/搜索引擎/, 'search engine'],
    [/密码管理/, 'password manager'],
    [/监控|监测/, 'monitor'],
    [/代码审[查核]|代码评审/, 'code review'],
    [/编程|写代码/, 'coding'],
    [/竞品|用户痛点|创意侦察/, 'issue analysis'],
    [/浏览器扩展|浏览器插件/, 'browser extension'],
    [/浏览器/, 'browser'],
    [/自动化/, 'automation'],
    [/网页抓取|爬虫/, 'web scraper'],
    [/健身/, 'fitness'],
    [/天气/, 'weather'],
    [/大模型/, 'LLM'],
    [/人工智能/, 'AI'],
    [/项目管理/, 'project management'],
    [/看板/, 'kanban'],
    [/思维导图/, 'mind map'],
  ];
  const filler =
    /^(a|an|the|i|we|my|our|want|need|to|make|build|create|develop|for|with|and|that|can|on|of|in|your|would|like|is|it|which|lets|helps?|people|users?|tools?|apps?|application|simple|tool|open|source|new|free|please|based|analyze|idea|using)$/i;
  const slug = /^[a-z0-9][a-z0-9-]{0,38}\/(?!\.{1,2}$)[\w.-]{1,100}$/i;
  function keywords(idea) {
    let value = idea.trim();
    for (const [re, term] of vocabulary) value = value.replace(re, ' ' + term + ' ');
    const tokens = (value.match(/[a-z0-9][a-z0-9+#.-]*/gi) || []).map((s) => s.replace(/[.]+$/, ''));
    let result = [...new Set(tokens.filter((w) => !filler.test(w.toLowerCase())))].slice(0, 4);
    if (result.length) return result.join(' ');
    return value
      .replace(/^(我想|我准备|帮我|请帮我|我要|想要|想)?(开发|制作|设计|做|找)?(一个|一款|一种)?/, '')
      .replace(/(的软件|的工具|的软件工具|工具|软件|应用|平台|。|！)+$/g, '')
      .trim()
      .slice(0, 80);
  }

  // Each item is a reviewable hypothesis. One title may belong to several groups.
  const categories = [
    [
      'auto',
      '自动录制与停止',
      'Automatic recording',
      /auto[- ]?(?:record|stop)|automatic.{0,22}(?:record|detect meeting)|detect (?:meetings?|calls?)|自动录制|自动停止/i,
      '做一个只提示、不直接录音的会议检测器。回放 5 次通话和 5 次普通音频，记录漏报与误报。',
      'Prototype a consent prompt before recording. Test five calls and five non-call clips. Log false starts and missed calls.',
    ],
    [
      'calendar',
      '日历联动',
      'Calendar integration',
      /calendar|日历|日程/i,
      '先做只读的日历连接，验证能否在会议前一键准备录音。找三位日历用户比较现有操作。',
      'Try a read-only calendar link with a one-click meeting setup. Compare steps with three calendar users.',
    ],
    [
      'edit',
      '转写纠错',
      'Transcript corrections',
      /edit(?:ing)? (?:of )?(?:the )?transcript|misheard|correct.{0,18}transcript|转写纠错/i,
      '让用户改正一次专有名词，再批量预览同词替换。比较一段十分钟录音的校对时间。',
      'Correct a name once and preview every replacement. Time a ten-minute transcript edit against the current workflow.',
    ],
    [
      'speaker',
      '说话人识别',
      'Speaker identification',
      /diari[zs]|speaker (?:recognition|attribution|name|id)|identify.{0,16}(?:speaker|attendee)|voice print|说话人|声纹/i,
      '让用户确认一次姓名，再批量纠正发言归属。拿三人对话测试需要手动纠正几次。',
      'Confirm a name once and reassign its turns. Count remaining corrections on a three-person conversation.',
    ],
    [
      'template',
      '摘要模板',
      'Summary templates',
      /summary (?:style|template)|template.{0,24}summary|prompt.{0,20}summary|摘要模板/i,
      '对同一段记录生成两种可编辑模板，让使用者标出仍需手动补写的内容。',
      'Offer two editable templates for the same transcript. Ask what still needs manual work.',
    ],
    [
      'audio',
      '音频采集',
      'Audio capture',
      /record computer audio|audio (?:capture|setup|input|lost|dropout)|capture.{0,15}audio|microphone|muted-mic|pipewire|sound not captured|麦克风|音频采集/i,
      '做一个十秒输入检测，录制前显示每个音源是否有声音。用静音和设备切换试验。',
      'Prototype a ten-second sound check per input. Test mute and device switching before recording.',
    ],
    [
      'device',
      '本地模型',
      'Local models',
      /ollama|lm ?studio|local.{0,12}(?:model|whisper|transcription)|own model file|本地模型/i,
      '用一个本地模型跑通首次设置，断网重试。比较用户从安装到第一次成功输出用了多久。',
      'Support one local model end to end. Repeat offline and measure time from install to first output.',
    ],
    [
      'byo',
      '自定义模型接口',
      'Custom model endpoints',
      /openai[- ]?compatible|custom (?:openai|api|model endpoint)|byo[ka]|own api key|自定义接口/i,
      '做一个连接测试，先区分地址、密钥和模型名错误。让用户尝试接入第二个服务。',
      'Build a connection check that distinguishes address, key and model errors. Test a second provider.',
    ],
    [
      'storage',
      '文件位置与整理',
      'Storage & folders',
      /folder (?:location|structure)|save (?:folder|location|path)|custom (?:folder|path)|storage location|保存路径|存储位置/i,
    ],
    ['theme', '深色模式', 'Dark mode', /dark (?:mode|theme)|暗色|深色模式/i],
    ['gpu', '硬件加速', 'Hardware acceleration', /\b(?:gpu|cuda|npu|vram|metal|rocm)\b|硬件加速|显存/i],
    [
      'translate',
      '多语言支持',
      'Language support',
      /multilingual|multi[- ]?language|language (?:support|option|selection)|(?:add|support|summary|output).{0,20}language|translat|多语言|翻译/i,
    ],
    ['offline', '离线可用', 'Offline use', /\boffline\b|without internet|离线/i],
    [
      'sync',
      '同步与冲突',
      'Sync & conflicts',
      /\bsync(?:hroni[zs]\w*|ing|ed)?\b|同步|冲突/i,
      '让两台设备在离线时修改同一条记录。做一个保留双方版本的合并预览，检查是否丢失任何改动。',
      'Edit the same item offline on two devices. Preview both changes and check for lost edits after merging.',
    ],
    [
      'export',
      '数据导出',
      'Data export',
      /\bexport(?:ing|ed|s)?\b(?! time)|导出/i,
      '选一份真实项目，导出后重新导入。列出丢失的字段，先修复最影响迁移的那一项。',
      'Export a real project and import it again. Identify lost fields and fix the most disruptive loss first.',
    ],
    [
      'import',
      '数据导入',
      'Data import',
      /\bimport(?:ing|ed|s)? (?:from|files?|data|notes?|bookmarks?)|导入/i,
    ],
    [
      'backup',
      '备份与恢复',
      'Backup & restore',
      /\bbackups?\b|restore data|data loss|lost data|备份|数据丢失|数据恢复/i,
    ],
    ['key', '快捷键', 'Keyboard shortcuts', /shortcut|hot ?key|keybind|keyboard navigation|快捷键/i],
    ['search', '搜索与过滤', 'Search & filters', /full.text|search(?:ing)?\b|\bfilters?\b|搜索|过滤/i],
    [
      'startup',
      '启动与安装',
      'Startup & installation',
      /install(?:ation|er|ing)?\b|startup|on launch|won.t (?:open|start)|安装|启动/i,
    ],
    [
      'speed',
      '速度与内存',
      'Speed & memory',
      /slow|memory (?:usage|leak)|cpu usage|\blag(?:gy|ging)?\b|high (?:ram|cpu)|out of memory|内存|卡顿|很慢/i,
    ],
    ['login', '登录与认证', 'Sign-in', /login|log in|sign[ -]?in|oauth|single sign.on|登录|登陆/i],
    ['privacy', '权限与隐私', 'Permissions & privacy', /privacy|permission|tracking|telemetry|隐私|权限/i],
    [
      'crash',
      '崩溃与无响应',
      'Crashes & freezes',
      /crash|freeze|freezing|hangs\b|not responding|闪退|崩溃|卡死/i,
    ],
    ['mobile', '移动端适配', 'Mobile support', /\bandroid\b|\bios\b|mobile|ipad|手机版|移动端/i],
    ['linux', 'Linux 适配', 'Linux support', /\blinux\b|ubuntu|wayland|debian|fedora/i],
    ['windows', 'Windows 适配', 'Windows support', /\b(?:windows|win10|win11)\b/i],
    [
      'mac',
      'macOS 适配',
      'macOS support',
      /\b(?:macos|apple silicon|mac os|osx)\b/i,
      '按系统版本核对最近的故障，用两个项目各跑一次相同操作。先验证一项启动前的兼容性检查，能否给出可行的修复步骤。',
      'Group recent reports by OS version. Repeat one action in two apps. Test a compatibility check that suggests a concrete fix before launch.',
    ],
    ['self', '自托管部署', 'Self-hosting', /self[- ]?host|docker compose|自托管|私有部署/i],
    ['batch', '批量操作', 'Batch actions', /\bbatch\b|\bbulk\b|multiple files|批量/i],
    ['access', '无障碍体验', 'Accessibility', /screen reader|accessibility|a11y|无障碍/i],
    ['autosave', '自动保存', 'Autosave', /auto[- ]?sav|自动保存/i],
    [
      'pointer',
      '鼠标与按键显示',
      'Cursor and keystrokes',
      /keystroke|mouse (?:click|cursor|movement)|cursor (?:movement|highlight)|鼠标轨迹|显示按键/i,
    ],
    ['format', '动图与图片格式', 'Image formats', /\b(?:gif|gifs|avif|webp|apng)\b|动图格式/i],
    ['ocr', '图片文字识别', 'OCR', /\bocr\b|文字识别/i],
    ['plugin', '扩展与插件', 'Plugins', /plug-?ins?|extensions?\b|插件/i],
  ];

  // Surface terms outside the dictionary without guessing their meaning.
  function extraTerms(open, query) {
    const ignore = new Set(
      (
        'request feature support google microsoft auto starting recording please ability option enhancement improve allow using add new error cannot does working work problem when after mode without change bug version from with failed fails failure issue should data file files configuration enable disable have during custom more show need used user windows linux macos android update make available button missing different adding some into model settings default only while time getting would this there title create could other than about possible wrong want remove also from being instead automatically where doesn correctly screen fix application unable like fails broken ' +
        query.toLowerCase()
      ).split(/\s+/),
    );
    const groups = new Map();
    for (const row of open) {
      if (categories.some((c) => c[3].test(row.title))) continue;
      for (const word of new Set(row.title.toLowerCase().match(/\b[a-z][a-z0-9]{3,19}\b/g) || [])) {
        if (ignore.has(word)) continue;
        if (!groups.has(word)) groups.set(word, new Set());
        groups.get(word).add(row.repo);
      }
    }
    return [...groups]
      .filter(([, s]) => s.size >= 2)
      .sort((a, b) => b[1].size - a[1].size)
      .slice(0, 8)
      .map(([key]) => [
        'word-' + key,
        '关键词 · ' + key,
        'Term · ' + key,
        new RegExp('\\b' + key + '\\b', 'i'),
      ]);
  }

  function rank(issues, query = '') {
    const open = issues.filter((i) => i.state === 'open');
    const closed = issues.filter((i) => i.state === 'closed');
    function group([id, zh, en, re, planZh, planEn]) {
      const active = open.filter((i) => re.test(i.title));
      const related = closed.filter((i) => re.test(i.title));
      const coverage = new Set(active.map((i) => i.repo)).size;
      const votes = active.reduce((n, i) => n + i.votes, 0);
      return { id, zh, en, planZh, planEn, open: active, closed: related, coverage, votes };
    }
    return categories
      .concat(extraTerms(open, query))
      .map(group)
      .filter((g) => g.open.length)
      .sort(
        (a, b) =>
          Number(a.id.startsWith('word-')) - Number(b.id.startsWith('word-')) ||
          b.coverage - a.coverage ||
          b.open.length - a.open.length ||
          b.votes - a.votes,
      );
  }

  function repoRow(item) {
    if (!slug.test(item.full_name) || item.private || (item.visibility && item.visibility !== 'public'))
      throw Error('private');
    return {
      name: item.full_name,
      stars: item.stargazers_count,
      description: (item.description || '').slice(0, 240),
      pushed: (item.pushed_at || '').slice(0, 10),
    };
  }
  function issueRow(item) {
    return {
      repo: item.repository_url.split('/repos/').pop(),
      number: item.number,
      title: item.title.slice(0, 240),
      state: item.state,
      updated: item.updated_at.slice(0, 10),
      votes: item.reactions?.['+1'] || 0,
      comments: item.comments,
      reason: item.state_reason || null,
    };
  }
  function parseNames(input) {
    const names = [
      ...new Set(
        input
          .trim()
          .split(/[\s,，]+/)
          .filter(Boolean)
          .map((n) => n.replace(/^https:\/\/github\.com\//i, '').replace(/\/$/, '')),
      ),
    ];
    if (names.length > 5 || names.some((n) => !slug.test(n))) throw Error('names');
    return names;
  }
  async function scan(query, names, call, stage = () => {}) {
    const warnings = [],
      totals = {},
      issues = new Map();
    stage('repositories');
    let repos;
    if (names.length) {
      repos = [];
      for (const name of names) repos.push(repoRow(await call('repos/' + name, {})));
      repos = repos.filter((r, n, a) => n === a.findIndex((s) => s.name === r.name));
    } else {
      const result = await call('search/repositories', {
        q: query + ' archived:false fork:false is:public',
        per_page: 8,
        sort: 'stars',
        order: 'desc',
      });
      if (result.incomplete_results) warnings.push('incomplete');
      repos = result.items.slice(0, 5).map(repoRow);
    }
    if (!repos.length) throw Error('empty');
    const prefix = repos.map((r) => 'repo:' + r.name).join(' ');
    for (const [state, sort, size] of [
      ['open', 'reactions-+1', 60],
      ['closed', 'reactions-+1', 60],
      ['closed', 'updated', 20],
    ]) {
      stage(state);
      let page;
      try {
        page = await call('search/issues', {
          q: prefix + ' is:issue is:' + state,
          per_page: size,
          sort,
          order: 'desc',
        });
      } catch (err) {
        if (state === 'open' || err.name === 'AbortError') throw err;
        warnings.push(sort === 'updated' ? 'recent' : 'closed');
        break;
      }
      if (page.incomplete_results) warnings.push('incomplete');
      totals[state] = page.total_count;
      for (const item of page.items) {
        if (item.pull_request) continue;
        const row = issueRow(item);
        if (repos.some((r) => r.name === row.repo)) issues.set(row.repo + '#' + row.number, row);
      }
    }
    return {
      query,
      names,
      date: new Date().toISOString().slice(0, 10),
      repos,
      issues: [...issues.values()],
      totals,
      warnings,
    };
  }
  function byAge(rows, date, days) {
    if (!days) return rows;
    const end = Date.parse(date);
    return rows.filter((i) => {
      const age = end - Date.parse(i.updated);
      return age >= 0 && age < days * 86400000;
    });
  }
  return { keywords, rank, scan, parseNames, slug, byAge };
})();
if (typeof module !== 'undefined') module.exports = Trail;
