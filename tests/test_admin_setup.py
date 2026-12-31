import sqlite3
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PySide6.QtCore import QObject, QPointF, Qt, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest

from radionette.admin import AdminGate
from radionette.app import Radio, ROOT
from radionette.display_setup import PreviewSettings, SetupController
from radionette.model import Settings


class AdminSetupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])

    def test_password_change_stored_as_hash_and_temporary_password_expires(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Settings(Path(tmp)/"settings.db"); gate = AdminGate(store.db)
            try:
                self.assertTrue(gate.temporary)
                self.assertFalse(gate.unlock("wrong"))
                self.assertTrue(gate.unlock("admin"))
                self.assertFalse(gate.changePassword("admin", "too short", "different"))
                self.assertTrue(gate.changePassword("admin", "testpassord42", "testpassord42"))
                self.assertFalse(gate.temporary); gate.lock()
                saved = store.db.execute("SELECT salt, digest FROM admin_credentials").fetchone()
                self.assertNotIn("testpassord42", str(saved))
                self.assertFalse(gate.unlock("admin"))
                self.assertTrue(gate.unlock("testpassord42"))
            finally: store.close()

    def test_too_many_attempts_pause_login(self):
        db = sqlite3.connect(":memory:"); gate = AdminGate(db)
        try:
            with patch("radionette.admin.time.monotonic", return_value=100):
                for _ in range(5): self.assertFalse(gate.unlock("wrong"))
                self.assertFalse(gate.unlock("admin"))
            with patch("radionette.admin.time.monotonic", return_value=131):
                self.assertTrue(gate.unlock("admin"))
        finally: db.close()

    def test_password_recovery_requires_explicit_confirmation(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp)/"Radionette"; directory.mkdir()
            store=Settings(directory/"settings.sqlite3"); gate=AdminGate(store.db)
            self.assertTrue(gate.unlock("admin"))
            self.assertTrue(gate.changePassword("admin", "temporary-test-pass", "temporary-test-pass"))
            store.close()
            env=dict(os.environ); env["APPDATA"]=tmp
            command=[sys.executable,"-m","radionette.display_setup","--reset-admin"]
            result=subprocess.run(command,cwd=ROOT,env=env,capture_output=True,text=True,timeout=15)
            self.assertEqual(result.returncode,2)
            check=Settings(directory/"settings.sqlite3"); self.assertFalse(AdminGate(check.db).temporary);check.close()
            result=subprocess.run(command+["--confirm-reset-admin"],cwd=ROOT,env=env,capture_output=True,text=True,timeout=15)
            self.assertEqual(result.returncode,0)
            check=Settings(directory/"settings.sqlite3"); self.assertTrue(AdminGate(check.db).temporary);check.close()

    def test_setup_is_preview_until_save_and_preserves_other_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Settings(Path(tmp)/"settings.db")
            initial = store.load(); initial["volume"] = 42; store.save(initial)
            temporary = PreviewSettings(store); radio = Radio(temporary)
            controller = SetupController(store, radio)
            try:
                radio.setValue("display_width", 73)
                radio.setValue("display_x", 6)
                radio.setValue("volume", 88)
                self.assertEqual(store.load()["display_width"], 100)
                self.assertTrue(controller.save())
                saved = store.load()
                self.assertEqual((saved["display_width"], saved["display_x"]), (73, 6))
                self.assertEqual(saved["volume"], 42)
            finally: radio.timer.stop(); temporary.db.close(); store.close()

    def test_separate_setup_window_loads_without_altering_settings(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Settings(Path(tmp)/"settings.db"); temporary = PreviewSettings(store)
            radio = Radio(temporary); controller = SetupController(store, radio)
            engine = QQmlApplicationEngine()
            engine.rootContext().setContextProperty("radioBridge", radio)
            engine.rootContext().setContextProperty("setupController", controller)
            try:
                engine.load(QUrl.fromLocalFile(str(ROOT/"qml"/"DisplaySetup.qml")))
                self.assertTrue(engine.rootObjects())
                window = engine.rootObjects()[0]; QTest.qWait(150)
                def find(item, name):
                    if item.objectName() == name: return item
                    for child in item.childItems():
                        result = find(child, name)
                        if result is not None: return result
                    return None
                self.assertIsNotNone(find(window.contentItem(), "calibration-display_width"))
                radio.setValue("display_width", 60)
                self.assertEqual(store.load()["display_width"], 100)
                window.setVisible(False)
            finally: radio.timer.stop(); temporary.db.close(); store.close()

    def test_three_taps_require_password_and_close_locks(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = Settings(Path(tmp)/"settings.db"); radio = Radio(store)
            engine = QQmlApplicationEngine()
            engine.rootContext().setContextProperty("radio", radio)
            engine.rootContext().setContextProperty("skipStartup", True)
            engine.load(QUrl.fromLocalFile(str(ROOT/"qml"/"Main.qml")))
            self.assertTrue(engine.rootObjects())
            window = engine.rootObjects()[0]
            try:
                QTest.qWait(500); radio.setValue("mode", 6); QTest.qWait(200)
                def find(item, name):
                    if item.objectName() == name: return item
                    for child in item.childItems():
                        result = find(child, name)
                        if result is not None: return result
                    return None
                trigger = find(window.contentItem(), "admin-trigger")
                point = trigger.mapToScene(QPointF(trigger.width()/2, trigger.height()/2)).toPoint()
                for _ in range(2): QTest.mouseClick(window, Qt.LeftButton, pos=point); QTest.qWait(60)
                self.assertFalse(window.property("adminVisible"))
                QTest.mouseClick(window, Qt.LeftButton, pos=point); QTest.qWait(100)
                self.assertTrue(window.property("adminVisible")); self.assertFalse(radio.admin.unlocked)
                password = find(window.contentItem(), "admin-password")
                for char in "admin":
                    key = find(window.contentItem(), "admin-key-"+char)
                    point = key.mapToScene(QPointF(key.width()/2, key.height()/2)).toPoint()
                    QTest.mouseClick(window, Qt.LeftButton, pos=point); QTest.qWait(30)
                self.assertEqual(password.property("text"), "admin")
                button = find(window.contentItem(), "admin-unlock")
                point = button.mapToScene(QPointF(button.width()/2, button.height()/2)).toPoint()
                QTest.mouseClick(window, Qt.LeftButton, pos=point); QTest.qWait(150)
                self.assertTrue(radio.admin.unlocked)
                close = find(window.contentItem(), "admin-close")
                point = close.mapToScene(QPointF(close.width()/2, close.height()/2)).toPoint()
                QTest.mouseClick(window, Qt.LeftButton, pos=point); QTest.qWait(100)
                self.assertFalse(window.property("adminVisible")); self.assertFalse(radio.admin.unlocked)
            finally: radio.timer.stop(); window.close(); store.close()

if __name__ == "__main__": unittest.main()
