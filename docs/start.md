# GapTrail Studio

[简体中文指南](https://github.com/leoleinuo/GapTrail/blob/main/docs/studio.zh-CN.md) · [English manual](https://github.com/leoleinuo/GapTrail/blob/main/docs/studio.md) · [Source](https://github.com/leoleinuo/GapTrail)

## 开始使用

1. 把整个 ZIP 解压到可写目录。Windows x64 免安装版已含运行环境，标准版还需 Python 3.10+ 和 Node.js 20+。请安装 Edge 或 Chrome。
2. Windows 双击 `start-studio.cmd`。其他系统在解压目录执行 `python3 studio.py`。保持终端打开，按 Ctrl+C 退出。
3. 在 Ollama 中准备本机模型或启动 LM Studio 本地服务，点击 **重新检测**。使用 Claude Code 前请核对当前服务商，确认后可能联网发送项目内容并计费。发行包不含模型、账号或密钥。
4. 在 **AI 自动交付** 输入一句需求，或点选报价工具、发布清单、客户跟进表任一示例，点击 **开始制作**。通过检查和 AI 评审后可以预览、下载成品或交付资料。要改版时补充反馈，之前的版本依然保留。
5. 没有模型也可以选择 **手动工作流 → 工期估算器**，体验浏览器测试、体验验收和本地交付。

**从旧版升级**　0.4.x 及更早版本需要先停止旧服务，保留旧目录，首次启动新版前把整个 `.gaptrail/` 复制到新版 `studio.py` 旁。0.5.0 起使用默认工作区的发行版可在侧栏点击 **检查更新 → 一键升级**。先保存所有窗口的修改并等待任务完成，升级时保持终端打开。切换成功后原入口会启动新版。保留各版本目录，回退时在旧目录使用 `.\start-studio.cmd --this-version` 或 `python3 studio.py --this-version`。0.4.x 及更早版本直接启动即可。两边后续修改不会自动合并。

工作区保存在 `.gaptrail/`，未额外加密。手动升级前关闭程序并备份整个目录。请勿输入凭据。AI 可能犯错，请检查生成代码、数据、版权和资料后再使用或分享。

## Get started

1. Extract the entire ZIP to a writable folder. Windows x64 portable includes the runtimes. The standard ZIP requires Python 3.10+ and Node.js 20+. Install Edge or Chrome.
2. On Windows double-click `start-studio.cmd`. On macOS or Linux run `python3 studio.py`. Keep that terminal open. Stop the server with Ctrl+C.
3. Prepare a local model with Ollama or start the LM Studio local server and select **Refresh**. Claude Code can send content to its configured provider and incur charges after confirmation. No models, accounts or keys are included.
4. In **AI delivery** enter a request or pick an example, then choose **Start building**. Preview or download after checks and AI review. Request a change to create a new version and keep the old one.
5. Without a model, try **Guided workflow → Delivery estimator** to explore browser tests, approval and local release.

**Upgrades** · From 0.4.x or earlier, stop Studio, keep the old installation and copy its entire `.gaptrail/` next to the new `studio.py` before first launch. From 0.5.0, use **Check for updates → Update now** in the sidebar with the default workspace. Save all edits, wait for tasks to finish and leave the terminal open. The original launcher follows a successful update. Keep the version folders together. To roll back, run `.\start-studio.cmd --this-version` or `python3 studio.py --this-version` in the earlier folder. Start pre-0.5.0 installations normally. Later edits stay in their respective folders.

Stop Studio and back up the unencrypted `.gaptrail/` folder before a manual upgrade. Keep credentials out of requests. Review generated files and internal records before use or sharing. AI can make mistakes.

See `release.json` for the installed version and `CHANGELOG.md` for upgrade and rollback instructions. 版本信息见 `release.json`，升级和回退说明见 `CHANGELOG.md`。

The Windows x64 portable build bundles unmodified Python and Node.js binaries. See `runtime/python/LICENSE.txt`, `runtime/python/GAPTRAIL.txt`, `runtime/node/LICENSE` and `runtime/sources.json` for terms, the Python path adjustment and official artifact hashes.

GapTrail is MIT licensed. The bundled playwright-core distribution includes its own LICENSE, NOTICE and ThirdPartyNotices.txt under `node_modules/playwright-core/`.
