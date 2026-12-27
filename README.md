<p align="center">
  <img src=".github/media/studio-cover.webp" width="100%" alt="GapTrail Studio — One request. A file you can verify.">
</p>

<p align="center">
  <strong>Describe the result. Get a working file and the checks behind it.</strong><br>
  GapTrail uses your own AI setup to build a single-page app, Markdown document or CSV. It plans, builds, checks and repairs the result before unlocking the download.
</p>

<p align="center">
  <a href="https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio-Windows-x64.zip"><img src=".github/media/studio-get.png" width="172" alt="Windows x64 portable ZIP"></a>&nbsp;
  <a href="https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio.zip"><img src=".github/media/studio-standard.png" width="152" alt="Standard ZIP for an existing Python and Node setup"></a>&nbsp;
  <a href="https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html"><img src=".github/media/studio-sample.png" width="154" alt="Download the standalone research app"></a>
</p>

<p align="center">
  <a href="README.zh-CN.md"><strong>简体中文</strong></a> &nbsp;·&nbsp;
  <a href="#quick-start">Quick start</a> &nbsp;·&nbsp;
  <a href="docs/studio.md">Studio manual</a> &nbsp;·&nbsp;
  <a href="docs/guide.md">Research guide</a> &nbsp;·&nbsp;
  <a href="CHANGELOG.md">Changelog</a> &nbsp;·&nbsp;
  <a href="https://github.com/leoleinuo/GapTrail/releases">Releases</a>
</p>

![GapTrail Studio with one request for a project quote calculator and an eight-stage delivery workflow.](.github/media/studio-automatic.webp)

## Quick start

1. **Download and extract** the [Windows x64 portable ZIP](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio-Windows-x64.zip) or [standard ZIP](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio.zip). Windows portable includes Python, Node.js and Playwright Core. Standard requires Python 3.10+ and Node.js 20+. Install Edge or Chrome for browser checks.
2. **Use your own model.** Prepare a local chat model in Ollama or start the LM Studio server. Studio can also call an installed Claude Code CLI with your confirmation. [Model setup and privacy](docs/studio.md#model-setup)
3. **Launch** `start-studio.cmd` on Windows or `python3 studio.py` on macOS and Linux. Keep the terminal open. In **AI delivery**, enter a request and click **Start building**.
4. **Preview and download** the finished file. Open **Process and verification** to inspect results. Request a change in the same workspace to make another version.

> **Try it** · Build a mobile-friendly project quote calculator. Multiply hours by the hourly rate, then apply a percentage discount. Reject blank and negative inputs. Ten hours at 50 with a 10% discount should give 450.00.

No model available? Choose **Guided workflow → Delivery estimator** to explore browser testing, review and release with an editable example. [Guided walkthrough](docs/studio.md#reproduce-a-repair)

**Already installed?** From v0.5.0, packaged releases using the default workspace support **Check for updates → Update now** in the sidebar. For earlier versions, stop Studio, extract the new ZIP separately and copy the entire old `.gaptrail/` folder before first launch. [Migration and rollback](docs/studio.md#studio-updates)

<details>
<summary><strong>Run from source</strong></summary>

```bash
git clone https://github.com/leoleinuo/GapTrail.git
cd GapTrail
npm ci --ignore-scripts
python studio.py
```

Use `python3` if needed. Stop with Ctrl+C and back up `.gaptrail/` before upgrading. [Troubleshooting](docs/studio.md#troubleshooting)

</details>

## What you get

| Ask for | Download | Automatic checks |
| --- | --- | --- |
| A quote calculator or interactive checklist | `index.html` | Real clicks, values and text in a fresh browser at phone and desktop widths. Script errors, horizontal overflow and missing labels can block delivery. |
| A launch plan with rollback steps | `document.md` | Title, ordered sections with content, unfinished placeholders and selected unsafe markup or commands. |
| A customer tracker with fictional examples | `data.csv` | Unique headers, required columns, consistent row widths and common spreadsheet formula prefixes. |

Download just the product, or keep the **delivery ZIP** with `START.md` and `delivery.json`. The record includes decisions, test cases, observed results, repairs, AI review and the file’s SHA-256. Inspect it for private information before sharing.

## How a release earns its status

1. **Define the outcome.** A product session turns the request into observable criteria and flags unsupported work. An architect compares two approaches, including privacy, rights and failure risks.
2. **Design the tests first.** The designer describes the interface or file structure. A separate session writes acceptance checks before implementation. The repair session cannot rewrite them.
3. **Build and verify.** Studio runs the checks independently of the model. A fresh AI session reviews the output and evidence against the request. A failed check or rejected review triggers up to two automatic repairs and retests.
4. **Keep the evidence.** Only a checked, reviewed file can be downloaded. Feedback creates a new version. Web app revisions also replay up to eight earlier scenarios. You can still download earlier versions.

To replay checks on a trusted delivery without a model or the original database, run `python verify.py path/to/product.zip` from Studio. For portable Windows use `runtime\python\python.exe`. This checks consistency and behavior. Review the source, facts, rights and requirements yourself before real use.

[Workflow implementation](studio/workflow.py) · [Offline contracts](tests/test_auto.py) · [Browser journey](tests/studio.e2e.cjs) · [Versioned test policies](docs/studio.md#methods)

<details>
<summary><strong>See a release blocked by a real calculation error</strong></summary>

In the guided estimator test, changing `Math.ceil` to `Math.floor` promised delivery a day early. The browser caught the error at 390 and 1366 pixels.

![Requirement R1 returned 3 days instead of 4. Studio recorded defect D1 and reopened development.](.github/media/studio-defect.webp)

| Build | Results | Decision |
| --- | --- | --- |
| 1 | **4/6** | Record a defect and capture the failing screen. |
| 2 | **6/6** | A simulated reviewer asked for an ETA label and a regression test. |
| 3 | **8/8** | The regression passed at both widths. The test continued through release and feedback. |

[Reproduce this example](docs/studio.md#reproduce-a-repair) · [Browser steps](docs/studio.md#browser-steps) · [Release screen](.github/media/studio-live.webp)

</details>

## Privacy and limits

Studio runs on loopback and stores projects in local SQLite. No model weights, personal configuration or credentials ship with it. Local adapters use fixed loopback endpoints. Confirm how your server handles requests. **Claude Code may send project content to its configured provider and incur charges**, including when managed through CC Switch. Studio asks before invoking it. Keep secrets out of requests and files.

This release targets self-contained browser tools, documents and CSV data. It cannot deploy a service, provision accounts, produce native software or operate hardware. AI review can miss errors. Only run trusted code. [Data and trust](docs/studio.md#data-and-trust)

## Discover requests on GitHub

Research compares public issues across repositories. In a [snapshot of 139 issues](web/sample.json) from five meeting apps, four open requests across two projects mentioned automatic recording. One related issue was marked completed. Check the original threads. Select **Draft a web app request** to edit an excerpt in AI delivery, or **Start project** to attach the brief to a guided project. Live research and optional version checks contact GitHub.

[Read the brief](examples/automatic-recording.md) · [Research demo](.github/media/tour.gif?raw=true) · [Standalone research app](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html) · [Python CLI](docs/guide.md#command-line)

---

[Contributing](CONTRIBUTING.md) &nbsp;·&nbsp; [Report a problem](https://github.com/leoleinuo/GapTrail/issues/new) &nbsp;·&nbsp; [MIT license](LICENSE) &nbsp;·&nbsp; [中文文档](README.zh-CN.md)
