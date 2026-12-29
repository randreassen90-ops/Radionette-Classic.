import http.client
import json
import os
import shutil
import ssl
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

from PySide6.QtGui import QGuiApplication
from PySide6.QtTest import QTest

from radionette.app import Radio
from radionette.model import Settings
from radionette.remote import RemoteServer


class RemoteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])
        cls.openssl = shutil.which("openssl")
        if not cls.openssl and os.name == "nt":
            candidate = Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "Git/usr/bin/openssl.exe"
            if candidate.exists():
                cls.openssl = str(candidate)
        if not cls.openssl:
            raise unittest.SkipTest("OpenSSL kreves for lokal TLS-test")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.cert, self.key = root / "cert.pem", root / "key.pem"
        subprocess.run([self.openssl, "req", "-x509", "-newkey", "rsa:2048", "-nodes",
                        "-keyout", str(self.key), "-out", str(self.cert),
                        "-days", "1", "-subj", "/CN=radionette-test"],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        self.store = Settings(root / "settings.sqlite3")
        self.radio = Radio(self.store)
        self.token = "a" * 40
        self.server = RemoteServer(self.radio, "127.0.0.1", 0, str(self.cert), str(self.key), self.token)
        self.server.start()

    def tearDown(self):
        self.server.close()
        self.radio.closeAudio()
        self.radio.timer.stop()
        self.store.close()
        self.tmp.cleanup()

    def request(self, method, path, body=None, token=None):
        result = []
        def invoke():
            try:
                conn = http.client.HTTPSConnection("127.0.0.1", self.server.port,
                    context=ssl._create_unverified_context(), timeout=8)
                headers = {"Authorization": "Bearer " + (token if token is not None else self.token)}
                payload = None
                if body is not None:
                    payload = json.dumps(body)
                    headers["Content-Type"] = "application/json"
                conn.request(method, path, body=payload, headers=headers)
                response = conn.getresponse()
                result.append((response.status, json.loads(response.read())))
                conn.close()
            except Exception as exc:
                result.append(exc)
        thread = threading.Thread(target=invoke)
        thread.start()
        for _ in range(200):
            if not thread.is_alive():
                break
            QTest.qWait(25)
        thread.join(timeout=1)
        self.assertTrue(result, "Forespørselen svarte ikke")
        if isinstance(result[0], Exception):
            raise result[0]
        return result[0]

    def test_authorization_status_and_control(self):
        code, _ = self.request("GET", "/v1/state", token="wrong")
        self.assertEqual(code, 401)
        code, state = self.request("GET", "/v1/state")
        self.assertEqual(code, 200)
        self.assertFalse(state["audioActive"])
        self.assertEqual(state["audioStatus"], "Ingen aktiv lydkilde")
        self.assertNotIn("ha_url", state)

        code, state = self.request("POST", "/v1/command", {"action": "volume", "value": 23})
        self.assertEqual(code, 200)
        self.assertEqual(state["volume"], 23)
        self.assertEqual(self.store.load()["volume"], 23)
        code, state = self.request("POST", "/v1/command", {"action": "station", "value": 2})
        self.assertEqual(code, 200)
        self.assertEqual(state["station"], 2)
        self.assertEqual(self.store.load()["radio_station"], 2)

    def test_invalid_requests_do_not_change_state(self):
        original = self.radio.state["volume"]
        for body in ({"action": "volume", "value": 101},
                     {"action": "volume", "value": True},
                     {"action": "station", "value": -1},
                     {"action": "shutdown"},
                     {"action": "toggle", "extra": 1}):
            code, _ = self.request("POST", "/v1/command", body)
            self.assertEqual(code, 400)
        self.assertEqual(self.radio.state["volume"], original)


if __name__ == "__main__":
    unittest.main()
