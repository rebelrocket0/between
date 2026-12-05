# Plan 001: Close SQLite connections after `with connect()` blocks

- Repo: rebelrocket0/between
- Written against commit: 8881be2
- Branch: improve/fix-db-token-cors
- Effort: S    Risk: low    Status: TODO
- Depends on: none

## Why
`connect()` returns a plain `sqlite3.Connection`. Used as `with connect() as conn:`, the context manager only commits or rolls back. It does NOT close the connection. About 32 call sites leak connections until garbage collection. The test run prints `ResourceWarning: unclosed database` from `server.py:465`.

## Current state
`server.py:225-230`:
```python
def connect():
    DATA.mkdir(exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
```
Callers look like this (`server.py`, about 32 places, and `scripts/cleanup_duplicates.py:17`):
```python
with connect() as conn:
    conn.execute(...)
```

## Conventions to follow
Keep every call site unchanged. Fix it once, in `connect()`.

## Scope
In scope: `server.py` (the `connect` function only).
Out of scope: all call sites, schema code, `task_rules.py`, tests.

## Steps
1. Add a connection subclass whose `__exit__` commits or rolls back, then closes:
   ```python
   class _ClosingConnection(sqlite3.Connection):
       def __exit__(self, exc_type, exc, tb):
           try:
               return super().__exit__(exc_type, exc, tb)
           finally:
               self.close()
   ```
   Verify: `/usr/bin/python3 -m py_compile server.py` prints nothing and exits 0.
2. In `connect()`, pass `factory=_ClosingConnection`:
   `conn = sqlite3.connect(DB_PATH, factory=_ClosingConnection)`
   Verify: `grep -n "factory=_ClosingConnection" server.py` prints one line.
3. Add a test in `tests/test_time_logs.py` (or a new `tests/test_db_connections.py`) that opens `connect()` inside `with`, then asserts the connection is closed: `sqlite3.ProgrammingError` on `conn.execute("SELECT 1")`.
   Verify: `/usr/bin/python3 -m unittest tests.test_db_connections -v` shows `OK`.
4. Run the full suite: `/usr/bin/python3 -W error::ResourceWarning -m unittest discover -s tests -p 'test_*.py'`. Expected: `OK`. (If unrelated ResourceWarnings appear, report them and stop; do not widen scope.)

## Done criteria
- `grep -c "ResourceWarning" <full-suite output>` returns 0.
- `/usr/bin/python3 -m unittest discover -s tests -p 'test_*.py'` ends with `OK` and 262 tests run.

## STOP conditions
- If any call site uses `conn` after its `with` block exits, STOP and report the call site. Do not patch callers.

## Maintenance note
Any new code must keep using `with connect() as conn:`. The subclass closes the connection on exit.
