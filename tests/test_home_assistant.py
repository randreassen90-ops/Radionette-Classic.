import base64
import json
import threading
import tempfile
from pathlib import Path
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from PySide6.QtGui import QGuiApplication, QImage, QColor
from PySide6.QtCore import QObject, QUrl, QBuffer, QIODevice, QPointF, Qt, QTimer
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from radionette.app import Radio, ROOT
from radionette.model import Settings
from PySide6.QtTest import QTest
from radionette.home_assistant import HomeAssistant, parse_cameras, validate_base_url
from radionette.credential_vault import CredentialVault

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+iW1sAAAAASUVORK5CYII=")

class Handler(BaseHTTPRequestHandler):
    calls = []
    fail_once = False
    def log_message(self, *args):
        pass
    def do_GET(self):
        self.calls.append((self.path, self.headers.get("Authorization")))
        if self.headers.get("Authorization") == "Bearer redirect-token":
            self.send_response(302)
            self.send_header("Location","http://127.0.0.1:1/unsafe")
            self.end_headers()
            return
        if self.headers.get("Authorization") != "Bearer test-token":
            self.send_response(401); self.end_headers(); return
        if self.path == "/api/states" and Handler.fail_once:
            Handler.fail_once=False
            self.send_response(503); self.end_headers(); return
        if self.path == "/api/states":
            body=json.dumps([{"entity_id":"camera.inngang","state":"idle","attributes":{"friendly_name":"Inngang"}},{"entity_id":"light.stue","state":"on","attributes":{}}]).encode()
            content="application/json"
        elif self.path == "/api/camera_proxy/camera.inngang":
            body=PNG; content="image/png"
        else:
            self.send_response(404); self.end_headers(); return
        self.send_response(200)
        self.send_header("Content-Type",content)
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        try:
            self.wfile.write(body)
        except OSError:
            pass

def until(condition, timeout=3000):
    end=time.monotonic()+timeout/1000
    while time.monotonic()<end and not condition():
        QTest.qWait(20)
    return condition()

class HomeAssistantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QGuiApplication.instance() or QGuiApplication([])
        global PNG
        image=QImage(12,12,QImage.Format.Format_RGB32)
        image.fill(QColor("gold"))
        buffer=QBuffer()
        buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        image.save(buffer,"PNG")
        PNG=bytes(buffer.data())
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url="http://127.0.0.1:"+str(cls.server.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def setUp(self):
        Handler.calls=[]
        Handler.fail_once=False
        self.ha=HomeAssistant()
        self.ha.setLiveEnabled(False)

    def tearDown(self):
        self.ha.disconnectFrom()
        QTest.qWait(20)

    def test_validation_and_filtering(self):
        self.assertEqual(validate_base_url(self.url+"/"),self.url)
        with self.assertRaises(ValueError): validate_base_url("http://192.168.1.5:8123")
        with self.assertRaises(ValueError): validate_base_url("https://user:pass@example.com")
        with self.assertRaises(ValueError): validate_base_url("https://example.com/path")
        self.assertEqual(parse_cameras(b'[{"entity_id":"light.x"},{"entity_id":"camera.x","attributes":{}}]')[0]["id"],"camera.x")
        self.assertFalse(self.ha.configured)
        self.assertEqual(Handler.calls,[])

    def test_discovery_snapshot_and_stop(self):
        self.ha.connectTo(self.url,"test-token")
        self.assertTrue(until(lambda:self.ha.connected))
        self.assertEqual(self.ha.cameras[0]["name"],"Inngang")
        self.ha.selectCamera("camera.inngang")
        self.assertTrue(until(lambda:bool(self.ha.preview)))
        self.assertTrue(self.ha.preview.startswith("data:image/png;base64,"))
        self.assertTrue(all(auth=="Bearer test-token" for _,auth in Handler.calls))
        self.assertEqual(self.ha.selected,"camera.inngang")
        self.ha.stopPreview()
        self.assertEqual(self.ha.preview,"")
        self.assertEqual(self.ha.selected,"")
        count=len(Handler.calls)
        self.ha._get_image()
        QTest.qWait(100)
        self.assertEqual(len(Handler.calls),count)
        self.ha.disconnectFrom()
        self.assertFalse(self.ha.configured)
        self.assertEqual(self.ha._token,"")

    def test_live_unavailable_falls_back_to_authenticated_stills(self):
        self.ha.setLiveEnabled(True)
        self.ha.connectTo(self.url,"test-token")
        self.assertTrue(until(lambda:self.ha.connected))
        self.ha.selectCamera("camera.inngang")
        self.assertTrue(until(lambda:bool(self.ha.preview),timeout=5000))
        self.assertEqual(self.ha.streamState,"snapshot")
        self.assertTrue(self.ha._video_retry.isActive())
        self.ha.stopPreview()
        self.assertFalse(self.ha._video_retry.isActive())

    def test_qml_shows_camera_and_clears_on_exit(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        store=Settings(Path(tmp.name)/"settings.db")
        self.addCleanup(store.close)
        radio=Radio(store)
        radio.ha.setLiveEnabled(False)
        engine=QQmlApplicationEngine()
        engine.rootContext().setContextProperty("radio",radio)
        engine.rootContext().setContextProperty("skipStartup",True)
        engine.load(QUrl.fromLocalFile(str(ROOT/"qml"/"Main.qml")))
        self.assertTrue(engine.rootObjects())
        window=engine.rootObjects()[0]
        radio.setValue("mode",8)
        window.setProperty("smartPage","Kamera")
        radio.ha.connectTo(self.url,"test-token")
        self.assertTrue(until(lambda:radio.ha.connected))
        def find_visual(item, name):
            if item.objectName() == name:
                return item
            for child in item.childItems():
                found = find_visual(child, name)
                if found is not None:
                    return found
            return None
        camera_button=find_visual(window.contentItem(),"smart-action-camera.inngang")
        self.assertIsNotNone(camera_button)
        QTest.mouseClick(window,Qt.MouseButton.LeftButton,pos=camera_button.mapToScene(QPointF(camera_button.width()/2,camera_button.height()/2)).toPoint())
        self.assertEqual(radio.ha.selected,"camera.inngang")
        self.assertEqual(store.load()["ha_last_camera"],"camera.inngang")
        self.assertTrue(until(lambda:bool(radio.ha.preview)))
        image=window.findChild(QObject,"haPreview")
        self.assertIsNotNone(image)
        self.assertTrue(until(lambda:image.property("imageReady")))
        self.assertTrue(image.property("visible"))
        radio.setValue("mode",0)
        self.assertEqual(radio.ha.preview,"")
        self.assertEqual(radio.ha.selected,"")
        radio.ha.disconnectFrom()
        radio.timer.stop()
        window.close()


    def test_single_camera_is_automatically_selected_only_on_camera_page(self):
        self.ha.connectTo(self.url,"test-token")
        self.assertTrue(until(lambda:self.ha.connected))
        self.assertEqual(self.ha.selected,"")
        self.ha.setCameraPageActive(True)
        self.assertTrue(until(lambda:self.ha.selected=="camera.inngang"))
        self.assertTrue(until(lambda:bool(self.ha.preview)))
        self.ha.setCameraPageActive(False)
        self.assertEqual(self.ha.selected,"")
        self.assertEqual(self.ha.preview,"")

    def test_redirect_does_not_forward_credentials(self):
        self.ha.connectTo(self.url,"redirect-token")
        self.assertTrue(until(lambda:"Omdirigering" in self.ha.status))
        self.assertFalse(self.ha.connected)
        self.assertEqual(len(Handler.calls),1)
        self.assertNotIn("redirect-token",self.ha.status)

    def test_retry_is_scheduled_for_unavailable_service(self):
        Handler.fail_once=True
        self.ha.connectTo(self.url,"test-token")
        self.assertTrue(until(lambda:self.ha._reconnect.isActive()))
        self.assertFalse(self.ha.connected)
        self.ha._reconnect.stop()
        self.ha.refresh()
        self.assertTrue(until(lambda:self.ha.connected))

    def test_opt_in_vault_restores_and_forgets_without_sqlite_secret(self):
        values={}
        class Backend:
            priority=1
            def set_password(self,service,account,value): values[(service,account)]=value
            def get_password(self,service,account): return values.get((service,account))
            def delete_password(self,service,account): values.pop((service,account),None)
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        store=Settings(Path(tmp.name)/"settings.db")
        self.addCleanup(store.close)
        radio=Radio(store)
        radio.timer.stop()
        radio.ha._vault.completed.disconnect(radio.ha._vault_completed)
        radio.ha._vault=CredentialVault(radio.ha,backend_factory=Backend)
        radio.ha._vault.completed.connect(radio.ha._vault_completed)
        self.addCleanup(radio.ha.disconnectFrom)
        radio.ha.connectRemember(self.url,"test-token",True)
        self.assertTrue(until(lambda:radio.state["ha_remember"]))
        self.assertEqual(values[("Radionette.HomeAssistant",self.url)],"test-token")
        self.assertNotIn("test-token",str(store.db.execute("SELECT * FROM settings").fetchall()))
        radio.ha.disconnectFrom()
        radio.ha.restoreSaved(self.url)
        self.assertTrue(until(lambda:radio.ha.connected))
        radio.ha.forgetCredentials()
        self.assertTrue(until(lambda:not values))
        self.assertFalse(radio.state["ha_remember"])
        self.assertFalse(radio.ha.configured)

    def test_forget_while_save_is_in_progress_deletes_queued_secret(self):
        started=threading.Event()
        release=threading.Event()
        values={}
        class SlowBackend:
            priority=1
            def set_password(self,service,account,value):
                started.set()
                release.wait(3)
                values[(service,account)]=value
            def get_password(self,service,account): return values.get((service,account))
            def delete_password(self,service,account): values.pop((service,account),None)
        vault=CredentialVault(backend_factory=SlowBackend)
        ha=HomeAssistant(vault=vault)
        self.addCleanup(ha.disconnectFrom)
        self.addCleanup(release.set)
        ha.connectRemember(self.url,"test-token",True)
        self.assertTrue(until(started.is_set))
        heartbeat=[]
        QTimer.singleShot(0,lambda:heartbeat.append(True))
        self.assertTrue(until(lambda:bool(heartbeat)))
        ha.forgetCredentials()
        release.set()
        self.assertTrue(until(lambda:"fjernet" in ha.vaultStatus))
        self.assertEqual(values,{})
        self.assertFalse(ha.configured)

    def test_failed_deletion_keeps_address_for_retry_without_autologin(self):
        values={}
        class Backend:
            priority=1
            def set_password(self,service,account,value): values[(service,account)]=value
            def get_password(self,service,account): return values.get((service,account))
            def delete_password(self,service,account): raise RuntimeError("locked")
        vault=CredentialVault(backend_factory=Backend)
        ha=HomeAssistant(vault=vault)
        changes=[]
        ha.rememberChanged.connect(lambda enabled,base: changes.append((enabled,base)))
        self.addCleanup(ha.disconnectFrom)
        ha.connectRemember(self.url,"test-token",True)
        self.assertTrue(until(lambda:bool(changes)))
        ha.forgetCredentials()
        self.assertTrue(until(lambda:"Kunne ikke fjerne" in ha.vaultStatus))
        self.assertEqual(changes[-1],(False,self.url))
        self.assertEqual(ha._saved_base,self.url)
        self.assertFalse(ha.configured)

    def test_radio_restart_restores_opted_in_credentials_and_selects_camera(self):
        values={("Radionette.HomeAssistant",self.url):"test-token"}
        class Backend:
            priority=1
            def get_password(self,service,account): return values.get((service,account))
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        store=Settings(Path(tmp.name)/"settings.db")
        self.addCleanup(store.close)
        state=store.load()
        state["ha_remember"]=True
        state["ha_saved_url"]=self.url
        store.save(state)
        radio=Radio(store)
        radio.timer.stop()
        radio.ha.setLiveEnabled(False)
        radio.ha._vault.completed.disconnect(radio.ha._vault_completed)
        radio.ha._vault=CredentialVault(radio.ha,backend_factory=Backend)
        radio.ha._vault.completed.connect(radio.ha._vault_completed)
        radio.ha.setCameraPageActive(True)
        self.addCleanup(radio.ha.disconnectFrom)
        self.assertTrue(until(lambda:radio.ha.connected))
        self.assertTrue(until(lambda:radio.ha.selected=="camera.inngang"))
        self.assertNotIn("test-token",str(store.db.execute("SELECT * FROM settings").fetchall()))

    def test_unavailable_vault_never_uses_plaintext_fallback(self):
        def unavailable():
            raise RuntimeError("test-token")
        vault=CredentialVault(backend_factory=unavailable)
        ha=HomeAssistant(vault=vault)
        ha.setLiveEnabled(False)
        self.addCleanup(ha.disconnectFrom)
        ha.connectRemember(self.url,"test-token",True)
        self.assertTrue(until(lambda:"ikke lagres sikkert" in ha.vaultStatus))
        self.assertTrue(ha.connected)
        self.assertNotIn("test-token",ha.vaultStatus)

    def test_invalid_login_is_not_saved(self):
        values={}
        class Backend:
            priority=1
            def set_password(self,service,account,value): values[(service,account)]=value
        vault=CredentialVault(backend_factory=Backend)
        ha=HomeAssistant(vault=vault)
        self.addCleanup(ha.disconnectFrom)
        ha.connectRemember(self.url,"wrong",True)
        self.assertTrue(until(lambda:"avslått" in ha.status))
        QTest.qWait(100)
        self.assertEqual(values,{})

    def test_bad_token_and_offline_recovery(self):
        self.ha.connectTo(self.url,"wrong")
        self.assertTrue(until(lambda:"avslått" in self.ha.status))
        self.assertFalse(self.ha.connected)
        self.ha.connectTo(self.url,"test-token")
        self.assertTrue(until(lambda:self.ha.connected))
        self.assertNotIn("test-token",self.ha.status)

if __name__=="__main__":
    unittest.main()
