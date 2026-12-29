import tempfile
import unittest
from pathlib import Path
from PySide6.QtCore import QObject, Qt, QUrl, QPointF
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from PySide6.QtTest import QTest
from radionette.app import Radio, ROOT
from radionette.model import Settings, MODES, MODE_IDS
from radionette.encoders import DEFAULT_BINDINGS

class UiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])
        cls.tmp = tempfile.TemporaryDirectory()
        cls.store = Settings(Path(cls.tmp.name) / "settings.sqlite3")
        cls.radio = Radio(cls.store)
        cls.engine = QQmlApplicationEngine()
        cls.engine.rootContext().setContextProperty("radio", cls.radio)
        cls.engine.rootContext().setContextProperty("skipStartup", True)
        cls.engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
        if not cls.engine.rootObjects():
            raise RuntimeError("QML failed to load")
        cls.window = cls.engine.rootObjects()[0]
        QTest.qWait(700)

    @classmethod
    def tearDownClass(cls):
        cls.radio.timer.stop()
        cls.window.close()
        cls.store.close()
        cls.tmp.cleanup()

    def test_01_layout_resizes_and_renders(self):
        canvas = self.window.findChild(QObject, "canvas")
        for width, height in ((800,450), (1200,675)):
            self.window.resize(width,height)
            QTest.qWait(250)
            # The window manager may constrain requested dimensions to the screen.
            self.assertEqual(round(canvas.property("width")), self.window.width())
            self.assertEqual(round(canvas.property("height")), self.window.height())
            self.assertGreaterEqual(self.window.width(), 640)
            self.assertGreaterEqual(self.window.height(), 360)
            image=self.window.grabWindow()
            self.assertFalse(image.isNull())
            # A blank black canvas must fail this test.
            self.assertTrue(any(image.pixelColor(x,y).red()>80 for x in range(0,image.width(),20) for y in range(0,image.height(),20)))

    def test_01a_encoder_navigation_and_saved_settings(self):
        self.radio.setValue("enabled_modes", [0, 7, 8])
        self.radio.setValue("mode", 0)
        self.radio.encoderEvent(4, "rotate", -1)
        self.assertEqual(self.radio.state["mode"], 8)
        self.radio.encoderEvent(4, "rotate", 1)
        self.assertEqual(self.radio.state["mode"], 0)
        old = self.radio.state["volume"]
        self.radio.encoderEvent(1, "rotate", 1)
        self.assertEqual(self.radio.state["volume"], min(100, old + 2))
        self.assertEqual(self.store.load()["enabled_modes"], [0, 7, 8])
        self.radio.setValue("enabled_modes", list(MODE_IDS))
        self.window.assignEncoder(2, "rotate", "volume")
        self.assertEqual(self.radio.encoders.bindings["2"]["rotate"], "volume")
        self.assertEqual(self.radio.encoders.bindings["1"]["rotate"], "bass")
        self.radio.setValue("encoder_bindings", {k:dict(v) for k,v in DEFAULT_BINDINGS.items()})
        self.radio.setValue("default_mode", 7)
        self.radio.setValue("standby_seconds", 1)
        self.radio.last_activity -= 2
        self.radio.tick()
        self.assertEqual(self.radio.state["mode"], 7)
        self.radio.setValue("standby_seconds", 0)
        self.radio.setValue("default_mode", 0)
        self.radio.setValue("mode", 0)
        self.radio._overlay = ""
        self.radio.overlayChanged.emit()
        QTest.qWait(400)

    def test_01b_smart_home_touch_and_camera_cleanup(self):
        self.radio.setValue("mode", 0)
        QTest.qWait(100)
        before = self.radio.state["mode"]
        QTest.mouseClick(self.window, Qt.LeftButton, pos=self.window.contentItem().mapToScene(QPointF(100, 100)).toPoint())
        self.assertEqual(self.radio.state["mode"], before)
        self.radio.setValue("mode", 8)
        QTest.qWait(300)
        def find_visual(item, name):
            if item.objectName() == name:
                return item
            for child in item.childItems():
                result = find_visual(child, name)
                if result is not None:
                    return result
            return None
        tab = find_visual(self.window.contentItem(), "smart-tab-Kamera")
        self.assertIsNotNone(tab)
        pos = tab.mapToScene(QPointF(tab.width()/2, tab.height()/2)).toPoint()
        QTest.mouseClick(self.window, Qt.LeftButton, pos=pos)
        QTest.qWait(100)
        action = find_visual(self.window.contentItem(), "smart-action-Inngang")
        self.assertIsNotNone(action)
        pos = action.mapToScene(QPointF(action.width()/2, action.height()/2)).toPoint()
        QTest.mouseClick(self.window, Qt.LeftButton, pos=pos)
        QTest.qWait(100)
        self.assertTrue(self.radio.home.snapshot()["camera_active"])
        self.radio.setValue("mode", 0)
        self.assertFalse(self.radio.home.snapshot()["camera_active"])

    def test_02_controls_and_developer_mode(self):
        self.window.requestActivate()
        QTest.qWait(150)
        mode=self.radio.state["mode"]
        QTest.keyClick(self.window,Qt.Key_Down)
        QTest.qWait(100)
        self.assertEqual(self.radio.state["mode"], MODE_IDS[(MODE_IDS.index(mode)+1)%len(MODE_IDS)])
        QTest.keyClick(self.window,Qt.Key_F12)
        QTest.qWait(100)
        self.assertTrue(self.window.property("panelVisible"))
        QTest.keyClick(self.window,Qt.Key_Escape)
        QTest.qWait(100)
        self.assertFalse(self.window.property("panelVisible"))
        QTest.keyClick(self.window,Qt.Key_F11)
        QTest.qWait(150)
        self.assertEqual(self.window.visibility(),QQuickWindow.Visibility.FullScreen)
        QTest.keyClick(self.window,Qt.Key_F11)
        QTest.qWait(150)
        self.assertNotEqual(self.window.visibility(),QQuickWindow.Visibility.FullScreen)
        QTest.keyClick(self.window,Qt.Key_F5)
        QTest.qWait(100)
        self.assertTrue(self.window.property("startupVisible"))

    def test_removed_battery_screen_is_skipped_and_cannot_be_selected(self):
        self.radio.setValue("enabled_modes", list(range(len(MODES))))
        self.assertEqual(self.radio.state["enabled_modes"], list(MODE_IDS))
        self.radio.setValue("mode", 4)
        self.radio.navigate(1)
        self.assertEqual(self.radio.state["mode"], 6)
        self.radio.navigate(-1)
        self.assertEqual(self.radio.state["mode"], 4)
        self.radio.setValue("mode", 5)
        self.radio.setValue("default_mode", 5)
        self.assertNotEqual(self.radio.state["mode"], 5)
        self.assertNotEqual(self.radio.state["default_mode"], 5)
        self.assertFalse(any(item["name"] == "Battery" for item in self.radio.availableModes))
        self.radio.setValue("mode", 8)
        self.assertEqual(self.window.findChild(QObject, "displayModeChoice").property("currentIndex"), MODE_IDS.index(8))
        self.radio.setValue("default_mode", 9)
        self.assertEqual(self.window.findChild(QObject, "defaultModeChoice").property("currentIndex"), MODE_IDS.index(9))
        self.radio.setValue("mode", 0)
        self.radio.setValue("default_mode", 0)

if __name__ == "__main__":
    unittest.main()
