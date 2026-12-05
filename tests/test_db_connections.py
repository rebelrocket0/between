import importlib.util
import sqlite3
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("server", ROOT / "server.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)


class ConnectionLifecycleTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        server.DATA = Path(self.tmp.name)
        server.DB_PATH = server.DATA / "test.sqlite"

    def tearDown(self):
        self.tmp.cleanup()

    def test_with_block_commits_and_closes(self):
        with server.connect() as conn:
            conn.execute("CREATE TABLE t (x INTEGER)")
            conn.execute("INSERT INTO t VALUES (1)")
        with self.assertRaises(sqlite3.ProgrammingError):
            conn.execute("SELECT 1")
        # The commit happened: a fresh connection sees the row.
        with server.connect() as again:
            self.assertEqual(again.execute("SELECT COUNT(*) FROM t").fetchone()[0], 1)

    def test_with_block_rolls_back_and_closes_on_error(self):
        with server.connect() as conn:
            conn.execute("CREATE TABLE t (x INTEGER)")
        with self.assertRaises(RuntimeError):
            with server.connect() as conn:
                conn.execute("INSERT INTO t VALUES (2)")
                raise RuntimeError("boom")
        with self.assertRaises(sqlite3.ProgrammingError):
            conn.execute("SELECT 1")
        with server.connect() as again:
            self.assertEqual(again.execute("SELECT COUNT(*) FROM t").fetchone()[0], 0)


if __name__ == "__main__":
    unittest.main()
