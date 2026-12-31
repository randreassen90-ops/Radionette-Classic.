import json
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import unittest
from pathlib import Path
from unittest.mock import patch
from PySide6.QtGui import QGuiApplication, QImage
from PySide6.QtCore import QUrl, QPointF, Qt
from PySide6.QtNetwork import QHostAddress
from PySide6.QtTest import QTest
from PySide6.QtWebSockets import QWebSocketServer
from radionette.radio_catalog import RadioCatalog, clean_station, parse_results
from radionette.app import Radio
from radionette.model import Settings
from radionette.lighting import parse_weather
from radionette.soloist import Soloist
from radionette.audio import metadata_fields
from PySide6.QtMultimedia import QMediaMetaData
from test_lighting import Handler as HAHandler, until
from PySide6.QtQml import QQmlApplicationEngine
from radionette.app import ROOT

class NewMediaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.app=QGuiApplication.instance() or QGuiApplication([])

    def test_source_metadata_and_embedded_cover_without_lookup(self):
        image=QImage(16,16,QImage.Format.Format_RGB32);image.fill(0xffcc8844)
        class Metadata:
            def value(self,key):
                return {QMediaMetaData.Key.Title:'Synthetic title',QMediaMetaData.Key.ContributingArtist:['Test artist'],QMediaMetaData.Key.AlbumTitle:'Test album',QMediaMetaData.Key.CoverArtImage:image}.get(key)
        title,artist,album,cover=metadata_fields(Metadata())
        self.assertEqual((title,artist,album),('Synthetic title','Test artist','Test album'))
        self.assertTrue(cover.startswith('data:image/png;base64,'))
        class Empty:
            def value(self,key): return None
        self.assertEqual(metadata_fields(Empty()),('','','',''))

    def test_radio_screen_search_and_add_with_touch_controls(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Settings(Path(tmp)/'settings.db');radio=Radio(db);engine=QQmlApplicationEngine()
            engine.rootContext().setContextProperty('radio',radio);engine.rootContext().setContextProperty('skipStartup',True)
            engine.load(QUrl.fromLocalFile(str(ROOT/'qml'/'Main.qml')))
            self.assertTrue(engine.rootObjects());window=engine.rootObjects()[0]
            def find(item,name):
                if item.objectName()==name:return item
                for child in item.childItems():
                    found=find(child,name)
                    if found:return found
                return None
            def click(item):
                pos=item.mapToScene(QPointF(item.width()/2,item.height()/2)).toPoint()
                QTest.mouseClick(window,Qt.MouseButton.LeftButton,pos=pos);QTest.qWait(80)
            try:
                radio.setValue('mode',10);QTest.qWait(300)
                field=find(window.contentItem(),'radio-search-text');self.assertIsNotNone(field)
                click(field)
                self.assertTrue(find(window.contentItem(),'radio-onscreen-keys').isVisible())
                QTest.keyClick(window,Qt.Key.Key_Escape)
                radio.radioCatalog._results=[{'id':'touch-test','name':'Synthetic FM','url':'https://example.test/stream'}]
                radio.radioCatalog.changed.emit()
                # Hide the keyboard to make results visible.
                browser=find(window.contentItem(),'radioBrowser');browser.setProperty('showKeys',False);QTest.qWait(100)
                button=find(window.contentItem(),'radio-add-touch-test');self.assertIsNotNone(button)
                click(button)
                self.assertTrue(any(s['id']=='touch-test' for s in radio.state['radio_favorites']))
            finally:
                radio.timer.stop();window.close();db.close();QTest.qWait(20)

    def test_catalog_validates_untrusted_data(self):
        raw=[{'stationuuid':'abc-12','name':'Test FM','url_resolved':'https://example.test/stream'}, {'stationuuid':'abc-12','name':'duplicate','url':'https://example.test/a'}, {'stationuuid':'bad','name':'Oops','url':'file:///tmp/a'}, {'stationuuid':'bad2','name':'Oops','url':'https://user:pass@example.test/a'}]
        self.assertEqual(parse_results(json.dumps(raw).encode()), [{'id':'abc-12','name':'Test FM','url':'https://example.test/stream'}])
        with self.assertRaises(ValueError): parse_results(b'not json')
        with self.assertRaises(ValueError): parse_results(b' '*1000001)

    def test_favorites_persist_and_remove_safely(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Settings(Path(tmp)/'settings.db'); radio=Radio(db)
            try:
                radio.radioCatalog._results=[{'id':'test-123','name':'Test','url':'https://example.test/radio'}]
                radio.addRadioFavorite('test-123');radio.addRadioFavorite('test-123')
                self.assertEqual(sum(s['id']=='test-123' for s in db.load()['radio_favorites']),1)
                radio.setRadioStation(3);self.assertEqual(db.load()['radio_station'],3)
                radio.removeRadioFavorite(3)
                self.assertEqual(len(db.load()['radio_favorites']),3)
                self.assertLess(db.load()['radio_station'],3)
            finally: radio.timer.stop();db.close()

    def test_catalog_search_over_local_http(self):
        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                payload=json.dumps([{'stationuuid':'local-1','name':'Example FM','url':'https://example.test/stream'}]).encode()
                self.send_response(200);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(payload)));self.end_headers();self.wfile.write(payload)
            def log_message(self,*args): pass
        server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:
            catalog=RadioCatalog()
            with patch('radionette.radio_catalog.API',f'http://127.0.0.1:{server.server_port}/search'):
                catalog.search('Example')
                for _ in range(100):
                    if not catalog.busy: break
                    QTest.qWait(20)
            self.assertFalse(catalog.busy)
            self.assertEqual(catalog.results[0]['name'],'Example FM')
        finally: server.shutdown();server.server_close();thread.join(timeout=2)

    def test_soloist_websocket_exchanges_local_events_and_commands(self):
        server=QWebSocketServer('test',QWebSocketServer.SslMode.NonSecureMode)
        self.assertTrue(server.listen(QHostAddress(QHostAddress.SpecialAddress.LocalHost),0))
        peers=[];messages=[]
        def accept():
            peer=server.nextPendingConnection();peers.append(peer)
            peer.textMessageReceived.connect(lambda payload:messages.append(json.loads(payload)))
            peer.sendTextMessage(json.dumps({'type':'auth_state','logged_in':True,'is_active':True}))
            peer.sendTextMessage(json.dumps({'type':'playback_state','status':'playing','is_active':True,'item':{'decorations':{'identity':{'name':'Local synthetic state'}}}}))
        server.newConnection.connect(accept)
        solo=Soloist()
        try:
            solo._socket.open(QUrl(f'ws://127.0.0.1:{server.serverPort()}'))
            for _ in range(100):
                if solo.track: break
                QTest.qWait(20)
            self.assertTrue(solo.connected);self.assertEqual(solo.track,'Local synthetic state')
            solo.command('pause')
            for _ in range(100):
                if messages: break
                QTest.qWait(20)
            self.assertEqual(messages[0],{'type':'command','command':'pause'})
        finally:
            solo.disconnectLocal();server.close()
            for peer in peers: peer.close()
            QTest.qWait(30)

    def test_radio_screen_keeps_useful_errors_when_help_text_is_hidden(self):
        with tempfile.TemporaryDirectory() as tmp:
            db=Settings(Path(tmp)/'settings.db');radio=Radio(db)
            try:
                self.assertEqual(radio.stateMap['radioStatus'],'')
                with patch('radionette.audio.LocalAudio', side_effect=ValueError('Lydutgang utilgjengelig')):
                    self.assertFalse(radio.prepare_radio())
                self.assertEqual(radio.stateMap['radioStatus'],'Lydutgang utilgjengelig')
            finally: radio.timer.stop();db.close()

    def test_weather_does_not_invent_missing_values(self):
        raw=[{'entity_id':'weather.home','state':'rainy','last_updated':'2026-12-26T12:00:00Z','attributes':{'friendly_name':'Met.no','temperature':4.2,'temperature_unit':'°C','wind_speed':3,'wind_speed_unit':'m/s'}}]
        result=parse_weather(json.dumps(raw).encode())
        self.assertEqual(result[0]['temperature'],4.2);self.assertIsNone(result[0]['pressure'])
        self.assertEqual(result[0]['updated'],'2026-12-26T12:00:00Z')

    def test_weather_from_home_assistant_and_unavailable_on_disconnect(self):
        HAHandler.states=[{'entity_id':'weather.home','state':'cloudy','last_updated':'2026-12-26T12:00:00Z','attributes':{'friendly_name':'Met.no','temperature':4.2,'temperature_unit':'°C'}}]
        server=ThreadingHTTPServer(('127.0.0.1',0),HAHandler)
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        with tempfile.TemporaryDirectory() as tmp:
            db=Settings(Path(tmp)/'settings.db');radio=Radio(db);engine=QQmlApplicationEngine()
            engine.rootContext().setContextProperty('radio',radio);engine.rootContext().setContextProperty('skipStartup',True)
            engine.load(QUrl.fromLocalFile(str(ROOT/'qml'/'Main.qml')))
            self.assertTrue(engine.rootObjects());window=engine.rootObjects()[0]
            try:
                radio.setValue('mode',7)
                radio.ha.connectTo(f'http://127.0.0.1:{server.server_port}','test-token')
                self.assertTrue(until(lambda:radio.ha.lighting.online))
                self.assertEqual(radio.stateMap['weatherData']['temperature'],4.2)
                self.assertEqual(radio.stateMap['weatherData']['name'],'Met.no')
                radio.ha.lighting._online=False
                self.assertEqual(radio.stateMap['weatherData'],{})
                self.assertTrue(radio.stateMap['weatherConnected'])
            finally:
                radio.ha.disconnectFrom();radio.timer.stop();window.close();db.close();QTest.qWait(20)
                server.shutdown();server.server_close();thread.join(timeout=2)

    def test_soloist_protocol_uses_local_control_and_real_events(self):
        solo=Soloist();solo._on_message(json.dumps({'type':'auth_state','logged_in':True,'is_active':True}))
        solo._on_message(json.dumps({'type':'playback_state','status':'playing','is_active':True,'volume':25,'item':{'decorations':{'identity':{'name':'Synthetic title'},'creators':[{'entity':{'decorations':{'identity':{'name':'Synthetic artist'}}}}]}}}))
        self.assertEqual((solo.track,solo.artist,solo.playing,solo.volume),('Synthetic title','Synthetic artist',True,25))
        with patch.object(solo._socket,'open') as opened:
            solo.connectLocal();self.assertEqual(opened.call_args.args[0].toString(),'ws://127.0.0.1:9090')
        solo._on_message('bad json');self.assertEqual(solo.track,'Synthetic title')
        solo._on_disconnected();self.assertFalse(solo.playing)

if __name__=='__main__': unittest.main()
