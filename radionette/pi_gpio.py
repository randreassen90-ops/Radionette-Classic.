"""Opt-in Raspberry Pi 5 encoder inputs; no GPIO is opened on import."""
import json
import re
import time
from pathlib import Path
from threading import RLock

from .hardware import EncoderAdapter

RESERVED = {0, 1, 2, 3, 18, 19, 20, 21}  # ID/I2C and the planned single-lane I2S interface

def load_config(path):
    with Path(path).open(encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or set(data) != {"encoders"}:
        raise ValueError("Konfigurasjonen må inneholde bare 'encoders'.")
    items = data["encoders"]
    if not isinstance(items, list) or len(items) != 5:
        raise ValueError("Nøyaktig fem encodere må konfigureres.")
    used, ids, result = set(), set(), []
    for item in items:
        if not isinstance(item, dict) or set(item) != {"id", "pin_a", "pin_b", "button_pin", "reverse", "steps_per_event"}:
            raise ValueError("Hver encoder må ha id, pin_a, pin_b, button_pin, reverse og steps_per_event.")
        number = item["id"]
        if type(number) is not int or number not in range(1, 6) or number in ids:
            raise ValueError("Encoder-ID må være unik og mellom 1 og 5.")
        ids.add(number)
        for key in ("pin_a", "pin_b", "button_pin"):
            pin = item[key]
            if type(pin) is not int or pin not in range(4, 28) or pin in RESERVED or pin in used:
                raise ValueError(f"Ugyldig, reservert eller duplisert BCM-pin: {pin}")
            used.add(pin)
        if type(item["reverse"]) is not bool or type(item["steps_per_event"]) is not int or not 1 <= item["steps_per_event"] <= 8:
            raise ValueError("reverse må være true/false og steps_per_event 1-8.")
        result.append(dict(item))
    return sorted(result, key=lambda item: item["id"])

def find_rp1_chip(root=Path("/sys/bus/gpio/devices")):
    """Resolve the character-device index via RP1's device-tree compatibility."""
    found = []
    for path in Path(root).glob("gpiochip*"):
        try:
            compatible = (path / "of_node" / "compatible").read_bytes().split(b"\0")
        except OSError:
            continue
        match = re.fullmatch(r"gpiochip(\d+)", path.name)
        if match and b"raspberrypi,rp1-gpio" in compatible:
            found.append(int(match.group(1)))
    if len(found) != 1:
        raise RuntimeError("Fant ikke entydig RP1-gpiochip. Kontroller Raspberry Pi 5 og GPIO-rettigheter.")
    return found[0]

class PiEncoderAdapter(EncoderAdapter):
    """GPIO Zero owns quadrature decoding; callbacks must marshal to the GUI thread."""
    def __init__(self, configs, on_rotate, on_button, *, backend=None, clock=time.monotonic):
        self.configs, self.on_rotate, self.on_button = configs, on_rotate, on_button
        self.backend, self.clock = backend, clock
        self.devices, self.factory = [], None
        self.lock, self.active = RLock(), False
        self.accum = {c["id"]: 0 for c in configs}

    def start(self):
        if self.active or self.devices:
            raise RuntimeError("GPIO-adapteren er allerede startet.")
        try:
            if self.backend is None:
                from gpiozero import Button, RotaryEncoder
                from gpiozero.pins.lgpio import LGPIOFactory
                self.factory = LGPIOFactory(chip=find_rp1_chip())
                rotary, button = RotaryEncoder, Button
            else:
                rotary, button, self.factory = self.backend
            for c in self.configs:
                encoder = rotary(c["pin_a"], c["pin_b"], max_steps=0, pin_factory=self.factory)
                self.devices.append(encoder)
                switch = button(c["button_pin"], pull_up=True, bounce_time=0.035, pin_factory=self.factory)
                self.devices.append(switch)
                def rotate_callback(config, direction):
                    return lambda: self._rotated(config, direction)
                def button_callback(number, down):
                    return lambda: self._button(number, down)
                encoder.when_rotated_clockwise = rotate_callback(c, 1)
                encoder.when_rotated_counter_clockwise = rotate_callback(c, -1)
                switch.when_pressed = button_callback(c["id"], True)
                switch.when_released = button_callback(c["id"], False)
            with self.lock:
                self.active = True
        except Exception as exc:
            self.close()
            raise RuntimeError(f"Kunne ikke åpne GPIO-inngangene: {exc}") from exc

    def _rotated(self, c, direction):
        with self.lock:
            if not self.active:
                return
            if c["reverse"]:
                direction = -direction
            old = self.accum[c["id"]]
            count = (old if old * direction > 0 else 0) + direction
            if abs(count) >= c["steps_per_event"]:
                self.accum[c["id"]] = 0
                self.on_rotate(c["id"], direction)
            else:
                self.accum[c["id"]] = count

    def _button(self, number, down):
        with self.lock:
            if self.active:
                self.on_button(number, down, self.clock())

    def close(self):
        with self.lock:
            self.active = False
        for device in reversed(self.devices):
            device.close()
        self.devices.clear()
        if self.factory is not None and self.backend is None:
            self.factory.close()
        self.factory = None
        self.accum = {c["id"]: 0 for c in self.configs}
