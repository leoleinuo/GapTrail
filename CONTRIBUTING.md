# Contributing to GapTrail

Bug reports and patches in English or Chinese are welcome.

## Studio

- Keep state transitions and validation in [studio/engine.py](studio/engine.py). Add tests for both the happy path and rejected changes in [tests/test_studio.py](tests/test_studio.py).
- Maintain atomic writes, stale edit detection and archived releases in [studio/store.py](studio/store.py). Keep untrusted browser input separate from run results and review history.
- Update both languages in [studio/static/app.js](studio/static/app.js). Check the interface at phone and desktop widths. Update the [English](docs/studio.md) and [Chinese](docs/studio.zh-CN.md) guides together.
- Use [studio/runner.cjs](studio/runner.cjs) for browser tests. A policy change must preserve the checks used by existing projects and releases. Review optional local model changes with mocked responses and keep model output out of approval logic.

## Research

- Improve keyword extraction or a topic rule in [web/core.js](web/core.js). Include a match and a near miss in [tests/core.test.cjs](tests/core.test.cjs).
- Improve the interface in [web/app.js](web/app.js), [web/index.html](web/index.html) or [web/style.css](web/style.css). Keep both locales in sync.
- Adjust the Python collector in [scout.py](scout.py). Keep the CLI and browser sampling rules aligned and include an offline regression test.

## Local checks

Use Python 3.10+ and Node.js 20+. The following checks run offline with standard libraries.

```bash
python scout.py --sample
python tools/check.py
```

The first command rebuilds [docs/index.html](docs/index.html) from [web/](web/). Include the rebuilt page in the same patch. The second command verifies that it matches the source and exercises search, ranking, filtering, error handling, and HTML serialization.

Test the file directly in a browser at a narrow and wide width. Try switching languages, inspecting closed issues, excluding a repository, limiting dates, and exporting a report. Opening the example should make no network requests.

## Browser and distribution checks

Run these commands against trusted code in a clean checkout with Edge or Chrome. The first installs the pinned browser driver. The tests use temporary databases.

```bash
npm ci --ignore-scripts
npm run test:studio
python tools/package_studio.py
python tests/release_smoke.py
```

The [browser journey](tests/studio.e2e.cjs) covers budget enforcement, failed checks, repairs, review, release, feedback, policy changes and HTML import. If needed, set `GAPTRAIL_BROWSER` to the browser executable and `PYTHON` to your interpreter. Set `STUDIO_SHOTS` to a private folder for screenshots.

Build distributions from an unmodified npm installation. The packager writes `GapTrail-Studio.zip`, `GapTrail.html` and `SHA256SUMS.txt` under `dist/`. The [smoke test](tests/release_smoke.py) extracts the app outside the checkout, tests the inbox, stops the service and independently replays a downloaded product release.

[Optional GitHub Actions configuration](tools/test.yml.example) runs the offline checks. Maintainers can install it as `.github/workflows/test.yml` in a checkout with workflow permissions.

## Evidence and privacy

Never include tokens, user history, private repository names or local paths. Use synthetic fixtures in tests. Please keep the example snapshot stable unless a change specifically requires replacing it. Provide the exact public search query and sampling date if you propose an update.

If reporting a missed topic, include a public issue URL and explain how the grouping changed your decision. PRs should describe the user-visible behavior, tests and any change in false positives. Contributions are licensed under the project's [MIT license](LICENSE).
