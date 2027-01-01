import json
import tempfile
import threading
import time
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from PySide6.QtCore import QObject, QPointF, Qt, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest

from radionette.app import Radio, ROOT
from radionette.lighting import HomeLighting, parse_entities
from radionette.model import Settings

def until(test, timeout=4000):
    end=time.monotonic()+timeout/1000
    while time.monotonic()<end and not test():
        QTest.qWait(20)
    return bool(test())

class Handler(BaseHTTPRequestHandler):
    commands=[]
    get_calls=0
    deny=False
    states=[]
    def log_message(self,*args): pass
    def respond(self,code,body):
        try:
            self.send_response(code)
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length",str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except OSError:
            pass
    def do_GET(self):
        Handler.get_calls+=1
        if self.headers.get("Authorization")!="Bearer test-token":
            self.respond(401,b"{}");return
        if self.path!="/api/states":
            self.respond(404,b"{}");return
        self.respond(200,json.dumps(self.states).encode())
    def do_POST(self):
        if self.headers.get("Authorization")!="Bearer test-token":
            self.respond(401,b"{}");return
        payload=json.loads(self.rfile.read(int(self.headers.get("Content-Length","0"))))
        self.commands.append((self.path,payload))
        if self.deny:
            self.respond(503,b"{}");return
        target=next((x for x in self.states if x["entity_id"]==payload.get("entity_id")),None)
        if target and self.path.startswith("/api/services/light/"):
            target["state"]="off" if self.path.endswith("/turn_off") else "on"
            if "brightness_pct" in payload:
                target["attributes"]["brightness"]=round(payload["brightness_pct"]*255/100)
            if "color_temp_kelvin" in payload:
                target["attributes"]["color_temp_kelvin"]=payload["color_temp_kelvin"]
            if "hs_color" in payload:
                target["attributes"]["hs_color"]=payload["hs_color"]
        self.respond(200,b"[]")

def initial_states():
    return [
        {"entity_id":"light.stue","state":"off","attributes":{"friendly_name":"Stuelampe","supported_color_modes":["hs","color_temp"],"min_color_temp_kelvin":2000,"max_color_temp_kelvin":6500,"brightness":100,"hs_color":[30,80]}},
        {"entity_id":"light.stue_rom","state":"on","attributes":{"friendly_name":"Stue – rom","supported_color_modes":["brightness"],"brightness":128}},
        {"entity_id":"light.defekt","state":"unavailable","attributes":{"friendly_name":"Utilgjengelig","supported_color_modes":["onoff"]}},
        {"entity_id":"scene.kveld","state":"unknown","attributes":{"friendly_name":"Kveld"}},
        {"entity_id":"camera.inngang","state":"idle","attributes":{}},
    ]

class LightingTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QGuiApplication.instance() or QGuiApplication([])
        cls.server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        cls.thread=threading.Thread(target=cls.server.serve_forever,daemon=True)
        cls.thread.start()
        cls.url="http://127.0.0.1:"+str(cls.server.server_port)

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown();cls.server.server_close();cls.thread.join(timeout=2)

    def setUp(self):
        Handler.states=initial_states()
        Handler.commands=[]
        Handler.get_calls=0
        Handler.deny=False
        self.light=HomeLighting()
        self.light.setActive(True)
        self.light.setSession(self.url,"test-token")
        self.assertTrue(until(lambda:self.light.online))

    def tearDown(self):
        self.light.clearSession()
        QTest.qWait(30)

    def wait_action(self,count):
        self.assertTrue(until(lambda:len(Handler.commands)>=count and not self.light.busy))
        self.assertTrue(until(lambda:self.light.online and not self.light.busy))

    def test_discovery_is_read_only_and_includes_groups_and_scenes(self):
        self.assertEqual(Handler.commands,[])
        self.assertEqual({x["id"] for x in self.light.lights},{"light.stue","light.stue_rom","light.defekt"})
        self.assertEqual(self.light.scenes[0]["id"],"scene.kveld")
        self.assertTrue(self.light.scenes[0]["available"])
        self.light.selectLight("light.stue")
        self.assertTrue(self.light.selected["can_dim"])
        self.assertTrue(self.light.selected["can_temp"])
        self.assertTrue(self.light.selected["can_color"])

    def test_explicit_actions_and_actual_refreshed_state(self):
        self.light.selectLight("light.stue")
        self.light.power("light.stue",True)
        self.wait_action(1)
        self.assertTrue(until(lambda:self.light.selected.get("on") is True))
        self.light.brightness("light.stue",50)
        self.wait_action(2)
        self.assertTrue(until(lambda:self.light.selected.get("brightness")==50))
        self.light.temperature("light.stue",3000)
        self.wait_action(3)
        self.light.color("light.stue",120,70)
        self.wait_action(4)
        self.light.activateScene("scene.kveld")
        self.wait_action(5)
        self.assertEqual(Handler.commands[0],("/api/services/light/turn_on",{"entity_id":"light.stue"}))
        self.assertEqual(Handler.commands[1][1],{"entity_id":"light.stue","brightness_pct":50})
        self.assertEqual(Handler.commands[2][1],{"entity_id":"light.stue","color_temp_kelvin":3000})
        self.assertEqual(Handler.commands[3][1],{"entity_id":"light.stue","hs_color":[120,70]})
        self.assertEqual(Handler.commands[4],("/api/services/scene/turn_on",{"entity_id":"scene.kveld"}))

    def test_external_change_and_invalid_commands(self):
        self.light.selectLight("light.stue")
        Handler.states[0]["state"]="on"
        self.light.refresh()
        self.assertTrue(until(lambda:self.light.selected.get("on") is True))
        self.light.power("light.unknown",False)
        self.light.power("light.defekt",True)
        self.light.brightness("light.stue",101)
        self.light.temperature("light.stue",100)
        self.light.color("light.stue",400,20)
        self.light.activateScene("scene.not_found")
        QTest.qWait(100)
        self.assertEqual(Handler.commands,[])

    def test_failed_command_is_reported_and_not_optimistic(self):
        self.light.selectLight("light.stue")
        Handler.deny=True
        self.light.power("light.stue",True)
        self.assertTrue(until(lambda:len(Handler.commands)==1 and not self.light.busy))
        self.assertFalse(self.light.online)
        self.assertFalse(self.light.selected["on"])
        self.assertIn("utilgjengelig",self.light.status.lower())
        self.light.power("light.stue",True)
        QTest.qWait(50)
        self.assertEqual(len(Handler.commands),1)

    def test_disconnected_or_closed_page_sends_no_actions(self):
        self.light.setActive(False)
        count=Handler.get_calls
        self.light.refresh()
        self.light.power("light.stue",True)
        QTest.qWait(100)
        self.assertEqual(Handler.get_calls,count)
        self.assertEqual(Handler.commands,[])
        self.light.setSession(self.url,"wrong-token")
        self.light.setActive(True)
        self.assertTrue(until(lambda:"avslått" in self.light.status))
        self.light.power("light.stue",True)
        QTest.qWait(50)
        self.assertEqual(Handler.commands,[])

    def test_capabilities_without_declared_range_are_not_guessed(self):
        lights,_=parse_entities(json.dumps([{"entity_id":"light.x","state":"on","attributes":{"supported_color_modes":["color_temp"]}}]).encode())
        self.assertFalse(lights[0]["can_temp"])

    def test_real_qml_light_and_scene_controls(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        store=Settings(Path(tmp.name)/"settings.sqlite")
        self.addCleanup(store.close)
        radio=Radio(store)
        radio.ha.setLiveEnabled(False)
        engine=QQmlApplicationEngine()
        engine.rootContext().setContextProperty("radio",radio)
        engine.rootContext().setContextProperty("skipStartup",True)
        engine.load(QUrl.fromLocalFile(str(ROOT/"qml"/"Main.qml")))
        self.assertTrue(engine.rootObjects())
        window=engine.rootObjects()[0]
        window.resize(1200,675)
        radio.setValue("mode",8)
        window.setProperty("smartPage","Lys")
        radio.ha.connectTo(self.url,"test-token")
        self.assertTrue(until(lambda:radio.ha.lighting.online))
        def find(item,name):
            if item.objectName()==name:return item
            for child in item.childItems():
                result=find(child,name)
                if result is not None:return result
            return None
        def click(item):
            QTest.mouseClick(window,Qt.MouseButton.LeftButton,pos=item.mapToScene(QPointF(item.width()/2,item.height()/2)).toPoint())
        try:
            self.assertTrue(until(lambda:find(window.contentItem(),"ha-entity-light.stue") is not None))
            click(find(window.contentItem(),"ha-entity-light.stue"))
            self.assertTrue(until(lambda:radio.ha.lighting.selected.get("id")=="light.stue"))
            power=find(window.contentItem(),"ha-light-power")
            self.assertIsNotNone(power)
            click(power)
            self.assertTrue(until(lambda:any(path.endswith("/light/turn_on") for path,_ in Handler.commands)))
            self.assertTrue(until(lambda:not radio.ha.lighting.busy))
            slider=find(window.contentItem(),"ha-brightness")
            self.assertIsNotNone(slider)
            start=slider.mapToScene(QPointF(slider.width()*.3,slider.height()/2)).toPoint()
            end=slider.mapToScene(QPointF(slider.width()*.7,slider.height()/2)).toPoint()
            QTest.mousePress(window,Qt.MouseButton.LeftButton,pos=start)
            QTest.mouseMove(window,end,50)
            QTest.mouseRelease(window,Qt.MouseButton.LeftButton,pos=end)
            self.assertTrue(until(lambda:any("brightness_pct" in payload for _,payload in Handler.commands)))
            self.assertTrue(until(lambda:not radio.ha.lighting.busy))
            window.setProperty("adminVisible",True)
            self.assertTrue(radio.admin.unlock("admin"))
            window.findChild(QObject,"admin-panel").setProperty("page","Scener")
            self.assertTrue(until(lambda:find(window.contentItem(),"ha-entity-scene.kveld") is not None))
            click(find(window.contentItem(),"ha-entity-scene.kveld"))
            self.assertTrue(until(lambda:any(path.endswith("/scene/turn_on") for path,_ in Handler.commands)))
        finally:
            radio.ha.disconnectFrom()
            radio.timer.stop()
            window.close()

if __name__=="__main__":
    unittest.main()
