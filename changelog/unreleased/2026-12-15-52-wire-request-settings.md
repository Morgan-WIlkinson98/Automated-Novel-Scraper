# Wire the dead request-shaping settings into the request paths

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#52](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/52)
- **Branch:** `feature/52-wire-request-settings`

## What changed
`EXTRA_HTTP_HEADERS` is now merged into every `requests`-based path: `politeness.polite_get` (and its robots.txt fetch), `link_resolver._get_request_kwargs`, and `rss_watcher.fetch_authenticated_feed`. The same pass wired the sibling dead knobs named in the issue thread: `polite_get` honors `MIN_DELAY_SECONDS`, `extract_chapter` passes `MIN_CHARS`/`MIN_PARAGRAPHS` to `quality_check`, and the politeness layer sends the configured `USER_AGENT` instead of its own constant. The Playwright path is deliberately untouched — forged headers trip the Cloudflare check.

## Why
Users were told these settings help with Cloudflare bypass and tuning, but nothing ever read them — the Settings UI wrote values into a void.
