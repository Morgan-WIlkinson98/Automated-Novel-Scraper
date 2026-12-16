# Changelog

Changes merged to `main`, newest first. Changes still in progress are in
[changelog/unreleased/](changelog/unreleased/) with status Pending.

**Archives:** none yet

## 2026

### 2026-12-15 — Resolve the Flask `secret_key` from settings instead of a committed placeholder

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#59](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/59)
- **Pull request:** [#<n>](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/<n>) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/<n>/files)

**What changed:** `web_ui.py` no longer carries the literal `'novel-scraper-secret-key-change-in-production'` — it reads `get_settings().FLASK_SECRET_KEY`. The new setting resolves env → `config.py` → a `secrets.token_hex(32)` value generated once and appended to `config.py` (a read-only mount just logs a warning and uses the ephemeral key). `to_dict()` skips the key entirely so `/api/config` can never leak it, and `save_to_file` now keeps the current value for keys a form doesn't submit instead of resetting them to defaults. `core/config.example.py` and docs updated.

**Why:** A public placeholder key signed every Flask session cookie on a UI bound to `0.0.0.0` — forgeable sessions waiting for session features to exist.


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

