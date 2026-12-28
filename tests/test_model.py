import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
from radionette.model import Settings, charge_estimate, demo_spectrum, oslo_clock

class ModelTests(unittest.TestCase):
    def test_persistence(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Settings(Path(tmp) / "settings.db")
            settings = db.load()
            settings["volume"] = 71
            db.save(settings)
            self.assertEqual(db.load()["volume"], 71)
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

    def test_battery_is_bounded(self):
        self.assertEqual(charge_estimate(20), 0)
        self.assertEqual(charge_estimate(29), 100)

if __name__ == "__main__":
    unittest.main()
