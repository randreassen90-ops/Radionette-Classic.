import tempfile
import threading
import unittest
from http.server import ThreadingHTTPServer
from pathlib import Path

from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest

from radionette.app import Radio, ROOT
from radionette.model import Settings
from test_lighting import Handler, until


def find(item, name):
    if item.objectName() == name:
        return item
    for child in item.childItems():
        result = find(child, name)
        if result:
            return result
    return None


class HomeSensorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = "http://127.0.0.1:" + str(cls.server.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def test_sensor_page_uses_real_states_refreshes_and_never_shows_stale_as_live(self):
        Handler.states = [
            {"entity_id": "sensor.temperatur", "state": "21.6",
             "attributes": {"friendly_name": "Stue temperatur", "unit_of_measurement": "°C"},
             "last_updated": "2026-12-01T12:00:00Z"},
            {"entity_id": "binary_sensor.dor", "state": "unavailable",
             "attributes": {"friendly_name": "Dør"}},
        ]
        Handler.commands = []
        with tempfile.TemporaryDirectory() as tmp:
            store = Settings(Path(tmp) / "settings.db")
            radio = Radio(store)
            engine = QQmlApplicationEngine()
            engine.rootContext().setContextProperty("radio", radio)
            engine.rootContext().setContextProperty("skipStartup", True)
            engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
            self.assertTrue(engine.rootObjects())
            window = engine.rootObjects()[0]
            try:
                radio.setValue("mode", 8)
                window.setProperty("smartPage", "Sensorer")
                radio.ha.connectTo(self.url, "test-token")
                self.assertTrue(until(lambda: radio.ha.lighting.online))
                root = window.contentItem()
                self.assertEqual(find(root, "smartDataSource").property("text"), "HOME ASSISTANT  ·  KUN AVLESNING")
                self.assertTrue(until(lambda: find(root, "ha-sensor-value-sensor.temperatur") is not None))
                value = find(root, "ha-sensor-value-sensor.temperatur")
                self.assertEqual(value.property("text"), "21.6 °C")
                self.assertEqual(find(root, "ha-sensor-value-binary_sensor.dor").property("text"), "Utilgjengelig")
                Handler.states[0]["state"] = "22.8"
                radio.ha.lighting.refresh()
                self.assertTrue(until(lambda: (find(root, "ha-sensor-value-sensor.temperatur") is not None and find(root, "ha-sensor-value-sensor.temperatur").property("text") == "22.8 °C")))
                self.assertEqual(Handler.commands, [])
                radio.ha.lighting._online = False
                radio.ha.lighting.changed.emit()
                self.assertEqual(find(root, "haSensorStatus").property("text"), "Ingen oppdatert forbindelse til Home Assistant.")
                self.assertEqual(find(root, "haSensorList").property("count"), 0)
                self.assertEqual(find(root, "smartDataSource").property("text"), "HOME ASSISTANT  ·  INGEN OPPDATERTE DATA")
            finally:
                radio.ha.disconnectFrom()
                radio.timer.stop()
                window.close()
                store.close()
                QTest.qWait(50)


if __name__ == "__main__":
    unittest.main()
