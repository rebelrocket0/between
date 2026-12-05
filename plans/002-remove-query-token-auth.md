# Plan 002: Stop accepting the phone token in API query strings

- Repo: rebelrocket0/between
- Written against commit: 8881be2
- Branch: improve/fix-db-token-cors
- Effort: S    Risk: low    Status: TODO
- Depends on: none

## Why
`supplied_token()` accepts `?token=` on any `/api/` request (`server.py:540`). Tokens in URLs get stored in browser history, and LAN URLs print them (`server.py:568-577`). The dashboard does not need this. It reads `?token=` from the page URL once, saves it, strips it from the address bar, and then sends the `X-Life-Brain-Token` header (`public/app.js:26-36`, `:57`). The Shortcut uses the path form `/api/capture/<token>` or the header, both of which stay.

## Current state
`server.py:530-541`:
```python
def supplied_token(handler, parsed):
    path_token_match = re.match(r"^/api/capture/([^/]+)$", parsed.path)
    if path_token_match:
        return unquote(path_token_match.group(1)).strip()
    auth = handler.headers.get("Authorization", "")
    if auth.lower().startswith("bearer "):
        return auth[7:].strip()
    header_token = handler.headers.get("X-Life-Brain-Token")
    if header_token:
        return header_token.strip()
    query_token = parse_qs(parsed.query).get("token", [""])[0]
    return query_token.strip()
```

## Conventions to follow
Keep the existing comment style. Keep `hmac.compare_digest` in `is_authorized`.

## Scope
In scope: `server.py` (`supplied_token` only), `tests/test_phone_capture.py` (the assertion that a query token authorizes `/api/today`).
Out of scope: the `local_network_urls` links (the page URL still carries `?token=` for first load, which is intended), `public/app.js`, `Caddyfile`, Shortcut setup text.

## Steps
1. Delete the last two lines of `supplied_token` (the `query_token` lines) and `return` the empty string instead:
   ```python
       return ""
   ```
   Verify: `grep -n "query_token" server.py` prints nothing.
2. In `tests/test_phone_capture.py`, find the assertion at line 127: `self.assertTrue(authorized("127.0.0.1", f"/api/today?token={self.token}"))`. Change it to `assertFalse`, and rename the test's comment to say query tokens are no longer accepted for API calls. Keep the header and path assertions.
   Verify: `/usr/bin/python3 -m unittest tests.test_phone_capture -v` ends with `OK`.
3. Add an assertion that the header form still works: `authorized("203.0.113.5", "/api/today", headers={"X-Life-Brain-Token": self.token})` is True. Use the helper already in that test file; if its signature does not accept headers, STOP and report.
   Verify: the same test command ends with `OK`.
4. Run the full suite. Expected: `OK`.

## Done criteria
- `grep -n "parse_qs(parsed.query)" server.py` prints nothing.
- Full suite ends with `OK`.

## STOP conditions
- If the Shortcut setup text (`server.py:1545-1560`) builds an `/api/...?token=` URL for a POST, STOP and report. A Shortcut must not break.
- If `tests/test_phone_capture.py` has no `authorized` helper that takes headers, STOP and report.

## Maintenance note
Dashboard and Shortcut tokens travel in headers or path segments only. Do not add query-string token support back.
