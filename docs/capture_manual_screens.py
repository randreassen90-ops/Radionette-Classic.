"""Capture reproducible manual screenshots using an in-memory demo model."""
from pathlib import Path
from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest
from radionette.app import Radio, ROOT
from radionette.model import Settings

def main():
    app = QGuiApplication.instance() or QGuiApplication([])
    store = Settings(":memory:")
    radio = Radio(store)
    radio.timer.stop()
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("radio", radio)
    engine.rootContext().setContextProperty("skipStartup", True)
    engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
    if not engine.rootObjects():
        raise RuntimeError("Kunne ikke åpne QML")
    window = engine.rootObjects()[0]
    out = ROOT / "docs" / "images"
    try:
        radio.setValue("mode", 2)
        QTest.qWait(3000)
        if not window.grabWindow().save(str(out / "manual_skjerm_avspilling.png")):
            raise RuntimeError("Kunne ikke lagre avspillingsskjerm")
        radio.setValue("mode", 8)
        window.setProperty("smartPage", "Sensorer")
        radio.ha._token = "test-token"
        radio.ha.lighting._online = True
        radio.ha.lighting._sensors = [
            {"id":"sensor.stue", "name":"Stue temperatur", "state":"21.6", "unit":"°C",
             "available":True, "updated":"2026-12-28T12:00:00Z"},
            {"id":"sensor.utendors", "name":"Utetemperatur", "state":"4.2", "unit":"°C",
             "available":True, "updated":"2026-12-28T12:00:00Z"},
            {"id":"sensor.eksempel", "name":"Eksempelsensor", "state":"unavailable", "unit":"",
             "available":False, "updated":""},
        ]
        radio.ha.changed.emit()
        radio.ha.lighting.changed.emit()
        QTest.qWait(3000)
        if not window.grabWindow().save(str(out / "manual_skjerm_sensorer.png")):
            raise RuntimeError("Kunne ikke lagre sensorskjerm")
    finally:
        radio.ha._token = ""
        radio.ha.lighting.clearSession()
        window.close()
        store.close()

if __name__ == "__main__":
    main()
