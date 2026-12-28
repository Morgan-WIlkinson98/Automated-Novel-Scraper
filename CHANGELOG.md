# Changelog

Changes merged to `main`, newest first. Changes still in progress are in
[changelog/unreleased/](changelog/unreleased/) with status Pending.

**Archives:** none yet

## 2026

### 2026-12-28 — Install changelog-check CI on PRs

- **Status:** Approved
- **Type:** Change
- **Issue:** [#82](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/82)
- **Pull request:** [#<n>](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/<n>) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/<n>/files)

**What changed:** Adds `.github/workflows/changelog-check.yml` — a `pull_request`-only check that fails when a PR adds neither a `changelog/unreleased/*.md` entry nor a compiled `CHANGELOG.md` change; `skip-changelog` label is the escape hatch, matching morganwilkinson.com's shape.

**Why:** The session-side changelog-gate hook only covers work done on this machine; merges through GitHub/mobile can bypass it.

### 2026-12-15 — Make the documented Docker route reachable — nginx app block is now the default server

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#61](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/61)
- **Pull request:** [#81](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/81) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/81/files)

**What changed:** `nginx.conf`'s app server block is now `listen 80 default_server`, so `http://localhost/` (and the machine's IP, and `novelscraper.local`) all reach the UI on port 80. The catch-all `default_server` block that returned 404 for every other Host was removed — unmatched Hosts fall through to the app. `docs/02` quickstart and the `docs/06` troubleshooting row updated to match.

**Why:** Following the docs dead-ended: nginx only served `Host: novelscraper.local` — a `.local` mDNS name the container never advertises — while everything else got a bare 404 and the app container published no port at all.
### 2026-12-15 — Resolve the Flask `secret_key` from settings instead of a committed placeholder

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#59](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/59)
- **Pull request:** [#79](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/79) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/79/files)

**What changed:** `web_ui.py` no longer carries the literal `'novel-scraper-secret-key-change-in-production'` — it reads `get_settings().FLASK_SECRET_KEY`. The new setting resolves env → `config.py` → a `secrets.token_hex(32)` value generated once and appended to `config.py` (a read-only mount just logs a warning and uses the ephemeral key). `to_dict()` skips the key entirely so `/api/config` can never leak it, and `save_to_file` now keeps the current value for keys a form doesn't submit instead of resetting them to defaults. `core/config.example.py` and docs updated.

**Why:** A public placeholder key signed every Flask session cookie on a UI bound to `0.0.0.0` — forgeable sessions waiting for session features to exist.
### 2026-12-15 — Remove the dead PostgreSQL backend

- **Status:** Approved
- **Type:** Change
- **Issue:** [#53](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/53)
- **Pull request:** [#77](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/77) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/77/files)

**What changed:** `core/database_manager.py` no longer carries a `postgresql` path — `DB_TYPE` accepts only `sqlite` (default) and `firestore`, and any other value fails loudly with a clear error instead of silently falling back to SQLite. The psycopg2-only `dict_factory` helper went with it, `psycopg2-binary` was dropped from `requirements.txt`, and the docs tables were updated.

**Why:** The postgres path could never have worked — `?` placeholders throughout the codebase, `conn.row_factory` set on a psycopg2 connection, no schema file, and manifest drift (`psycopg2-binary` absent from `pyproject.toml`). Firestore covers the multi-writer use case, so the dead code only confused readers.
### 2026-12-15 — Stop `GET /api/config` from leaking session cookies, feed URL, and other secrets

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#51](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/51)
- **Pull request:** [#75](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/75) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/75/files)

**What changed:** `Settings.to_dict(hide_secrets=True)` now masks every credential-bearing key — `RSS_FEED_URL`, `NOVELUPDATES_COOKIES`, `NOVELUPDATES_PASSWORD`, `FIREBASE_SERVICE_ACCOUNT_JSON`, and `EXTRA_HTTP_HEADERS` — via a `SECRET_KEYS` set, instead of masking only the password. `save_to_file` also treats a posted-back `******` placeholder as "keep the current value" so a round-tripped masked dict can't overwrite real secrets. The `/settings` page still renders real values via `to_dict()` (unmasked), so editing is unchanged.

**Why:** The UI binds `0.0.0.0`, so the endpoint handed live `wordpress_logged_in_*`/`cf_clearance` cookies and the private keyed feed URL to anyone who could reach the port.
### 2026-12-15 — Scope the NU exporter extension's `host_permissions` to novelupdates.com

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#60](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/60)
- **Pull request:** [#80](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/80) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/80/files)

**What changed:** `tools/nu-reading-list-exporter/manifest.json` now requests `host_permissions: ["*://www.novelupdates.com/*"]` instead of `["*://*/"]`. Every `XMLHttpRequest` in `script.js` is same-origin to `www.novelupdates.com`, so nothing else is needed.

**Why:** Access to every website is exactly what Chrome Web Store review flags and what a security-conscious reader checks first; the broad grant also travels with the vendored copy if it's ever reshared.
### 2026-12-15 — Make the `EXPORT_DIR` default portable instead of a hardcoded personal path

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#58](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/58)
- **Pull request:** [#78](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/78) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/78/files)

**What changed:** `EXPORT_DIR_MAC` and `EXPORT_DIR_WINDOWS` now both default to the repo-relative `exports/` folder (already gitignored) instead of an owner-specific `/Users/...` absolute path — a fresh checkout on any OS exports somewhere sensible without setting anything. The two keys remain as per-OS override knobs; `core/config.example.py` already documented `EXPORT_DIR = "exports"` and now matches reality. Docs and the settings-page hint updated.

**Why:** On any machine that wasn't the owner's Mac, EPUB export targeted a foreign absolute path — it either failed on permissions or silently created a stray directory tree. The committed personal path also leaked a bit of machine layout.
### 2026-12-15 — Wire the dead request-shaping settings into the request paths

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#52](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/52)
- **Pull request:** [#76](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/76) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/76/files)

**What changed:** `EXTRA_HTTP_HEADERS` is now merged into every `requests`-based path: `politeness.polite_get` (and its robots.txt fetch), `link_resolver._get_request_kwargs`, and `rss_watcher.fetch_authenticated_feed`. The same pass wired the sibling dead knobs named in the issue thread: `polite_get` honors `MIN_DELAY_SECONDS`, `extract_chapter` passes `MIN_CHARS`/`MIN_PARAGRAPHS` to `quality_check`, and the politeness layer sends the configured `USER_AGENT` instead of its own constant. The Playwright path is deliberately untouched — forged headers trip the Cloudflare check.

**Why:** Users were told these settings help with Cloudflare bypass and tuning, but nothing ever read them — the Settings UI wrote values into a void.
### 2026-12-15 — Point `auth/` helpers at `core.settings` and drop the stale `core/config.py`

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#50](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/50)
- **Pull request:** [#74](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/74) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/74/files)

**What changed:** `auth/test_auth.py` now resolves credentials through `core.settings.get_settings()` like the rest of the app instead of importing `core.config`. `auth/set_cookies.py`'s default target moved from `core/config.py` to the repo-root `config.py` the app actually reads, and its replace now covers a multi-line `NOVELUPDATES_COOKIES` dict (the old one-line regex left orphaned cookie lines behind) and appends the assignment when none exists. The stale `core/config.py` duplicate was deleted from the working tree — it was never tracked, so the fix is that nothing references it anymore. Docs updated to match.

**Why:** The auth helpers read and wrote a credentials file the application never uses, so edits made via the Settings UI were invisible to them and vice versa. One credentials file — root `config.py`, gitignored — ends the split-brain.
### 2026-12-15 — Fix missing `urlparse` import in `web_ui.py`

- **Status:** Approved
- **Type:** Fix
- **Issue:** [#49](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/49)
- **Pull request:** [#73](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/73) · [Files changed](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/pull/73/files)

**What changed:** Added `from urllib.parse import urlparse` to `web_ui.py`'s imports. The site-override fallback in `_process_chapter_downloads` calls `urlparse(final_url).netloc`, which raised `NameError` on any download that reached that path.

**Why:** The fallback exists to rescue chapters that fail generic extraction; the missing import meant it always failed instead.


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

