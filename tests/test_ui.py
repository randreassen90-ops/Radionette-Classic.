import tempfile
import unittest
from unittest.mock import patch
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

    def test_startup_uses_clock_instead_of_last_visited_screen(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Settings(Path(tmp) / "restart.sqlite3")
            state = store.load(); state.update(mode=10, default_mode=9)
            store.save(state)
            radio = Radio(store)
            try:
                self.assertEqual(radio.state["mode"], 0)
                self.assertEqual(radio.state["default_mode"], 9)
                radio.setValue("enabled_modes", [8, 9])
                radio.setValue("mode_order", [9, 8, 0, 2, 10, 1, 4, 7, 6])
            finally:
                radio.timer.stop()
            reopened = Radio(store)
            try:
                self.assertEqual(reopened.state["mode"], 9)
            finally:
                reopened.timer.stop(); store.close()

    def test_01_display_calibration_persists_and_keeps_touch_aligned(self):
        radio = self.radio
        radio.resetDisplayCalibration()
        radio.setValue("mode", 8)
        for key, value in (("display_width", 80), ("display_height", 75), ("display_x", 5), ("display_y", -4)):
            radio.setValue(key, value)
        self.assertEqual([self.store.load()[key] for key in ("display_width", "display_height", "display_x", "display_y")], [80, 75, 5, -4])
        QTest.qWait(400)
        viewport = self.window.findChild(QObject, "displayViewport")
        self.assertAlmostEqual(viewport.property("x"), self.window.width()*.15, delta=1)
        self.assertAlmostEqual(viewport.property("y"), self.window.height()*.085, delta=1)
        def find_visual(item, name):
            if item.objectName() == name: return item
            for child in item.childItems():
                result = find_visual(child, name)
                if result is not None: return result
            return None
        def click(item):
            point = item.mapToScene(QPointF(item.width()/2, item.height()/2)).toPoint()
            QTest.mouseClick(self.window, Qt.LeftButton, pos=point)
            QTest.qWait(150)
        click(find_visual(self.window.contentItem(), "smart-tab-Skjermer"))
        self.assertEqual(self.window.property("smartPage"), "Skjermer")
        radio.resetDisplayCalibration()
        self.assertEqual([radio.state[key] for key in ("display_width", "display_height", "display_x", "display_y")], [100, 100, 0, 0])
        self.assertEqual(self.store.load()["display_width"], 100)
        radio.setValue("mode", 0)

    def test_01a_encoder_navigation_and_saved_settings(self):
        self.radio.setValue("enabled_modes", [0, 7, 8])
        self.radio.setValue("mode", 0)
        self.radio.encoderEvent(5, "rotate", -1)
        self.assertEqual(self.radio.state["mode"], 0)
        self.radio.encoderEvent(5, "rotate", 1)
        self.assertEqual(self.radio.state["mode"], 7)
        self.radio.encoderEvent(5, "rotate", 1)
        self.assertEqual(self.radio.state["mode"], 8)
        self.radio.encoderEvent(5, "rotate", 1)
        self.assertEqual(self.radio.state["mode"], 8)
        self.radio.encoderEvent(5, "rotate", -1)
        self.radio.encoderEvent(5, "rotate", -1)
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

    def test_screen_sequence_has_clear_ends_and_preserves_enabled_selection(self):
        self.radio.setValue("enabled_modes", list(reversed(MODE_IDS)))
        self.assertEqual(self.radio.state["enabled_modes"], list(MODE_IDS))
        self.radio.setValue("mode", MODE_IDS[0])
        self.radio.navigate(-1)
        self.assertEqual(self.radio.state["mode"], 0)
        visited = [self.radio.state["mode"]]
        for _ in range(len(MODE_IDS) - 1):
            self.radio.navigate(1)
            visited.append(self.radio.state["mode"])
        self.assertEqual(visited, [0, 2, 10, 1, 4, 9, 7, 8, 6])
        self.radio.navigate(1)
        self.assertEqual(self.radio.state["mode"], 6)
        self.radio.navigate(-1)
        self.assertEqual(self.radio.state["mode"], 8)
        self.radio.setValue("enabled_modes", [6, 0, 8])
        self.radio.setValue("mode", 0)
        self.radio.navigate(1)
        self.assertEqual(self.radio.state["mode"], 8)
        self.radio.navigate(1)
        self.assertEqual(self.radio.state["mode"], 6)
        self.radio.setValue("enabled_modes", list(MODE_IDS))
        self.radio.setValue("mode", 0)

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

    def test_01c_smart_home_screen_settings_touch_and_persistence(self):
        self.radio.resetModeOrder()
        self.radio.setValue("enabled_modes", list(MODE_IDS))
        self.radio.setValue("mode", 8)
        QTest.qWait(200)
        def find_visual(item, name):
            if item.objectName() == name:
                return item
            for child in item.childItems():
                result = find_visual(child, name)
                if result is not None:
                    return result
            return None
        def click(name):
            item = find_visual(self.window.contentItem(), name)
            self.assertIsNotNone(item, name)
            point = item.mapToScene(QPointF(item.width()/2, item.height()/2)).toPoint()
            QTest.mouseClick(self.window, Qt.LeftButton, pos=point)
            QTest.qWait(100)
        click("smart-tab-Skjermer")
        self.assertEqual(self.window.property("smartPage"), "Skjermer")
        click("screen-down-0")
        self.assertEqual(self.radio.state["mode_order"][:2], [2, 0])
        click("screen-toggle-0")
        self.assertNotIn(0, self.radio.state["enabled_modes"])
        restored = self.store.load()
        self.assertEqual(restored["mode_order"][:2], [2, 0])
        self.assertNotIn(0, restored["enabled_modes"])
        self.radio.toggleMode(8)
        self.assertIn(8, self.radio.state["enabled_modes"])
        click("screen-toggle-0")
        self.assertIn(0, self.radio.state["enabled_modes"])
        click("screen-reset-order")
        self.assertEqual(self.radio.state["mode_order"], list(MODE_IDS))
        self.radio.setValue("mode", 0)

    def test_01d_home_setup_and_handover(self):
        self.radio.setValue("enabled_modes", list(MODE_IDS))
        self.radio.setValue("mode", 8)
        self.window.setProperty("smartPage", "Lys")
        self.assertNotIn("Wi-Fi", self.window.property("smartTabs").toVariant())
        self.assertNotIn("Scener", self.window.property("smartTabs").toVariant())
        self.assertFalse(self.radio.admin.unlocked)
        self.window.setProperty("adminVisible", True)
        admin = self.window.findChild(QObject, "admin-panel")
        admin.setProperty("page", "Hjem")
        self.assertFalse(self.window.findChild(QObject, "homeSetup").property("visible"))
        self.assertTrue(self.radio.admin.unlock("admin"))
        QTest.qWait(100)
        self.assertIsNotNone(self.window.findChild(QObject, "homeSetup"))
        self.assertTrue(self.window.findChild(QObject, "homeSetup").property("visible"))
        self.assertIsNotNone(self.window.findChild(QObject, "home-setup-token"))
        def find_visual(item, name):
            if item.objectName() == name:
                return item
            for child in item.childItems():
                result = find_visual(child, name)
                if result is not None:
                    return result
            return None
        onboarding = find_visual(self.window.contentItem(), "home-onboarding")
        self.assertIsNotNone(onboarding)
        point = onboarding.mapToScene(QPointF(onboarding.width()/2, onboarding.height()/2)).toPoint()
        QTest.mouseClick(self.window, Qt.LeftButton, pos=point)
        QTest.qWait(100)
        guide = self.window.findChild(QObject, "home-onboarding-guide")
        self.assertTrue(guide.property("visible"))
        with patch("radionette.app.QDesktopServices.openUrl", return_value=True) as open_url:
            self.assertTrue(self.radio.openLocalHomeAssistant())
            self.assertEqual(open_url.call_args.args[0].toString(), "http://127.0.0.1:8123/")
        guide.reject()
        QTest.qWait(100)
        reset = find_visual(self.window.contentItem(), "home-reset")
        self.assertIsNotNone(reset)
        point = reset.mapToScene(QPointF(reset.width()/2, reset.height()/2)).toPoint()
        QTest.mouseClick(self.window, Qt.LeftButton, pos=point)
        QTest.qWait(100)
        dialog = self.window.findChild(QObject, "home-reset-confirm")
        self.assertIsNotNone(dialog)
        self.assertTrue(dialog.property("visible"))
        dialog.reject()
        self.radio.setValue("ha_url", "https://example.org:8123")
        self.radio.state["ha_last_camera"] = "camera.test"
        self.radio.state["ha_energy_entities"] = {"home_power": "sensor.old_house"}
        self.radio.resetHomeSetup()
        saved = self.store.load()
        self.assertEqual(saved["ha_url"], "http://127.0.0.1:8123")
        self.assertEqual(saved["ha_last_camera"], "")
        self.assertEqual(saved["ha_energy_entities"], {})
        close = find_visual(self.window.contentItem(), "admin-close")
        point = close.mapToScene(QPointF(close.width()/2, close.height()/2)).toPoint()
        QTest.mouseClick(self.window, Qt.LeftButton, pos=point)
        QTest.qWait(100)
        self.radio.setValue("mode", 0)

    def test_02_controls_and_developer_mode(self):
        self.window.requestActivate()
        QTest.qWait(150)
        mode=self.radio.state["mode"]
        QTest.keyClick(self.window,Qt.Key_Down)
        QTest.qWait(100)
        self.assertEqual(self.radio.state["mode"], MODE_IDS[min(MODE_IDS.index(mode)+1,len(MODE_IDS)-1)])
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
        self.assertEqual(self.radio.state["mode"], 9)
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
