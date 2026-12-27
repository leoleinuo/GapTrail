# GapTrail research guide

[Project overview](../README.md) · [Studio manual](studio.md) · [简体中文](guide.zh-CN.md) · [Download research only](https://github.com/leoleinuo/GapTrail/releases/latest/download/GapTrail.html)

GapTrail helps product managers, maintainers and developers compare requests across open-source projects. You can explore the bundled example without a connection. To research another idea, use the browser app or the Python CLI.

To start development, open **Research** from the [Studio](studio.md) sidebar, select a topic and click **Start project**. The new project includes the research brief and original issue links for review.

## Reproduce the meeting example

Open `GapTrail.html` and select **Load offline example** in the footer. The example was captured on **December 25, 2026 UTC**. A live scan will return different results as repositories and discussions change.

1. Select **Automatic recording**. The unfiltered sample has 139 issues from five repositories. Four open titles in two repositories match this topic. Select **Copy brief** to produce [this Markdown example](../examples/automatic-recording.md).
2. Select **Closed issues**. [Yogurt #147](https://github.com/FrigadeHQ/yogurt/issues/147) is marked completed. Check which part of the request that status covers. A detection toggle and calendar-based recording solve different problems.
3. Choose **Updated in 90 days**, then select **Automatic recording** again. There are 53 issues left in the sample. Only one open title still matches this topic, [Minutes #867](https://github.com/silverstein/minutes/issues/867).
4. Return to **All dates** and deselect **meetily**. Three of the four open matches disappear. This helps you see how much of the apparent demand comes from one community.

The 90-day filter includes the snapshot day. It compares update dates, so an old issue with a new comment can still appear. A more recent update alone cannot establish demand.

## Start a new comparison

| Goal | Action |
| --- | --- |
| Discover similar tools | Enter a short idea such as `screen recorder`. Check **Keywords** and edit the terms before sending them to GitHub. |
| Compare known competitors | Select **Choose repos** and enter up to five public GitHub URLs or `owner/repo` names. Clear this list to resume automatic discovery. |
| Spot irrelevant results | Select **Compare repos** to review descriptions, last push dates and sample counts. Toggle a repository name to exclude it from ranking. |
| Look beyond the topic list | Use **Browse all issues** to filter titles and repository names, including unclassified results. Open a title for the original discussion. |
| Share the reasoning | **Copy brief** copies a single topic with sources and a suggested experiment. **Export report** downloads the current repository and date selection as Markdown. The text filter in the issue browser does not narrow the full export. |

![GapTrail desktop interface with repository filters, ranked topics and source links](../.github/media/research.png)

## Sampling and ranking

1. **Discovery.** The browser uses a [local keyword dictionary](../web/core.js) for common English and Chinese ideas. The CLI takes search terms directly. Automatic selection takes up to five public, non-archived, non-fork repositories by star count. Manual selection accepts public repositories.
2. **Collection.** By default, three GitHub issue queries cover all selected repositories together. They request up to 60 open and 60 closed issues sorted by thumbs-up reactions, plus 20 recently updated closed issues. Duplicate results and pull requests are excluded. A large project may dominate this pooled sample.
3. **Grouping.** Topic rules match title text. Multiple rules can match the same issue. Unclassified titles also provide up to eight shared English terms found across repositories. Those terms appear below named topics.
4. **Ordering.** Named topics rank by the number of repositories with open matches, then open issue count, then total thumbs-up reactions on the open matches. Stars only influence repository discovery. Closed matches provide context and do not raise the rank.

The app does not analyze comment bodies or run an LLM. It uses templates for suggested experiments. Treat title matches as starting points for review. Verify what's shipped and interview users before estimating willingness to pay.

## Command line

Start in the repository root with Python 3.10 or newer. There are no third-party Python requirements.

```bash
python scout.py "clipboard manager"
python scout.py --repos p0deje/Maccy hluk/CopyQ --limit 30 --json sample.json -o compare.html
python scout.py --sample -o offline.html
```

| Argument | Behavior |
| --- | --- |
| `"keywords"` | Use GitHub repository search terms directly. |
| `--repos owner/a owner/b` | Select one to five public repositories by name. |
| `--limit N` | Request 1–100 results per reaction-sorted query, default 60. The recent closed query uses the smaller of N and 20. |
| `-o FILE` | Write a portable HTML report. A live scan otherwise saves under `reports/`. |
| `--json FILE` | Also write the compact sample. |
| `--sample` | Build from the bundled snapshot offline. Without `-o`, this rebuilds `docs/index.html`. |

## Data handling

- A live scan sends terms or repository names to [api.github.com](https://docs.github.com/en/rest/search/search). The dictionary may leave unfamiliar text intact. Review the terms and avoid secrets. A private idea can be explored using only a manually selected list of public repositories.
- The app keeps up to five previous successful searches in local browser storage where available. Use **History → Clear local history** to remove them. Downloaded files and clipboard contents are separate.
- Reports may contain search terms, public repository metadata and issue titles. Review them before sharing. Treat external text as untrusted material if you send it to another tool.
- Only the CLI optionally reads `GAPTRAIL_TOKEN` from the environment. Use a token with minimal public read access. Never paste tokens into a search field or commit them.

## Troubleshooting

| Symptom | Next step |
| --- | --- |
| The browser shows the sample after a failed search | Read the status message. The previous result stays visible until a new scan succeeds. |
| GitHub denies or rate-limits a request | Wait and retry. Automatic discovery normally uses four API calls. See [GitHub rate limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api). |
| Closed results are missing | Check the warning above the topic list. Retry before drawing conclusions about previous solutions. |
| Results are unrelated | Shorten the query to two or three terms, or supply exact repository names. |
| Clipboard access is blocked | Select and copy the text in the fallback dialog. |

[Back to the project](../README.md) · [Contributing](../CONTRIBUTING.md) · [MIT license](../LICENSE)
