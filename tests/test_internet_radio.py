import http.server
import tempfile
import threading
import unittest
from pathlib import Path
from functools import partial

import numpy as np
from PySide6.QtCore import QUrl, QObject, QMetaObject, Q_ARG
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest
from radionette.app import Radio, ROOT
from radionette.audio import LocalAudio, list_outputs
from radionette.i2s_test_tone import write_tone
from radionette.model import Settings, RADIO_STATIONS
from test_audio import wait_until
from unittest.mock import patch


class InternetRadioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Settings(Path(self.tmp.name) / "settings.db")
        self.radio = Radio(self.store)

    def tearDown(self):
        self.radio.closeAudio()
        self.radio.timer.stop()
        self.store.close()
        self.tmp.cleanup()

    def test_removed_screen_is_skipped_and_old_settings_are_migrated(self):
        self.radio.setValue("mode", 1)
        self.radio.navigate(1)
        self.assertEqual(self.radio.state["mode"], 4)
        self.radio.setValue("mode", 3)
        self.assertEqual(self.radio.state["mode"], 4)
        self.radio.state["mode"] = 3
        self.radio.state["default_mode"] = 3
        self.radio.state["enabled_modes"] = [0, 2, 3, 4]
        self.store.save(self.radio.state)
        loaded = self.store.load()
        self.assertNotEqual(loaded["mode"], 3)
        self.assertNotEqual(loaded["default_mode"], 3)
        self.assertNotIn(3, loaded["enabled_modes"])

    def test_radio_can_be_selected_and_prepared_from_settings(self):
        engine = QQmlApplicationEngine()
        engine.rootContext().setContextProperty("radio", self.radio)
        engine.rootContext().setContextProperty("skipStartup", True)
        engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
        self.assertTrue(engine.rootObjects())
        window = engine.rootObjects()[0]
        try:
            choice = window.findChild(QObject, "radioStationChoice")
            button = window.findChild(QObject, "prepareRadio")
            self.assertIsNotNone(choice)
            self.assertIsNotNone(button)
            choice.setProperty("currentIndex", 2)
            self.assertTrue(QMetaObject.invokeMethod(choice, "activated", Q_ARG(int, 2)))
            self.assertEqual(self.radio.state["radio_station"], 2)
            self.assertEqual(self.store.load()["radio_station"], 2)
            with patch.object(self.radio, "prepare_radio", return_value=True) as prepare:
                button.clicked.emit()
                prepare.assert_called_once()
            self.assertEqual(self.radio.state["mode"], 2)
            self.assertNotIn("Radio scale", [m["name"] for m in self.radio.availableModes])
        finally:
            window.close()

    def test_search_result_decodes_without_saving_favorite(self):
        devices = list_outputs()
        if not devices: self.skipTest("Ingen tilgjengelig lydutgang")
        tone = Path(self.tmp.name) / "tone.wav"
        write_tone(tone)
        class SilentHandler(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args): pass
        handler = partial(SilentHandler, directory=self.tmp.name)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True); thread.start()
        station = {"id":"local-test", "name":"Testtone", "url":f"http://127.0.0.1:{server.server_port}/tone.wav"}
        self.radio.radioCatalog._results = [station]
        self.radio._audio_device = devices[0][0]
        try:
            self.radio.playSearchStation("local-test")
            self.assertIsNotNone(self.radio.audio)
            self.radio.audio.output.setVolume(0)
            self.radio.setValue("volume", 30)
            self.assertTrue(wait_until(lambda: self.radio.audio._received_any, timeout=8))
            self.assertEqual(self.radio.stateMap["radioTemporaryId"], "local-test")
            self.assertFalse(any(s["id"] == "local-test" for s in self.store.load()["radio_favorites"]))
        finally:
            self.radio.closeAudio(); server.shutdown(); server.server_close(); thread.join(timeout=2)

    def test_http_audio_is_decoded_and_processed_by_equalizer(self):
        devices = list_outputs()
        if not devices:
            self.skipTest("Ingen tilgjengelig lydutgang")
        tone = Path(self.tmp.name) / "tone.wav"
        write_tone(tone)
        class SilentHandler(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *args):
                pass
        handler = partial(SilentHandler, directory=self.tmp.name)
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        station = {"name": "Testtone", "url": "http://127.0.0.1:%d/tone.wav" % server.server_port}
        player = LocalAudio([], devices[0][0], stations=[station])
        try:
            player.output.setVolume(0)
            player.set_volume(100)
            buffers = []
            player.processed.connect(lambda samples: buffers.append(samples.copy()))
            player.toggle()
            self.assertTrue(wait_until(lambda: len(buffers) >= 9, timeout=12), player.status)
            flat = np.sqrt(np.mean(np.concatenate(buffers[-3:]) ** 2))
            gains = [0.0] * 10
            gains[4] = -6
            player.configure_equalizer(gains)
            count = len(buffers)
            self.assertTrue(wait_until(lambda: len(buffers) >= count + 12, timeout=8), player.status)
            cut = np.sqrt(np.mean(np.concatenate(buffers[-3:]) ** 2))
            self.assertGreater(flat, 0)
            self.assertLess(cut, flat * .8)
            self.assertGreater(player.written_bytes, 0)
        finally:
            player.close()
            server.shutdown()
            server.server_close()
            thread.join(timeout=3)


if __name__ == "__main__":
    unittest.main()
