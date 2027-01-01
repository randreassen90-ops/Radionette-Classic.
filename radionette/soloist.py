"""Optional control of an already-running local Spotify Soloist process.

No credentials, Spotify audio, or remote endpoint are handled here.
"""
import json
import time
from urllib.parse import urlsplit
from PySide6.QtCore import QObject, Property, Signal, Slot, QUrl
from PySide6.QtWebSockets import QWebSocket


class Soloist(QObject):
    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._socket=QWebSocket()
        self._connected=False
        self._status='Soloist er ikke tilkoblet.'
        self._track=''; self._artist=''; self._playing=False; self._active=False; self._volume=0
        self._album=''; self._cover=''; self._duration=0; self._position=0; self._position_time=time.monotonic(); self._speed=0
        self._socket.connected.connect(self._on_connected)
        self._socket.disconnected.connect(self._on_disconnected)
        self._socket.textMessageReceived.connect(self._on_message)
        self._socket.errorOccurred.connect(self._on_error)

    @Property(bool, notify=changed)
    def connected(self): return self._connected
    @Property(str, notify=changed)
    def status(self): return self._status
    @Property(str, notify=changed)
    def track(self): return self._track
    @Property(str, notify=changed)
    def artist(self): return self._artist
    @Property(bool, notify=changed)
    def playing(self): return self._playing
    @Property(bool, notify=changed)
    def active(self): return self._active
    @Property(int, notify=changed)
    def volume(self): return self._volume
    @property
    def album(self): return self._album
    @property
    def cover(self): return self._cover
    @property
    def duration_text(self):
        seconds = self._duration // 1000
        return f'{seconds // 60}:{seconds % 60:02d}' if seconds else '--:--'
    @property
    def progress(self):
        if not self._duration: return 0.0
        position = self._position + (time.monotonic()-self._position_time)*1000*self._speed
        return max(0., min(1., position/self._duration))

    def _set_position(self, position):
        if not isinstance(position, dict): return
        value, speed, stamp = position.get('position_ms'), position.get('speed'), position.get('timestamp_ms')
        if type(value) not in (int, float) or type(speed) not in (int, float): return
        if not all(__import__('math').isfinite(x) for x in (value, speed)): return
        elapsed = max(0., min(30., time.time()-stamp/1000)) if type(stamp) in (int, float) and __import__('math').isfinite(stamp) else 0.
        self._position=max(0., value+elapsed*1000*speed); self._speed=max(0., min(4., speed)); self._position_time=time.monotonic()

    @Slot()
    def connectLocal(self):
        self._status='Kobler til Soloist på denne maskinen …'; self.changed.emit()
        self._socket.open(QUrl('ws://127.0.0.1:9090'))

    @Slot()
    def disconnectLocal(self):
        self._socket.close()

    def _on_connected(self):
        self._connected=True; self._status='Tilkoblet Soloist. Velg radioen i Spotify-appen.'
        self.changed.emit()

    def _on_disconnected(self):
        self._connected=False; self._playing=False; self._active=False
        self._status='Soloist er ikke tilkoblet.'; self.changed.emit()

    def _on_error(self, *_):
        self._connected=False; self._playing=False; self._active=False
        self._status='Ingen kontakt. Start Soloist med lokal kontroll på port 9090.'; self.changed.emit()

    @Slot(str)
    def command(self, action):
        if self._connected and action in ('play','pause','skip_next','skip_prev','get_state','deactivate'):
            self._socket.sendTextMessage(json.dumps({'type':'command','command':action}))

    @Slot(int)
    def setVolume(self, value):
        if self._connected and type(value) is int and 0 <= value <= 100:
            self._socket.sendTextMessage(json.dumps({'type':'command','command':'set_volume','volume':value}))

    @Slot()
    def toggle(self):
        self.command('pause' if self._playing else 'play')

    def _on_message(self, payload):
        if len(payload)>65536:
            return
        try:
            event=json.loads(payload)
            if not isinstance(event,dict): return
            kind=event.get('type')
            if kind=='auth_state':
                self._active=event.get('is_active') is True
                self._status='Spotify er paret.' if event.get('logged_in') is True else 'Velg radioen i Spotify-appen for å pare.'
            elif kind in ('playback_state','track_changed'):
                if kind=='playback_state':
                    self._playing=event.get('status')=='playing'
                    self._active=event.get('is_active') is True
                    v=event.get('volume'); self._volume=max(0,min(100,int(v))) if type(v) in (int,float) else self._volume
                item=event.get('item') or {}; decorations=item.get('decorations') or {}
                identity=decorations.get('identity') or {}; self._track=str(identity.get('name') or '')[:120]
                parent=(decorations.get('parent') or {}).get('entity') or {}
                self._album=str(((parent.get('decorations') or {}).get('identity') or {}).get('name') or '')[:120]
                playback=decorations.get('playback') or {}
                duration=playback.get('duration_ms'); self._duration=int(duration) if type(duration) in (int, float) and 0 < duration < 86400000 else 0
                self._cover=''
                best_size = -1
                sizes = {'small': 0, 'default': 1, 'large': 2, 'xlarge': 3}
                for image in (decorations.get('visual_identity') or {}).get('cover', []):
                    if not isinstance(image, dict):
                        continue
                    url = image.get('url', '')
                    if not isinstance(url, str):
                        continue
                    parsed = urlsplit(url)
                    size = sizes.get(image.get('size'), -1)
                    if (parsed.scheme == 'https' and parsed.netloc == 'i.scdn.co'
                            and parsed.path.startswith('/image/')
                            and (not self._cover or size > best_size)):
                        self._cover, best_size = url, size
                if kind=='playback_state': self._set_position(event.get('position'))
                else: self._position=0; self._position_time=time.monotonic()
                creators=decorations.get('creators') or []
                names=[]
                for creator in creators[:5]:
                    nested=creator.get('entity',{}).get('decorations',{}).get('identity',{}).get('name','')
                    if isinstance(nested,str) and nested: names.append(nested[:80])
                self._artist=', '.join(names)
            elif kind=='playback_changed':
                self._position=self.progress*self._duration; self._position_time=time.monotonic()
                self._playing=event.get('status')=='playing'; self._speed=1. if self._playing else 0.
            elif kind=='position_sync': self._set_position(event.get('position'))
            elif kind=='volume_changed':
                v=event.get('volume'); self._volume=max(0,min(100,int(v))) if type(v) in (int,float) else self._volume
            elif kind=='device_changed': self._active=event.get('is_active') is True
            elif kind=='error': self._status='Soloist rapporterte en feil. Sjekk den lokale tjenesten.'
            else: return
            self.changed.emit()
        except (ValueError, TypeError, AttributeError, OverflowError):
            return
