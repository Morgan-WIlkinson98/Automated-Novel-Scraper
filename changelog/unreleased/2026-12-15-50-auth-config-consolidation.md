# Point `auth/` helpers at `core.settings` and drop the stale `core/config.py`

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#50](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/50)
- **Branch:** `feature/50-auth-config-consolidation`

## What changed
`auth/test_auth.py` now resolves credentials through `core.settings.get_settings()` like the rest of the app instead of importing `core.config`. `auth/set_cookies.py`'s default target moved from `core/config.py` to the repo-root `config.py` the app actually reads, and its replace now covers a multi-line `NOVELUPDATES_COOKIES` dict (the old one-line regex left orphaned cookie lines behind) and appends the assignment when none exists. The stale `core/config.py` duplicate was deleted from the working tree — it was never tracked, so the fix is that nothing references it anymore. Docs updated to match.

## Why
The auth helpers read and wrote a credentials file the application never uses, so edits made via the Settings UI were invisible to them and vice versa. One credentials file — root `config.py`, gitignored — ends the split-brain.
