import tempfile
import time
import unittest
import json
from pathlib import Path
from unittest.mock import patch

import numpy as np
from PySide6.QtCore import QObject, QPointF, QUrl, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtQml import QQmlApplicationEngine, QQmlEngine
from PySide6.QtTest import QTest

from radionette.app import Radio, ROOT
from radionette.audio import list_outputs
from radionette.equalizer import PROFILE_NAMES, PRESETS
from radionette.i2s_test_tone import write_tone
from radionette.model import Settings
from test_audio import wait_until


class AudioSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / "lyd æøå.wav"
        write_tone(self.path)
        self.store = Settings(Path(self.temp.name) / "settings.sqlite3")
        self.radio = Radio(self.store)

    def tearDown(self):
        audio = self.radio.audio
        self.radio.closeAudio()
        if audio:
            wait_until(lambda: audio.player.mediaStatus() == QMediaPlayer.MediaStatus.NoMedia)
        self.radio.cleanupTestTone()
        self.radio.timer.stop()
        self.store.close()
        deadline = time.monotonic() + 4
        while True:
            try:
                self.temp.cleanup()
                break
            except PermissionError:
                if time.monotonic() >= deadline:
                    raise
                QTest.qWait(100)

    def test_selection_is_explicit_and_bad_files_do_not_replace_selection(self):
        radio = self.radio
        radio.selectAudioFiles([QUrl.fromLocalFile(str(self.path))])
        self.assertEqual(radio.selectedAudioFiles, [self.path.name])
        radio.selectAudioFiles([QUrl("https://example.com/file.wav")])
        self.assertEqual(radio.selectedAudioFiles, [self.path.name])
        self.assertIn("lokale", radio.audioSetupStatus)
        radio.selectAudioOutput("invalid")
        radio.prepareAudio()
        self.assertIsNone(radio.audio)

    def test_builtin_tone_is_selected_without_starting_audio(self):
        self.radio.selectTestTone()
        self.assertEqual(self.radio.selectedAudioFiles, ["testtone.wav"])
        self.assertTrue(Path(self.radio._audio_files[0]).is_file())
        self.assertIsNone(self.radio.audio)
        self.assertTrue(self.path.exists())
        self.radio.selectTestTone()
        self.assertEqual(self.radio.selectedAudioFiles, ["testtone.wav"])

    def test_qml_has_file_dialog_and_output_controls(self):
        engine = QQmlApplicationEngine()
        engine.rootContext().setContextProperty("radio", self.radio)
        engine.rootContext().setContextProperty("skipStartup", True)
        engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
        self.assertTrue(engine.rootObjects())
        window = engine.rootObjects()[0]
        try:
            QTest.qWait(150)
            QTest.keyClick(window, Qt.Key.Key_F12)
            self.assertTrue(window.property("panelVisible"))
            for name in ("audioFileDialog", "audioOutputChoice", "chooseAudioFiles", "chooseTestTone", "prepareAudio", "playAudio", "audioVolume"):
                self.assertIsNotNone(window.findChild(QObject, name), name)
            self.assertFalse(window.findChild(QObject, "prepareAudio").property("enabled"))
            if self.radio.audioOutputs:
                self.radio.selectAudioOutput(self.radio.audioOutputs[0]["id"])
                QQmlEngine.setObjectOwnership(self.radio, QQmlEngine.ObjectOwnership.CppOwnership)
                engine.globalObject().setProperty("testRadio", engine.newQObject(self.radio))
                result = engine.evaluate("testRadio.selectAudioFiles([" + json.dumps(QUrl.fromLocalFile(str(self.path)).toString()) + "])")
                self.assertFalse(result.isError(), result.toString())
                QTest.qWait(50)
                self.assertTrue(window.findChild(QObject, "prepareAudio").property("enabled"))
                self.assertGreater(window.findChild(QObject, "audioOutputChoice").property("currentIndex"), 0)
                button = window.findChild(QObject, "prepareAudio")
                position = button.mapToScene(QPointF(button.width() / 2, button.height() / 2)).toPoint()
                QTest.mouseClick(window, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, position)
                self.assertIsNotNone(self.radio.audio, self.radio.audioSetupStatus)
                self.assertFalse(self.radio.audio.playing)
        finally:
            window.close()

    def test_panel_play_keeps_local_source_on_now_playing_screen(self):
        if not self.radio.audioOutputs:
            self.skipTest("Ingen Qt-lydutgang tilgjengelig i testmiljøet")
        self.radio.selectAudioOutput(self.radio.audioOutputs[0]["id"])
        self.radio.selectAudioFiles([QUrl.fromLocalFile(str(self.path))])
        self.radio.prepareAudio()
        local = self.radio.audio
        self.radio.setValue("mode", 2)
        engine = QQmlApplicationEngine()
        engine.rootContext().setContextProperty("radio", self.radio)
        engine.rootContext().setContextProperty("skipStartup", True)
        engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
        self.assertTrue(engine.rootObjects())
        window = engine.rootObjects()[0]
        try:
            status = window.findChild(QObject, "audioSourceStatus")
            self.assertIn("Lokal lyd:", status.property("text"))
            with patch.object(local, "toggle") as toggle:
                window.findChild(QObject, "playAudio").clicked.emit()
                toggle.assert_called_once()
            self.assertIs(self.radio.audio, local)
            self.assertFalse(self.radio.audio.is_radio)
        finally:
            window.close()

    def test_prepared_file_is_processed_by_real_equalizer_and_replacement_is_paused(self):
        if not self.radio.audioOutputs:
            self.skipTest("Ingen Qt-lydutgang tilgjengelig i testmiljøet")
        radio = self.radio
        radio.selectAudioOutput(radio.audioOutputs[0]["id"])
        radio.selectAudioFiles([QUrl.fromLocalFile(str(self.path))])
        radio.setValue("eq_gains", [0, 0, 0, 0, 6, 0, 0, 0, 0, 0])
        radio.prepareAudio()
        self.assertIsNotNone(radio.audio, radio.audioSetupStatus)
        first = radio.audio
        self.assertFalse(first.playing)
        self.assertEqual(radio.state["volume"], 0)
        self.assertEqual(first.eq.target_volume, 0)
        self.assertAlmostEqual(first.output.volume(), .2, places=5)
        samples = []
        first.processed.connect(lambda data: samples.append(np.array(data)))
        first.output.setVolume(0)
        radio.setValue("volume", 40)
        radio.command("space")
        self.assertTrue(wait_until(lambda: bool(samples)), first.status)
        self.assertGreater(max(float(np.max(np.abs(x))) for x in samples), 0)
        self.assertEqual(radio.state["eq_gains"][4], 6)
        radio.eq_action("profile", PROFILE_NAMES.index("Pop") - PROFILE_NAMES.index(radio.state["eq_profile"]))
        np.testing.assert_array_equal(first.eq.target[1:11], PRESETS["Pop"])
        radio.prepareAudio()
        self.assertFalse(first.available)
        wait_until(lambda: first.player.mediaStatus() == QMediaPlayer.MediaStatus.NoMedia)
        self.assertIsNot(radio.audio, first)
        self.assertFalse(radio.audio.playing)
        self.assertEqual(radio.state["volume"], 0)

