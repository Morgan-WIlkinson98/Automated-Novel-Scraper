# Fix missing `urlparse` import in `web_ui.py`

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#49](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/49)
- **Branch:** `feature/49-urlparse-import`

## What changed
Added `from urllib.parse import urlparse` to `web_ui.py`'s imports. The site-override fallback in `_process_chapter_downloads` calls `urlparse(final_url).netloc`, which raised `NameError` on any download that reached that path.

## Why
The fallback exists to rescue chapters that fail generic extraction; the missing import meant it always failed instead.
