### 2026-12-28 — Install changelog-check CI on PRs

- **Status:** Pending
- **Type:** Change
- **Issue:** [#82](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/82)
- **Pull request:** [#<n>](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/<n>) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/<n>/files)

**What changed:** Adds `.github/workflows/changelog-check.yml` — a `pull_request`-only check that fails when a PR adds neither a `changelog/unreleased/*.md` entry nor a compiled `CHANGELOG.md` change; `skip-changelog` label is the escape hatch, matching morganwilkinson.com's shape.

**Why:** The session-side changelog-gate hook only covers work done on this machine; merges through GitHub/mobile can bypass it.
