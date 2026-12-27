# Contributing to GapTrail

Bug reports and patches in English or Chinese are welcome.

## Studio

- Keep automated jobs in [studio/jobs.py](studio/jobs.py) and role prompts, tests and release rules in [studio/workflow.py](studio/workflow.py). Every repair must rerun the original checks. Preserve independent replay in [verify.py](verify.py).
- Implement adapters in [studio/providers.py](studio/providers.py). Use synthetic data in [tests/test_auto.py](tests/test_auto.py). Never read a contributor's private provider settings, make a paid request or send prompts from CI. Keep browser subprocess environments minimal.
- Keep state transitions and validation in [studio/engine.py](studio/engine.py). Add tests for both the happy path and rejected changes in [tests/test_studio.py](tests/test_studio.py).
- Maintain atomic writes, stale edit detection and archived releases in [studio/store.py](studio/store.py). Keep untrusted browser input separate from run results and review history.
- Update both languages in [studio/static/app.js](studio/static/app.js). Check the interface at phone and desktop widths. Update the [English](docs/studio.md) and [Chinese](docs/studio.zh-CN.md) guides together.
- Use [studio/runner.cjs](studio/runner.cjs) for browser tests. A policy change must preserve the checks used by existing projects and releases. Mock AI calls in tests. AI approval alone must never unlock downloads.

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
python tests/update_smoke.py
```

The [browser journey](tests/studio.e2e.cjs) uses scripted model replies with real browser execution. It covers automatic repair and download, budget enforcement, failed checks, repairs, review, release, feedback, policy changes and HTML import. If needed, set `GAPTRAIL_BROWSER` to the browser executable and `PYTHON` to your interpreter. Set `STUDIO_SHOTS` to a private folder for screenshots.

Build distributions from an unmodified npm installation. The packager writes `GapTrail-Studio.zip`, `GapTrail.html` and `SHA256SUMS.txt` under `dist/`. The [smoke test](tests/release_smoke.py) extracts the app outside the checkout, tests the inbox, stops the service and independently replays a downloaded product release.

The [upgrade test](tests/update_smoke.py) simulates a previous version and a GitHub release in a temporary directory. It uses a real ZIP and a real browser to exercise draft protection, a concurrent check, download verification, SQLite migration, automatic relaunch and rollback. Keep the test independent of the network and personal workspaces.

[Optional GitHub Actions configuration](tools/test.yml.example) runs the offline checks. Maintainers can install it as `.github/workflows/test.yml` in a checkout with workflow permissions.

## Release procedure

1. Choose the next semantic version. Use `npm version 0.x.y --no-git-tag-version --ignore-scripts` with the intended number. Add the newest entry first in [CHANGELOG.md](CHANGELOG.md). Use the existing naming pattern for published assets so that latest-download links continue to work.
2. Run the offline checks, install from the lockfile and run the browser journey. On Windows run `python tools/package_studio.py --windows --tag v0.x.y` with the planned tag. This requires matching package and lock versions, a matching changelog and the expected driver. Official runtime ZIPs are pinned by SHA-256 in [windows-runtimes.json](tools/windows-runtimes.json) and cached under `.local/runtimes/`. Verify official checksums, publishers and licenses when updating pins.
3. Run `python tests/release_smoke.py` and `python tests/release_smoke.py --windows`. Run `python tests/update_smoke.py` and `python tests/update_smoke.py --windows` on the same builds. Verify `dist/SHA256SUMS.txt`. The Windows ZIP keeps the Node.js runtime and license, plus the Python embeddable distribution with the application folder on its isolated import path.
4. Commit the reviewed changes. From a clean tree tag that commit with `git tag -a v0.x.y -m "GapTrail Studio v0.x.y"`. Push the branch and tag together with `git push --atomic origin main refs/tags/v0.x.y`. Publish a GitHub Release using `--verify-tag`. Attach `GapTrail-Studio.zip`, `GapTrail-Studio-Windows-x64.zip`, `GapTrail.html` and `SHA256SUMS.txt` as draft assets. Check each asset’s size and GitHub `sha256:` digest against the local build before marking the release stable and latest. The updater expects a tag of the form `vMAJOR.MINOR.PATCH`, these exact ZIP names and the packager’s versioned root directories. Verify the anonymous latest-release API, public downloads and tagged revision.
5. Preserve old tags and assets. If a correction is necessary, issue a new patch release. Keep each version in a separate directory and start rollback from the matching database backup.

## Evidence and privacy

Never include tokens, user history, private repository names or local paths. Use synthetic fixtures in tests. Please keep the example snapshot stable unless a change specifically requires replacing it. Provide the exact public search query and sampling date if you propose an update.

If reporting a missed topic, include a public issue URL and explain how the grouping changed your decision. PRs should describe the user-visible behavior, tests and any change in false positives. Contributions are licensed under the project's [MIT license](LICENSE).
