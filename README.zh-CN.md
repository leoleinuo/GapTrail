<p align="center">
  <img src=".github/media/cover-zh.webp" width="100%" alt="GapTrail — 从 GitHub Issue 发现产品需求">
</p>

<p align="center">
  <strong>同类产品的用户，反复在提哪些需求？</strong><br>
  输入一个产品想法，或指定最多 5 个公开仓库。用 GapTrail 对照未关闭的需求和已关闭的讨论，导出一份带原帖链接的 Markdown 调研简报。
</p>

<p align="center">
  <a href="https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html"><img src=".github/media/get-zh.png" width="131" alt="下载 GapTrail"></a>&nbsp;
  <a href="examples/automatic-recording.zh-CN.md"><img src=".github/media/sample-zh.png" width="137" alt="查看简报示例"></a>
</p>

<p align="center">
  <a href="README.md"><strong>English</strong></a> &nbsp;·&nbsp;
  <a href="#快速开始">快速开始</a> &nbsp;·&nbsp;
  <a href="docs/guide.zh-CN.md">使用指南</a> &nbsp;·&nbsp;
  <a href="https://github.com/leoleinuo/GapTrail/releases">版本记录</a>
</p>

## 调研示例 · 会议助手值得做自动录制吗？

以「AI 会议转写」为例，GapTrail 在 [5 个项目的 139 条样本](web/sample.json)中找到了 **4 条未关闭的自动录制需求**。截至 2026 年 12 月 25 日，只有 **1 条**在最近 90 天内更新过。

![GapTrail 显示 4 条未关闭的自动录制需求，以及 1 条标记为已完成的相关讨论。](.github/media/evidence-zh.webp)

<p align="center"><a href=".github/media/tour-zh.gif?raw=true">观看操作演示</a> &nbsp;·&nbsp; <a href="examples/automatic-recording.zh-CN.md">阅读调研简报</a> &nbsp;·&nbsp; <a href=".github/media/research-zh.png">查看完整界面</a></p>

| 证据 | 原帖里有哪些细节 |
| --- | --- |
| **4 条未关闭** | 用户分别想要[日历触发](https://github.com/Zackriya-Solutions/meetily/issues/449)、[识别会议](https://github.com/Zackriya-Solutions/meetily/issues/218)、[自动停止](https://github.com/Zackriya-Solutions/meetily/issues/531)和[按个人设置录制通话](https://github.com/silverstein/minutes/issues/867)。 |
| **1 条已关闭** | [Yogurt #147](https://github.com/FrigadeHQ/yogurt/issues/147) 标记为已完成。值得先试试它的会议检测开关。 |
| **1 条近期更新** | 筛选后仍未关闭的 [Minutes #867](https://github.com/silverstein/minutes/issues/867) 明确提到了 Microsoft Teams。 |

**第一步只做一个小实验。** 检测到 Teams 通话时弹窗请用户确认，暂不录音。分别播放 5 段通话和 5 段普通音频，记录漏报和误报次数，再决定要不要开发录制功能。

## 快速开始

1. **[下载 GapTrail.html](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html)**，双击用浏览器打开。内置示例可以离线查看，无需安装、登录或配置 API 密钥。
2. **查自己的点子。** 输入“我想做一个录屏工具”，或选择**指定仓库**。确认检索词后点击**开始侦察**。实时查询需要联网。
3. **核对证据。** 选择一个主题，打开原帖。取消勾选反馈最多的项目，或缩短时间范围，看看哪些需求仍然存在。
4. **分享结果。** 用**复制简报**分享单个主题，或用**导出报告**保存当前筛选范围内的全部主题。

<details>
<summary><strong>命令行运行</strong> · Python 3.10 及以上 · 仅使用标准库</summary>

```bash
git clone https://github.com/leoleinuo/GapTrail.git
cd GapTrail
python scout.py "screen recorder"
```

在 `reports/` 目录打开带时间戳的 HTML 文件。也可以指定项目对比，同时保存样本数据。

```bash
python scout.py --repos wulkano/Kap lihaoyun6/QuickRecorder -o comparison.html --json sample.json
```

[命令行参数和常见问题](docs/guide.zh-CN.md#命令行)

</details>

## 如何解读结果

- **排序依据。** 先看有多少个仓库出现同类未关闭反馈，再看条数和点赞。详见[取样和排序规则](docs/guide.zh-CN.md#取样与排序)。
- **判断边界。** 大仓库可能占据多数样本，标题可能含糊，旧帖也可能已经过时。软件按标题规则分组，用模板提出实验建议。维护者可能因重复或无计划而关帖，做决定前请核实原文。
- **数据去向。** 实查时，检索词或指定仓库名直接发往 GitHub。最近 5 次成功结果保存在浏览器本地。GapTrail 没有应用后端或统计埋点，也不调用大模型。详见[数据处理说明](docs/guide.zh-CN.md#数据处理)。

---

[参与贡献](CONTRIBUTING.md) &nbsp;·&nbsp; [反馈问题](https://github.com/leoleinuo/GapTrail/issues/new) &nbsp;·&nbsp; [MIT 许可证](LICENSE) &nbsp;·&nbsp; [English](README.md)
