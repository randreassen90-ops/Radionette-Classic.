import tempfile
import unittest
from pathlib import Path
from PySide6.QtGui import QGuiApplication
from radionette.brightness import display_brightness
from radionette.model import Settings
from radionette.app import Radio

class BrightnessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.app=QGuiApplication.instance() or QGuiApplication([])

    def test_auto_without_sensor_uses_fixed_value_and_ignores_simulated_light(self):
        value,status=display_brightness({"brightness":80,"auto_brightness":True,"light":1},[],False)
        self.assertEqual(value,80); self.assertIn("velg en lyssensor",status)

    def test_sensor_light_affects_image_with_cap_and_fail_safe(self):
        settings={"brightness":75,"auto_brightness":True,"ha_light_sensor":"sensor.lux"}
        sensor={"id":"sensor.lux","state":"0","unit":"lx","device_class":"illuminance","name":"Stue","available":True}
        dark,status=display_brightness(settings,[sensor],True)
        self.assertEqual(dark,15); self.assertIn("Automatisk",status)
        sensor["state"]="10000"; self.assertEqual(display_brightness(settings,[sensor],True)[0],75)
        for bad in ("nan","-1","inf","bad"):
            sensor["state"]=bad; self.assertEqual(display_brightness(settings,[sensor],True)[0],75)
        self.assertEqual(display_brightness(settings,[sensor],False)[0],75)
        settings["auto_brightness"]=False;self.assertEqual(display_brightness(settings,[sensor],True)[0],75)

    def test_selection_persists_and_clears_on_handover(self):
        with tempfile.TemporaryDirectory() as tmp:
            store=Settings(Path(tmp)/"settings.db"); radio=Radio(store)
            try:
                self.assertTrue(radio.state["auto_brightness"])
                radio.setBrightnessSensor("sensor.unknown")
                self.assertEqual(radio.state["ha_light_sensor"],"")
                radio.ha.lighting._sensors=[{"id":"sensor.lux","unit":"lx","device_class":"illuminance","state":"10","name":"Stue","available":True}]
                radio.setBrightnessSensor("sensor.lux")
                self.assertEqual(store.load()["ha_light_sensor"],"sensor.lux")
                self.assertEqual(radio.stateMap["effectiveBrightness"],100)  # disconnected fallback
                radio.ha.lighting._online=True
                self.assertLess(radio.stateMap["effectiveBrightness"],100)
                self.assertIn("Stue",radio.stateMap["brightnessStatus"])
                radio.ha.lighting._sensors[0]["state"]="unavailable"
                self.assertEqual(radio.stateMap["effectiveBrightness"],100)
                radio.resetHomeSetup()
                self.assertEqual(store.load()["ha_light_sensor"],"")
            finally:
                radio.timer.stop(); store.close()

if __name__=="__main__": unittest.main()
