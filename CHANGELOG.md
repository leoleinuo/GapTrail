# Changelog

Each stable release has a Git tag, a GitHub Release and checksums for its downloadable files. Studio follows [Semantic Versioning](https://semver.org/). During 0.x development, a minor release may change how a workspace works. Keep a backup before upgrading.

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
