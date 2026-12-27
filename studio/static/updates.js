'use strict';

const releasePage = 'https://github.com/leoleinuo/GapTrail/releases';
const runningUpdate = ['downloading', 'verifying', 'extracting', 'copying', 'starting', 'ready'];
let updateTimer = 0,
  updateInFlight = false;

function updateError(code) {
  const notices = {
    network: t(
      '无法连接 GitHub。检查网络后重试，或打开发布页。',
      'Could not reach GitHub. Check your connection or open Releases.',
    ),
    rate: t(
      'GitHub 暂时限制了检查请求，请稍后重试。',
      'GitHub temporarily limited update checks. Try again later.',
    ),
    package: t('该发行包不完整或不适用于这台电脑。', 'The package is incomplete or incompatible.'),
    integrity: t(
      '安装包大小或 SHA-256 校验失败。请重新检查更新。',
      'The package size or SHA-256 check failed. Check again.',
    ),
    origin: t('无法确认下载来源，已停止。', 'Unexpected download source. Update stopped.'),
    exists: t(
      '目标版本目录已存在。为保护里面的数据，已停止升级。',
      'The target folder already exists. Its contents were left untouched.',
    ),
    cache: t(
      '下载目录中已有同名文件，校验未通过。请移走该文件后重试。',
      'An existing download failed verification. Move it aside before retrying.',
    ),
    storage: t(
      '检查安装目录和下载目录的写入权限与可用空间。',
      'Check free space and write access to the install and download folders.',
    ),
    backup: t(
      '未能复制或验证工作区。请检查磁盘空间和数据库。',
      'Workspace copy or validation failed. Check storage and database access.',
    ),
    startup: t(
      '新版启动检查失败，原来的工作台仍然可用。',
      'The new version did not start correctly. This installation is still active.',
    ),
  };
  return (
    notices[code] ||
    t(
      '无法完成更新。原版和本地数据已保留。',
      'Could not complete the update. This version and its data were kept.',
    )
  );
}

function updateDialog(state) {
  const { phase, current, latest, size, manual, received, platform } = state;
  const running = runningUpdate.includes(phase);
  updateInFlight = running;
  $('dismiss').hidden = running;
  const step = {
    checking: t('正在检查 GitHub 正式版…', 'Checking GitHub releases…'),
    downloading: t('正在下载安装包', 'Downloading package'),
    verifying: t('正在核对 SHA-256', 'Verifying SHA-256'),
    extracting: t('正在解压到新目录', 'Extracting to a new folder'),
    copying: t('正在复制并校验本地数据', 'Copying and verifying the workspace'),
    starting: t('正在试启动新版', 'Testing the new version'),
    ready: t('升级完成，正在打开新版', 'Updated. Opening Studio…'),
    available: t('发现新版本', 'Update available'),
    current: t('已经是最新版本', 'You’re up to date'),
    error: t('更新未完成', 'Update unavailable'),
  }[phase];
  const downloading = phase === 'downloading';
  const percent = downloading && size ? Math.min(100, Math.floor((received / size) * 100)) : 0;
  const fmt = (n) => (n / 1048576).toFixed(1) + ' MB';
  let content =
    '<div class="stack updatePanel" id="updatePanel" role="status"><div class="line"><div class="row">' +
    '<span class="updateMark">' +
    icon(phase === 'current' || phase === 'ready' ? 'tick' : 'update') +
    '</span><h2>' +
    esc(step) +
    '</h2></div>' +
    (downloading ? badge(percent + '%') : '') +
    '</div>' +
    '<div class="two">' +
    fact(t('当前版本', 'Installed'), 'v' + current) +
    fact(t('最新正式版', 'Latest stable'), latest ? 'v' + latest : '—') +
    '</div>';
  if (phase === 'available') {
    content +=
      '<div><h3>' +
      esc(state.title) +
      '</h3><small>' +
      esc(platform === 'windows-x64' ? 'Windows x64' : t('标准版', 'Standard')) +
      ' · ' +
      fmt(size) +
      '</small></div>';
    if (manual) {
      content += note(
        manual === 'previous'
          ? t(
              '已保留这个旧版本，请从新版检查更新。',
              'This is an archived installation. Check from the newer version.',
            )
          : manual === 'source'
            ? t(
                '当前为源码环境。请从发布页获取新版，项目文件会保持原样。',
                'This is a source checkout. Get the new package from Releases.',
              )
            : t(
                '当前使用自定义数据目录。请关闭程序，备份该目录，再手动升级。',
                'This workspace uses a custom data directory. Stop Studio and back it up before upgrading manually.',
              ),
      );
    } else {
      content +=
        '<p>' +
        t(
          '升级会保留旧版，复制项目和本机配置。新版启动成功后会自动切换。请先保存所有窗口里的修改。',
          'Your previous installation stays available. Studio copies your projects and local settings, then switches after the new version starts. Save changes in every window first.',
        ) +
        '</p>';
      if (dirty)
        content += note(
          t(
            '当前还有未保存的内容。请先保存或完成编辑，再检查更新。',
            'Finish or save the current draft before updating.',
          ),
          'alert',
        );
      else
        content +=
          '<small>' +
          t(
            '校验安装包 · 备份工作区 · 保留旧版',
            'SHA-256 verification · Workspace copy · Previous version retained',
          ) +
          '</small>';
    }
  } else if (phase === 'error') {
    content += note(state.message || updateError(state.error), 'alert');
  } else if (phase === 'current') {
    content +=
      '<p>' +
      t(
        '当前版本无需升级。下次点击「检查更新」即可查看新的正式版。',
        'No upgrade is needed. Check again whenever you want to see the latest release.',
      ) +
      '</p>';
  } else {
    content +=
      '<progress aria-label="' +
      esc(step) +
      '" max="100" ' +
      (downloading ? 'value="' + percent + '"' : '') +
      '></progress>';
    if (downloading) content += '<small>' + fmt(received) + ' / ' + fmt(size) + '</small>';
    content +=
      '<p>' +
      (running
        ? t('请保持工作台和终端开启。', 'Keep Studio and the terminal open.')
        : t(
            '只查询公开版本信息，不会上传项目、模型或密钥。',
            'Checks public releases only. Your projects, models and keys stay on this computer.',
          )) +
      '</p>';
  }
  if (!running && phase !== 'checking') {
    const release = latest ? releasePage + '/tag/v' + encodeURIComponent(latest) : releasePage;
    content +=
      '<div class="line updateFooter"><a href="' +
      release +
      '" rel="noopener noreferrer" target="_blank">' +
      t('查看发布说明', 'Release notes') +
      ' ↗</a>' +
      (phase === 'available' && !manual && !dirty
        ? btn('upgradeStudio', t('一键升级', 'Update now') + ' · v' + latest, 'primary', 'down')
        : phase === 'current' || phase === 'available'
          ? btn('finishCheck', t('关闭', 'Close'))
          : btn('retryUpdate', t('重新检查', 'Try again'), 'primary', 'update')) +
      '</div>';
  }
  modal(t('软件更新', 'Studio updates'), content + '</div>');
  bind('finishCheck', () => $('modal').close());
  bind('retryUpdate', openUpdates);
  bind('upgradeStudio', async () => {
    if (dirty || updateInFlight) return;
    $('upgradeStudio').disabled = true;
    $('dismiss').hidden = true;
    updateInFlight = true;
    try {
      const result = await api('studio-update', { action: 'install', version: latest, ticket: state.ticket });
      await observeUpdate(result);
    } catch (err) {
      updateDialog({ current, phase: 'error', message: err.message });
    }
  });
}

function stillChecking(panel) {
  return panel && $('updatePanel') === panel && $('modal').open;
}

async function observeUpdate(state, failures = 0) {
  clearTimeout(updateTimer);
  if (state) {
    if (dirty && runningUpdate.includes(state.phase)) {
      updateInFlight = false;
      $('dismiss').hidden = false;
      modal(
        t('软件更新', 'Studio updates'),
        note(
          t(
            '另一个窗口正在升级。请先复制本页未保存的内容，升级完成后从原入口打开新版。',
            'Another window started the update. Copy any unsaved work here. Use your usual launcher when the update finishes.',
          ),
          'alert',
        ),
      );
      return;
    }
    updateDialog(state);
    if (state.phase === 'ready' && Number.isInteger(state.port) && state.port > 0 && state.port <= 65535) {
      const hash = location.hash;
      location.replace('http://127.0.0.1:' + state.port + '/' + hash);
      return;
    }
    if (state.phase !== 'checking' && !runningUpdate.includes(state.phase)) return;
  }
  const panel = $('updatePanel');
  updateTimer = setTimeout(async () => {
    if (!stillChecking(panel)) return;
    try {
      const result = await api('studio-update');
      if (stillChecking(panel)) await observeUpdate(result);
    } catch {
      if (!stillChecking(panel)) return;
      if (failures < 4) return observeUpdate(null, failures + 1);
      updateDialog({
        phase: 'error',
        current: document.querySelector('meta[name=studio-version]').content,
        message: t(
          '工作台连接中断。请从原启动入口重新打开。',
          'Connection lost. Reopen Studio from your usual launcher.',
        ),
      });
    }
  }, 650);
}

async function openUpdates() {
  if (updateInFlight) return;
  const current = document.querySelector('meta[name=studio-version]').content;
  $('rail').classList.remove('visible');
  clearTimeout(updateTimer);
  updateDialog({ phase: 'checking', current });
  const panel = $('updatePanel');
  try {
    const result = await api('studio-update', { action: 'check' });
    if (stillChecking(panel)) await observeUpdate(result);
  } catch (err) {
    if (stillChecking(panel)) updateDialog({ current, phase: 'error', message: err.message });
  }
}
document.getElementById('modal').addEventListener('cancel', (event) => {
  if (updateInFlight) event.preventDefault();
});
