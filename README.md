<p align="center">
  <img src=".github/media/cover.webp" width="100%" alt="GapTrail — Product research with GitHub Issues">
</p>

<p align="center">
  <strong>Find recurring requests across GitHub projects.</strong><br>
  Enter an idea or choose up to five public repositories. GapTrail compares open requests with related closed issues and turns the results into a Markdown brief with source links.
</p>

<p align="center">
  <a href="https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html"><img src=".github/media/get.png" width="151" alt="Download GapTrail"></a>&nbsp;
  <a href="examples/automatic-recording.md"><img src=".github/media/sample.png" width="144" alt="Sample brief"></a>
</p>

<p align="center">
  <a href="README.zh-CN.md"><strong>简体中文</strong></a> &nbsp;·&nbsp;
  <a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
  <a href="docs/guide.md">Guide</a> &nbsp;·&nbsp;
  <a href="https://github.com/leoleinuo/GapTrail/releases">Releases</a>
</p>

## Example · Should a meeting app record automatically?

In a [sample of 139 issues from five meeting apps](web/sample.json), **four open requests** mentioned automatic recording. Only **one** had been updated in the 90 days ending December 25, 2026.

![GapTrail shows four open requests for automatic recording and one related issue marked completed.](.github/media/evidence.webp)

<p align="center"><a href=".github/media/tour.gif?raw=true">Watch the demo</a> &nbsp;·&nbsp; <a href="examples/automatic-recording.md">Read the brief</a> &nbsp;·&nbsp; <a href=".github/media/research.png">Full screenshot</a></p>

| Evidence | What the issues say |
| --- | --- |
| **4 open** | Users asked for [calendar triggers](https://github.com/Zackriya-Solutions/meetily/issues/449), [meeting detection](https://github.com/Zackriya-Solutions/meetily/issues/218), [automatic stop](https://github.com/Zackriya-Solutions/meetily/issues/531) and [opt-in recording](https://github.com/silverstein/minutes/issues/867). |
| **1 closed** | [Yogurt #147](https://github.com/FrigadeHQ/yogurt/issues/147) was marked completed. Check how its meeting detection toggle works. |
| **1 recent** | The remaining open request, [Minutes #867](https://github.com/silverstein/minutes/issues/867), specifically mentions Microsoft Teams. |

**What to test first** — Can the app detect a Teams call without interrupting ordinary audio? Try five calls and five unrelated clips. Count missed calls and false prompts before building a recorder.

## Quick start

1. **[Download GapTrail.html](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html)** and open it in your browser. The example runs offline. No installation, sign-in or API key required.
2. **Try your own idea.** Enter `screen recorder` or use **Choose repos**. Review **Keywords**, then select **Scan GitHub**. Live searches need internet access.
3. **Check the evidence.** Select a topic and open the linked issues. Exclude a large repository or change the date range to see which requests still appear.
4. **Share the results.** Use **Copy brief** for one topic or **Export report** for all topics in the current view.

<details>
<summary><strong>Run from the command line</strong> · Python 3.10+ · standard library only</summary>

```bash
git clone https://github.com/leoleinuo/GapTrail.git
cd GapTrail
python scout.py "screen recorder"
```

Open the timestamped HTML file in `reports/`. This command compares two specific projects and saves the underlying sample.

```bash
python scout.py --repos wulkano/Kap lihaoyun6/QuickRecorder -o comparison.html --json sample.json
```

[CLI options and troubleshooting](docs/guide.md#command-line)

</details>

## How to read the results

- **Ranking** prioritizes topics with open matches in more repositories. Issue counts and upvotes break ties. [See the sampling rules](docs/guide.md#sampling-and-ranking).
- **Limitations** include stale reports, ambiguous titles and uneven coverage. The app uses title rules and experiment templates. A closed issue can be a duplicate or a declined request. Read the thread before drawing conclusions.
- **Privacy.** Live scans send the displayed terms or repository names directly to GitHub. The last five successful scans stay in browser storage. No GapTrail backend, analytics or LLM calls. [Data handling](docs/guide.md#data-handling).

---

[Contribute](CONTRIBUTING.md) &nbsp;·&nbsp; [Report a problem](https://github.com/leoleinuo/GapTrail/issues/new) &nbsp;·&nbsp; [MIT license](LICENSE) &nbsp;·&nbsp; [中文文档](README.zh-CN.md)
