# GapTrail Studio manual

[Project overview](../README.md) · [简体中文](studio.zh-CN.md) · [Windows x64](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio-Windows-x64.zip) · [Standard ZIP](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail-Studio.zip) · [Research](guide.md)

Studio helps an individual developer or product lead validate small web products on one computer. Each project has its own criteria, decisions, source snapshots, tests and releases. Shipping requires a successful browser run and a review of that same build.

## Setup

- **Windows x64 portable** includes Python, Node.js and Playwright Core. Keep the `runtime/` and `node_modules/` folders intact. For commands in this guide use `runtime\python\python.exe` and `runtime\node\node.exe` in place of `python` and `node`.
- **Standard ZIP** requires Python 3.10+ and Node.js 20+. Both distributions need an installed Edge or Chrome browser. Extract the entire ZIP into a writable folder.
- **Upgrading** from 0.2.0 preserves the database format. Stop the old service, keep the old directory and copy `.gaptrail/` into the new folder. If you configured a custom data path, use a separate copy for the new version. [Version history and rollback](../CHANGELOG.md)
- Double-click `start-studio.cmd` on Windows. On macOS or Linux run `python3 studio.py` in the extracted folder. The terminal shows the local address and database path. Studio opens your browser. Stop the service with Ctrl+C.
- For a source checkout run `npm ci --ignore-scripts` followed by `python studio.py` from the project root. The Windows launcher tries to install the driver if missing, which requires a connection.
- To keep a stable bookmark and browser history, run `python studio.py --no-open --port 42865` and open the printed URL. The default port varies. Browser storage depends on the port. SQLite projects use the same folder across ports.
- [GapTrail.html](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html) offers research on its own. For a direct handoff to Studio open **Research** from its sidebar and select **Start project** alongside the brief.

## Check the installed version

Run `python studio.py --version` or `.\start-studio.cmd --version` on Windows. The version in the sidebar and `release.json` should match the GitHub tag. For an integrity check, compare your ZIP's SHA-256 with the matching release's `SHA256SUMS.txt`. On Windows, use `Get-FileHash .\GapTrail-Studio-Windows-x64.zip -Algorithm SHA256`.

## Delivery workflow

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

- Studio listens on `127.0.0.1`. Projects live in `.gaptrail/studio.sqlite3`. Override the directory with `--data` or `GAPTRAIL_HOME`. Stop the server and back up the whole data directory before changing installations. Restore that directory into the new installation. A product ZIP cannot restore your workspace.
- This is a single-user service. SQLite data is stored unencrypted. Protect the OS account and keep the service off public networks. Run only inspected, trusted code. Browser restrictions cannot make hostile code safe. Review names, costs, screenshots, feedback, research and source before sharing archives.
- Live scans and enabled version checks contact GitHub. See [research data handling](guide.md#data-handling) for query terms, repository names and local history. Treat external issues as unverified input.
- **Draft with AI** is optional. Prepare a trusted local [Ollama](https://docs.ollama.com/api) model and save the draft. Studio queries the model list on `127.0.0.1:11434`. Generation sends current and previous stage documents, research excerpts, feedback, pending defects and source during Development. Check that the chosen model runs locally. Inspect before applying. A draft cannot approve stages or certify test results.

## Troubleshooting

| Symptom | Next check |
| --- | --- |
| Browser unavailable | Run `node studio/runner.cjs --check` to check discovery. Set `GAPTRAIL_BROWSER` to the absolute path of a Chrome, Chromium or Edge executable if needed. |
| Service restarted or save conflict | Copy any unsaved content before refreshing from the terminal URL. Studio rejects edits from stale windows. |
| Test fails | Inspect failure steps and screenshots. Compare input, selectors, expectations and viewport. If the specification is wrong, reopen Design and review the changes. |
| Model unavailable or invalid reply | Check the Ollama service and installed models. Manual editing and workspace exports remain available. |
| No projects after restart | Compare the database path printed in the terminal to your original data directory. |
