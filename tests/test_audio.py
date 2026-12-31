import tempfile
import time
import unittest
import numpy as np
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtMultimedia import QMediaPlayer
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest
from radionette.audio import LocalAudio, list_outputs
from radionette.i2s_test_tone import write_tone

def wait_until(predicate, timeout=4):
    end = time.monotonic() + timeout
    while time.monotonic() < end and not predicate():
        loop = QEventLoop(); QTimer.singleShot(20, loop.quit); loop.exec()
    return predicate()

class AudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])
        cls.tmp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.tmp.name) / "testtone.wav"
        write_tone(cls.path)

    @classmethod
    def tearDownClass(cls): cls.tmp.cleanup()

    def setUp(self):
        devices = list_outputs()
        if not devices: self.skipTest("Ingen Qt-lydutgang tilgjengelig i testmiljøet")
        self.device_id = devices[0][0]
        self.audio = LocalAudio([str(self.path)], self.device_id)

    def tearDown(self):
        if hasattr(self, "audio"):
            self.audio.close()
            wait_until(lambda: self.audio.player.mediaStatus() == QMediaPlayer.MediaStatus.NoMedia)

    def test_initially_paused_silent_and_volume_capped(self):
        self.assertFalse(self.audio.playing)
        self.assertEqual(self.audio.eq.target_volume, 0)
        self.assertAlmostEqual(self.audio.output.volume(), .2, places=5)
        self.audio.set_volume(100)
        self.assertAlmostEqual(self.audio.output.volume(), .2, places=5)
        self.assertEqual(self.audio.eq.target_volume, 1)
        self.audio.set_volume(50)
        self.assertEqual(self.audio.eq.target_volume, .5)
        self.audio.set_volume(-5)
        self.assertEqual(self.audio.eq.target_volume, 0)

    def test_stop_resets_stream_without_resuming_and_can_start_again(self):
        self.audio.output.setVolume(0)
        self.audio.set_volume(20)
        self.audio.toggle()
        self.assertTrue(wait_until(lambda: self.audio.written_bytes > 0, timeout=8))
        self.audio.stop()
        self.assertFalse(self.audio.playing)
        self.assertFalse(self.audio._started)
        self.assertFalse(self.audio._pending)
        self.assertEqual(self.audio.status, "Stoppet")
        written = self.audio.written_bytes
        QTest.qWait(250)
        self.assertEqual(self.audio.written_bytes, written)
        self.audio.toggle()
        self.assertTrue(wait_until(lambda: self.audio.written_bytes > written, timeout=8))

    def test_missing_source_and_device_fail_closed(self):
        with self.assertRaises(ValueError): LocalAudio(["nonexistent.wav"], self.device_id)
        with self.assertRaises(ValueError): LocalAudio([str(self.path)], "not-hex")
        with self.assertRaises(ValueError): LocalAudio([str(self.path)], "00")
        with self.assertRaises(ValueError): LocalAudio([str(self.path)], self.device_id, 101)

    def test_disconnect_stops_and_mutes_without_automatic_resume(self):
        self.audio.set_volume(80)
        with patch("radionette.audio.QMediaDevices") as devices:
            devices.audioOutputs.return_value = []
            self.audio._outputs_changed()
        self.assertFalse(self.audio.available)
        self.assertEqual(self.audio.output.volume(), 0)
        self.audio.set_volume(100); self.audio.toggle()
        self.assertEqual(self.audio.output.volume(), 0)
        self.assertFalse(self.audio.playing)

    def test_playback_error_mutes_and_remains_visible(self):
        self.audio.set_volume(80)
        self.audio._error(QMediaPlayer.Error.ResourceError, "Filen kunne ikke leses")
        self.assertFalse(self.audio.available)
        self.assertEqual(self.audio.output.volume(), 0)
        self.assertIn("Filen kunne ikke leses", self.audio.status)
        self.audio.toggle()
        self.assertIn("Filen kunne ikke leses", self.audio.status)

    def test_end_of_media_without_samples_fails_closed(self):
        self.audio._started = True
        self.audio._media_status(QMediaPlayer.MediaStatus.EndOfMedia)
        self.assertFalse(self.audio.available)
        self.assertEqual(self.audio.output.volume(), 0)
        self.assertIn("Ingen dekodede", self.audio.status)
        self.audio.toggle()
        self.assertIn("Ingen dekodede", self.audio.status)

    def test_real_decoding_with_output_muted(self):
        received = []
        self.audio.output.setVolume(0)
        self.audio.set_volume(100)
        self.audio.processed.connect(lambda samples: received.append(samples))
        self.assertEqual(self.audio.output.volume(), 0)
        self.audio.toggle()
        self.assertTrue(wait_until(lambda: bool(received)), self.audio.status)
        self.assertGreater(max(abs(float(x)) for x in received[0].flat), 0)
        self.assertTrue(wait_until(lambda: self.audio.player.position() > 0))
        self.assertTrue(wait_until(lambda: self.audio.written_bytes > 0))
        self.assertGreater(self.audio.player.duration(), 0)
        self.audio.toggle()
        self.assertTrue(wait_until(lambda: not self.audio.playing))

    def test_eq_changes_the_actual_decoded_signal(self):
        buffers=[]
        self.audio.output.setVolume(0)
        self.audio.set_volume(100)
        self.audio.processed.connect(lambda samples: buffers.append(samples.copy()))
        self.audio.toggle()
        self.assertTrue(wait_until(lambda: len(buffers)>=9), self.audio.status)
        flat=np.sqrt(np.mean(np.concatenate(buffers[-3:])**2))
        gains=[0.0]*10; gains[4]=-6.0
        self.audio.configure_equalizer(gains)
        before=len(buffers)
        self.assertTrue(wait_until(lambda: len(buffers)>=before+12), self.audio.status)
        cut=np.sqrt(np.mean(np.concatenate(buffers[-3:])**2))
        self.assertGreater(flat,0)
        self.assertLess(cut, flat*.8)
        self.assertGreater(cut, flat*.3)

    def test_complete_short_file_reaches_processed_output_without_dropped_frames(self):
        counts=[]
        self.audio.output.setVolume(0)
        self.audio.set_volume(100)
        self.audio.processed.connect(lambda samples: counts.append(len(samples)))
        self.audio.toggle()
        self.assertTrue(wait_until(lambda: sum(counts)>=144000, timeout=7), self.audio.status)
        self.assertTrue(wait_until(lambda: not self.audio._pending, timeout=3), self.audio.status)
        self.assertEqual(sum(counts),144000)
        self.assertEqual(self.audio.written_bytes,144000*self.audio.sink_format.bytesPerFrame())
        self.assertTrue(self.audio.available, self.audio.status)

    def test_radio_encoders_control_real_stream_without_playing(self):
        from radionette.app import Radio
        from radionette.model import Settings
        with tempfile.TemporaryDirectory() as td:
            store = Settings(Path(td) / "settings.sqlite3")
            radio = Radio(store)
            try:
                radio.audio = self.audio
                radio.state["volume"] = 0
                radio.encoderEvent(1, "rotate", 1)
                self.assertEqual(radio.stateMap["volume"], 2)
                self.assertAlmostEqual(self.audio.eq.target_volume, .02, places=5)
                radio.encoderEvent(1, "rotate", -1)
                self.assertEqual(self.audio.eq.target_volume, 0)
                self.assertTrue(radio.stateMap["audioActive"])
                self.assertEqual(radio.stateMap["trackInfo"][0], "testtone")
            finally:
                radio.timer.stop(); store.close()

    def test_playlist_navigation_remains_paused(self):
        second = Path(self.tmp.name) / "second.wav"
        write_tone(second)
        playlist = LocalAudio([str(self.path), str(second)], self.device_id)
        try:
            playlist.navigate(1)
            self.assertEqual(playlist.title, "second")
            self.assertFalse(playlist.playing)
            self.assertEqual(playlist.eq.target_volume, 0)
            playlist.navigate(1)
            self.assertEqual(playlist.title, "testtone")
        finally:
            playlist.close()
            wait_until(lambda: playlist.player.mediaStatus() == QMediaPlayer.MediaStatus.NoMedia)
            second.unlink()

    def test_audio_view_renders_and_encoder_changes_stream_volume(self):
        from radionette.app import Radio, ROOT
        from radionette.model import Settings
        with tempfile.TemporaryDirectory() as td:
            store = Settings(Path(td) / "settings.sqlite3")
            radio = Radio(store)
            radio.audio = self.audio
            radio.state["volume"] = 0
            engine = QQmlApplicationEngine()
            engine.rootContext().setContextProperty("radio", radio)
            engine.rootContext().setContextProperty("skipStartup", True)
            engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
            self.assertTrue(engine.rootObjects())
            window = engine.rootObjects()[0]
            try:
                radio.setValue("mode", 2)
                radio.encoderEvent(1, "rotate", 1)
                QTest.qWait(500)
                self.assertFalse(window.grabWindow().isNull())
                self.assertEqual(radio.stateMap["trackInfo"][0], "testtone")
                self.assertAlmostEqual(self.audio.eq.target_volume, .02, places=5)
                self.assertFalse(self.audio.playing)
            finally:
                self.audio.set_volume(0)
                window.close(); radio.timer.stop(); store.close()

if __name__ == "__main__": unittest.main()
