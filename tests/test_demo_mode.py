import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("server", ROOT / "server.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)
server.AUTO_SYNC_GOOGLE_TASKS = False

import demo_data  # noqa: E402


class DemoModeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.original_load_config = server.load_config
        self.original_demo = server.DEMO_MODE
        server.DATA = Path(self.tmp.name)
        server.DB_PATH = server.DATA / "demo.sqlite"
        server.PHONE_TOKEN_PATH = server.DATA / "phone-token"
        server.DEMO_MODE = True
        server.load_config = lambda: dict(demo_data.DEMO_CONFIG)
        server.init_db()
        server.plan_cache_clear()

    def tearDown(self):
        server.DEMO_MODE = self.original_demo
        server.load_config = self.original_load_config
        self.tmp.cleanup()

    def test_outside_requests_are_refused_without_any_network_call(self):
        with patch.object(server, "urlopen", side_effect=AssertionError("network used in demo mode")):
            with self.assertRaises(ValueError):
                server.json_request("https://example.com/anything")

    def test_gemini_is_never_reached_in_demo_mode(self):
        config = {"GEMINI_API_KEY": "not-a-real-key", "GEMINI_MODEL": ""}
        with patch.object(server, "urlopen", side_effect=AssertionError("network used in demo mode")):
            with self.assertRaises(ValueError):
                server.gemini_json("plan my day", config)

    def test_seeding_inserts_every_sample_task(self):
        server.seed_demo_data()
        with server.connect() as conn:
            # The app adds ordered steps under larger tasks; count only top-level tasks.
            count = conn.execute("SELECT COUNT(*) FROM tasks WHERE parent_task_id IS NULL").fetchone()[0]
        self.assertEqual(count, len(demo_data.TASKS))

    def test_sample_busy_times_reach_the_planner(self):
        tz = server.app_timezone(server.load_config())
        blocks = server.busy_blocks_from_google(server.google_freebusy(), tz)
        self.assertEqual(len(blocks), len(demo_data.BUSY))

    def test_demo_config_does_not_read_env(self):
        self.assertEqual(set(server.load_config()), set(demo_data.DEMO_CONFIG))


if __name__ == "__main__":
    unittest.main()
