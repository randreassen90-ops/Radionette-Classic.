"""Playback-based amplifier policy, with hardware control explicitly opt-in."""
import time
from PySide6.QtCore import QObject, Property, Signal

IDLE_SECONDS = 600


class NoAmplifierHardware:
    """Default adapter: never opens a GPIO or claims a physical state."""
    available = False


class AmplifierPolicy(QObject):
    changed = Signal()

    def __init__(self, adapter=None, idle_seconds=IDLE_SECONDS, clock=time.monotonic, parent=None):
        super().__init__(parent)
        self.adapter = adapter if adapter is not None else NoAmplifierHardware()
        self.idle_seconds = idle_seconds
        self.clock = clock
        self._requested = False
        self._last_playing = None
        self._error = ""

    @Property(bool, notify=changed)
    def requestedOn(self): return self._requested

    @Property(bool, notify=changed)
    def hardwareAvailable(self): return bool(self.adapter.available)

    @Property(str, notify=changed)
    def status(self):
        if self._error:
            return self._error
        if not self.hardwareAvailable:
            return "Forsterkerstyring er ikke tilkoblet. Automatisk styring er kun simulert."
        return "Forsterker: på forespurt" if self._requested else "Forsterker: hvile forespurt"

    def _request(self, enabled):
        if enabled == self._requested:
            return
        self._requested = enabled
        self._error = ""
        if self.hardwareAvailable:
            try:
                self.adapter.set_enabled(enabled)
            except Exception:
                self._error = "Forsterkerstyringen feilet; fysisk tilstand er ukjent."
        self.changed.emit()

    def update(self, playing, standby=False, now=None):
        now = self.clock() if now is None else now
        if standby:
            self._last_playing = None
            self._request(False)
        elif playing:
            self._last_playing = now
            self._request(True)
        elif self._requested and self._last_playing is not None and now - self._last_playing >= self.idle_seconds:
            self._last_playing = None
            self._request(False)
