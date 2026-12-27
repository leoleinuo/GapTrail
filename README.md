<p align="center">
  <img src=".github/media/studio-cover.webp" width="100%" alt="GapTrail Studio — From user needs to tested web apps">
</p>

<p align="center">
  <strong>Build a single-page web app and show exactly what passed.</strong><br>
  Turn a GitHub issue or your own idea into acceptance criteria. Test real interactions in a browser, review the working app and ship a ZIP with the source and test history.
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

![Start with a working feedback inbox, delivery estimator or custom HTML. All eight delivery stages are visible on the right.](.github/media/studio-new.webp)

## Quick start

**[Windows x64 portable](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio-Windows-x64.zip)** includes Python, Node.js and Playwright Core. All you need is Edge or Chrome. For macOS, Linux or an existing Python 3.10+ and Node.js 20+ setup, choose the **[standard ZIP](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio.zip)** and use Edge or Chrome. Both examples work offline without an account or model.

Upgrading from 0.2.0? Stop Studio and copy the old `.gaptrail/` folder into the new version's folder. [Upgrade and rollback](CHANGELOG.md)

1. Extract the whole ZIP. On Windows, double-click `start-studio.cmd`. On macOS or Linux, run `python3 studio.py` inside the extracted folder.
2. Choose **Delivery estimator**. Review the three requirements, set an owner, check the budget and approve the design. The example includes editable code and browser steps.
3. Check the implementation tasks, add a build note and submit. Run the tests, then try the app yourself. Enter **20 hours** and **6 hours per day**. Expect **4 working days**.
4. Accept the build, describe when to roll it back and create a local release. The product ZIP contains a runnable `index.html`. Inspect the rest of the archive before sharing internal notes or screenshots.

<details>
<summary><strong>Run from source</strong></summary>

```bash
git clone https://github.com/leoleinuo/GapTrail.git
cd GapTrail
npm ci --ignore-scripts
python studio.py
```

Use `python3` if needed. Keep the terminal open. Stop with Ctrl+C and back up `.gaptrail/` before changing installations. [Setup and troubleshooting](docs/studio.md)

</details>

## A bug that blocked release

In the [browser journey](tests/studio.e2e.cjs), changing `Math.ceil` to `Math.floor` made the estimator promise delivery a day early. A test caught the error at both 390 and 1366 pixels.

![Failed requirement R1 is linked to defect D1. Studio shows the expected 4 and received 3 and reopens Development.](.github/media/studio-defect.webp)

| Build | Browser checks | Decision |
| --- | --- | --- |
| 1 | **4/6** | Studio logged the failed requirement, captured the screen and reopened development. |
| 2 | **6/6** | The calculation was fixed. A simulated reviewer asked for an ETA label and added `text h1 ETA` to future checks. |
| 3 | **8/8** | The new regression passed at both widths. The test exercised acceptance, release and the next feedback cycle. |

[See the release screen](.github/media/studio-live.webp) · [Reproduce the failure](docs/studio.md#reproduce-a-repair) · [Write a browser scenario](docs/studio.md#browser-steps)

## How the work stays connected

| Stage | What you do | What Studio records or checks |
| --- | --- | --- |
| Requirements → Solution | Identify the user and success metric. Compare two approaches. | Numbered criteria, owner, risks, workdays, cost and budget limit. |
| Design → Development | Map each requirement to a task and browser scenario. Edit or import HTML. | A source snapshot and SHA-256 digest for each submitted build. |
| Testing → User review | Run Playwright and try the same build. Reject a defect or accept the fixes. | Per-viewport results, failed steps, review notes and regression checks. |
| Release → Feedback | Download a version, restore a previous one or start another cycle. | Release archive, rollback plan, observed outcome and actual versus planned hours. |

**Bring your own coding tool.** Export `TASK.md`, `PRODUCT.md`, `checks.json` and the source. Return the edited `index.html` for testing. An optional local Ollama model can draft requirements, solutions, tests and fixes. You decide what to apply and approve.

**Repeat a release check.** Run `python verify.py path/to/product.zip` (portable Windows uses `runtime\python\python.exe` in place of `python`) from Studio with a trusted product release. It checks the archive against its review record and replays the scenarios without opening the project database.

**Evolve the process.** Save versioned test widths, repeat counts and basic accessibility checks. Studio can check upstream Spec Kit and Playwright releases on request. Active iterations keep their original policy. [Methods and data handling](docs/studio.md#methods)

## Start from real user requests

Use **Research** to compare public GitHub projects. In a [snapshot of 139 issues](web/sample.json) from five meeting apps, four requests across two repos mentioned automatic recording. One related issue was marked completed. Check the original threads, then use **Start project** to carry the selected evidence into Studio.

[Read the brief](examples/automatic-recording.md) · [Watch the research demo](.github/media/tour.gif?raw=true) · [Download research only](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html) · [Python CLI](docs/guide.md#command-line)

## Scope and privacy

Studio is a single-user local workspace for self-contained HTML, CSS and JavaScript. It creates downloadable builds. Hosting, shared accounts, backend deployment and production monitoring remain external. Only run trusted code. Live scans and upstream version checks contact GitHub. Local projects use SQLite. [Read the operating limits](docs/studio.md#data-and-trust)

---

[Contributing](CONTRIBUTING.md) &nbsp;·&nbsp; [Report a problem](https://github.com/leoleinuo/GapTrail/issues/new) &nbsp;·&nbsp; [MIT license](LICENSE) &nbsp;·&nbsp; [中文文档](README.zh-CN.md)
