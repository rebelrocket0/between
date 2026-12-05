import importlib.util
import io
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("server", ROOT / "server.py")
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)


class FakeHandler:
    """Records headers the real send_json writes; no socket involved."""

    def __init__(self):
        self.headers_sent = {}
        self.wfile = io.BytesIO()

    def send_response(self, status):
        self.status = status

    def send_header(self, name, value):
        self.headers_sent[name] = value

    def end_headers(self):
        pass


class CorsHeaderTests(unittest.TestCase):
    def test_api_responses_send_no_wildcard_origin(self):
        handler = FakeHandler()
        server.Handler.send_json(handler, {"ok": True})
        self.assertNotIn("Access-Control-Allow-Origin", handler.headers_sent)
        self.assertEqual(handler.headers_sent["Content-Type"], "application/json")

    def test_preflight_sends_no_cors_headers(self):
        handler = FakeHandler()
        server.Handler.do_OPTIONS(handler)
        self.assertEqual(handler.status, 204)
        self.assertFalse(any(name.startswith("Access-Control-") for name in handler.headers_sent))


if __name__ == "__main__":
    unittest.main()
