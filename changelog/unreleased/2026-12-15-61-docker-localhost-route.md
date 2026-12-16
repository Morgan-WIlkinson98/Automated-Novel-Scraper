# Make the documented Docker route reachable — nginx app block is now the default server

- **Status:** Pending
- **Type:** Fix
- **Issue:** [#61](https://github.com/Morgan-WIlkinson98/Automated-Novel-Scraper/issues/61)
- **Branch:** `feature/61-docker-localhost-route`

## What changed
`nginx.conf`'s app server block is now `listen 80 default_server`, so `http://localhost/` (and the machine's IP, and `novelscraper.local`) all reach the UI on port 80. The catch-all `default_server` block that returned 404 for every other Host was removed — unmatched Hosts fall through to the app. `docs/02` quickstart and the `docs/06` troubleshooting row updated to match.

## Why
Following the docs dead-ended: nginx only served `Host: novelscraper.local` — a `.local` mDNS name the container never advertises — while everything else got a bare 404 and the app container published no port at all.
