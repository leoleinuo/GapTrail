# Contributing to GapTrail

Bug reports and patches in English or Chinese are welcome.

## Where to start

- Improve keyword extraction or a topic rule in [web/core.js](web/core.js). Include a match and a near miss in [tests/core.test.cjs](tests/core.test.cjs).
- Improve the interface in [web/app.js](web/app.js), [web/index.html](web/index.html) or [web/style.css](web/style.css). Keep both locales in sync.
- Adjust the Python collector in [scout.py](scout.py). Keep the CLI and browser sampling rules aligned and include an offline regression test.

## Local checks

Use Python 3.10+ and Node.js 20+. All checks run offline with standard libraries.

```bash
python scout.py --sample
python tools/check.py
```

The first command rebuilds [docs/index.html](docs/index.html) from [web/](web/). Include the rebuilt page in the same patch. The second command verifies that it matches the source and exercises search, ranking, filtering, error handling, and HTML serialization.

Test the file directly in a browser at a narrow and wide width. Try switching languages, inspecting closed issues, excluding a repository, limiting dates, and exporting a report. Opening the example should make no network requests.

[Optional GitHub Actions configuration](tools/test.yml.example) runs the same checks. Maintainers can install it as `.github/workflows/test.yml` in a checkout with workflow permissions.

## Evidence and privacy

Never include tokens, user history, private repository names or local paths. Use synthetic fixtures in tests. Please keep the example snapshot stable unless a change specifically requires replacing it. Provide the exact public search query and sampling date if you propose an update.

If reporting a missed topic, include a public issue URL and explain how the grouping changed your decision. PRs should describe the user-visible behavior, tests and any change in false positives. Contributions are licensed under the project's [MIT license](LICENSE).
