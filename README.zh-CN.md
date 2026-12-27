<p align="center"><img src=".github/media/mark.svg" width="72" alt=""></p>
<h1 align="center">GapTrail</h1>
<p align="center"><strong>有了产品想法，先看看同类项目的用户还在为什么发愁。</strong><br>
对比多个 GitHub 仓库的公开反馈，核对已经关闭的讨论，把下一步值得验证的问题整理成简报。</p>
<p align="center">
  <a href=".github/media/walkthrough-zh.gif"><strong>查看演示</strong></a> &nbsp; · &nbsp;
  <a href="https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html">下载单文件版</a> &nbsp; · &nbsp;
  <a href="README.md">English</a>
</p>

[![GapTrail 比较 5 个 AI 会议转写项目中的反馈，并列出相关的已关闭记录](.github/media/research-zh.png)](.github/media/walkthrough-zh.gif)

## 用 30 秒看懂一次判断

假设你想做一款会议助手。好几个项目都有人要求“自动录制”，这个功能值得做吗？

打开下载的网页，选择**自动录制与停止**。随附快照里，两个项目共有四条未关闭的反馈。仔细看，它们分别在问不同的问题。

| 原始讨论 | 值得核实的细节 |
| --- | --- |
| [Meetily #449](https://github.com/Zackriya-Solutions/meetily/issues/449) | 日历能不能触发录制开始和结束？ |
| [Meetily #218](https://github.com/Zackriya-Solutions/meetily/issues/218) | 应用能不能识别会议已经开始？ |
| [Meetily #531](https://github.com/Zackriya-Solutions/meetily/issues/531) | 如果大家都离开了，能不能自动停止？ |
| [Minutes #867](https://github.com/silverstein/minutes/issues/867) | 用户能否自行决定是否为 Teams 通话开启检测？ |
| [Yogurt #147](https://github.com/FrigadeHQ/yogurt/issues/147) | 相关开关已标记为完成。值得先试试它在哪些情况下会漏报。 |

![从相似需求找到已关闭的讨论，并复制验证简报](.github/media/walkthrough-zh.gif)

**第一步可以只做一个实验。**只在识别到通话时提示用户确认，不实际录音。分别播放五次会议和五次普通音频，看看会误报和漏报几次。

原始线索来自[内置数据快照](web/sample.json)，原帖状态可能变化。实验是供你选择的验证方法。

## 查自己的点子

1. 下载 [GapTrail.html](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html)，双击即可在浏览器打开。示例可以离线使用。
2. 输入“我想做一个录屏工具”。检查下方的**检索词**，可以改为更准确的英文短语，也可以指定最多五个公开仓库。
3. 点击**开始侦察**。取消勾选反馈最多的仓库，或者只看近 90 天更新的样本，观察结论是否还成立。
4. 打开原帖读上下文。**复制简报**可以把一个方向交给同事或 AI 继续分析，**导出报告**会把当前选中的仓库和时间范围保存为 Markdown 文件。

无需安装程序、注册账号或配置模型密钥。工具栏可切换中英文。

## 怎么排出优先级

| 环节 | 规则 |
| --- | --- |
| 查找项目 | 在未归档、非派生的公开仓库中按星标数取前五个，也可以自己指定。 |
| 选取样本 | 跨仓库合并查询，取获赞较多的未关闭和已关闭 Issue 各至多 60 条，再补充最近更新的已关闭记录至多 20 条。排除 PR，按链接去重。 |
| 归类 | 用[可检查的规则](web/core.js)匹配标题，同一条可命中多个主题。未分类标题里跨仓库重复出现的英文词放在后面。 |
| 排序 | 已知主题先比未关闭反馈覆盖的仓库数，再比反馈条数，最后看点赞。仓库星标数不参与这一步。 |
| 核对 | 单独展示相关的已关闭记录，区分已完成、重复和无计划等状态。实际交付情况要看原帖和现有产品。 |

**判断边界**　大仓库容易占据多数样本。时间筛选只在已有样本上按快照日期回看。标题可能误判，关闭也不等于解决，不能用这些结果推断市场规模和付费意愿。实验建议来自模板。当前版本不读取评论正文，也不调用大模型。

## Python 命令行

使用 Python 3.10 及以上版本，无需安装额外库。

```bash
git clone https://github.com/leoleinuo/GapTrail.git
cd GapTrail
python scout.py "screen recorder"
python scout.py --repos wulkano/Kap lihaoyun6/QuickRecorder -o comparison.html
```

第一条查询把带时间戳的网页保存到 `reports/`，第二条把指定仓库的对比保存为 `comparison.html`。加上 `--json snapshot.json` 可以保留精简数据。

## 隐私与访问限制

- 实查时会将检索词或指定仓库名直接发往 [GitHub API](https://docs.github.com/en/rest/search/search)。生僻词可能原样发出，发送前请检查，不要输入机密。
- 最近五次成功检索仅保存在浏览器本地，可在**历史记录**中清空。没有应用后端和统计埋点。
- 一次常规查询使用四次 API 请求。遇到限流请稍后重试。命令行支持通过 `GAPTRAIL_TOKEN` 环境变量提供只读令牌，请勿将令牌提交到仓库。
- Issue 标题来自外部用户。将简报交给 AI 时，请将标题当作引用资料处理。

## 参与改进

如果发现某条反馈被分错了，欢迎提供一条应该命中的标题和一条相似但不该命中的标题。构建和测试方法见[贡献指南](CONTRIBUTING.md)。

代码采用 [MIT 许可证](LICENSE)。示例中的公开 GitHub 元数据归各自作者所有。GapTrail 是独立项目。
