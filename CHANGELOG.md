# Changelog

Changes merged to `main`, newest first. Changes still in progress are in
[changelog/unreleased/](changelog/unreleased/) with status Pending.

**Archives:** none yet

## 2026

### 2026-12-15 — Point `auth/` helpers at `core.settings` and drop the stale `core/config.py`

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#50](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/50)
- **Pull request:** [#<n>](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/<n>) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/<n>/files)

**What changed:** `auth/test_auth.py` now resolves credentials through `core.settings.get_settings()` like the rest of the app instead of importing `core.config`. `auth/set_cookies.py`'s default target moved from `core/config.py` to the repo-root `config.py` the app actually reads, and its replace now covers a multi-line `NOVELUPDATES_COOKIES` dict (the old one-line regex left orphaned cookie lines behind) and appends the assignment when none exists. The stale `core/config.py` duplicate was deleted from the working tree — it was never tracked, so the fix is that nothing references it anymore. Docs updated to match.

**Why:** The auth helpers read and wrote a credentials file the application never uses, so edits made via the Settings UI were invisible to them and vice versa. One credentials file — root `config.py`, gitignored — ends the split-brain.


### 2026-12-13 - Centralize repo rules into the global ruleset

- **Status:** Approved
- **Type:** Change
- **Issue:** [#71](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/71)
- **Pull request:** [#72](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/72) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/72/files)

**What changed:** Repo-level agent rules were centralized: AGENTS.md was replaced by a pointer to the global ruleset and .devin/rules/REPOSITORY_RULES.md was removed. Behavioral rules now come from the global ruleset (morgan-wilkinson-skills plugin); repo-specific operational context moved to `rules/repos/` there.

**Why:** Rule files across repos duplicated the global ruleset and had drifted from it (e.g. requiring approval for `dev` merges, which the global pipeline now automates). One managed location ends the drift.


### 2026-11-02 — Adopt branch workflow and changelog standard

- **Status:** Approved
- **Type:** Change
- **Issue:** [#69](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/69)
- **Pull request:** [#70](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/70) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/70/files)

**What changed:** Feature branches start from `main` and ship to `main` by a PR from the feature branch, or several together from a `release/<yyyy-mm-dd>` branch cut from `main`. `dev` becomes a testing branch that features merge into without a PR and that is never merged into `main`. Adds `CHANGELOG.md`, `changelog/unreleased/` for Pending entries, and a Ship to `main` section in the deployment checklist, including the post-merge `dev` sync.

**Why:** Aligns the repository with the global workflow standard. Changes stay Pending until the PR that carries them is merged to `main`.

