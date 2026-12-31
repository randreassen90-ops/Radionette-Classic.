import tempfile
import unittest
from pathlib import Path
from PySide6.QtCore import QUrl, Qt, QPoint
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest
from radionette.app import Radio, ROOT
from radionette.model import Settings
from radionette.equalizer import PROFILE_NAMES, PRESETS

class EqControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.app = QGuiApplication.instance() or QGuiApplication([])
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = Settings(Path(self.tmp.name)/"settings.sqlite3")
        self.radio = Radio(self.store)
        self.radio.setValue("mode",9)
    def tearDown(self):
        self.radio.timer.stop(); self.store.close(); self.tmp.cleanup()

    def test_encoders_adjust_q_enable_reset_and_save_user_profiles(self):
        r=self.radio
        r.encoderEvent(2,"rotate",1); self.assertEqual(r.state["eq_band"],1)
        r.encoderEvent(3,"rotate",1); self.assertEqual(r.state["eq_gains"][1],.5)
        r.encoderEvent(3,"short",0); r.encoderEvent(3,"rotate",1)
        self.assertEqual(r.state["eq_qs"][1],1.5)
        r.setValue("bass", 3); r.setValue("treble", -2)
        r.encoderEvent(2,"long",0); self.assertEqual(r.state["eq_profile"],"Egen 1")
        r.encoderEvent(3,"long",0); self.assertEqual(r.state["eq_gains"],[0.0]*10)
        self.assertEqual((r.state["bass"],r.state["treble"]),(0,0))
        r.eq_action("profile",PROFILE_NAMES.index("Egen 1")); self.assertEqual(r.state["eq_profile"],"Egen 1")
        self.assertEqual(r.state["eq_gains"][1],.5)
        self.assertEqual(r.state["eq_qs"][1],1.5)
        self.assertEqual((r.state["bass"],r.state["treble"]),(3,-2))
        r.physicalButton(5,True,10); r.physicalButton(5,False,11)
        self.assertFalse(r.state["eq_enabled"])
        saved=self.store.load()
        self.assertEqual(saved["eq_user_profiles"]["Egen 1"]["gains"][1],.5)
        self.assertEqual(saved["eq_qs"][1],1.5)
        self.assertFalse(saved["eq_enabled"])
        old_volume=r.state["volume"]; r.encoderEvent(1,"rotate",1)
        self.assertEqual(r.state["volume"],min(100,old_volume+2))

    def test_genre_presets_preserve_user_profiles_and_survive_restart(self):
        r = self.radio
        r.state["eq_user_profiles"] = {"Egen 2": {"gains": [1.5]*10, "qs": [1.4]*10, "bass": 2, "treble": -1}}
        r.store.save(r.state)
        for name in ("Pop", "Rock", "Jazz", "Klassisk", "Elektronisk", "Hip-hop", "Akustisk"):
            r.eq_action("profile", PROFILE_NAMES.index(name) - PROFILE_NAMES.index(r.state["eq_profile"]))
            self.assertEqual(r.state["eq_gains"], PRESETS[name])
            self.assertEqual((r.state["bass"], r.state["treble"]), (0, 0))
            saved = self.store.load()
            self.assertEqual(saved["eq_profile"], name)
            self.assertEqual(saved["eq_gains"], PRESETS[name])
            self.assertEqual(saved["eq_user_profiles"]["Egen 2"]["gains"], [1.5]*10)
        r.eq_action("profile", PROFILE_NAMES.index("Egen 2") - PROFILE_NAMES.index(r.state["eq_profile"]))
        self.assertEqual(r.state["eq_gains"], [1.5]*10)
        self.assertEqual((r.state["bass"], r.state["treble"]), (2, -1))

    def test_equalizer_view_renders_and_mouse_does_not_change_settings(self):
        engine=QQmlApplicationEngine()
        engine.rootContext().setContextProperty("radio",self.radio)
        engine.rootContext().setContextProperty("skipStartup",True)
        engine.load(QUrl.fromLocalFile(str(ROOT/"qml"/"Main.qml")))
        self.assertTrue(engine.rootObjects())
        window=engine.rootObjects()[0]
        try:
            QTest.qWait(400)
            self.assertFalse(window.grabWindow().isNull())
            before=self.radio.state["eq_gains"].copy()
            QTest.mouseClick(window,Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,QPoint(window.width()//2,window.height()//2))
            self.assertEqual(self.radio.state["eq_gains"],before)
            self.assertEqual(self.radio.state["mode"],9)
            QTest.keyClick(window, Qt.Key.Key_A)
            self.assertEqual(self.radio.state["eq_band"], 1)
            QTest.keyClick(window, Qt.Key.Key_W)
            self.assertEqual(self.radio.state["eq_gains"][1], .5)
            QTest.keyClick(window, Qt.Key.Key_E)
            self.assertFalse(self.radio.state["eq_enabled"])
            QTest.keyClick(window, Qt.Key.Key_Right)
            self.assertTrue(self.radio.overlay.startswith("VOLUME|"))
            self.radio.tick()
            self.assertTrue(self.radio.overlay.startswith("VOLUME|"))
            QTest.keyClick(window, Qt.Key.Key_Down)
            self.assertNotEqual(self.radio.state["mode"], 9)
            self.assertEqual(self.radio.overlay, "")
        finally:
            window.close()

    def test_old_database_gains_new_screen_without_losing_values(self):
        with tempfile.TemporaryDirectory() as td:
            db=Settings(Path(td)/"old.sqlite3")
            db.db.execute("INSERT INTO settings VALUES (?, ?)",("enabled_modes","[0, 2, 8]"))
            db.db.execute("INSERT INTO settings VALUES (?, ?)",("volume","71"));db.db.commit()
            state=db.load();self.assertEqual(state["enabled_modes"],[0,2,10,9,8]);self.assertEqual(state["volume"],71)
            state["enabled_modes"].remove(9);db.save(state)
            self.assertEqual(db.load()["enabled_modes"],[0,2,10,8])
            db.close()

    def test_volume_overlay_closes_when_changing_screen(self):
        radio = self.radio
        radio.encoderEvent(1, "rotate", 1)
        self.assertTrue(radio.overlay.startswith("VOLUME|"))
        radio.setValue("mode", 9)
        self.assertTrue(radio.overlay.startswith("VOLUME|"))
        radio.encoderEvent(5, "rotate", 1)
        self.assertNotEqual(radio.state["mode"], 9)
        self.assertEqual(radio.overlay, "")
        radio.encoderEvent(1, "rotate", 1)
        self.assertTrue(radio.overlay.startswith("VOLUME|"))
        radio.setValue("mode", 9)
        self.assertEqual(radio.overlay, "")
        radio.encoderEvent(1, "rotate", 1)
        self.assertTrue(radio.overlay.startswith("VOLUME|"))
        radio.setValue("enabled_modes", [0, 8])
        self.assertEqual(radio.state["mode"], 0)
        self.assertEqual(radio.overlay, "")

if __name__ == "__main__": unittest.main()
