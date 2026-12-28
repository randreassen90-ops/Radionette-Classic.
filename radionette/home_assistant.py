"""Optional Home Assistant camera client; no network activity until requested.

Live HLS and snapshot fallback are optional. Authentication is held in memory only.
"""
import base64
import json
import re
from urllib.parse import urlsplit

from PySide6.QtCore import QObject, Property, QTimer, QUrl, Signal, Slot
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkProxy, QNetworkRequest, QNetworkReply
from .live_camera import HlsNegotiator
from .stream_proxy import LocalHlsProxy
from .credential_vault import CredentialVault
from .lighting import HomeLighting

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
    cameraSelected = Signal(str)
    rememberChanged = Signal(bool, str)

    def __init__(self, parent=None, vault=None):
        super().__init__(parent)
        self._lighting = HomeLighting(self)
        self._vault = vault if vault is not None else CredentialVault(self)
        self._vault.completed.connect(self._vault_completed)
        self._vault_generation = 0
        self._vault_status = ""
        self._saved_base = ""
        self._vault_base = ""
        self._want_save = False
        self._pending_save_base = ""
        self._proxy = LocalHlsProxy()
        self._live = HlsNegotiator(self)
        self._live.ready.connect(self._stream_ready)
        self._live.failed.connect(self._stream_failed)
        self._video_timeout = QTimer(self)
        self._video_timeout.setSingleShot(True)
        self._video_timeout.timeout.connect(self.videoFailed)
        self._video_retry = QTimer(self)
        self._video_retry.setSingleShot(True)
        self._video_retry.timeout.connect(self._retry_live)
        self._stream_url = ""
        self._stream_state = "idle"
        self._live_enabled = True
        self._camera_page = False
        self._preferred = ""
        self._video_sink = None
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

    @Property(QObject, constant=True)
    def lighting(self): return self._lighting

    @Property(str, notify=changed)
    def vaultStatus(self): return self._vault_status

    @Slot(str)
    def restoreSaved(self, base):
        try:
            base = validate_base_url(base)
        except ValueError:
            self._vault_status = "Lagret adresse er ugyldig."
            self.changed.emit()
            return
        self._saved_base = base
        self._vault_generation += 1
        self._vault_base = base
        self._vault_status = "Henter nøkkel fra systemets nøkkellager …"
        self.changed.emit()
        self._vault.request(self._vault_generation, "load", base)

    @Slot(str)
    def setSavedBase(self, base):
        if base:
            try:
                self._saved_base = validate_base_url(base)
            except ValueError:
                self._saved_base = ""

    @Slot(str, str, bool)
    def connectRemember(self, base, token, remember):
        if self._pending_save_base:
            self._vault_status = "Venter på at nøkkellageret skal bli ferdig."
            self.changed.emit()
            return
        if self._saved_base:
            try:
                candidate = validate_base_url(base)
            except ValueError:
                candidate = ""
            if not remember or candidate != self._saved_base:
                self._vault_status = "Velg «Glem lagret nøkkel» før du endrer eller slutter å lagre den."
                self.changed.emit()
                return
        self.connectTo(base, token)
        self._want_save = bool(remember) and bool(self._token)

    @Slot()
    def forgetCredentials(self):
        base = self._saved_base or self._pending_save_base
        self.disconnectFrom()
        self._pending_save_base = ""
        self._saved_base = base
        self.rememberChanged.emit(False, base)
        self._vault_generation += 1
        if base:
            self._vault_status = "Fjerner lagret nøkkel …"
            self._vault.request(self._vault_generation, "delete", base)
        else:
            self._vault_status = "Ingen lagret nøkkel."
        self.changed.emit()

    def _vault_completed(self, ident, action, success, result):
        if ident != self._vault_generation:
            return
        if action == "load":
            if success and isinstance(result, str) and result:
                base = self._vault_base
                self._vault_status = "Lagret nøkkel hentet."
                self.connectTo(base, result)
            else:
                self._vault_status = "Nøkkellageret er utilgjengelig eller nøkkelen mangler. Koble til manuelt."
                self.changed.emit()
        elif action == "save":
            self._pending_save_base = ""
            if success:
                self._saved_base = self._vault_base
                self.rememberChanged.emit(True, self._saved_base)
                self._vault_status = "Nøkkelen er lagret i systemets nøkkellager."
            else:
                self._vault_status = "Nøkkelen kunne ikke lagres sikkert. Tilkoblingen gjelder bare denne økten."
            self.changed.emit()
        elif action == "delete":
            if success:
                self._saved_base = ""
                self.rememberChanged.emit(False, "")
                self._vault_status = "Lagret nøkkel er fjernet."
            else:
                self._vault_status = "Kunne ikke fjerne nøkkelen fra systemets nøkkellager. Prøv igjen."
            self.changed.emit()

    @Property(str, notify=changed)
    def streamUrl(self): return self._stream_url

    @Property(str, notify=changed)
    def streamState(self): return self._stream_state

    @Property(bool, notify=changed)
    def liveEnabled(self): return self._live_enabled

    @Slot(bool)
    def setLiveEnabled(self, enabled):
        self._live_enabled = bool(enabled)
        if self._view_active:
            self.selectCamera(self._selected)
        self.changed.emit()

    @Slot(str)
    def setPreferredCamera(self, entity):
        self._preferred = entity if _CAMERA.fullmatch(entity) else ""

    @Slot(bool)
    def setCameraPageActive(self, active):
        active = bool(active)
        if active == self._camera_page:
            return
        self._camera_page = active
        if not active:
            self.stopPreview()
        else:
            self._auto_select()

    def _auto_select(self):
        if not self._camera_page or not self._connected or self._selected:
            return
        available = [c for c in self._cameras if c["state"] not in ("unavailable", "unknown")]
        preferred = next((c for c in available if c["id"] == self._preferred), None)
        if preferred:
            self.selectCamera(preferred["id"])
        elif len(available) == 1:
            self.selectCamera(available[0]["id"])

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
        self._want_save = False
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
        # A user-approved save remains valid even if they disconnect mid-write.
        # An in-flight restore, however, must not reconnect after disconnection.
        if not self._pending_save_base:
            self._vault_generation += 1
        self._want_save = False
        self.stopPreview()
        self._lighting.clearSession()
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
        self._preferred = entity
        self.cameraSelected.emit(entity)
        self._view_active = True
        if self._live_enabled:
            self._stream_state = "connecting"
            self._status = "Starter direktevideo …"
            self.changed.emit()
            self._live.start(self._base, self._token, entity)
        else:
            self._stream_state = "snapshot"
            self._status = "Henter kamerabilde …"
            self.changed.emit()
            self._get_image()

    @Slot()
    def stopPreview(self):
        self._timer.stop()
        self._live.stop()
        self._video_timeout.stop()
        self._video_retry.stop()
        self._stream_url = ""
        self._proxy.stop()
        self._stream_state = "idle"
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

    def _stream_ready(self, url):
        if not self._view_active:
            return
        try:
            self._stream_url = self._proxy.start(url)
        except (OSError, ValueError):
            self.videoFailed()
            return
        self._stream_state = "connecting"
        self._preview = ""
        self._status = "Laster direktevideo …"
        self._video_timeout.start(20000)
        self.changed.emit()

    def _stream_failed(self, reason):
        if self._view_active:
            self._fallback_video(retry="avviste videotilgangen" not in reason)

    @Slot(QObject)
    def bindVideoSink(self, sink):
        if self._video_sink is sink:
            return
        if self._video_sink is not None:
            try:
                self._video_sink.videoFrameChanged.disconnect(self._video_frame)
            except (RuntimeError, TypeError):
                pass
        self._video_sink = sink
        if sink is not None:
            sink.videoFrameChanged.connect(self._video_frame)

    def _video_frame(self, frame):
        if frame.isValid():
            self.videoReady()

    @Slot()
    def videoReady(self):
        if self._view_active and self._stream_url and self._stream_state != "video":
            self._video_timeout.stop()
            self._stream_state = "video"
            self._preview = ""
            self._status = "Direktevideo fra Home Assistant"
            self.changed.emit()

    @Slot()
    def videoFailed(self):
        self._fallback_video(retry=True)

    def _fallback_video(self, retry):
        if not self._view_active or self._stream_state == "snapshot":
            return
        self._video_timeout.stop()
        self._live.stop()
        self._stream_url = ""
        self._proxy.stop()
        self._stream_state = "snapshot"
        self._status = "Video utilgjengelig – prøver stillbilder"
        self.changed.emit()
        self._get_image()
        if retry and self._live_enabled:
            self._video_retry.start(60000)

    def _retry_live(self):
        if not self._view_active or not self._live_enabled or not self._selected:
            return
        if self._reply is not None:
            self._video_retry.start(10000)
            return
        self._timer.stop()
        self._stream_state = "connecting"
        self._status = "Prøver direktevideo igjen …"
        self.changed.emit()
        self._live.start(self._base, self._token, self._selected)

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
            self._lighting.clearSession()
            self._video_retry.stop()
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
                self._lighting.setSession(self._base, self._token)
                self._status = "Tilkoblet – velg et kamera" if self._cameras else "Tilkoblet – ingen kameraer funnet"
                if self._want_save:
                    self._want_save = False
                    self._vault_generation += 1
                    self._vault_base = self._base
                    self._pending_save_base = self._base
                    self._vault.request(self._vault_generation, "save", self._base, self._token)
                self._auto_select()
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
