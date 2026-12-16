# Scope the NU exporter extension's `host_permissions` to novelupdates.com

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#60](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/60)
- **Branch:** `feature/60-scope-extension-permissions`

## What changed
`tools/nu-reading-list-exporter/manifest.json` now requests `host_permissions: ["*://www.novelupdates.com/*"]` instead of `["*://*/"]`. Every `XMLHttpRequest` in `script.js` is same-origin to `www.novelupdates.com`, so nothing else is needed.

## Why
Access to every website is exactly what Chrome Web Store review flags and what a security-conscious reader checks first; the broad grant also travels with the vendored copy if it's ever reshared.
