"""
Automated Unit & Integration Tests for python-jenkins-demo (test_app.py)
"""

import json
import threading
import unittest
import urllib.error
import urllib.request

from app import APP_NAME, APP_VERSION, add, create_server, get_health_status, multiply


class TestMathLogic(unittest.TestCase):
    def test_add_positive_and_negative(self):
        self.assertEqual(add(10, 5), 15)
        self.assertEqual(add(-3, 7), 4)
        self.assertAlmostEqual(add(1.5, 2.25), 3.75)

    def test_multiply(self):
        self.assertEqual(multiply(6, 7), 42)
        self.assertEqual(multiply(0, 99), 0)
        self.assertEqual(multiply(-4, 5), -20)

    def test_health_payload(self):
        health = get_health_status()
        self.assertEqual(health["status"], "UP")
        self.assertEqual(health["service"], APP_NAME)
        self.assertEqual(health["version"], APP_VERSION)


class TestHttpEndpoints(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = create_server(host="127.0.0.1", port=0)
        cls.port = cls.server.server_address[1]
        cls.base_url = f"http://127.0.0.1:{cls.port}"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=5)

    def test_home_page_returns_html(self):
        with urllib.request.urlopen(f"{self.base_url}/", timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            body = resp.read().decode("utf-8")
            self.assertIn(APP_NAME, body)
            self.assertIn("STATUS: UP", body)

    def test_health_endpoint(self):
        with urllib.request.urlopen(f"{self.base_url}/health", timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["status"], "UP")
            self.assertEqual(data["version"], APP_VERSION)

    def test_calc_endpoint_valid(self):
        with urllib.request.urlopen(f"{self.base_url}/api/calc?a=12&b=4", timeout=5) as resp:
            self.assertEqual(resp.status, 200)
            data = json.loads(resp.read().decode("utf-8"))
            self.assertEqual(data["sum"], 16.0)
            self.assertEqual(data["product"], 48.0)

    def test_calc_endpoint_invalid_input(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f"{self.base_url}/api/calc?a=abc&b=4", timeout=5)
        self.assertEqual(ctx.exception.code, 400)

    def test_not_found_endpoint(self):
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(f"{self.base_url}/does-not-exist", timeout=5)
        self.assertEqual(ctx.exception.code, 404)


if __name__ == "__main__":
    unittest.main(verbosity=2)
