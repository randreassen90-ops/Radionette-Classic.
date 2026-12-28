import json
import time
import unittest
import threading
import tempfile
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

from PySide6.QtGui import QGuiApplication, QImage, QColor
from PySide6.QtMultimedia import QVideoFrame, QVideoSink, QMediaPlayer
from PySide6.QtCore import QUrl
from PySide6.QtQml import QQmlApplicationEngine
from radionette.app import Radio, ROOT
from radionette.model import Settings
from PySide6.QtNetwork import QHostAddress
from PySide6.QtTest import QTest
from PySide6.QtWebSockets import QWebSocketServer
from radionette.live_camera import HlsNegotiator, validated_hls_url
from radionette.home_assistant import HomeAssistant
from radionette.stream_proxy import LocalHlsProxy, validate_playlist

def until(predicate, timeout=3000):
    end=time.monotonic()+timeout/1000
    while time.monotonic()<end and not predicate():
        QTest.qWait(20)
    return predicate()

class LiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QGuiApplication.instance() or QGuiApplication([])

    def setUp(self):
        self.server=QWebSocketServer("HA test",QWebSocketServer.SslMode.NonSecureMode)
        self.assertTrue(self.server.listen(QHostAddress(QHostAddress.SpecialAddress.LocalHost),0))
        self.peers=[]
        self.messages=[]
        self.path="/api/hls/abcdefghijklmnop1234567890/playlist.m3u8"
        self.server.newConnection.connect(self.accept)
        self.client=HlsNegotiator()
        self.ready=[]
        self.failed=[]
        self.client.ready.connect(self.ready.append)
        self.client.failed.connect(self.failed.append)

    def tearDown(self):
        self.client.stop()
        for peer in self.peers:
            peer.close()
        self.server.close()
        QTest.qWait(30)

    def accept(self):
        peer=self.server.nextPendingConnection()
        self.peers.append(peer)
        peer.textMessageReceived.connect(lambda msg:self.receive(peer,msg))
        peer.sendTextMessage(json.dumps({"type":"auth_required"}))

    def receive(self, peer, text):
        msg=json.loads(text)
        self.messages.append(msg)
        if msg["type"]=="auth":
            peer.sendTextMessage(json.dumps({"type":"auth_ok"}))
        elif msg["type"]=="camera/stream":
            peer.sendTextMessage(json.dumps({"id":1,"type":"result","success":True,"result":{"url":self.path}}))

    def test_hls_handshake_and_cleanup(self):
        base="http://127.0.0.1:"+str(self.server.serverPort())
        self.client.start(base,"test-token","camera.inngang")
        self.assertTrue(until(lambda:bool(self.ready)))
        self.assertEqual(self.ready,[base+self.path])
        self.assertEqual(self.messages[0],{"type":"auth","access_token":"test-token"})
        self.assertEqual(self.messages[1]["entity_id"],"camera.inngang")
        self.assertEqual(self.messages[1]["format"],"hls")
        self.assertFalse(self.client._active)
        self.assertEqual(self.client._token,"")

    def test_rejects_untrusted_stream_paths(self):
        for path in ("https://evil.invalid/x","//evil.invalid/x","/api/hls/../../etc/passwd","/api/hls/x/playlist.m3u8","/api/hls/abcdefghijklmnop/playlist.m3u8?token=x"):
            with self.assertRaises(ValueError):
                validated_hls_url("http://127.0.0.1",path)
        self.path="//evil.invalid/a"
        self.client.start("http://127.0.0.1:"+str(self.server.serverPort()),"test-token","camera.inngang")
        self.assertTrue(until(lambda:bool(self.failed)))
        self.assertEqual(self.ready,[])

    def test_proxy_rejects_unsafe_playlists(self):
        valid=b'#EXTM3U\n#EXT-X-MAP:URI="init.mp4"\n#EXTINF:3,\nsegment.mp4\n'
        self.assertEqual(validate_playlist(valid),valid)
        for text in (b'#EXTM3U\nhttps://evil.invalid/segment.mp4\n',
                     b'#EXTM3U\n#EXT-X-KEY:URI="http://evil.invalid/key"\n',
                     b'#EXTM3U\n../secret\n', b'#EXTM3U\n#EXT-X-KEY:URI=//evil/key\n'):
            with self.assertRaises(ValueError):
                validate_playlist(text)

    def test_proxy_rejects_upstream_playlist_with_external_url(self):
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args): pass
            def do_GET(self):
                data=b"#EXTM3U\nhttp://evil.invalid/segment.ts\n"
                self.send_response(200)
                self.send_header("Content-Length",str(len(data)))
                self.end_headers()
                try: self.wfile.write(data)
                except OSError: pass
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        proxy=LocalHlsProxy()
        try:
            local=proxy.start("http://127.0.0.1:%s/api/hls/UPSTREAMSECRETtoken123/playlist.m3u8" % server.server_port)
            with self.assertRaises(HTTPError) as error:
                urlopen(local,timeout=2)
            self.assertEqual(error.exception.code,502)
        finally:
            proxy.stop()
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_local_proxy_and_real_hls_playback(self):
        asset=(Path(__file__).parent/"fixtures"/"silent-test.mp4").read_bytes()
        upstream_token="UPSTREAMSECRETtoken123"
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args): pass
            def do_GET(self):
                if self.path.endswith(".m3u8"):
                    data=b"#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:4\n#EXTINF:3.0,\nsegment.mp4\n#EXT-X-ENDLIST\n"
                    mime="application/vnd.apple.mpegurl"
                else:
                    data=asset; mime="video/mp4"
                self.send_response(200)
                self.send_header("Content-Type",mime)
                self.send_header("Content-Length",str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        proxy=LocalHlsProxy()
        player=QMediaPlayer()
        sink=QVideoSink()
        player.setVideoSink(sink)
        frames=[]
        sink.videoFrameChanged.connect(lambda f:frames.append(True) if f.isValid() else None)
        try:
            upstream="http://127.0.0.1:%s/api/hls/%s/playlist.m3u8" % (server.server_port,upstream_token)
            local=proxy.start(upstream)
            self.assertNotIn(upstream_token,local)
            with self.assertRaises(HTTPError):
                urlopen(local.replace(local.split("/")[-2],"wrong-capability"),timeout=2)
            player.setSource(QUrl(local))
            player.play()
            self.assertTrue(until(lambda:bool(frames),timeout=8000),"Qt did not decode the local HLS test stream")
        finally:
            player.stop()
            player.setSource(QUrl())
            proxy.stop()
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_qml_live_video_starts_and_stops(self):
        asset=(Path(__file__).parent/"fixtures"/"silent-test.mp4").read_bytes()
        class Handler(BaseHTTPRequestHandler):
            def log_message(self,*args): pass
            def do_GET(self):
                if self.path.endswith(".m3u8"):
                    data=b"#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:4\n#EXTINF:3.0,\nsegment.mp4\n#EXT-X-ENDLIST\n"
                    mime="application/vnd.apple.mpegurl"
                else:
                    data=asset; mime="video/mp4"
                try:
                    self.send_response(200)
                    self.send_header("Content-Type",mime)
                    self.send_header("Content-Length",str(len(data)))
                    self.end_headers()
                    self.wfile.write(data)
                except OSError:
                    pass
        server=ThreadingHTTPServer(("127.0.0.1",0),Handler)
        thread=threading.Thread(target=server.serve_forever,daemon=True)
        thread.start()
        tmp=tempfile.TemporaryDirectory()
        store=Settings(Path(tmp.name)/"settings.db")
        radio=Radio(store)
        engine=QQmlApplicationEngine()
        engine.rootContext().setContextProperty("radio",radio)
        engine.rootContext().setContextProperty("skipStartup",True)
        engine.load(QUrl.fromLocalFile(str(ROOT/"qml"/"Main.qml")))
        self.assertTrue(engine.rootObjects())
        window=engine.rootObjects()[0]
        try:
            radio.setValue("mode",8)
            window.setProperty("smartPage","Kamera")
            radio.ha._connected=True
            radio.ha._token="test-token"
            radio.ha._view_active=True
            radio.ha._stream_state="connecting"
            upstream="http://127.0.0.1:%s/api/hls/UPSTREAMSECRETtoken123/playlist.m3u8" % server.server_port
            radio.ha._stream_ready(upstream)
            self.assertTrue(until(lambda:radio.ha.streamState=="video",timeout=8000))
            self.assertNotIn("UPSTREAMSECRETtoken123",radio.ha.streamUrl)
            radio.setValue("mode",0)
            self.assertEqual(radio.ha.streamUrl,"")
            self.assertEqual(radio.ha.streamState,"idle")
        finally:
            radio.ha.disconnectFrom()
            radio.timer.stop()
            window.close()
            store.close()
            tmp.cleanup()
            server.shutdown()
            server.server_close()
            thread.join(timeout=2)

    def test_video_failure_falls_back_and_retry_stops_on_exit(self):
        ha=HomeAssistant()
        ha._view_active=True
        ha._selected="camera.inngang"
        ha._base="http://127.0.0.1:8123"
        ha._token="test-token"
        ha._stream_state="connecting"
        ha._get_image=lambda:None
        attempts=[]
        ha._live.start=lambda base,token,entity: attempts.append((base,entity))
        ha.videoFailed()
        self.assertEqual(ha.streamState,"snapshot")
        self.assertTrue(ha._video_retry.isActive())
        ha._video_retry.stop()
        ha._retry_live()
        self.assertEqual(attempts,[("http://127.0.0.1:8123","camera.inngang")])
        ha.videoFailed()
        self.assertTrue(ha._video_retry.isActive())
        ha.stopPreview()
        self.assertFalse(ha._video_retry.isActive())
        self.assertEqual(ha.streamState,"idle")

    def test_video_frame_and_stop_release_resources(self):
        ha=HomeAssistant()
        sink=QVideoSink()
        ha.bindVideoSink(sink)
        ha._view_active=True
        ha._stream_url="http://127.0.0.1/api/hls/abcdefghijklmnop/playlist.m3u8"
        ha._stream_state="connecting"
        image=QImage(4,4,QImage.Format.Format_RGB32)
        image.fill(QColor("gold"))
        sink.setVideoFrame(QVideoFrame(image))
        self.assertEqual(ha.streamState,"video")
        ha.stopPreview()
        self.assertEqual(ha.streamState,"idle")
        self.assertEqual(ha.streamUrl,"")
        self.assertFalse(ha._live._active)

if __name__=="__main__":
    unittest.main()
