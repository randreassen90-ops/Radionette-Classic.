import json
import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from PySide6.QtCore import QUrl, QMetaObject, Q_ARG
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest

from radionette.app import Radio, ROOT
from radionette.lighting import parse_sensors
from radionette.model import Settings
from test_lighting import Handler, until


class EnergyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = "http://127.0.0.1:" + str(cls.server.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join(timeout=2)

    def test_parse_real_states_with_units_unavailable_and_timestamp(self):
        raw = json.dumps([
            {"entity_id": "sensor.zaptec_power", "state": "2.4", "attributes": {"friendly_name": "Lader", "unit_of_measurement": "kW"}, "last_updated": "2026-01-01T12:00:00Z"},
            {"entity_id": "sensor.sense", "state": "unavailable", "attributes": {}},
            {"entity_id": "switch.lader", "state": "on", "attributes": {}},
        ]).encode()
        values = {s["id"]: s for s in parse_sensors(raw)}
        self.assertEqual(set(values), {"sensor.zaptec_power", "sensor.sense"})
        self.assertEqual((values["sensor.zaptec_power"]["state"], values["sensor.zaptec_power"]["unit"]), ("2.4", "kW"))
        self.assertTrue(values["sensor.zaptec_power"]["updated"])
        self.assertFalse(values["sensor.sense"]["available"])

    def test_sensor_mapping_is_read_only_saved_and_displays_missing_data(self):
        Handler.states = [
            {"entity_id": "sensor.zaptec_effect", "state": "2200", "attributes": {"friendly_name": "Zaptec effekt", "unit_of_measurement": "W"}, "last_updated": "2026-01-01T12:00:00Z"},
            {"entity_id": "sensor.zaptec_status", "state": "charging", "attributes": {"friendly_name": "Laderstatus"}},
        ]
        Handler.commands = []
        with tempfile.TemporaryDirectory() as tmp:
            store = Settings(Path(tmp) / "settings.sqlite")
            radio = Radio(store)
            engine = QQmlApplicationEngine()
            engine.rootContext().setContextProperty("radio", radio)
            engine.rootContext().setContextProperty("skipStartup", True)
            engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
            self.assertTrue(engine.rootObjects())
            window = engine.rootObjects()[0]
            def find(item, name):
                if item.objectName() == name: return item
                for child in item.childItems():
                    found = find(child, name)
                    if found: return found
                return None
            try:
                radio.setValue("mode", 8)
                window.setProperty("smartPage", "Energi")
                radio.ha.connectTo(self.url, "test-token")
                self.assertTrue(until(lambda: radio.ha.lighting.online))
                self.assertEqual(find(window.contentItem(), "smartDataSource").property("text"), "HOME ASSISTANT  ·  KUN AVLESNING")
                self.assertTrue(until(lambda: find(window.contentItem(), "energy-value-charger_power") is not None))
                value = find(window.contentItem(), "energy-value-charger_power")
                self.assertEqual(value.property("text"), "Ikke valgt")
                window.setProperty("panelVisible", True)
                choice = find(window.contentItem(), "energy-choice-charger_power")
                self.assertIsNotNone(choice)
                index = next(i+1 for i,s in enumerate(radio.ha.lighting.sensors) if s["id"] == "sensor.zaptec_effect")
                choice.setProperty("currentIndex", index)
                self.assertTrue(QMetaObject.invokeMethod(choice, "activated", Q_ARG(int, index)))
                radio.setEnergyEntity("charger_status", "sensor.zaptec_status")
                radio.setEnergyEntity("home_power", "sensor.not_discovered")
                self.assertTrue(until(lambda: value.property("text") == "2200 W"))
                self.assertNotIn("home_power", radio.state["ha_energy_entities"])
                self.assertEqual(store.load()["ha_energy_entities"]["charger_power"], "sensor.zaptec_effect")
                self.assertEqual(Handler.commands, [])
                Handler.states[0]["state"] = "unavailable"
                radio.ha.lighting.refresh()
                self.assertTrue(until(lambda: value.property("text") == "Utilgjengelig"))
                radio.ha.disconnectFrom()
                self.assertTrue(until(lambda: value.property("text") == "Utilgjengelig"))
                self.assertEqual(Handler.commands, [])
            finally:
                radio.ha.disconnectFrom(); radio.timer.stop(); window.close(); store.close()
                QTest.qWait(50)

