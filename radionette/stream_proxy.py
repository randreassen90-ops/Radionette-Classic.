"""Short-lived, loopback-only proxy for Home Assistant HLS media.

The player never receives the upstream capability URL. No request is logged.
"""
import re
import secrets
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

_MAX_BYTES = 16 * 1024 * 1024
_PATH = re.compile(r"^[A-Za-z0-9_./-]+$")
_QUERY = re.compile(r"^[A-Za-z0-9_=&.-]*$")
_URI = re.compile(r'URI="([^"]+)"')

def safe_relative(path):
    parsed = urlsplit(path)
    if parsed.scheme or parsed.netloc or parsed.fragment or parsed.path.startswith("/"):
        return False
    if not parsed.path or not _PATH.fullmatch(parsed.path) or not _QUERY.fullmatch(parsed.query):
        return False
    return all(part != ".." for part in parsed.path.split("/"))

def validate_playlist(data):
    text = data.decode("utf-8-sig")
    if not text.startswith("#EXTM3U"):
        raise ValueError("Invalid playlist")
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        if not line.startswith("#") and not safe_relative(line):
            raise ValueError("Unsafe playlist path")
        matches = _URI.findall(line)
        if len(re.findall(r"URI\s*=", line, re.IGNORECASE)) != len(matches):
            raise ValueError("Malformed playlist URI")
        for uri in matches:
            if not safe_relative(uri):
                raise ValueError("Unsafe playlist URI")
    return data

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class LocalHlsProxy:
    def __init__(self):
        self._server = None
        self._thread = None
        self._active = threading.Event()
        self._slots = threading.BoundedSemaphore(6)

    def start(self, upstream_url):
        self.stop()
        parts=urlsplit(upstream_url)
        if parts.scheme not in ("http","https") or not parts.hostname or parts.username or parts.password or parts.query or parts.fragment:
            raise ValueError("Invalid upstream")
        if parts.scheme == "http" and parts.hostname.lower() not in ("127.0.0.1","::1","localhost"):
            raise ValueError("Insecure upstream")
        if not re.fullmatch(r"/api/hls/[A-Za-z0-9_-]{16,}/(?:master_)?playlist\.m3u8",parts.path):
            raise ValueError("Invalid upstream path")
        origin=parts.scheme+"://"+parts.netloc
        root=origin+parts.path.rsplit("/",1)[0]+"/"
        filename=parts.path.rsplit("/",1)[1]
        capability=secrets.token_urlsafe(24)
        self._active=threading.Event()
        active=self._active
        slots=self._slots
        active.set()

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.1"
            def setup(self):
                super().setup()
                self.connection.settimeout(5)
            def log_message(self, *args):
                pass
            def do_HEAD(self):
                self._serve(True)
            def do_GET(self):
                self._serve(False)
            def _error(self, status):
                try:
                    self.send_response(status)
                    self.send_header("Content-Length","0")
                    self.send_header("Connection","close")
                    self.end_headers()
                except OSError:
                    pass
                self.close_connection=True
            def _serve(self, head):
                if not active.is_set():
                    self._error(503); return
                try:
                    prefix="/"+capability+"/"
                    parsed=urlsplit(self.path)
                    if not parsed.path.startswith(prefix):
                        self._error(404); return
                    relative=parsed.path[len(prefix):]
                    if not safe_relative(relative+("?" + parsed.query if parsed.query else "")):
                        self._error(400); return
                    if self.headers.get("Range") and not re.fullmatch(r"bytes=\d+-\d*",self.headers["Range"]):
                        self._error(400); return
                    headers={}
                    if self.headers.get("Range"):
                        headers["Range"]=self.headers["Range"]
                    opener=build_opener(ProxyHandler({}),NoRedirect())
                    request=Request(root+relative+("?" + parsed.query if parsed.query else ""),headers=headers,method="GET")
                    try:
                        with opener.open(request,timeout=10) as response:
                            data=response.read(_MAX_BYTES+1)
                            code=response.status
                            content_type=response.headers.get("Content-Type","application/octet-stream")
                            content_range=response.headers.get("Content-Range")
                    except (HTTPError,URLError,OSError,ValueError):
                        self._error(502); return
                    if not active.is_set():
                        self._error(503); return
                    if len(data)>_MAX_BYTES:
                        self._error(502); return
                    if relative.endswith(".m3u8"):
                        try:
                            validate_playlist(data)
                        except (ValueError,UnicodeDecodeError):
                            self._error(502); return
                    try:
                        self.send_response(code)
                        self.send_header("Content-Type",content_type)
                        self.send_header("Content-Length",str(len(data)))
                        if content_range:
                            self.send_header("Content-Range",content_range)
                        self.send_header("Cache-Control","no-store")
                        self.send_header("Connection","close")
                        self.end_headers()
                        if not head:
                            self.wfile.write(data)
                    except OSError:
                        pass
                    self.close_connection=True
                finally:
                    self.close_connection=True

        class Server(ThreadingHTTPServer):
            daemon_threads = True
            block_on_close = False
            allow_reuse_address = False
            request_queue_size = 16

            def process_request(self, request, client_address):
                # Bound threads before reading request headers, including idle clients.
                if not slots.acquire(blocking=False):
                    self.shutdown_request(request)
                    return
                try:
                    super().process_request(request, client_address)
                except Exception:
                    slots.release()
                    raise

            def process_request_thread(self, request, client_address):
                try:
                    super().process_request_thread(request, client_address)
                finally:
                    slots.release()

        try:
            self._server=Server(("127.0.0.1",0),Handler)
            self._thread=threading.Thread(target=self._server.serve_forever,kwargs={"poll_interval":.1},daemon=True)
            self._thread.start()
            return "http://127.0.0.1:%d/%s/%s" % (self._server.server_port,capability,filename)
        except Exception:
            active.clear()
            self.stop()
            raise

    def stop(self):
        self._active.clear()
        server,self._server=self._server,None
        thread,self._thread=self._thread,None
        if server is not None:
            server.shutdown()
            server.server_close()
        if thread is not None and thread.is_alive():
            thread.join(timeout=.3)
