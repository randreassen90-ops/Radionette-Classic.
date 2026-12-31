import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from PySide6.QtCore import QObject, QPoint, Qt, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest

from radionette.app import Radio, ROOT
from radionette.encoders import DEFAULT_BINDINGS, PREVIOUS_BINDINGS
from radionette.model import Settings
from radionette.remote import RemoteBridge


class StandbyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.app = QGuiApplication.instance() or QGuiApplication([])

    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.store=Settings(Path(self.tmp.name)/"settings.sqlite3")
        self.radio=Radio(self.store)

    def tearDown(self):
        self.radio.timer.stop(); self.store.close(); self.tmp.cleanup()

    def test_standby_stops_local_audio_and_deactivates_spotify(self):
        audio=Mock(); audio.playing=True; audio.is_radio=False
        self.radio.audio=audio
        self.radio.soloist._connected=True; self.radio.soloist._active=True; self.radio.soloist._playing=True
        self.radio.setValue("mode",9)
        with patch.object(self.radio.soloist, "command") as command:
            self.radio.encoderEvent(5,"long",0)
            self.assertTrue(self.radio.screenSleeping)
            audio.stop.assert_called_once()
            audio.close.assert_not_called()
            self.assertIs(self.radio.audio,audio)
            self.assertEqual([c.args[0] for c in command.call_args_list], ["pause","deactivate"])
            self.assertFalse(self.radio.state["playing"])
            self.radio.encoderEvent(1,"rotate",1)
            self.assertFalse(self.radio.screenSleeping)
            self.assertEqual(self.radio.state["mode"],0)
            self.assertEqual(command.call_count,2)  # waking never restarts playback

    def test_wake_button_release_does_not_start_playback(self):
        self.radio.sleepScreen()
        before=self.radio.state["playing"]
        self.radio.physicalButton(1,True,10.0)
        self.radio.physicalButton(1,False,11.0)
        self.assertFalse(self.radio.screenSleeping)
        self.assertEqual(self.radio.state["playing"],before)

    def test_remote_commands_wake_without_starting_or_changing_radio(self):
        bridge = RemoteBridge(self.radio)
        original_volume = self.radio.state["volume"]
        original_station = self.radio.state["radio_station"]
        for action, value in (("toggle", None), ("volume", 1), ("station", 0)):
            self.radio.sleepScreen()
            with patch.object(self.radio, "prepare_radio") as prepare:
                result = bridge.execute(action, value)
                self.assertFalse(self.radio.screenSleeping)
                prepare.assert_not_called()
                self.assertFalse(result["playing"])
                self.assertEqual(self.radio.state["volume"], original_volume)
                self.assertEqual(self.radio.state["radio_station"], original_station)
        self.radio.sleepScreen()
        bridge.execute("state")
        self.assertTrue(self.radio.screenSleeping)
        with self.assertRaises(ValueError):
            bridge.execute("volume", -1)
        self.assertTrue(self.radio.screenSleeping)

    def test_old_default_bindings_gain_standby_without_overwriting_custom(self):
        state=self.store.load();state["encoder_bindings"]={k:dict(v) for k,v in PREVIOUS_BINDINGS.items()};self.store.save(state)
        migrated=self.store.load()
        self.assertIsNone(migrated["encoder_bindings"])
        self.assertEqual(DEFAULT_BINDINGS["5"]["long"],"screen_sleep")
        custom={k:dict(v) for k,v in PREVIOUS_BINDINGS.items()};custom["2"]["long"]="play_pause"
        state["encoder_bindings"]=custom;self.store.save(state)
        self.assertEqual(self.store.load()["encoder_bindings"],custom)

    def test_black_screen_wakes_to_startup_then_clock(self):
        engine=QQmlApplicationEngine()
        engine.rootContext().setContextProperty("radio",self.radio)
        engine.rootContext().setContextProperty("skipStartup",True)
        engine.load(QUrl.fromLocalFile(str(ROOT/"qml"/"Main.qml")))
        self.assertTrue(engine.rootObjects());window=engine.rootObjects()[0]
        try:
            QTest.qWait(450);self.radio.setValue("mode",10)
            self.radio.encoderEvent(5,"long",0);QTest.qWait(100)
            overlay=window.findChild(QObject,"radio-standby")
            self.assertTrue(overlay.property("visible"))
            picture=window.grabWindow()
            self.assertLess(picture.pixelColor(picture.width()//2,picture.height()//2).value(),5)
            QTest.mouseClick(window,Qt.LeftButton,pos=QPoint(window.width()//2,window.height()//2));QTest.qWait(100)
            self.assertFalse(self.radio.screenSleeping)
            self.assertTrue(window.property("startupVisible"))
            self.assertEqual(self.radio.state["mode"],0)
        finally:
            window.close()

if __name__ == "__main__": unittest.main()
