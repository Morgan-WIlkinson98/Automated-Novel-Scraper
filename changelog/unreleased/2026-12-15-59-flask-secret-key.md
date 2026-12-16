# Resolve the Flask `secret_key` from settings instead of a committed placeholder

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#59](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/59)
- **Branch:** `feature/59-flask-secret-key`

## What changed
`web_ui.py` no longer carries the literal `'novel-scraper-secret-key-change-in-production'` — it reads `get_settings().FLASK_SECRET_KEY`. The new setting resolves env → `config.py` → a `secrets.token_hex(32)` value generated once and appended to `config.py` (a read-only mount just logs a warning and uses the ephemeral key). `to_dict()` skips the key entirely so `/api/config` can never leak it, and `save_to_file` now keeps the current value for keys a form doesn't submit instead of resetting them to defaults. `core/config.example.py` and docs updated.

## Why
A public placeholder key signed every Flask session cookie on a UI bound to `0.0.0.0` — forgeable sessions waiting for session features to exist.
