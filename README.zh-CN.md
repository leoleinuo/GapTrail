<p align="center">
  <img src=".github/media/studio-cover-zh.webp" width="100%" alt="GapTrail Studio — 从用户需求到可验收的 Web 产品">
</p>

<p align="center">
  <strong>把一个想法做成能运行、能验收、能交付的单页 Web 应用。</strong><br>
  从自己的需求或 GitHub 用户反馈出发，写下验收条件，让浏览器实测。发现问题就退回开发，确认修复后交付源码和测试记录。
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

![工作台新建项目页，可选反馈收集台、工期估算器或自定义 HTML，右侧显示完整的八个交付阶段。](.github/media/studio-new-zh.webp)

## 快速开始

**[Windows x64 免安装版](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio-Windows-x64.zip)** 已内置 Python、Node.js 和 Playwright Core，电脑只需装有 Edge 或 Chrome。macOS、Linux 或已有 Python 3.10+ 和 Node.js 20+ 环境的用户可以下载**[标准版](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio.zip)**，同样需要 Edge 或 Chrome。两种版本的内置示例都支持离线体验，无需注册或配置模型。

从 0.2.0 升级时，请先退出旧版，再将旧目录的 `.gaptrail/` 复制到新版目录。[查看升级与回退说明](CHANGELOG.md)

1. 完整解压 ZIP。Windows 双击 `start-studio.cmd`。macOS 或 Linux 在解压目录执行 `python3 studio.py`。
2. 选择**工期估算器**。核对三条需求，填写负责人，检查预算，确认设计。示例已附可编辑的源码和测试步骤。
3. 核对开发任务，填写提交说明，提交构建并运行全部测试。进入体验验收后，输入 **20 小时、每天 6 小时**，应得到 **4 个工作日**。
4. 确认体验，写下回退条件和操作，创建本地版本。下载产品包并解压，打开 `index.html` 即可使用。整包还含内部记录和截图，分享前请检查。

<details>
<summary><strong>从源码启动</strong></summary>

```bash
git clone https://github.com/leoleinuo/GapTrail.git
cd GapTrail
npm ci --ignore-scripts
python studio.py
```

部分系统使用 `python3`。保持终端开启，按 Ctrl+C 停止服务。更换安装目录前请备份 `.gaptrail/`。[安装与常见问题](docs/studio.zh-CN.md)

</details>

## 一次被拦下的交付

在[浏览器端到端测试](tests/studio.e2e.cjs)中，我们故意把向上取整 `Math.ceil` 改成向下取整 `Math.floor`，工期就少算了一天。浏览器在 390 和 1366 像素两个屏宽都发现了这个错误。

![需求 R1 应该得到 4 天，实际得到 3 天。系统记录缺陷 D1，并退回开发与修复。](.github/media/studio-defect-zh.webp)

| 构建 | 浏览器检查 | 处理结果 |
| --- | --- | --- |
| 第 1 次 | **4/6** | 需求 R1 在两个屏宽上都失败。系统记录缺陷、截图，退回开发。 |
| 第 2 次 | **6/6** | 工期已修复。模拟体验验收时，要求标题明确标注 ETA，并追加回归步骤 `text h1 ETA`。 |
| 第 3 次 | **8/8** | 新增检查也在两个屏宽上通过。测试继续走完验收、交付和下一轮反馈。 |

[查看交付界面](.github/media/studio-live-zh.webp) · [复现修复过程](docs/studio.zh-CN.md#复现一次修复) · [编写浏览器测试](docs/studio.zh-CN.md#浏览器步骤)

## 每一环如何衔接

| 阶段 | 你做的决定 | 工作台负责的记录和检查 |
| --- | --- | --- |
| 需求定义 → 方案决策 | 定义用户、目标和成功指标，比较两条实现路径 | 验收编号、负责人、风险、工期、成本和预算上限 |
| 交互与设计 → 开发与修复 | 为每条需求指定开发任务和测试步骤，编辑或导入 HTML | 每次提交的源码快照和 SHA-256 摘要 |
| 自动化测试 → 体验验收 | 运行 Playwright，亲自试用同一份构建，决定退回或通过 | 各屏宽结果、失败步骤、修复说明和回归检查 |
| 打包交付 → 运营与反馈 | 下载版本、回退或开始新一轮 | 版本归档、回退预案、实测指标、预计与实际工时对比 |

**使用你自己的编程工具。** 导出含 `TASK.md`、`PRODUCT.md`、`checks.json` 和代码的工作包，改好 `index.html` 再导回测试。可选的本机 Ollama 模型能起草需求、方案、测试和修复代码，采用和验收由你决定。

**独立复验交付物。** 在工作台目录对可信产品包执行 `python verify.py path/to/product.zip`，程序会核对验收记录并重新运行浏览器检查，无需原项目数据库。免安装版请把命令中的 `python` 换成 `runtime\python\python.exe`。

**按迭代改进研发方法。** 屏宽、重复次数和基础无障碍检查都可按版本保存。工作台支持核对 Spec Kit 和 Playwright 的官方新版本，进行中的迭代沿用原有规则。[方法演进与数据处理](docs/studio.zh-CN.md#方法演进)

## 从真实用户反馈出发

在**创意侦察**中对比 GitHub 公开项目。以五款会议工具的 [139 条 Issue 样本](web/sample.json) 为例，两个项目中共有 4 条未关闭的自动录制需求，另有 1 条相关讨论标记为已完成。核实原帖后，点击**带入研发工作台**，就能把选中的主题和证据放进项目。

[阅读简报](examples/automatic-recording.zh-CN.md) · [观看调研动图](.github/media/tour-zh.gif?raw=true) · [下载独立调研版](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html) · [Python 命令行](docs/guide.zh-CN.md#命令行)

## 适用范围与隐私

Studio 面向本地单用户，支持把 HTML、CSS 和 JavaScript 放在一个文件中的 Web 应用。交付物是可下载的产品包，多人账号、后端部署、网站托管和生产监控需另行安排。请只运行可信代码。实查和版本核对会访问 GitHub，项目数据保存在本机 SQLite 中。[查看运行边界](docs/studio.zh-CN.md#数据与安全)

---

[参与贡献](CONTRIBUTING.md) &nbsp;·&nbsp; [反馈问题](https://github.com/leoleinuo/GapTrail/issues/new) &nbsp;·&nbsp; [MIT 许可证](LICENSE) &nbsp;·&nbsp; [English](README.md)
