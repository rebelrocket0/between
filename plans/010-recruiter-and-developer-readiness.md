# Plan 010: Make Between easy for recruiters to view and developers to run

- Repo: rebelrocket0/between
- Written against commit: 8881be2 (branch `improve/fix-db-token-cors`, with plans 001-003 applied)
- Effort: L overall (split into phases; each step is S or M)    Risk: low to medium
- Status: TODO
- Depends on: plans 001-003 (done, see README)

## Why

A recruiter or developer who opens the repo today hits three walls:

1. **They can't see the app without your credentials.** The server needs Gemini and Google keys, so a fresh clone shows an empty, broken-looking dashboard. There is no demo data.
2. **They can't run it outside your Mac.** `README.md` and `AGENTS.md` once assumed `/usr/bin/python3` and macOS-only commands. The Dockerfile uses Python 3.12, which the README never mentions.
3. **There is no proof the project works beyond the README's claims.** No CI runs the 266 backend tests or the frontend checks on push. There is no LICENSE, so nobody can legally reuse the code. There are no real screenshots (`docs/ROADMAP-STATUS.md` deliberately avoids fabricating them).

This plan fixes those three things, then makes the code easier to read.

## Decisions the owner must make first (ask, do not guess)

- **License.** Pick one: MIT (permissive, matches the shadcn skill this project's tooling was adapted from), Apache-2.0 (adds a patent grant), or none (keep all rights). Phase B2 cannot start without this.
- **Demo data.** Use invented names, tasks, and calendar blocks only. Never use the owner's real calendar, Canvas, or task data. Confirm this is acceptable.
- **Public demo link.** The README links `pipbetween.duckdns.org`. Confirm whether recruiters should use it, or whether a demo mode should be the primary way to view the app.

## Conventions to follow

- Standard library only for the server. Do not add runtime dependencies. Test-only tooling is acceptable if isolated under `tests/` or a dev requirements file.
- Keep the Pip character original. Do not copy existing characters or art.
- Follow `AGENTS.md`: no co-author trailers, no secrets in output, no deployment.

## Phase A: Run it anywhere

### A1. Portable run instructions (S)

Scope: `README.md` "Run locally" section only.

Steps:
1. Replace the macOS-only run block with this:
   ```bash
   git clone https://github.com/rebelrocket0/between.git
   cd between
   python3 --version          # needs 3.12 or newer
   python3 -m unittest discover -s tests -p 'test_*.py'
   node tests/frontend_runtime.cjs
   python3 server.py
   ```
   Keep one note: "On macOS, if `python3` fails TLS checks against Google, use `/usr/bin/python3`."
2. Add a sentence that a rules-only preview runs with no `.env` at all.
3. Verify: `python3 -c "import ast,sys; ast.parse(open('README.md').read())"` is not meaningful for markdown, so check by hand that every command in the block appears exactly once and matches the commands above.

Done criteria:
- `grep -c "/usr/bin/python3" README.md` returns 1 at most (only in the TLS note).
- `grep -n "python3 -m unittest" README.md` returns one line.

### A2. Demo mode (M)

Goal: `python3 server.py --demo` starts with a seeded, throwaway database and makes no Gemini or Google calls.

Scope: `server.py` (argument parsing, a `seed_demo()` function), a new `demo_data.py` holding invented tasks and busy blocks, and a test file `tests/test_demo_mode.py`.

Steps:
1. Create `demo_data.py` with about 8 invented tasks across the three categories (`urgent_important`, `urgent`, `important`), 2 quiet "Someday" items, 3 busy blocks, and 1 Canvas-style assignment. Use names like "Problem set 4" and "Read chapter 6". No real course names, places, or people.
   Verify: `python3 -c "import demo_data; print(len(demo_data.TASKS))"` prints a number from 8 to 12.
2. In `server.py`, add `--demo` to argument parsing. When set: use a temporary `DATA` directory, set `DB_PATH` inside it, call `init_db()`, insert the demo rows, and set every external connector to disabled (no Gemini key read, `AUTO_SYNC_GOOGLE_TASKS = False`, no Canvas calls).
3. Print a banner on startup: `Demo mode: sample data, no accounts connected.`
4. Add `tests/test_demo_mode.py`: start the seeding function against a temp directory and assert `GET /api/state` returns at least 8 tasks and makes no external calls (mock `urllib.request.urlopen` and assert it is never called).
   Verify: `/usr/bin/python3 -m unittest tests.test_demo_mode -v` ends with `OK`.
5. Run the full suite. Expected: `OK`.

Done criteria:
- `timeout 5 python3 server.py --demo` prints the demo banner and does not print any traceback.
- `curl -s http://127.0.0.1:8765/api/state` (with demo server running) returns JSON with a non-empty task list and no `GEMINI` or `google` strings.

STOP conditions:
- If demo mode would need to read `.env`, STOP. Demo mode must work with no `.env` file.
- If seeding would write into `data/` (the real data folder), STOP and report. Demo data must go to a temporary directory.

### A3. Local Docker quick start (M)

Goal: `docker compose -f docker-compose.demo.yml up --build` serves the demo at `http://127.0.0.1:8765` with no secrets.

Steps:
1. Create `docker-compose.demo.yml`: one `between` service, `build: .`, port `8765:8765`, command `python server.py --host 0.0.0.0 --port 8765 --demo`, no volumes for `.env` or `data/`.
2. Do not change the existing `docker-compose.yml` (hosting).
3. Add a "Try it in Docker" section to README with the one command above.
   Verify: `docker compose -f docker-compose.demo.yml config` exits 0 and prints no `.env` path.
4. If Docker is unavailable in the sandbox, record that in the PR description and leave the step unverified rather than skipping it silently.

Done criteria:
- `grep -c "env_file\|\.env" docker-compose.demo.yml` returns 0.

## Phase B: Trust signals

### B1. Continuous integration (S)

Goal: every push and pull request runs the backend suite and frontend checks.

Steps:
1. Create `.github/workflows/tests.yml`:
   ```yaml
   name: tests
   on: [push, pull_request]
   jobs:
     test:
       runs-on: ubuntu-latest
       steps:
         - uses: actions/checkout@v4
         - uses: actions/setup-python@v5
           with: { python-version: "3.12" }
         - uses: actions/setup-node@v4
           with: { node-version: "20" }
         - run: python -m unittest discover -s tests -p 'test_*.py'
         - run: node tests/frontend_runtime.cjs
   ```
   Verify: `python3 -c "import yaml" 2>/dev/null && python3 -c "import yaml,sys; yaml.safe_load(open('.github/workflows/tests.yml')); print('ok')"` prints `ok`. If PyYAML is not installed, verify by reading the file.
2. Add a CI badge to the top of README.
3. Verify locally that the exact commands in the workflow pass: run both `python3 -m unittest ...` and `node tests/frontend_runtime.cjs` from the repo root.

Done criteria:
- The workflow file exists and both `run:` commands pass locally.
- README shows the badge.

### B2. License (S, blocked until the owner decides)

Steps:
1. Ask the owner which license to use (see Decisions above). Do not pick one.
2. After the answer, add `LICENSE` with the standard text for that license and a `license` line in README.
   Verify: `head -1 LICENSE` matches the chosen license title.

### B3. Contributing and security notes (S)

Create `CONTRIBUTING.md` (how to run tests, branch naming `improve/<slug>` or `feature/<slug>`, no co-author trailers, keep the stdlib-only rule) and `SECURITY.md` (how the phone token works: header or path only, stored in `data/`, rotated via `/api/setup/reset-token`; how to report a vulnerability: a private GitHub security advisory).

Verify: both files exist and `grep -c "" CONTRIBUTING.md SECURITY.md` returns non-zero counts. Do not include real token values, hostnames beyond the public README link, or account names.

### B4. Architecture page (S)

Create `docs/ARCHITECTURE.md`: one short page with the request path (browser or iPhone Shortcut, Caddy, Python server, SQLite, Gemini, Google), the planner's inputs and outputs, and the rule that Python validates all model output. Reuse the diagram from README; do not duplicate long prose.

Verify: `grep -c "mermaid" docs/ARCHITECTURE.md` returns 1 and the file links back to `README.md`.

### B5. Real screenshots from demo mode (M)

Depends on A2.

Steps:
1. Run `python3 server.py --demo` and capture three screenshots with a headless browser: the task list, the "Today" plan, and "Ask Pip". Save them as `docs/assets/screenshot-*.png`.
2. Add them to README under "What it does", with one sentence of caption each.
3. Verify: `ls docs/assets/screenshot-*.png | wc -l` prints 3.

Note: screenshots come from demo data only. Check each image before committing and reject any that show real names, real times, or personal events.

## Phase C: Make the code easy to review

### C1. Split `server.py` (L, do last)

Depends on B1 (CI must be green before a large refactor).

Goal: no file over about 1,000 lines. Move code without changing behavior.

Suggested seams, based on the existing function groups:
- `storage.py`: `connect()`, `init_db()`, migrations (`ensure_column`, table creation).
- `http_app.py`: `Handler`, routing, `send_json`, auth (`is_authorized`, `supplied_token`).
- `planner_glue.py`: plan generation around `task_rules.py`.
- `google_sync.py`: OAuth, Calendar and Tasks calls.
- `canvas_import.py`: Canvas sync and import.
- `gemini_client.py`: Gemini calls and validation wrappers.
- `server.py`: entry point only (`main()`, argument parsing).

Steps:
1. Move one seam at a time. After each move, run the full suite. Expected: `OK` with the same test count.
2. Keep public names stable. Tests reference `server.connect`, `server.init_db`, and so on. Re-export moved names from `server.py` so tests do not change.
3. Update `Dockerfile` `COPY` lines to include each new module. Verify: `docker build` succeeds, or if Docker is unavailable, grep the Dockerfile for every new file name.

STOP conditions:
- If a move changes the test count or any test fails and the fix is not obvious, STOP and report. Revert that move.
- If `Dockerfile` or `docker-compose.yml` would need changes beyond adding `COPY` lines, STOP.

Done criteria:
- `wc -l server.py` returns under 400.
- `find . -name '*.py' -not -path './tests/*' -exec wc -l {} + | sort -n | tail -2` shows no file over 1,000 lines.
- Full suite ends with `OK` and the same number of tests as before the split.

## Phase D: Verify the user experience

### D1. Browser smoke test (M)

Depends on A2.

Steps:
1. Add `tests/browser_smoke.md` describing four checks: dashboard loads with demo tasks; typing a capture adds a task; the "Today" list shows a time block; a question answer form submits. Keep it manual unless a headless browser is available in CI.
2. If Playwright is available, add `scripts/smoke.py` that runs the four checks against `--demo` and exits non-zero on failure. Do not add it to CI until it is stable.
   Verify: `python3 scripts/smoke.py` exits 0 against a running demo server.

### D2. Accessibility pass (S)

Steps:
1. Check every `<input>` has a label or `aria-label`. `public/app.js` already uses `aria-label="Your answer"`; check the rest by reading `public/index.html` and the templates in `app.js`.
2. Check that category headings are real headings, not styled list items.
3. Record findings in `docs/ROADMAP-STATUS.md` under "Limits". Do not claim accessibility compliance without a tested audit.
   Verify: `grep -c "aria-label\|<label" public/index.html` is non-zero.

## Done criteria for the whole plan

- A fresh clone runs `python3 server.py --demo` with no `.env` and shows populated screens.
- CI is green on the default branch.
- README has portable run steps, a Docker demo path, screenshots from demo data, and a license.
- No file in the repo is a secret, a real calendar export, or a real task list.
- `AGENTS.md` and `CONTRIBUTING.md` agree on how to run and test.

## Maintenance note

Demo data is public. Keep it invented. If a new feature needs real-looking fixtures, add them to `demo_data.py` and not to any file that could contain personal data.
