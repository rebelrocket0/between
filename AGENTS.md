# AGENTS.md — Between

Read this before changing anything. It is written for coding agents and contributors.

## What this is

Between is a single-user task planner. A student types or dictates brain dumps; Gemini splits them into tasks with estimates and deadlines; Google Calendar supplies busy time; a two-week planner fits work into free gaps before each deadline and writes "Between:" blocks to Google Calendar and a daily list to Google Tasks. The web app is a vanilla-JS PWA served by the Python server.

Status: submitted to SunHacks 2026 and hosted as a working prototype. Read `docs/ROADMAP-STATUS.md` and `docs/RELEASE-REVIEW.md` for what is implemented, verified, and still open. Do not restart earlier build phases.

## Hard rules

- **Secrets:** never print, log, commit, or paste `.env` values, OAuth client secrets or refresh tokens, API keys, the phone capture token, or private calendar links. `.env` and `data/` are gitignored; keep them that way. If a secret appears in output, say so and recommend rotation.
- **Data and infrastructure:** do not delete user data, change the hosted database, deploy, rotate the device token, change Google Cloud settings, or create billable cloud resources unless the current task explicitly asks.
- **Scope:** make the change that was asked. Do not add features, refactor unrelated code, or reformat files you did not need to touch.
- **Commits:** run `git status` first. Confirm no `.env`, `data/`, or `client_secret*.json` is staged. Do not add AI co-author trailers to commit messages.
- **Tests never touch real accounts.** Gemini and Google are mocked in every test; keep it that way (`AUTO_SYNC_GOOGLE_TASKS = False` in tests).

## Run and test

Requires Python 3.12 or newer. Standard library only for the server; no `pip install` is needed.

```bash
python3 -m unittest discover -s tests -p 'test_*.py'   # backend suite (266 tests at last run)
node tests/frontend_runtime.cjs                         # frontend checks in a synthetic DOM
python3 server.py                                       # serves http://127.0.0.1:8765
```

On macOS, if `python3` fails TLS checks against Google, use `/usr/bin/python3` instead.

Run a server only from a clean checkout without production credentials. Account-level Google checks contact real services; run them only when a task explicitly authorizes it.

After changing `public/app.js` or `public/styles.css`, bump `CACHE_NAME` in `public/sw.js` (currently `between-v6`) so installed PWAs pick up the new files.

## Code map

- `server.py`: stdlib `ThreadingHTTPServer`, SQLite, routes, Gemini calls, Google sync, planner glue, and a background sync loop. Large (about 3,000 lines); see `plans/` for the planned split.
- `task_rules.py`: pure logic. Category mapping, due-word parsing, `plan_blocks`, `validate_plan`, `spread_sessions`, skip rules. Keep it free of I/O so it stays easy to test.
- `gap_engine.py`: "fits your window" logic.
- `canvas_processing.py`, `pip_intelligence.py`: Canvas import helpers and the read-only Ask Pip context.
- `public/`: `index.html`, `app.js`, `styles.css`, `sw.js`, `manifest.webmanifest`. No build step.
- `scripts/`: Google OAuth setup (`google_auth.py`), connection checks, schedule dump, and one-off cleanup tools.
- `tests/`: unittest files. Each test uses a temporary database and mocked external services.
- `deploy/`, `Caddyfile`, `Dockerfile`, `docker-compose.yml`: hosting. Do not change these without an explicit deployment task.

## Conventions

- **Database access:** always `with connect() as conn:`. `connect()` commits or rolls back and then closes the connection. Do not keep a connection open past its block.
- **Migrations:** add schema changes as additive `ensure_column` or `CREATE TABLE IF NOT EXISTS` steps. Never drop or rewrite existing user data.
- **Authentication:** the phone token is accepted in the `X-Life-Brain-Token` header, an `Authorization: Bearer` header, or the `/api/capture/<token>` path. Query-string tokens are not accepted for API calls. Compare tokens with `hmac.compare_digest`.
- **Logging:** never log request URLs or bodies. The capture token can appear there.
- **Model output is untrusted.** Validate every Gemini response against application rules and fall back to deterministic rules when it fails.
- **Frontend:** build DOM with `escapeHtml()` for any user-supplied text. Do not add frameworks or a build step.

## Key routes

- GET: `/api/state`, `/api/today`, `/api/free-time`, `/api/plan?minutes=N`, `/api/questions`
- POST: `/api/capture`, `/api/capture/<token>`, `/api/tasks/<id>/log|estimate|skip`, `/api/questions/<id>/answer`, `/api/setup/reset-token`, `/api/connectors/google/{tasks,blocks,canvas}/sync`
- PATCH: `/api/tasks/<id>`

## Configuration

Set in `.env` (see `.env.example`). Names only; never print values:

- `GEMINI_API_KEY`, `GEMINI_MODEL`
- `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REFRESH_TOKEN`, optional `GOOGLE_CALENDAR_ID`
- `CANVAS_CALENDAR_NAME` (default `canvas`), `CANVAS_BASE_URL`, `CANVAS_ACCESS_TOKEN`
- `TIMEZONE`, `APP_URL`, `BETWEEN_BEHIND_PROXY` (set to `1` when running behind Caddy)

`.env` takes precedence over shell environment variables.

## Known limits (do not "fix" these silently)

- Single-user. Not designed for multiple accounts.
- Scheduling is greedy; it does not guarantee every deadline fits.
- Task durations are estimates; Canvas estimates come from assignment titles only.
- Google Calendar and Google Tasks sync asynchronously and cannot be updated atomically.
- Gemini receives calendar times, not event titles. Keep it that way unless told otherwise.
- Planning window is 7am–10pm; minimum session is 10 minutes.
- Voice capture uses iPhone dictation. Gemini Live is not implemented.

## Changing behavior

If a change alters scheduling rules, validation, or privacy behavior, update the matching tests in `tests/` and state the change in the commit message. If a change touches the deployed server, say so and wait for an explicit deployment task.
