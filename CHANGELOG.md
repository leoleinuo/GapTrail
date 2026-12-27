# Changelog

Each stable release has a Git tag, a GitHub Release and checksums for its downloadable files. Studio follows [Semantic Versioning](https://semver.org/). During 0.x development, a minor release may change how a workspace works. Keep a backup before upgrading.

## 0.5.0 — 2026-12-27

[Download](https://github.com/leoleinuo/GapTrail/releases/tag/v0.5.0) · [Compare with 0.4.1](https://github.com/leoleinuo/GapTrail/compare/v0.4.1...v0.5.0)

- Open **Check for updates** in the sidebar to query the latest stable GapTrail Studio release. Updates are user-initiated. There is no background polling of GitHub.
- **Update now** verifies the matching ZIP against GitHub's published SHA-256, extracts to a sibling folder, backs up the SQLite workspace, copies local runtime settings and checks the new server before switching. Active jobs or writes block the update.
- Packaged installations with their default data directory can upgrade in place from the UI. The original launcher follows successful upgrades. Run that folder's launcher with `--this-version` to reopen its original data. Source checkouts and custom workspaces get release links.
- **First upgrade from 0.4.x or earlier** · Stop the old service, extract the whole new ZIP separately and copy the old `.gaptrail/` folder into the new folder before launching. Keep both folders. [Upgrade and rollback](docs/studio.md#studio-updates)

**中文说明** · 新增侧栏「检查更新」。旧版本需先独立解压一次新版并复制 `.gaptrail/`。以后使用默认数据目录的发行版可直接在工作台升级，保留旧目录和升级前的数据。源码和自定义数据目录请手动升级。[升级与回退](docs/studio.zh-CN.md#工作台更新)

## 0.4.1 — 2026-12-27

[Download](https://github.com/leoleinuo/GapTrail/releases/tag/v0.4.1) · [Compare with 0.4.0](https://github.com/leoleinuo/GapTrail/compare/v0.4.0...v0.4.1)

- Separate document headings from content goals before writing. Verify each heading, its position and nonempty body. AI review evaluates the meaning of the text, so a useful list can satisfy an objective without copying it verbatim.
- Show document and CSV acceptance criteria in the evidence panel. Preserve replay for previously delivered 0.4.0 files.
- Stop Studio and copy the old `.gaptrail/` into the new folder. Existing jobs keep their frozen tests. Start a new request to use the updated document workflow. Keep the 0.4.0 folder for rollback.

**中文说明** · 修复把整句内容要求当成文档标题而误判失败的问题。工作台分开验证章节结构和评审正文，保留旧版复验。关闭程序，将原 `.gaptrail/` 复制到新版目录。旧任务保留原验收标准，重新发起需求可使用新版规则。保留旧目录即可回退。

## 0.4.0 — 2026-12-27

[Download](https://github.com/leoleinuo/GapTrail/releases/tag/v0.4.0) · [Compare with 0.3.0](https://github.com/leoleinuo/GapTrail/compare/v0.3.0...v0.4.0)

- Open on **AI delivery**. One request starts separate sessions for scope, options, design, tests, implementation, review and handoff. The guided workflow remains available without a model.
- Discover Ollama and LM Studio on loopback or use an installed Claude Code CLI after explicit confirmation. The distributions contain no model weights, user settings or credentials.
- Build a single offline HTML app, Markdown document or CSV table. Automated checks and AI review must pass on the same version. Repair attempts are bounded. Preview, download or replay an approved delivery with `verify.py`.
- Resume interrupted jobs, request changes and retain prior versions. Related jobs receive distinct minor versions. Web app iterations carry forward up to eight previous browser scenarios.

**Upgrade from 0.3.0** · Stop Studio, keep the original installation and copy the entire `.gaptrail/` folder into a newly extracted 0.4.0 directory before launch. New tables hold automated jobs and version counters. Use separate database copies. For rollback stop 0.4.0 and start the previous version with its original data. Subsequent changes remain in their respective directories.

**中文升级说明** · 首页改为一句话自动交付，支持单页应用、Markdown 文档和 CSV 表格。手动工作流仍可离线使用。关闭旧版，完整备份并复制 `.gaptrail/` 到新版目录。新版会增加任务及版本记录表。回退时用原版和原数据启动，各版后续修改互相独立。

## 0.3.0 — 2026-12-27

[Download](https://github.com/leoleinuo/GapTrail/releases/tag/v0.3.0) · [Compare with 0.2.0](https://github.com/leoleinuo/GapTrail/compare/v0.2.0...v0.3.0)

- Added a Windows x64 distribution with Python 3.14.11, Node.js 24.24.0 and Playwright Core 1.66.1. Extract and run `start-studio.cmd`. Use an installed Edge or Chrome browser.
- Preserved the standard Studio ZIP for existing Python and Node installations and the single-file research app.
- Added versioned extraction folders and `release.json`. The command line, UI and new browser runs use the version from `package.json`.
- Added packaging checks for the tag, lockfile, changelog and official runtime digests. [Release procedure](https://github.com/leoleinuo/GapTrail/blob/v0.3.0/CONTRIBUTING.md#release-procedure)

**Upgrade from 0.2.0** · Stop Studio. Keep the old installation and copy its complete `.gaptrail/` folder into a newly extracted 0.3.0 folder before starting it. The SQLite schema is unchanged. Use a separate copy for each version. For a rollback, stop 0.3.0 and start the previous installation with its original data. Changes made after the copy stay in the new folder.

**中文升级说明** · 新增 Windows x64 免安装版。关闭旧工作台，保留原目录，将完整的 `.gaptrail/` 数据目录复制到新版解压目录再启动。数据库结构未变。回退时关闭新版，用旧版和原数据启动。两个目录各自保存后续修改。

## 0.2.0 — 2026-12-27

[Download](https://github.com/leoleinuo/GapTrail/releases/tag/v0.2.0) · [Compare with 0.1.0](https://github.com/leoleinuo/GapTrail/compare/v0.1.0...v0.2.0)

- Introduced the eight-stage local workspace with project discovery, browser testing, review, release archives and feedback.
- Added optional Ollama drafts, versioned quality policies and product ZIP replay.

## 0.1.0 — 2026-12-27

[Download](https://github.com/leoleinuo/GapTrail/releases/tag/v0.1.0)

- Released standalone GitHub issue research, bilingual reports and the Python command line.
