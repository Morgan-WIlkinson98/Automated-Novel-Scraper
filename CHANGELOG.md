# Changelog

Changes merged to `main`, newest first. Changes still in progress are in
[changelog/unreleased/](changelog/unreleased/) with status Pending.

**Archives:** none yet

## 2026

### 2026-12-15 — Make the `EXPORT_DIR` default portable instead of a hardcoded personal path

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#58](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/58)
- **Pull request:** [#<n>](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/<n>) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/<n>/files)

**What changed:** `EXPORT_DIR_MAC` and `EXPORT_DIR_WINDOWS` now both default to the repo-relative `exports/` folder (already gitignored) instead of an owner-specific `/Users/...` absolute path — a fresh checkout on any OS exports somewhere sensible without setting anything. The two keys remain as per-OS override knobs; `core/config.example.py` already documented `EXPORT_DIR = "exports"` and now matches reality. Docs and the settings-page hint updated.

**Why:** On any machine that wasn't the owner's Mac, EPUB export targeted a foreign absolute path — it either failed on permissions or silently created a stray directory tree. The committed personal path also leaked a bit of machine layout.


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

