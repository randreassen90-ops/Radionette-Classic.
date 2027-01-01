import json
import tempfile
import unittest
from pathlib import Path
from PySide6.QtCore import QPointF, Qt, QUrl
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest
from radionette.app import Radio, ROOT
from radionette.lighting import parse_climates
from radionette.model import Settings
from test_lighting import LightingTests, Handler, until


def climate():
    return {"entity_id":"climate.stue", "state":"heat", "last_updated":"2026-12-01T10:00:00Z",
            "attributes":{"friendly_name":"Varmepumpe stue", "temperature":21, "current_temperature":20,
              "temperature_unit":"°C", "min_temp":16, "max_temp":30, "target_temp_step":0.5,
              "supported_features":1, "hvac_modes":["off","heat","cool"], "fan_modes":["auto","quiet"],
              "fan_mode":"auto", "swing_modes":["auto","swing"], "swing_mode":"auto",
              "swing_horizontal_modes":["auto","swing"], "swing_horizontal_mode":"auto"}}

class ClimateTests(LightingTests):
    def setUp(self):
        super().setUp()
        Handler.states.append(climate())
        self.light.refresh()
        self.assertTrue(until(lambda:len(self.light.climates)==1))

    def test_climate_discovery_and_validated_actions(self):
        self.assertEqual(Handler.commands, [])
        self.light.selectClimate("climate.stue")
        self.assertEqual(self.light.selectedClimate["current"],20)
        self.light.climateTemperature("climate.stue",21.5); self.wait_action(1)
        self.light.climateOption("climate.stue","mode","cool"); self.wait_action(2)
        self.light.climateOption("climate.stue","fan","quiet"); self.wait_action(3)
        self.light.climateOption("climate.stue","swing","swing"); self.wait_action(4)
        self.light.climateOption("climate.stue","horizontal","swing"); self.wait_action(5)
        self.assertEqual(Handler.commands[0], ("/api/services/climate/set_temperature",{"entity_id":"climate.stue","temperature":21.5}))
        self.assertEqual(Handler.commands[1][1]["hvac_mode"],"cool")
        self.assertEqual(Handler.commands[2][1]["fan_mode"],"quiet")
        self.assertEqual(Handler.commands[3][1]["swing_mode"],"swing")
        self.assertEqual(Handler.commands[4], ("/api/services/climate/set_swing_horizontal_mode",{"entity_id":"climate.stue","swing_horizontal_mode":"swing"}))
        self.light.climateTemperature("climate.stue",31)
        self.light.climateTemperature("climate.stue",21.3)
        self.light.climateOption("climate.stue","mode","unsupported")
        self.light.climateOption("climate.other","fan","auto")
        QTest.qWait(100)
        self.assertEqual(len(Handler.commands),5)
        self.light.setActive(False)
        self.light.climateOption("climate.stue","mode","off")
        QTest.qWait(30)
        self.assertEqual(len(Handler.commands),5)

    def test_no_guessed_capabilities_and_offline(self):
        raw=json.dumps([{"entity_id":"climate.x","state":"off","attributes":{"temperature":20}},
                        {"entity_id":"climate.bad","state":"unavailable","attributes":{}}]).encode()
        parsed=parse_climates(raw)
        self.assertFalse(next(x for x in parsed if x["id"]=="climate.x")["can_temperature"])
        self.light.selectClimate("climate.stue")
        self.light._online=False
        self.light.climateOption("climate.stue","mode","off")
        self.assertEqual(Handler.commands,[])
        self.light.clearSession()
        self.assertEqual(self.light.climates,[])
        self.assertEqual(self.light.selectedClimate,{})

    def test_two_real_devices_are_selected_and_addressed_independently(self):
        other = climate(); other["entity_id"] = "climate.andre"; other["attributes"]["friendly_name"] = "Andre etasje"
        Handler.states.append(other); self.light.refresh()
        self.assertTrue(until(lambda: len(self.light.climates)==2))
        self.light.selectClimate("climate.andre")
        self.light.climateOption("climate.stue", "mode", "off")
        QTest.qWait(50); self.assertEqual(Handler.commands, [])
        self.light.climateOption("climate.andre", "mode", "off"); self.wait_action(1)
        self.assertEqual(Handler.commands[0][1]["entity_id"], "climate.andre")
        self.light.selectClimate("climate.stue")
        self.light.climateTemperature("climate.stue", 21.5); self.wait_action(2)
        self.assertEqual(Handler.commands[1][1]["entity_id"], "climate.stue")

    def test_demo_two_units_isolated_and_replaced_on_connection(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        store=Settings(Path(tmp.name)/"demo.sqlite"); self.addCleanup(store.close)
        radio=Radio(store); radio.ha.setLiveEnabled(False)
        engine=QQmlApplicationEngine(); engine.rootContext().setContextProperty("radio",radio)
        engine.rootContext().setContextProperty("skipStartup",True)
        engine.load(QUrl.fromLocalFile(str(ROOT/"qml"/"Main.qml")))
        self.assertTrue(engine.rootObjects()); window=engine.rootObjects()[0]
        window.resize(1200,675); radio.setValue("mode",8); window.setProperty("smartPage","Klima")
        def find(item,name):
            if item.objectName()==name:return item
            for child in item.childItems():
                found=find(child,name)
                if found:return found
            return None
        def click(item):
            self.assertIsNotNone(item)
            QTest.mouseClick(window,Qt.LeftButton,pos=item.mapToScene(QPointF(item.width()/2,item.height()/2)).toPoint())
        try:
            QTest.qWait(150); click(find(window.contentItem(),"climate-demo-toggle"))
            panel=find(window.contentItem(),"climateControl")
            self.assertTrue(panel.property("demo"))
            self.assertIn("SIMULERING",find(window.contentItem(),"smartDataSource").property("text"))
            self.assertTrue(until(lambda:find(window.contentItem(),"ha-climate-demo.etasje") is not None))
            click(find(window.contentItem(),"ha-climate-demo.etasje"))
            self.assertEqual(panel.property("chosen").toVariant()["target"],20)
            chosen=panel.property("chosen").toVariant()
            self.assertEqual(chosen["fan_modes"],["1","2","3","4","5"])
            self.assertTrue(chosen["swing_modes"])
            self.assertEqual(chosen["swing_horizontal_modes"],["auto","swing","left_1","left_2","middle","right_1","right_2","wide"])
            self.assertIsNotNone(find(window.contentItem(),"climate-option-horizontal"))
            click(find(window.contentItem(),"climate-option-fan"))
            self.assertTrue(until(lambda:find(window.contentItem(),"climate-choice-fan-5") is not None))
            click(find(window.contentItem(),"climate-choice-fan-5"))
            self.assertEqual(panel.property("chosen").toVariant()["fan"],"5")
            click(find(window.contentItem(),"climate-option-horizontal"))
            self.assertTrue(until(lambda:find(window.contentItem(),"climate-choice-horizontal-swing") is not None))
            click(find(window.contentItem(),"climate-choice-horizontal-swing"))
            self.assertEqual(panel.property("chosen").toVariant()["swing_horizontal"],"swing")
            click(find(window.contentItem(),"climate-option-horizontal"))
            popup=find(window.contentItem(),"climate-popup-list-horizontal")
            self.assertIsNotNone(popup)
            popup.setProperty("contentY", max(0, popup.property("contentHeight")-popup.property("height")))
            QTest.qWait(100)
            self.assertTrue(until(lambda:find(window.contentItem(),"climate-choice-horizontal-wide") is not None))
            click(find(window.contentItem(),"climate-choice-horizontal-wide"))
            self.assertEqual(panel.property("chosen").toVariant()["swing_horizontal"],"wide")
            up=find(window.contentItem(),"climate-temp-up")
            click(up)
            self.assertEqual(panel.property("chosen").toVariant()["target"],20.5)
            point=up.mapToScene(QPointF(up.width()/2,up.height()/2)).toPoint()
            QTest.mousePress(window,Qt.LeftButton,pos=point)
            QTest.qWait(750)
            self.assertGreater(panel.property("temperaturePreview"),21)
            self.assertEqual(panel.property("chosen").toVariant()["target"],20.5)
            QTest.mouseRelease(window,Qt.LeftButton,pos=point)
            self.assertGreater(panel.property("chosen").toVariant()["target"],21)
            self.assertEqual(Handler.commands,[])
            click(find(window.contentItem(),"ha-climate-demo.stue"))
            self.assertEqual(panel.property("chosen").toVariant()["target"],22)
            self.assertEqual(panel.property("chosen").toVariant()["fan"],"3")
            self.assertEqual(Handler.commands,[])
            radio.ha.connectTo(self.url,"test-token")
            self.assertTrue(until(lambda:radio.ha.configured))
            self.assertFalse(panel.property("demo"))
            self.assertEqual(Handler.commands,[])
        finally:
            radio.timer.stop(); radio.ha.disconnectFrom(); window.close()

    def test_keyboard_navigation_after_using_climate_controls(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        store=Settings(Path(tmp.name)/"focus.sqlite"); self.addCleanup(store.close)
        radio=Radio(store)
        engine=QQmlApplicationEngine(); engine.rootContext().setContextProperty("radio",radio)
        engine.rootContext().setContextProperty("skipStartup",True)
        engine.load(QUrl.fromLocalFile(str(ROOT/"qml"/"Main.qml")))
        self.assertTrue(engine.rootObjects()); window=engine.rootObjects()[0]
        window.resize(1200,675); radio.setValue("mode",8); window.setProperty("smartPage","Klima")
        def find(item,name):
            if item.objectName()==name:return item
            for child in item.childItems():
                found=find(child,name)
                if found:return found
            return None
        def click(name):
            item=find(window.contentItem(),name); self.assertIsNotNone(item,name)
            QTest.mouseClick(window,Qt.LeftButton,pos=item.mapToScene(QPointF(item.width()/2,item.height()/2)).toPoint()); QTest.qWait(80)
        def assert_next_screen():
            modes=radio.state["enabled_modes"]
            expected=modes[modes.index(8)+1]
            QTest.keyClick(window,Qt.Key_Down); QTest.qWait(80)
            self.assertEqual(radio.state["mode"],expected)
            radio.setValue("mode",8); QTest.qWait(80)
        try:
            window.requestActivate(); QTest.qWait(150)
            click("climate-demo-toggle")
            click("climate-temp-up"); assert_next_screen()
            click("climate-option-mode")
            QTest.keyClick(window,Qt.Key_Down); QTest.qWait(50)
            self.assertEqual(radio.state["mode"],8)  # dropdown keeps normal keyboard behavior while open
            click("climate-choice-mode-cool")
            volume=radio.state["volume"]
            QTest.keyClick(window,Qt.Key_Left); QTest.qWait(80)
            self.assertEqual(radio.state["volume"],volume-2)
            assert_next_screen()
            click("climate-option-fan"); click("climate-choice-fan-5"); assert_next_screen()
            click("climate-option-swing"); click("climate-choice-swing-1"); assert_next_screen()
            click("climate-option-horizontal"); click("climate-choice-horizontal-swing"); assert_next_screen()
            click("climate-option-fan")
            QTest.keyClick(window,Qt.Key_Escape); QTest.qWait(250)
            self.assertEqual(radio.state["mode"],8)
            assert_next_screen()
        finally:
            radio.timer.stop(); radio.ha.disconnectFrom(); window.close()

    def test_climate_qml_interaction(self):
        tmp=tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup)
        store=Settings(Path(tmp.name)/"settings.sqlite"); self.addCleanup(store.close)
        radio=Radio(store); radio.ha.setLiveEnabled(False)
        engine=QQmlApplicationEngine(); engine.rootContext().setContextProperty("radio",radio)
        engine.rootContext().setContextProperty("skipStartup",True)
        engine.load(QUrl.fromLocalFile(str(ROOT/"qml"/"Main.qml")))
        self.assertTrue(engine.rootObjects()); window=engine.rootObjects()[0]
        window.resize(1200,675); radio.setValue("mode",8); window.setProperty("smartPage","Klima")
        radio.ha.connectTo(self.url,"test-token")
        def find(item,name):
            if item.objectName()==name:return item
            for child in item.childItems():
                found=find(child,name)
                if found:return found
            return None
        def click(item):
            QTest.mouseClick(window,Qt.LeftButton,pos=item.mapToScene(QPointF(item.width()/2,item.height()/2)).toPoint())
        try:
            self.assertTrue(until(lambda:radio.ha.lighting.online))
            self.assertTrue(until(lambda:find(window.contentItem(),"ha-climate-climate.stue") is not None))
            click(find(window.contentItem(),"ha-climate-climate.stue"))
            self.assertTrue(until(lambda:radio.ha.lighting.selectedClimate.get("id")=="climate.stue"))
            up=find(window.contentItem(),"climate-temp-up")
            point=up.mapToScene(QPointF(up.width()/2,up.height()/2)).toPoint()
            QTest.mousePress(window,Qt.LeftButton,pos=point); QTest.qWait(750)
            self.assertFalse(any(path.endswith("set_temperature") for path,_ in Handler.commands))
            QTest.mouseRelease(window,Qt.LeftButton,pos=point)
            self.assertTrue(until(lambda:any(path.endswith("set_temperature") for path,_ in Handler.commands)))
            sent=[payload for path,payload in Handler.commands if path.endswith("set_temperature")]
            self.assertEqual(len(sent),1); self.assertGreater(sent[0]["temperature"],21.5)
            self.assertTrue(until(lambda:not radio.ha.lighting.busy))
            click(find(window.contentItem(),"climate-option-mode"))
            self.assertTrue(until(lambda:find(window.contentItem(),"climate-choice-mode-off") is not None))
            click(find(window.contentItem(),"climate-choice-mode-off"))
            self.assertTrue(until(lambda:any(path.endswith("set_hvac_mode") and payload.get("hvac_mode")=="off" for path,payload in Handler.commands)))
            radio.ha.disconnectFrom()
            self.assertTrue(until(lambda: "IKKE TILKOBLET" in find(window.contentItem(), "smartDataSource").property("text")))
        finally:
            radio.timer.stop(); radio.ha.disconnectFrom(); window.close()

if __name__=="__main__": unittest.main()
