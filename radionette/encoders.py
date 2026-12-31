"""Hardware-independent rotary encoder events and configurable routing."""
from dataclasses import dataclass
from typing import Callable
import time

DEFAULT_BINDINGS = {
    "1": {"rotate": "volume", "short": "play_pause", "long": "none"},
    "2": {"rotate": "bass", "short": "reset_bass", "long": "none"},
    "3": {"rotate": "mid", "short": "reset_mid", "long": "none"},
    "4": {"rotate": "treble", "short": "reset_treble", "long": "none"},
    "5": {"rotate": "display", "short": "amplifier", "long": "screen_sleep"},
}

# Older untouched defaults can adopt the new sleep action; custom bindings are preserved.
PREVIOUS_BINDINGS = {key: dict(value) for key, value in DEFAULT_BINDINGS.items()}
PREVIOUS_BINDINGS["5"]["long"] = "none"

LEGACY_BINDINGS = {
    "1": {"rotate": "volume", "short": "none", "long": "none"},
    "2": {"rotate": "bass", "short": "reset_bass", "long": "none"},
    "3": {"rotate": "treble", "short": "reset_treble", "long": "none"},
    "4": {"rotate": "display", "short": "none", "long": "none"},
    "5": {"rotate": "media", "short": "play_pause", "long": "none"},
}

@dataclass(frozen=True)
class EncoderEvent:
    encoder: int
    kind: str
    delta: int = 0

class EncoderRouter:
    """Classifies debounced button edges; physical drivers call the same API."""
    def __init__(self, dispatch: Callable, bindings=None, debounce_ms=35, long_ms=800, sensitivity=1):
        self.dispatch = dispatch
        self.bindings = bindings or DEFAULT_BINDINGS
        self.debounce = debounce_ms / 1000
        self.long = long_ms / 1000
        self.sensitivity = max(1, int(sensitivity))
        self.pressed = {}
        self.last_edge = {}
        self.on_press = None

    def rotate(self, encoder, delta):
        if encoder not in range(1, 6) or not delta:
            return
        action = self.bindings.get(str(encoder), {}).get("rotate", "none")
        if action != "none":
            self.dispatch(action, int(delta) * self.sensitivity)

    def button_edge(self, encoder, down, now=None):
        if encoder not in range(1, 6):
            return
        now = time.monotonic() if now is None else now
        if now - self.last_edge.get(encoder, -1e9) < self.debounce:
            return
        self.last_edge[encoder] = now
        if down:
            if encoder not in self.pressed:
                self.pressed[encoder] = now
        elif encoder in self.pressed:
            duration = now - self.pressed.pop(encoder)
            kind = "long" if duration >= self.long else "short"
            if self.on_press:
                self.on_press(encoder, kind)
            else:
                self.press(encoder, kind)

    def press(self, encoder, kind):
        if encoder not in range(1, 6) or kind not in ("short", "long"):
            return
        action = self.bindings.get(str(encoder), {}).get(kind, "none")
        if action != "none":
            self.dispatch(action, 0)
