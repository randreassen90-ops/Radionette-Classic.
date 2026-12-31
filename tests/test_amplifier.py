import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from PySide6.QtGui import QGuiApplication

from radionette.amplifier import AmplifierPolicy
from radionette.app import Radio
from radionette.model import Settings


class AmplifierTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.app = QGuiApplication.instance() or QGuiApplication([])

    def test_playback_and_ten_minute_timeout_with_fake_adapter(self):
        class FakeAdapter:
            available = True
            def __init__(self): self.requests=[]
            def set_enabled(self, value): self.requests.append(value)
        adapter = FakeAdapter(); policy = AmplifierPolicy(adapter=adapter)
        policy.update(True, now=100)
        self.assertEqual(adapter.requests, [True])
        policy.update(False, now=699)
        self.assertTrue(policy.requestedOn)
        policy.update(True, now=700)  # playback resumes before the timeout
        policy.update(False, now=1299)
        self.assertTrue(policy.requestedOn)
        policy.update(False, now=1300)
        self.assertEqual(adapter.requests, [True, False])
        policy.update(True, now=1400)
        policy.update(False, standby=True, now=1401)
        self.assertEqual(adapter.requests, [True, False, True, False])
        policy.update(True, standby=True, now=1402)
        self.assertFalse(policy.requestedOn)

    def test_missing_hardware_is_not_reported_as_physical_control(self):
        policy = AmplifierPolicy()
        policy.update(True, now=1)
        self.assertTrue(policy.requestedOn)
        self.assertFalse(policy.hardwareAvailable)
        self.assertIn("ikke tilkoblet", policy.status)
        policy.update(False, standby=True, now=2)
        self.assertFalse(policy.requestedOn)

    def test_stale_spotify_status_does_not_restart_after_wake(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Settings(Path(tmp) / "settings.db"); radio = Radio(store)
            try:
                radio._soloist._connected = True
                radio._soloist._active = True
                radio._soloist._playing = True
                radio.tick()
                self.assertTrue(radio.amplifier.requestedOn)
                radio.sleepScreen()
                radio.wakeScreen()
                radio.tick()
                self.assertFalse(radio.amplifier.requestedOn)
                radio._soloist._playing = False
                radio.tick()
                radio._soloist._playing = True
                radio.tick()
                self.assertTrue(radio.amplifier.requestedOn)
            finally:
                radio.timer.stop(); store.close()

    def test_radio_tracks_real_playback_state_and_standby(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=Settings(Path(tmp)/"settings.db"); radio=Radio(store)
            class FakeAudio:
                available=True; playing=True
                eq=SimpleNamespace(spectrum=[0.0]*64)
                def stop(self): self.playing=False
            radio.audio=FakeAudio()
            try:
                radio.tick()
                self.assertTrue(radio.amplifier.requestedOn)
                radio.sleepScreen()
                self.assertFalse(radio.amplifier.requestedOn)
                self.assertFalse(radio.audio.playing)
            finally:
                radio.audio=None;radio.timer.stop();store.close()

if __name__ == "__main__": unittest.main()
