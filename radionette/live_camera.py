"""Home Assistant HLS negotiation. Token-bearing stream URLs stay in memory."""
import json
import re

from PySide6.QtCore import QObject, QTimer, QUrl, Signal
from PySide6.QtNetwork import QNetworkProxy
from PySide6.QtWebSockets import QWebSocket

# Home Assistant's HLS URLs contain a temporary capability in this path.
_HLS = re.compile(r"^/api/hls/[A-Za-z0-9_-]{16,}/(?:master_)?playlist\.m3u8$")

def validated_hls_url(base, path):
    if not isinstance(path, str) or not _HLS.fullmatch(path):
        raise ValueError("Ugyldig adressesti for videostrøm.")
    return base + path

class HlsNegotiator(QObject):
    ready = Signal(str)
    failed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._socket = QWebSocket()
        self._socket.setParent(self)
        self._socket.setProxy(QNetworkProxy(QNetworkProxy.ProxyType.NoProxy))
        self._socket.setMaxAllowedIncomingMessageSize(65536)
        self._socket.textMessageReceived.connect(self._message)
        self._socket.disconnected.connect(self._disconnected)
        self._socket.errorOccurred.connect(self._error)
        self._timeout = QTimer(self)
        self._timeout.setSingleShot(True)
        self._timeout.timeout.connect(lambda: self._fail("Tidsavbrudd ved oppstart av video."))
        self._active = False
        self._stage = ""
        self._token = ""
        self._entity = ""
        self._base = ""

    def start(self, base, token, entity):
        self.stop()
        if not re.fullmatch(r"camera\.[a-z0-9_]+", entity):
            self.failed.emit("Ugyldig kamera.")
            return
        self._base, self._token, self._entity = base, token, entity
        self._active, self._stage = True, "auth_required"
        self._timeout.start(15000)
        websocket_url = ("wss://" + base[8:]) if base.startswith("https://") else ("ws://" + base[7:])
        self._socket.open(QUrl(websocket_url + "/api/websocket"))

    def stop(self):
        self._active = False
        self._stage = self._token = self._entity = self._base = ""
        self._timeout.stop()
        self._socket.abort()

    def _fail(self, message):
        if self._active:
            self.stop()
            self.failed.emit(message)

    def _disconnected(self):
        self._fail("Videotjenesten ble frakoblet.")

    def _error(self, _error):
        self._fail("Kan ikke koble til videotjenesten.")

    def _message(self, text):
        if not self._active:
            return
        try:
            message = json.loads(text)
            if not isinstance(message, dict):
                raise ValueError()
            kind = message.get("type")
            if self._stage == "auth_required" and kind == "auth_required":
                self._socket.sendTextMessage(json.dumps({"type":"auth","access_token":self._token}))
                self._token = ""
                self._stage = "auth_ok"
            elif self._stage == "auth_ok" and kind == "auth_ok":
                self._socket.sendTextMessage(json.dumps({"id":1,"type":"camera/stream","entity_id":self._entity,"format":"hls"}))
                self._stage = "stream"
            elif kind == "auth_invalid":
                self._fail("Home Assistant avviste videotilgangen.")
            elif self._stage == "stream" and kind == "result" and message.get("id") == 1:
                if not message.get("success") or not isinstance(message.get("result"), dict):
                    self._fail("Direktevideo er ikke tilgjengelig for kameraet.")
                    return
                url = validated_hls_url(self._base, message["result"].get("url"))
                self.stop()
                self.ready.emit(url)
        except (ValueError, TypeError, KeyError):
            self._fail("Ugyldig svar fra videotjenesten.")
