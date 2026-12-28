"""Optional Home Assistant camera client; no network activity until requested.

Camera previews are snapshots, not video. Authentication is held in memory only.
"""
import base64
import json
import re
from urllib.parse import urlsplit

from PySide6.QtCore import QObject, Property, QTimer, QUrl, Signal, Slot
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkProxy, QNetworkRequest, QNetworkReply

_CAMERA = re.compile(r"^camera\.[a-z0-9_]+$")
_MAX_STATES = 2 * 1024 * 1024
_MAX_IMAGE = 5 * 1024 * 1024

def validate_base_url(url):
    parts = urlsplit(url.strip())
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise ValueError("Bruk en gyldig http- eller https-adresse.")
    if parts.username or parts.password or parts.query or parts.fragment or parts.path not in ("", "/"):
        raise ValueError("Adressen må ikke inneholde passord, sti eller spørring.")
    try:
        port = parts.port
    except ValueError as exc:
        raise ValueError("Ugyldig portnummer.") from exc
    if parts.scheme == "http" and parts.hostname.lower() not in ("127.0.0.1", "::1", "localhost"):
        raise ValueError("Bruk HTTPS utenfor denne maskinen.")
    host = "[" + parts.hostname + "]" if ":" in parts.hostname else parts.hostname
    return parts.scheme + "://" + host + (":" + str(port) if port else "")

def parse_cameras(raw):
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("Uventet svar fra Home Assistant.")
    result = []
    for item in data:
        if not isinstance(item, dict):
            continue
        entity = item.get("entity_id", "")
        if not isinstance(entity, str) or not _CAMERA.fullmatch(entity):
            continue
        attrs = item.get("attributes") or {}
        name = attrs.get("friendly_name", entity) if isinstance(attrs, dict) else entity
        result.append({"id": entity, "name": str(name)[:120], "state": str(item.get("state", "unknown"))[:40]})
    return sorted(result, key=lambda x: x["name"].casefold())

class HomeAssistant(QObject):
    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._manager = QNetworkAccessManager(self)
        self._manager.setProxy(QNetworkProxy(QNetworkProxy.ProxyType.NoProxy))
        self._timer = QTimer(self)
        self._timer.setInterval(5000)
        self._timer.timeout.connect(self._get_image)
        self._reconnect = QTimer(self)
        self._reconnect.setSingleShot(True)
        self._reconnect.setInterval(30000)
        self._reconnect.timeout.connect(self.refresh)
        self._token = ""
        self._base = ""
        self._cameras = []
        self._selected = ""
        self._preview = ""
        self._status = "Ikke tilkoblet"
        self._connected = False
        self._view_active = False
        self._reply = None
        self._timeout = QTimer(self)
        self._timeout.setSingleShot(True)
        self._timeout.timeout.connect(self._abort_timeout)
        self._timed_out = False
        self._buffer = bytearray()
        self._too_large = False

    @Property(bool, notify=changed)
    def configured(self): return bool(self._token)

    @Property(bool, notify=changed)
    def connected(self): return self._connected

    @Property(str, notify=changed)
    def status(self): return self._status

    @Property("QVariantList", notify=changed)
    def cameras(self): return self._cameras

    @Property(str, notify=changed)
    def preview(self): return self._preview

    @Property(str, notify=changed)
    def selected(self): return self._selected

    @Slot(str, str)
    def connectTo(self, base, token):
        self.disconnectFrom()
        try:
            self._base = validate_base_url(base)
            if not token.strip() or any(c in token for c in "\r\n"):
                raise ValueError("Oppgi en gyldig Home Assistant-nøkkel.")
        except ValueError as exc:
            self._status = str(exc)
            self.changed.emit()
            return
        self._token = token.strip()
        self._status = "Kobler til …"
        self.changed.emit()
        self._request("/api/states", "states")

    @Slot()
    def disconnectFrom(self):
        self.stopPreview()
        if self._reply is not None:
            reply, self._reply = self._reply, None
            reply.abort()
            reply.deleteLater()
        self._timeout.stop()
        self._reconnect.stop()
        self._token = self._base = self._selected = self._preview = ""
        self._cameras = []
        self._connected = False
        self._status = "Ikke tilkoblet"
        self.changed.emit()

    @Slot()
    def refresh(self):
        if self._token and self._reply is None:
            self._request("/api/states", "states")

    @Slot(str)
    def selectCamera(self, entity):
        if not self._connected or not any(c["id"] == entity for c in self._cameras):
            return
        self.stopPreview()
        self._selected = entity
        self._view_active = True
        self._status = "Henter kamerabilde …"
        self.changed.emit()
        self._get_image()

    @Slot()
    def stopPreview(self):
        self._timer.stop()
        self._view_active = False
        self._selected = ""
        self._preview = ""
        self._buffer = bytearray()
        if self._reply is not None and self._reply.property("kind") == "image":
            reply, self._reply = self._reply, None
            reply.abort()
            reply.deleteLater()
            self._timeout.stop()
        self.changed.emit()

    def _get_image(self):
        if self._view_active and self._selected and self._reply is None:
            self._request("/api/camera_proxy/" + self._selected, "image")

    def _abort_timeout(self):
        if self._reply is not None:
            self._timed_out = True
            self._reply.abort()

    def _request(self, path, kind):
        request = QNetworkRequest(QUrl(self._base + path))
        request.setRawHeader(b"Authorization", ("Bearer " + self._token).encode("utf-8"))
        request.setRawHeader(b"Accept", b"application/json" if kind == "states" else b"image/jpeg,image/png")
        request.setAttribute(QNetworkRequest.Attribute.RedirectPolicyAttribute, QNetworkRequest.RedirectPolicy.ManualRedirectPolicy)
        self._buffer = bytearray()
        self._too_large = False
        self._timed_out = False
        reply = self._manager.get(request)
        reply.setProperty("kind", kind)
        reply.setReadBufferSize(256 * 1024)
        self._reply = reply
        reply.readyRead.connect(lambda: self._read(reply))
        reply.finished.connect(lambda: self._finished(reply))
        self._timeout.start(10000)

    def _read(self, reply):
        if reply is not self._reply:
            return
        self._buffer.extend(bytes(reply.readAll()))
        limit = _MAX_IMAGE if reply.property("kind") == "image" else _MAX_STATES
        if len(self._buffer) > limit:
            self._too_large = True
            reply.abort()

    def _finished(self, reply):
        if reply is not self._reply:
            return
        self._read(reply)
        self._timeout.stop()
        self._reply = None
        kind = reply.property("kind")
        http = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
        error = reply.error()
        reply.deleteLater()
        if kind == "image" and (self._too_large or self._timed_out or error != QNetworkReply.NetworkError.NoError or http != 200):
            self._preview = ""
        if self._too_large:
            self._status = "Svaret er for stort."
        elif self._timed_out:
            self._status = "Tilkoblingen tok for lang tid."
        elif http in (401, 403):
            self._status = "Tilgang ble avslått. Kontroller nøkkelen."
            self._connected = False
        elif http and 300 <= int(http) < 400:
            self._status = "Omdirigering er ikke tillatt."
            self._connected = False
        elif error != QNetworkReply.NetworkError.NoError or http != 200:
            self._status = "Home Assistant eller kameraet er utilgjengelig."
            if kind == "states":
                self._connected = False
        elif kind == "states":
            try:
                self._cameras = parse_cameras(bytes(self._buffer))
                self._connected = True
                self._status = "Tilkoblet – velg et kamera" if self._cameras else "Tilkoblet – ingen kameraer funnet"
            except (ValueError, UnicodeDecodeError):
                self._connected = False
                self._status = "Ugyldig svar fra Home Assistant."
        elif self._view_active:
            content_type = bytes(reply.rawHeader("Content-Type")).decode("ascii", "ignore").split(";")[0].lower()
            if content_type not in ("image/jpeg", "image/png", "image/webp"):
                self._preview = ""
                self._status = "Kameraet returnerte ikke et støttet bilde."
            else:
                self._preview = "data:" + content_type + ";base64," + base64.b64encode(self._buffer).decode("ascii")
                self._status = "Oppdatert stillbilde fra Home Assistant"
        if kind == "image" and self._view_active and http not in (401, 403):
            self._timer.start()
        if kind == "states" and not self._connected and self._token and http not in (401, 403) and not (http and 300 <= int(http) < 400):
            self._reconnect.start()
        self.changed.emit()
