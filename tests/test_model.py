import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from radionette.model import Settings, MODE_IDS, demo_spectrum, oslo_clock

class ModelTests(unittest.TestCase):
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Settings(Path(tmp) / "settings.db")
            settings = db.load()
            settings["volume"] = 71
            db.save(settings)
            self.assertEqual(db.load()["volume"], 71)
            db.close()

    def test_old_saved_selection_is_reordered_without_changing_screen_ids(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Settings(Path(tmp) / "settings.db")
            state = db.load()
            state.update(mode=8, default_mode=6, enabled_modes=[0, 1, 2, 4, 6, 7, 8, 9], eq_migrated=True, radio_screen_migrated=False, spotify_screen_migrated=False)
            db.save(state)
            restored = db.load()
            self.assertEqual(restored["enabled_modes"], [0, 2, 10, 1, 4, 9, 7, 8, 6])
            self.assertEqual((restored["mode"], restored["default_mode"]), (8, 6))
            db.close()

    def test_spectrum(self):
        values = demo_spectrum(1.0, 48)
        self.assertEqual(len(values), 48)
        self.assertTrue(all(0 <= v <= 1 for v in values))
        self.assertGreater(max(values), .1)
        self.assertEqual(values, demo_spectrum(1.0, 48))
        self.assertEqual(demo_spectrum(1, 32, False), [0.] * 32)

    def test_oslo_daylight_time(self):
        self.assertEqual(oslo_clock(datetime(2025, 7, 1, 12, 0, tzinfo=timezone.utc))[0], "14:00")
        self.assertEqual(oslo_clock(datetime(2025, 1, 1, 12, 0, tzinfo=timezone.utc))[0], "13:00")

    def test_removed_battery_mode_migrates_without_renumbering(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Settings(Path(tmp) / "settings.db")
            state = db.load()
            state.update(mode=5, default_mode=5, enabled_modes=[0, 5, 8, 9], eq_profile="Rock", volume=37, radio_screen_migrated=True, spotify_screen_migrated=True)
            db.save(state)
            loaded = db.load()
            self.assertEqual(loaded["enabled_modes"], [0, 9, 8])
            self.assertEqual((loaded["mode"], loaded["default_mode"]), (0, 0))
            self.assertEqual((loaded["eq_profile"], loaded["volume"]), ("Rock", 37))
            loaded["mode"] = 8
            loaded["default_mode"] = 9
            db.save(loaded)
            self.assertEqual((db.load()["mode"], db.load()["default_mode"]), (8, 9))
            self.assertNotIn(5, MODE_IDS)
            db.close()

if __name__ == "__main__":
    unittest.main()
