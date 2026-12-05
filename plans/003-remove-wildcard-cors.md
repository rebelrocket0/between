# Plan 003: Remove the wildcard CORS header from API responses

- Repo: rebelrocket0/between
- Written against commit: 8881be2
- Branch: improve/fix-db-token-cors
- Effort: S    Risk: low    Status: TODO
- Depends on: none

## Why
Every API response sends `Access-Control-Allow-Origin: *` (`server.py:2099`, `server.py:2251`). The dashboard and the PWA are served from the same origin as the API, so they need no CORS header. The iOS Shortcut is not a browser and ignores CORS. The wildcard lets any website make cross-origin reads of responses from a browser on the same network. The token still blocks most of that, but there is no reason to allow it.

## Current state
`server.py:2096-2102` (preflight) and `server.py:2247-2256` (`send_json`):
```python
self.send_header("Access-Control-Allow-Origin", "*")
```

## Conventions to follow
Keep `send_json` and the preflight handler structure. Remove only the CORS lines.

## Scope
In scope: `server.py` (CORS headers in `do_OPTIONS` and `send_json`).
Out of scope: auth logic, the static-file handler, `public/`, `Caddyfile`.

## Steps
1. In `do_OPTIONS`, delete the three `Access-Control-*` header lines. Keep `send_response(204)` and `end_headers()`.
   Verify: `sed -n '/def do_OPTIONS/,/end_headers/p' server.py` shows no `Access-Control`.
2. In `send_json`, delete the `Access-Control-Allow-Origin` line.
   Verify: `grep -n "Access-Control" server.py` prints nothing.
3. Add a test `tests/test_cors_headers.py` that calls `send_json` through a fake handler and asserts no `Access-Control-Allow-Origin` header is written. Copy the fake-handler pattern from `tests/test_today_route.py`.
   Verify: `/usr/bin/python3 -m unittest tests.test_cors_headers -v` ends with `OK`.
4. Run the full suite. Expected: `OK`.

## Done criteria
- `grep -rn "Access-Control-Allow-Origin" server.py` prints nothing.
- Full suite ends with `OK`.

## STOP conditions
- If `public/app.js` or `public/sw.js` fetches a different origin than the page's own (`grep -n "https\?://" public/*.js`), STOP and report. Those calls would need CORS.

## Maintenance note
Same-origin only. If the dashboard is ever served from a different domain, add an explicit origin check instead of `*`.
