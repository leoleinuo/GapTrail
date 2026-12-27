# GapTrail Studio manual

[Project overview](../README.md) · [简体中文](studio.zh-CN.md) · [Windows x64](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio-Windows-x64.zip) · [Standard ZIP](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio.zip) · [Research](guide.md)

Studio opens on AI delivery. Describe the file you need and preview or download it after verification. The guided workflow offers manual control over each stage of a self-contained web project.

## Setup

- **Windows x64 portable** includes Python, Node.js and Playwright Core. Keep the `runtime/` and `node_modules/` folders intact. For commands in this guide use `runtime\python\python.exe` and `runtime\node\node.exe` in place of `python` and `node`.
- **Standard ZIP** requires Python 3.10+ and Node.js 20+. Both distributions need an installed Edge or Chrome browser. Extract the entire ZIP into a writable folder.
- **Already using Studio?** See [Studio updates](#studio-updates) before starting a newly downloaded version.
- Double-click `start-studio.cmd` on Windows. On macOS or Linux run `python3 studio.py` in the extracted folder. The terminal shows the local address and database path. Studio opens your browser. Stop the service with Ctrl+C.
- For a source checkout run `npm ci --ignore-scripts` followed by `python studio.py` from the project root. The Windows launcher tries to install the driver if missing, which requires a connection.
- To keep a stable bookmark and browser history, run `python studio.py --no-open --port 42865` and open the printed URL. The default port varies. Browser storage depends on the port. SQLite projects use the same folder across ports.
- [GapTrail.html](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html) offers research on its own. For a direct handoff to Studio open **Research** from its sidebar and select **Start project** alongside the brief for the guided path. Choose **Draft a web app request** to edit a short research excerpt before starting AI delivery.

## Check the installed version

Run `python studio.py --version` or `.\start-studio.cmd --version` on Windows. The version in the sidebar and `release.json` should match the GitHub tag. For an integrity check, compare your ZIP's SHA-256 with the matching release's `SHA256SUMS.txt`. On Windows, use `Get-FileHash .\GapTrail-Studio-Windows-x64.zip -Algorithm SHA256`.

## Studio updates

**First upgrade from Studio 0.4.x or earlier**

1. Save edits, let tasks finish and press Ctrl+C in the terminal to stop Studio. Back up the entire `.gaptrail/` directory containing `studio.sqlite3`, including hidden files.
2. Download the matching Studio ZIP from the [latest stable release](https://github.com/leoleinuo/GapTrail/releases/latest). Extract it to a fresh folder and keep the old installation.
3. Before starting the new version, copy the backup next to its `studio.py`. Check the path is `.gaptrail/studio.sqlite3`. Launch Studio and check your projects in **Projects** and tasks in **AI delivery**. Point any existing desktop shortcut at the new `start-studio.cmd`.

**From Studio 0.5.0 onward**

Select **Check for updates** at the bottom of the sidebar. On a narrow screen open the top-left menu first. When a stable release is available, save edits in every window, let tasks finish and choose **Update now**. Keep Studio and the terminal open. Writes pause during installation.

- The updater requests public GitHub release information only when you ask. It sends no project files, model settings or keys. Upstream checks in **Methods** are independent.
- Studio downloads the matching ZIP, checks its size and SHA-256 against GitHub's release metadata, extracts to a sibling folder and verifies a SQLite backup. Local runtime and update settings are copied too. A conflicting destination or incorrect cached ZIP stops the update without overwriting it.
- After a successful startup check the browser switches to the new local address. The port changes, so browser preferences and research history tied to the old port stay there. Keep the version folders together to keep using the original launcher. If the tab loses contact, open the latest local address in the terminal.
- Downloads go to `Downloads` in your home directory or, if absent, the parent of the installation. For an existing writable folder of your choice, set `downloads` to its absolute path in the private file `.gaptrail/update-settings.json`.
- Windows x64 portable and standard releases support one-click upgrades with the default workspace. Source checkouts and custom data directories offer version checks and a manual download. Stop the service and use a separate copy of the workspace for the new version. Download the standalone research file separately.

**Rollback** · Stop the new version. In the previous version’s folder, run `.\start-studio.cmd --this-version` on Windows or `python3 studio.py --this-version` on macOS or Linux. For versions before 0.5.0, start the old launcher normally. This opens the earlier workspace snapshot. Later edits in each folder remain separate.

## AI delivery

Choose a provider, describe the result and select **Start building**. You can leave the browser tab while the local service runs. A job has up to 4,000 characters of input. Studio runs one automated job at a time per service. Each role gets a fresh request with the relevant structured outputs of earlier stages. A typical first pass uses seven role sessions and an independent programmatic verification step. The same underlying model may perform multiple roles. No human approval is implied.

| Step | Evidence and decision |
| --- | --- |
| Requirements and strategy | Define the audience and 2–4 observable criteria. Compare two approaches. Consider permissions, content rights, offline use, potential service failures and mitigations. Unsupported scope stops the job. |
| Design and test design | Specify controls, interactions, document structure or data columns. Freeze the expected checks before generating the product. |
| Implementation and verification | Build a single HTML app, Markdown document or CSV. Run Playwright at the selected widths for apps, or structural checks for files. Automatic web jobs always include basic label and document checks, a visible heading and a blank numeric input probe where applicable. |
| Review and repair | A new AI session examines the request, implementation and observed evidence. A failure or rejection can trigger two automatic repair attempts with unchanged acceptance tests. |
| Delivery and feedback | A successful job offers the file and an optional evidence ZIP. Describe one more change to start a new version. The original request, prior feedback and previous product inform the next build. |

For new documents, Studio freezes a list of headings and content objectives before writing. It checks heading order and nonempty bodies. A separate reviewer assesses the meaning of the content against the objectives. Existing jobs retain the checks they were originally given. Start a new request to use the updated criteria.

**Process and verification** links web criteria to browser steps and outcomes. R numbers are current requirements. G numbers are up to eight distinct earlier scenarios. If you intentionally need to break previous behavior, start a fresh request. Each branch reserves a unique minor version. Stopped and failed attempts may leave gaps. Versions are local to each product family.

**Stop** takes effect at a checkpoint, so an in-flight request may finish or incur costs. **Resume** uses the same adapter. If interrupted, reopen the job from the home screen after restarting Studio. After the repair limit, resuming authorizes one additional attempt. If the scope was misunderstood, revise the original request. The download stays locked until the current file, test record and review agree.

**Preview** shows the app in a restricted frame, a text-based Markdown preview or a table. Download the file for normal use. The HTML runs as code when opened. Review it first. The ZIP also contains `START.md` and `delivery.json`. Replay checks on a trusted ZIP with `python verify.py path/to/delivery.zip`. This runs the programmatic checks without another AI call. It cannot validate the author, verify external facts or certify legal rights. AI reviewers may miss requirements, especially in large artifacts where the model sees limited excerpts.

## Model setup

| Adapter | What Studio uses | How to prepare |
| --- | --- | --- |
| [Ollama](https://docs.ollama.com/api) | `127.0.0.1:11434` | Prepare a local chat model. Studio looks for a running service, then for an installed runtime and model manifests. It can start a loopback-only service for a job. |
| [LM Studio](https://lmstudio.ai/docs/developer/core/server) | `127.0.0.1:1234` | Load a chat model, enable the local OpenAI-compatible server and refresh. Use a model and server that support structured JSON. |
| [Claude Code](https://code.claude.com/docs/en/cli-reference) | Local CLI on PATH | Configure the CLI yourself. A profile managed by [CC Switch](https://github.com/farion1231/cc-switch) can work through the CLI if its settings are active there. Studio never opens the switcher's database. |

Local adapters prioritize coding models and filter known remote or embedding entries. A loopback service may itself proxy requests. Check its configuration and use only trusted software. Models and accounts are not bundled, downloaded or published by Studio. For a custom installation set `OLLAMA_MODELS` for your process, or create `.gaptrail/local-runtime.json` privately with optional absolute path fields `ollama_exe` and `models_dir`. Never commit the file. A running server takes precedence.

**Claude Code is an explicit external choice.** Studio asks for confirmation on start, resume and revision. The request, design, feedback, code and observations may reach the currently configured provider. Costs and retention depend on its policy. Use a CLI that supports safe mode, disabled tools and no session persistence. Some switcher profiles may not be visible in safe mode. Failure stops the job. Studio will not silently fall back to another adapter.

Avoid pasting credentials, proprietary data or content you lack permission to use. Common secret patterns are blocked on the automatic path, but pattern checks cannot detect every secret. Local records and product files can contain your input. Inspect before distribution. Automatic delivery does not deploy services, download media, access personal accounts or manage hardware.

## Guided workflow

| Stage | What to prepare | What happens next |
| --- | --- | --- |
| 01 Requirements | Define the problem, user, outcome, metric, exclusions and 1–16 distinct criteria. | Criteria get R numbers. After a build, preserve existing IDs and revise or append criteria. |
| 02 Solution | Describe two approaches, a decision and rationale, risks, owner, hours, daily capacity, rate and budget. | Days round up from hours divided by capacity. Cost is hours times rate. An over-budget plan blocks approval. |
| 03 Design | Describe interactions, data, architecture, errors and accessibility. Add one task and one scenario for each criterion. | Each scenario needs an assertion. Check selectors against the planned interface. |
| 04 Development | Edit, import or restore one HTML file. Preview it, confirm the tasks and describe the change. | Submission captures the source and digest. Repair outstanding issues before resubmitting. |
| 05 Testing | Each scenario starts in a fresh context at each width and pass. | An assertion failure, script error or horizontal overflow opens a defect and returns the build to development. Studio attempts to capture the first failure. |
| 06 User review | Try the exact build. Check the keyboard path, phone layout, wording and every pending fix. | Record reviewer and outcome. A rejection can add a recurring regression. Acceptance closes retested defects. |
| 07 Release | Use an unused three-part version, describe changes, monitoring and rollback procedure. | Studio checks the source digest, tests, review and open defects before archiving the build locally. |
| 08 Feedback | Download or restore releases. Record feedback and optionally the observed outcome and actual hours. | A new cycle carries the feedback and cost comparison forward. Archives and regression checks stay available. |

Use **Save draft** in the first four stages. Review earlier stages using the sidebar. **Reopen** invalidates downstream approvals. Start a new iteration from Feedback after release. **Trace and test history** shows the original criteria and steps for each run, the results and the defects. Duration varies with the machine and test matrix.

## Reproduce a repair

1. Start a **Delivery estimator** project using the default 390 and 1366 pixel viewports. Approve its three criteria, identify the owner and review the design.
2. In Development, change `Math.ceil(h/d)` to `Math.floor(h/d)`. Confirm the tasks, document the experiment, submit and run. The first scenario expects 4 and receives 3. Studio reopens Development. Expand **Inspect failed checks**.
3. Restore `Math.ceil(h/d)`, describe the fix and rerun. After all six checks pass, use the app. With 20 hours, 6 hours per day and a rate of 100, look for 4 days and 2000.00.
4. Request an ETA label in the review notes. Open the defect panel, select R1, enter `text h1 ETA` and reject. Change the heading to `<h1>ETA · Delivery estimator</h1>` and submit again. Four scenarios at two widths now give eight checks.
5. Verify and accept the fixes, then create `1.0.0`. Try adding feedback with 12 actual hours against 8 planned hours, a rate of 100 and a budget of 1000. The next cycle shows a cost of 1200 against 1000.

![Release archive, product download and feedback fields](../.github/media/studio-live.webp)

## Browser steps

Each scenario starts from a new page. Use up to 25 lines with at least one assertion. One command per line takes a CSS selector without spaces. Values can contain spaces. Omit quotes. Try this in the estimator.

```text
fill #hours 20
fill #daily 6
click #calc
equals #days 4
```

| Step | Meaning |
| --- | --- |
| `fill #field Ada Lovelace` | Fill a field |
| `click #save` | Click one element |
| `press #field Enter` | Press Enter, Escape, Tab, Space, ArrowDown or ArrowUp |
| `visible #notice` | Assert visibility |
| `text #result Saved` | Check that visible text contains a value |
| `equals #days 4` | Compare full visible text after trimming surrounding whitespace |
| `value #field Ada` | Check an exact input value |
| `count .row 2` | Check how many elements match |

Prefer stable IDs and a single matching element except for count. Add negative cases and edge cases. Browser assertions cover what you specify. Check real devices, usability and accessibility separately.

## Custom development and replay

**Custom product** requires your own criteria and implementation. Edit in Studio or save and export a workspace. Follow `TASK.md` and `PRODUCT.md` in your coding tool. Import the modified `index.html` in Development. Use inline CSS, JavaScript and embedded images within 350,000 characters. Browser tests block external requests and preview limits page capabilities. Avoid backend calls, navigation and persistent storage.

| File | Purpose |
| --- | --- |
| `index.html` | Standalone product. You can share just this file after review. |
| `PRODUCT.md` | Requirements, decisions, design, tasks, checks, review and delivery notes |
| `checks.json` | Executable scenarios and regression steps for this build |
| `trace.json` | Digests, policies, test snapshots, defects, activity and feedback |
| `evidence/run-N.jpg` | First successfully captured failure image for a run, if available |
| `TASK.md` | Coding instructions, included in workspace exports only |

Run the following command from Studio for a **trusted product release** downloaded in the final stage.

```bash
python verify.py path/to/product.zip
```

The verifier checks the source, suite, policy and approvals for internal consistency and replays the browser scenarios. Exit 0 means success, 1 means replay failure and 2 indicates an archive or environment problem. Consistent hashes cannot establish authorship. Inspect the origin and source first. Restoring a release changes the local active version. Update any externally hosted or distributed copies separately.

## Methods

- The workflow draws on [GitHub Spec Kit](https://github.com/github/spec-kit) for specification-driven development. [Playwright contexts](https://playwright.dev/docs/browser-contexts) isolate browser scenarios. Requirements and observed results are stored separately.
- In **Methods**, choose 2–4 distinct widths from 320 to 1920 pixels, including one at or below 430 and one at or above 1024. Repeat each case 1–3 times. Studio groups failures under the current policy from each project's last six runs and suggests additional passes.
- Optional document checks cover HTML language, title, image alt attributes and a subset of labels on common inputs, selects and textareas. For a comprehensive assessment see [WCAG 2.2](https://www.w3.org/TR/WCAG22/).
- **Check upstream releases** queries the latest stable tags of Spec Kit and Playwright on GitHub. Enable daily checks and publish the policy to have Studio check and cache results when first opening Methods each UTC day. Closing Studio stops all activity.
- Review the upstream release notes, record your reasoning and publish the new policy. It applies to new projects and future cycles. Active iterations keep their policy. Recording a tag leaves installed packages untouched. Upgrade runtime dependencies through the lockfile and rerun the checks.

## Data and trust

- Studio listens on `127.0.0.1`. Projects live in `.gaptrail/studio.sqlite3`. Override the directory with `--data` or `GAPTRAIL_HOME`. For a manual upgrade, stop the server and back up the whole data directory. Restore that directory into the new installation. A product ZIP cannot restore your workspace.
- This is a single-user service. SQLite data is stored unencrypted. Protect the OS account and keep the service off public networks. Run only inspected, trusted code. Browser restrictions cannot make hostile code safe. Review names, costs, screenshots, feedback, research and source before sharing archives.
- Live scans and enabled version checks contact GitHub. See [research data handling](guide.md#data-handling) for query terms, repository names and local history. Treat external issues as unverified input.
- **Draft with AI** is optional in guided projects. Prepare a trusted local [Ollama](https://docs.ollama.com/api) model and save the draft. Studio queries the model list on `127.0.0.1:11434`. Generation sends current and previous stage documents, research excerpts, feedback, pending defects and source during Development. Check that the chosen model runs locally. Inspect before applying. A draft cannot approve stages or certify test results.

## Troubleshooting

| Symptom | Next check |
| --- | --- |
| Browser unavailable | Run `node studio/runner.cjs --check` to check discovery. Set `GAPTRAIL_BROWSER` to the absolute path of a Chrome, Chromium or Edge executable if needed. |
| Service restarted or save conflict | Copy any unsaved content before refreshing from the terminal URL. Studio rejects edits from stale windows. |
| Test fails | Inspect failure steps and screenshots. Compare input, selectors, expectations and viewport. If the specification is wrong, reopen Design and review the changes. |
| Model unavailable or invalid reply | Check the Ollama service and installed models. Manual editing and workspace exports remain available. |
| No projects after restart | Compare the database path printed in the terminal to your original data directory. |
