<p align="center">
  <img src=".github/media/studio-cover-zh.webp" width="100%" alt="GapTrail Studio — 说出需求，AI 制作并验证交付物">
</p>

<p align="center">
  <strong>说出需求，让 AI 制作并验证成品。</strong><br>
  用自己电脑上的模型环境生成单页应用、Markdown 文档或 CSV 表格。工作台自动规划、制作、检查和修复，完成后直接下载。
</p>

<p align="center">
  <a href="https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio-Windows-x64.zip"><img src=".github/media/studio-get-zh.png" width="185" alt="下载 Windows x64 免安装版"></a>&nbsp;
  <a href="https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio.zip"><img src=".github/media/studio-standard-zh.png" width="126" alt="下载标准版 ZIP"></a>&nbsp;
  <a href="https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html"><img src=".github/media/studio-sample-zh.png" width="163" alt="下载独立调研版"></a>
</p>

<p align="center">
  <a href="README.md"><strong>English</strong></a> &nbsp;·&nbsp;
  <a href="#快速开始">快速开始</a> &nbsp;·&nbsp;
  <a href="docs/studio.zh-CN.md">工作台手册</a> &nbsp;·&nbsp;
  <a href="docs/guide.zh-CN.md">调研指南</a> &nbsp;·&nbsp;
  <a href="CHANGELOG.md">更新日志</a> &nbsp;·&nbsp;
  <a href="https://github.com/leoleinuo/GapTrail/releases">历史版本</a>
</p>

![自动交付首页输入报价计算器需求，选择本机服务后即可开始制作。](.github/media/studio-automatic-zh.webp)

## 快速开始

1. **下载并完整解压** [Windows x64 免安装版](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio-Windows-x64.zip) 或[标准版](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio.zip)。免安装版内置 Python、Node.js 和 Playwright Core。标准版需要 Python 3.10+ 和 Node.js 20+。网页测试需要 Edge 或 Chrome。
2. **使用自己的模型环境**。在 Ollama 中准备本地对话模型，或启动 LM Studio 本地服务。也可以确认后使用已安装的 Claude Code。[环境适配和隐私](docs/studio.zh-CN.md#模型环境)
3. **启动工作台**。Windows 双击 `start-studio.cmd`，macOS 和 Linux 执行 `python3 studio.py`。保持终端打开，在 **AI 自动交付** 里描述需求，点击 **开始制作**。
4. **预览并下载成品**。展开 **查看过程与验收证据** 可以核对实测结果。需要改动时，补充一句反馈即可制作下一版。

> **试着输入**　做一个手机上也能用的项目报价工具。工时乘以时薪，再按百分比优惠。空值或负数要提示错误。10 小时、时薪 50 元、优惠 10% 时应该显示 450.00 元。

还没有模型时，可以选择 **手动工作流 → 工期估算器**，用内置示例离线体验测试、验收和交付。[复现修复过程](docs/studio.zh-CN.md#复现一次修复)

**已经安装过？** 从 v0.5.0 起，使用默认数据目录的发行版支持 **侧栏 → 检查更新 → 一键升级**。早期版本需先关闭旧程序，把新包解压到独立目录，首次启动前复制旧版的整个 `.gaptrail/` 文件夹。[迁移与回退指南](docs/studio.zh-CN.md#工作台更新)

<details>
<summary><strong>从源码启动</strong></summary>

```bash
git clone https://github.com/leoleinuo/GapTrail.git
cd GapTrail
npm ci --ignore-scripts
python studio.py
```

部分系统使用 `python3`。按 Ctrl+C 停止服务。升级前备份 `.gaptrail/`。[常见问题](docs/studio.zh-CN.md#常见问题)

</details>

## 能交付什么

| 你想要的产品 | 下载文件 | 自动检查 |
| --- | --- | --- |
| 报价工具、交互式清单 | `index.html` | 在手机和桌面宽度下实际输入、点击、核对结果。脚本报错、横向溢出、缺少输入标签等问题会拦截交付。 |
| 发布方案、回退操作手册 | `document.md` | 标题、章节顺序、正文是否为空、未完成占位符和部分高风险标记或命令。 |
| 带虚构示例的客户跟进表 | `data.csv` | 表头唯一性、必需列、每行列数和常见表格公式前缀。 |

可以只下载成品，也可以保存 **交付资料 ZIP**，其中另有 `START.md` 和 `delivery.json`。资料记录方案选择、验收步骤、实测结果、修复、AI 评审和文件的 SHA-256 摘要。对外分享前请检查是否包含内部信息。

## 一份成品怎样通过验收

1. **先定目标**。产品会话把需求整理成可观察的结果，识别超出能力范围的任务。方案会话比较两条实现路径，评估隐私、授权和失败风险。
2. **先写验收，再制作**。设计会话定义交互或文件结构，测试会话提前写好验收条件。修复会话只能改成品，不能改测试来换取通过。
3. **实测并复核**。工作台独立执行检查。新的 AI 会话对照原需求、成品和证据做体验评审。检查失败或评审退回时，最多自动修复并复测两次。
4. **保留每一版**。只有同一份成品通过检查和评审后，才会开放下载。收到反馈后另建版本，网页应用还会复跑最多八组旧场景。之前的版本保留下载入口。

在工作台目录对可信交付包执行 `python verify.py path/to/product.zip` 就能复验，不需要模型或原项目数据库。免安装版用 `runtime\python\python.exe` 替代 `python`。复验用于检查文件和记录的一致性、重跑测试。实际使用前仍要核对代码、事实、授权和业务需求。

[工作流实现](studio/workflow.py) · [自动交付测试](tests/test_auto.py) · [浏览器端到端测试](tests/studio.e2e.cjs) · [研发方法与规则版本](docs/studio.zh-CN.md#方法演进)

<details>
<summary><strong>看一次真实计算错误怎样被拦下</strong></summary>

在手动工作流的工期估算器测试里，把向上取整 `Math.ceil` 改为向下取整 `Math.floor`，工期就少算了一天。浏览器在 390 和 1366 像素两个宽度都发现了错误。

![需求 R1 应为 4 天，实际得到 3 天。系统记录缺陷 D1，退回开发。](.github/media/studio-defect-zh.webp)

| 构建 | 检查结果 | 处理 |
| --- | --- | --- |
| 1 | **4/6** | 登记缺陷并保存失败截图。 |
| 2 | **6/6** | 修正计算后，模拟验收又提出增加 ETA 标题和回归检查。 |
| 3 | **8/8** | 新旧场景在两个宽度下全部通过，进入交付和反馈环节。 |

[复现过程](docs/studio.zh-CN.md#复现一次修复) · [浏览器步骤](docs/studio.zh-CN.md#浏览器步骤) · [交付界面](.github/media/studio-live-zh.webp)

</details>

## 隐私与适用范围

工作台只监听本机地址，项目保存在本地 SQLite 中。发行包不含模型权重、个人配置或凭据。本地适配器使用固定回环地址，请自行确认服务端是否转发请求。**Claude Code 可能将项目内容发给当前配置的服务商并产生费用**，包括由 CC Switch 管理的配置。调用前工作台会要求确认。请勿把密钥放入需求或文件。

当前可交付自包含的单页工具、文档和 CSV 数据。暂不支持部署后端、开通账号、制作原生软件或控制硬件。AI 评审可能漏掉问题，请只运行可信代码。[数据与安全](docs/studio.zh-CN.md#数据与安全)

## 从 GitHub 发现真实需求

创意侦察可以横向比较多个开源仓库。五款会议工具的 [139 条 Issue 样本](web/sample.json)中，两个项目共有 4 条未关闭的自动录制需求，另有 1 条相关讨论标记为已完成。核实原帖后点击 **用 AI 做网页工具**，即可在输入框中修改需求和摘录。也可以将完整简报带入手动工作流。实查和可选的版本核对会访问 GitHub。

[阅读简报](examples/automatic-recording.zh-CN.md) · [调研演示](.github/media/tour-zh.gif?raw=true) · [独立调研版](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html) · [Python 命令行](docs/guide.zh-CN.md#命令行)

---

[参与贡献](CONTRIBUTING.md) &nbsp;·&nbsp; [反馈问题](https://github.com/leoleinuo/GapTrail/issues/new) &nbsp;·&nbsp; [MIT 许可证](LICENSE) &nbsp;·&nbsp; [English](README.md)
