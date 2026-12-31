"""Opt-in HTTPS remote control. Radio access is always dispatched to the Qt thread."""
import hmac
import json
import ssl
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from PySide6.QtCore import QObject, Signal, Slot, Qt

from .model import RADIO_STATIONS


class RemoteBridge(QObject):
    requested = Signal(object)

    def __init__(self, radio):
        super().__init__(radio)
        self.radio = radio
        self.requested.connect(self._handle, Qt.ConnectionType.QueuedConnection)

    @Slot(object)
    def _handle(self, request):
        with request["lock"]:
            if request["cancelled"]:
                return
            try:
                request["result"] = self.execute(request["action"], request.get("value"))
            except (ValueError, TypeError):
                request["error"] = True
            finally:
                request["event"].set()

    def execute(self, action, value=None):
        radio = self.radio
        if action == "volume":
            if type(value) is not int or not 0 <= value <= 100:
                raise ValueError("invalid volume")
            if radio.screenSleeping:
                radio.wakeScreen()
            else:
                radio.activity()
                radio.setValue("volume", value)
        elif action == "station":
            if type(value) is not int or not 0 <= value < len(radio.state["radio_favorites"]):
                raise ValueError("invalid station")
            # The first remote command wakes the radio without changing stations.
            if radio.screenSleeping:
                radio.wakeScreen()
            else:
                radio.activity()
                radio.select_radio_station(value - radio.state["radio_station"])
        elif action == "toggle":
            if radio.screenSleeping:
                radio.wakeScreen()
            else:
                radio.activity()
                if radio.audio:
                    radio.toggleAudio()
                elif radio.prepare_radio():
                    radio.audio.toggle()
        elif action != "state":
            raise ValueError("unknown action")
        state = radio.stateMap
        return {
            "volume": state["volume"],
            "playing": state["playing"] if state["audioActive"] else False,
            "audioActive": state["audioActive"],
            "audioAvailable": state["audioAvailable"],
            "audioStatus": state["audioStatus"] if state["audioActive"] else "Ingen aktiv lydkilde",
            "radioActive": state["radioActive"],
            "station": state["radio_station"],
            "stations": [s["name"] for s in state["radioStations"]],
            "title": state["trackInfo"][0] if state["audioActive"] else "",
        }

    def dispatch(self, action, value=None):
        request = {"action": action, "value": value, "event": threading.Event(),
                   "lock": threading.Lock(), "cancelled": False}
        self.requested.emit(request)
        if not request["event"].wait(5):
            with request["lock"]:
                request["cancelled"] = True
            if not request["event"].is_set():
                raise TimeoutError()
        if request.get("error"):
            raise ValueError()
        return request["result"]


class RemoteServer:
    def __init__(self, radio, address, port, cert, key, token):
        if len(token) < 32 or not token.isascii() or any(c.isspace() for c in token):
            raise ValueError("Tilgangsnøkkelen må være minst 32 ASCII-tegn uten mellomrom.")
        self.bridge = RemoteBridge(radio)
        bridge = self.bridge

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"

            def log_message(self, *_):
                pass

            def reply(self, code, data):
                body = json.dumps(data, ensure_ascii=False).encode("utf-8")
                self.send_response(code)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.send_header("Connection", "close")
                self.end_headers()
                self.wfile.write(body)
                self.close_connection = True

            def handle_one_request(self):
                self.connection.settimeout(5)
                super().handle_one_request()

            def process(self):
                supplied = self.headers.get("Authorization", "")
                if not hmac.compare_digest(supplied.encode("utf-8"), ("Bearer " + token).encode("ascii")):
                    return self.reply(401, {"error": "unauthorized"})
                if self.path == "/v1/state" and self.command == "GET":
                    action, value = "state", None
                elif self.path == "/v1/command" and self.command == "POST":
                    try:
                        size = int(self.headers.get("Content-Length", "-1"))
                        if not 0 < size <= 1024 or self.headers.get("Transfer-Encoding"):
                            raise ValueError()
                        body = json.loads(self.rfile.read(size))
                        if not isinstance(body, dict) or set(body) - {"action", "value"}:
                            raise ValueError()
                        action, value = body.get("action"), body.get("value")
                        if action not in ("volume", "station", "toggle"):
                            raise ValueError()
                    except (ValueError, UnicodeDecodeError):
                        return self.reply(400, {"error": "invalid request"})
                else:
                    return self.reply(404, {"error": "not found"})
                try:
                    return self.reply(200, bridge.dispatch(action, value))
                except ValueError:
                    return self.reply(400, {"error": "invalid command"})
                except TimeoutError:
                    return self.reply(503, {"error": "radio unavailable"})

            do_GET = process
            do_POST = process

        class Server(ThreadingHTTPServer):
            daemon_threads = True
            allow_reuse_address = True

            def get_request(self):
                sock, address = super().get_request()
                sock.settimeout(5)
                try:
                    return context.wrap_socket(sock, server_side=True), address
                except Exception:
                    sock.close()
                    raise

        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.minimum_version = ssl.TLSVersion.TLSv1_2
        context.load_cert_chain(cert, key)
        self.server = Server((address, port), Handler)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)

    @property
    def port(self):
        return self.server.server_port

    def start(self):
        self.thread.start()

    def close(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=6)
