# Make the `EXPORT_DIR` default portable instead of a hardcoded personal path

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#58](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/58)
- **Branch:** `feature/58-portable-export-dir`

## What changed
`EXPORT_DIR_MAC` and `EXPORT_DIR_WINDOWS` now both default to the repo-relative `exports/` folder (already gitignored) instead of an owner-specific `/Users/...` absolute path — a fresh checkout on any OS exports somewhere sensible without setting anything. The two keys remain as per-OS override knobs; `core/config.example.py` already documented `EXPORT_DIR = "exports"` and now matches reality. Docs and the settings-page hint updated.

## Why
On any machine that wasn't the owner's Mac, EPUB export targeted a foreign absolute path — it either failed on permissions or silently created a stray directory tree. The committed personal path also leaked a bit of machine layout.
