# Plans

Written against commit 8881be2 (branch `improve/fix-db-token-cors`).

| # | Plan | Effort | Risk | Depends on | Status |
|---|------|--------|------|------------|--------|
| 001 | Close SQLite connections after `with connect()` | S | low | none | DONE (266 tests OK, 0 ResourceWarnings) |
| 002 | Stop accepting the phone token in API query strings | S | low | none | DONE (266 tests OK) |
| 003 | Remove the wildcard CORS header | S | low | none | DONE (266 tests OK) |
| 010 | Make the project easy for recruiters and developers to view and run | L (phased) | low–medium | 001–003 | TODO, owner decisions needed (license, demo data) |

Order: 001–003 are done. Start 010 at phase A.

Verification gate for every plan:
`/usr/bin/python3 -m unittest discover -s tests -p 'test_*.py'` must end with `OK`.
Frontend gate: `node tests/frontend_runtime.cjs` must pass.

Changes for 001–003 are not committed yet. They wait on the owner's approval.
