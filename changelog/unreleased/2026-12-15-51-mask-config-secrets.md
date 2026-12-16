# Stop `GET /api/config` from leaking session cookies, feed URL, and other secrets

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#51](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/51)
- **Branch:** `feature/51-mask-config-secrets`

## What changed
`Settings.to_dict(hide_secrets=True)` now masks every credential-bearing key — `RSS_FEED_URL`, `NOVELUPDATES_COOKIES`, `NOVELUPDATES_PASSWORD`, `FIREBASE_SERVICE_ACCOUNT_JSON`, and `EXTRA_HTTP_HEADERS` — via a `SECRET_KEYS` set, instead of masking only the password. `save_to_file` also treats a posted-back `******` placeholder as "keep the current value" so a round-tripped masked dict can't overwrite real secrets. The `/settings` page still renders real values via `to_dict()` (unmasked), so editing is unchanged.

## Why
The UI binds `0.0.0.0`, so the endpoint handed live `wordpress_logged_in_*`/`cf_clearance` cookies and the private keyed feed URL to anyone who could reach the port.
