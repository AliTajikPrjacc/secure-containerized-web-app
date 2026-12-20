"""Unit tests for the Flask app in app/app.py.

Redis is faked in-process, so no running Redis (or Docker stack) is needed:

    pip install -r app/requirements.txt
    python -m unittest discover -s tests -v
"""

import os
import sys
import types
import unittest
from unittest.mock import MagicMock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

# Fake the redis module before importing the app, so importing app.py never
# tries to reach a real Redis server.
fake_redis_module = types.ModuleType("redis")
fake_client = MagicMock()
fake_redis_module.Redis = MagicMock(return_value=fake_client)
sys.modules.setdefault("redis", fake_redis_module)

import app as app_module


class HealthEndpointTests(unittest.TestCase):
    def setUp(self):
        fake_client.reset_mock()
        fake_client.ping.side_effect = None
        self.client = app_module.app.test_client()

    def test_health_ok_when_redis_pings(self):
        fake_client.ping.return_value = True
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.get_json(), {"status": "healthy", "redis": "connected"}
        )

    def test_health_503_when_redis_is_down(self):
        fake_client.ping.side_effect = ConnectionError("redis unreachable")
        response = self.client.get("/health")
        self.assertEqual(response.status_code, 503)
        self.assertEqual(
            response.get_json(), {"status": "unhealthy", "redis": "disconnected"}
        )


class HomeEndpointTests(unittest.TestCase):
    def setUp(self):
        fake_client.reset_mock()
        fake_client.ping.side_effect = None
        self.client = app_module.app.test_client()

    def test_home_increments_visit_counter(self):
        fake_client.incr.return_value = 7
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        fake_client.incr.assert_called_once_with("visits")
        self.assertIn(b"7", response.data)


class ReadSecretTests(unittest.TestCase):
    def test_missing_secret_file_returns_none(self):
        self.assertIsNone(app_module.read_secret("/nonexistent/secret/path"))


if __name__ == "__main__":
    unittest.main()
