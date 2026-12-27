<p align="center">
  <img src=".github/media/mark.svg" width="72" alt="">
</p>
<h1 align="center">GapTrail</h1>
<p align="center"><strong>Find what users still need before you build.</strong><br>
Compare open requests with closed issues across GitHub projects. Follow every finding back to its source.</p>

<p align="center">
  <a href=".github/media/walkthrough.gif"><strong>Watch the demo</strong></a> &nbsp; · &nbsp;
  <a href="https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html">Download the HTML app</a> &nbsp; · &nbsp;
  <a href="README.zh-CN.md">简体中文</a>
</p>

<p align="center">
  <a href="https://github.com/leoleinuo/GapTrail/releases"><img src="https://img.shields.io/github/v/release/leoleinuo/GapTrail?color=f28b44&amp;label=release" alt="Latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-457e73" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/runtime_dependencies-0-555d6b" alt="No runtime dependencies">
</p>

[![GapTrail showing recurring requests for local models and related closed issues across five meeting transcription projects](.github/media/research.png)](.github/media/walkthrough.gif)

## See the difference in 30 seconds

Imagine building a meeting assistant. People have asked for **automatic recording**. Is that a reason to build another recorder?

Open the downloaded file and select **Automatic recording → Closed issues**. The bundled snapshot has four open matches in two repositories. They describe different moments in a call.

| Source | What to check |
| --- | --- |
| [Meetily #449](https://github.com/Zackriya-Solutions/meetily/issues/449) | Can a calendar event start and stop recording? |
| [Meetily #218](https://github.com/Zackriya-Solutions/meetily/issues/218) | Can the app detect a meeting? |
| [Meetily #531](https://github.com/Zackriya-Solutions/meetily/issues/531) | What happens if everyone leaves? |
| [Minutes #867](https://github.com/silverstein/minutes/issues/867) | Can users opt into detection for Teams calls? |
| [Yogurt #147](https://github.com/FrigadeHQ/yogurt/issues/147) | A related detection toggle was marked **completed**. Try it before assuming the feature is missing. |

![Four steps from a repeated request to an experiment with sources](.github/media/walkthrough.gif)

**What would you test first?** Show a confirmation prompt on a detected call. Run five calls and five unrelated audio clips. Count false prompts and missed calls before investing in a recording engine.

These are public issue titles from the [included snapshot](web/sample.json). The experiment is a suggestion. The linked discussions may have changed.

## Run your own search

1. Open [GapTrail.html](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html) in a modern browser. The included example works offline.
2. Enter an idea like `a screen recorder`. Check **Keywords** before scanning, or choose up to five public repositories yourself.
3. Select **Scan GitHub**. Toggle off a dominant project or change the date filter to see whether a topic still surfaces.
4. Read the source threads. **Copy brief** gives you a focused experiment with links. **Export report** saves a Markdown file covering the current repository and date selection.

No install, account or model key required. Switch between English and 简体中文 in the toolbar.

## How it ranks evidence

| Step | Rule |
| --- | --- |
| Discover | Search GitHub for public, non-fork, non-archived repositories. Take up to five by stars or use your own list. |
| Sample | Pool up to 60 open and 60 closed issues by 👍 reactions, plus 20 recently updated closed issues. Exclude pull requests and deduplicate. |
| Group | [Readable rules](web/core.js) match titles. A title can match several topics. Shared terms from unmatched titles appear after named topics. |
| Rank | Sort named topics by distinct repositories with open matches, then open issue count, then thumbs-up reactions. Stars never enter this ranking. |
| Check | Show related closed threads and their closure reasons separately. Click through to see what actually shipped. |

**Read the limits.** This is a sample. One large repository may dominate. The date filter narrows the sample by last update relative to the snapshot date. Titles can be ambiguous, closure can mean duplicate or declined, and reactions cannot establish market size or willingness to pay. Suggested experiments use templates. GapTrail does not read comment bodies or call an LLM.

## Optional Python CLI

Clone the repository and run with Python 3.10+ using only the standard library.

```bash
git clone https://github.com/leoleinuo/GapTrail.git
cd GapTrail
python scout.py "screen recorder"
python scout.py --repos wulkano/Kap lihaoyun6/QuickRecorder -o comparison.html
```

Open the generated HTML file. The first command writes a timestamped page to `reports/`. Add `--json snapshot.json` to keep the compact dataset. Run `python scout.py --help` for options.

## Privacy and rate limits

- Live scans send the displayed search terms or selected repository names to the [GitHub REST API](https://docs.github.com/en/rest/search/search). Review terms first. Unknown phrases may be sent verbatim.
- The app keeps up to five successful scans in local browser storage. Clear them in **History**. No application server or analytics. Prefer the downloaded build for local use.
- A typical search uses four API requests. If GitHub rate-limits a scan, wait before retrying. The CLI optionally accepts a public-read token via `GAPTRAIL_TOKEN`. Keep it out of source control.
- Treat issue text as untrusted content when pasting a brief into an AI tool.

## Contribute

A useful first patch is a title that should match a topic and a similar one that should not. See [CONTRIBUTING.md](CONTRIBUTING.md) for the build, tests, and where to add examples.

[MIT](LICENSE) covers the code. Public GitHub metadata in the example belongs to its respective authors. GapTrail is independent of GitHub.
