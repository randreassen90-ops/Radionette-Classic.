"""Optional Home Assistant light/scene controller.

All network operations are asynchronous. Only explicitly selected, discovered
entities can receive actions. No action is sent during discovery or navigation.
"""
import json
import math
import re

from PySide6.QtCore import QObject, Property, QTimer, QUrl, Signal, Slot
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkProxy, QNetworkReply, QNetworkRequest

_ENTITY = re.compile(r"^(light|scene)\.[a-z0-9_]+$")
_SENSOR = re.compile(r"^(sensor|binary_sensor)\.[a-z0-9_]+$")
_MAX_RESPONSE = 2 * 1024 * 1024

def _number(value, fallback):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        return fallback
    return value

def parse_entities(raw):
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("Invalid states")
    lights, scenes = [], []
    for item in data:
        if not isinstance(item, dict):
            continue
        entity = item.get("entity_id")
        if not isinstance(entity, str) or not _ENTITY.fullmatch(entity):
            continue
        attrs = item.get("attributes")
        if not isinstance(attrs, dict):
            attrs = {}
        state = str(item.get("state", "unknown"))
        entry = {"id": entity, "name": str(attrs.get("friendly_name") or entity)[:120],
                 "state": state, "available": state not in ("unknown", "unavailable")}
        if entity.startswith("scene."):
            # Scene state is commonly unknown until it is first activated.
            entry["available"] = state != "unavailable"
            scenes.append(entry)
            continue
        modes = attrs.get("supported_color_modes")
        modes = set(m for m in modes if isinstance(m, str)) if isinstance(modes, list) else set()
        hs = attrs.get("hs_color")
        if not isinstance(hs, (list, tuple)) or len(hs) != 2:
            hs = (0, 100)
        minimum = int(_number(attrs.get("min_color_temp_kelvin"), 0))
        maximum = int(_number(attrs.get("max_color_temp_kelvin"), 0))
        if not minimum or not maximum:
            min_mired = _number(attrs.get("min_mireds"), 0)
            max_mired = _number(attrs.get("max_mireds"), 0)
            if min_mired > 0 and max_mired >= min_mired:
                minimum, maximum = round(1000000 / max_mired), round(1000000 / min_mired)
        valid_range = 1000 <= minimum <= maximum <= 40000
        entry.update({
            "on": state == "on",
            "brightness": max(0, min(100, round(_number(attrs.get("brightness"), 0) * 100 / 255))),
            "can_dim": bool(modes - {"onoff"}),
            "can_color": bool(modes & {"hs", "rgb", "rgbw", "rgbww", "xy"}),
            "can_temp": "color_temp" in modes and valid_range,
            "min_kelvin": minimum if valid_range else 2000,
            "max_kelvin": maximum if valid_range else 6500,
            "kelvin": int(_number(attrs.get("color_temp_kelvin"), minimum if valid_range else 2700)),
            "hue": max(0, min(360, _number(hs[0], 0))),
            "saturation": max(0, min(100, _number(hs[1], 100))),
        })
        lights.append(entry)
    key = lambda e: (e["name"].casefold(), e["id"])
    return sorted(lights, key=key), sorted(scenes, key=key)

def parse_sensors(raw):
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("Invalid states")
    result = []
    for item in data:
        if not isinstance(item, dict):
            continue
        entity = item.get("entity_id")
        if not isinstance(entity, str) or not _SENSOR.fullmatch(entity):
            continue
        attrs = item.get("attributes") if isinstance(item.get("attributes"), dict) else {}
        state = str(item.get("state", "unknown"))[:80]
        result.append({"id": entity, "name": str(attrs.get("friendly_name") or entity)[:120],
                       "state": state, "unit": str(attrs.get("unit_of_measurement") or "")[:24],
                       "device_class": str(attrs.get("device_class") or "")[:40],
                       "available": state.lower() not in ("unknown", "unavailable", "none", ""),
                       "updated": str(item.get("last_updated") or "")[:40]})
    return sorted(result, key=lambda e: (e["name"].casefold(), e["id"]))

def parse_weather(raw):
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("Invalid states")
    result=[]
    for item in data:
        if not isinstance(item, dict): continue
        ident=item.get("entity_id")
        if not isinstance(ident,str) or not re.fullmatch(r"weather\.[a-z0-9_]+",ident): continue
        attrs=item.get("attributes") if isinstance(item.get("attributes"),dict) else {}
        state=str(item.get("state") or "unknown")[:80]
        result.append({"id":ident,"name":str(attrs.get("friendly_name") or ident)[:120],
            "condition":state,"available":state.lower() not in ("unknown","unavailable","none",""),
            "temperature":_number(attrs.get("temperature"),None),"temperature_unit":str(attrs.get("temperature_unit") or "")[:12],
            "wind_speed":_number(attrs.get("wind_speed"),None),"wind_speed_unit":str(attrs.get("wind_speed_unit") or "")[:12],
            "pressure":_number(attrs.get("pressure"),None),"pressure_unit":str(attrs.get("pressure_unit") or "")[:12],
            "updated":str(item.get("last_updated") or "")[:40]})
    return sorted(result,key=lambda item:(item["name"].casefold(),item["id"]))


def parse_climates(raw):
    """Expose only reported capabilities; discovery never controls a device."""
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("Invalid states")
    result = []
    def options(value):
        return list(dict.fromkeys(v for v in value if isinstance(v, str) and 0 < len(v) <= 80))[:80] if isinstance(value, list) else []
    for item in data:
        if not isinstance(item, dict):
            continue
        ident = item.get("entity_id")
        if not isinstance(ident, str) or not re.fullmatch(r"climate\.[a-z0-9_]+", ident):
            continue
        attrs = item.get("attributes") if isinstance(item.get("attributes"), dict) else {}
        state = str(item.get("state") or "unknown")[:80]
        minimum, maximum = _number(attrs.get("min_temp"), None), _number(attrs.get("max_temp"), None)
        target = _number(attrs.get("temperature"), None)
        step = _number(attrs.get("target_temp_step"), 0.5)
        if not 0 < step <= 10:
            step = 0.5
        valid_range = minimum is not None and maximum is not None and minimum < maximum and maximum - minimum <= 200
        result.append({"id": ident, "name": str(attrs.get("friendly_name") or ident)[:120],
            "state": state, "available": state.lower() not in ("unknown", "unavailable", "none", ""),
            "current": _number(attrs.get("current_temperature"), None), "target": target,
            "unit": str(attrs.get("temperature_unit") or "")[:12],
            "can_temperature": bool(valid_range and target is not None and int(_number(attrs.get("supported_features"), 0)) & 1),
            "min": minimum if valid_range else 0, "max": maximum if valid_range else 0, "step": step,
            "modes": options(attrs.get("hvac_modes")), "fan_modes": options(attrs.get("fan_modes")),
            "fan": str(attrs.get("fan_mode") or "")[:80],
            "swing_modes": options(attrs.get("swing_modes")), "swing": str(attrs.get("swing_mode") or "")[:80],
            "swing_horizontal_modes": options(attrs.get("swing_horizontal_modes")),
            "swing_horizontal": str(attrs.get("swing_horizontal_mode") or "")[:80],
            "updated": str(item.get("last_updated") or "")[:40]})
    return sorted(result, key=lambda e: (e["name"].casefold(), e["id"]))

class HomeLighting(QObject):
    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._network = QNetworkAccessManager(self)
        self._network.setProxy(QNetworkProxy(QNetworkProxy.ProxyType.NoProxy))
        self._timer = QTimer(self)
        self._timer.setInterval(5000)
        self._timer.timeout.connect(self.refresh)
        self._base = self._token = ""
        self._active = self._online = self._busy = False
        self._lights, self._scenes = [], []
        self._sensors = []
        self._weather = []
        self._climates, self._climate_selected = [], ""
        self._selected = ""
        self._status = "Home Assistant er ikke tilkoblet."
        self._pending = {}
        self._refresh_pending = False

    @Property("QVariantList", notify=changed)
    def lights(self): return self._lights

    @Property("QVariantList", notify=changed)
    def scenes(self): return self._scenes

    @Property("QVariantList", notify=changed)
    def sensors(self): return self._sensors

    @Property("QVariantList", notify=changed)
    def weather(self): return self._weather

    @Property("QVariantList", notify=changed)
    def climates(self): return self._climates

    @Property("QVariantMap", notify=changed)
    def selectedClimate(self):
        return next((dict(x) for x in self._climates if x["id"] == self._climate_selected), {})

    @Property("QVariantMap", notify=changed)
    def selected(self):
        return next((dict(x) for x in self._lights if x["id"] == self._selected), {})

    @Property(str, notify=changed)
    def status(self): return self._status

    @Property(bool, notify=changed)
    def online(self): return self._online

    @Property(bool, notify=changed)
    def busy(self): return self._busy

    def setSession(self, base, token):
        if self._base == base and self._token == token:
            return
        self.clearSession()
        self._base, self._token = base, token
        self._status = "Henter lys og scener …"
        if self._active:
            self.refresh()
            self._timer.start()
        self.changed.emit()

    def clearSession(self):
        self._timer.stop()
        self._base = self._token = ""
        self._online = self._busy = False
        self._lights, self._scenes, self._sensors, self._selected = [], [], [], ""
        self._weather = []
        self._climates, self._climate_selected = [], ""
        self._status = "Home Assistant er ikke tilkoblet."
        self._refresh_pending = False
        pending, self._pending = self._pending, {}
        for reply, state in pending.items():
            state["timer"].stop()
            reply.abort()
            reply.deleteLater()
        self.changed.emit()

    @Slot(bool)
    def setActive(self, active):
        active = bool(active)
        if active == self._active:
            return
        self._active = active
        if active and self._token:
            self._online = False
            self.refresh()
            self._timer.start()
        else:
            self._timer.stop()
        self.changed.emit()

    @Slot()
    def refresh(self):
        if not self._active or not self._token:
            return
        if any(p["kind"] == "states" for p in self._pending.values()):
            self._refresh_pending = True
            return
        self._send("states", "/api/states", None)

    @Slot(str)
    def selectLight(self, entity):
        if any(light["id"] == entity for light in self._lights):
            self._selected = entity
            self.changed.emit()

    def _can_act(self, entity, kind):
        if not self._active or not self._online or self._busy:
            return None
        collection = self._lights if kind == "light" else self._scenes
        return next((item for item in collection if item["id"] == entity and item["available"]), None)

    def _action(self, domain, service, entity, extra=None):
        if not self._can_act(entity, domain):
            return
        body = {"entity_id": entity}
        body.update(extra or {})
        self._busy = True
        self._status = "Sender kommando …"
        self.changed.emit()
        self._send("action", "/api/services/" + domain + "/" + service, body)

    @Slot(str, bool)
    def power(self, entity, on):
        self._action("light", "turn_on" if on else "turn_off", entity)

    @Slot(str, int)
    def brightness(self, entity, percent):
        light = self._can_act(entity, "light")
        if light and light["can_dim"] and 1 <= percent <= 100:
            self._action("light", "turn_on", entity, {"brightness_pct": percent})

    @Slot(str, int)
    def temperature(self, entity, kelvin):
        light = self._can_act(entity, "light")
        if light and light["can_temp"] and light["min_kelvin"] <= kelvin <= light["max_kelvin"]:
            self._action("light", "turn_on", entity, {"color_temp_kelvin": kelvin})

    @Slot(str, int, int)
    def color(self, entity, hue, saturation):
        light = self._can_act(entity, "light")
        if light and light["can_color"] and 0 <= hue <= 360 and 0 <= saturation <= 100:
            self._action("light", "turn_on", entity, {"hs_color": [hue, saturation]})

    @Slot(str)
    def activateScene(self, entity):
        self._action("scene", "turn_on", entity)

    @Slot(str)
    def selectClimate(self, entity):
        if any(item["id"] == entity for item in self._climates):
            self._climate_selected = entity
            self.changed.emit()

    def _climate(self, entity):
        if not self._active or not self._online or self._busy or entity != self._climate_selected:
            return None
        return next((item for item in self._climates if item["id"] == entity and item["available"]), None)

    def _climate_action(self, entity, service, values):
        self._busy = True
        self._status = "Sender kommando …"
        self.changed.emit()
        self._send("action", "/api/services/climate/" + service, {"entity_id": entity, **values})

    @Slot(str, float)
    def climateTemperature(self, entity, value):
        climate = self._climate(entity)
        if not climate or not climate["can_temperature"] or not math.isfinite(value):
            return
        steps = (value - climate["min"]) / climate["step"]
        if climate["min"] <= value <= climate["max"] and abs(steps - round(steps)) < 1e-6:
            self._climate_action(entity, "set_temperature", {"temperature": value})

    @Slot(str, str, str)
    def climateOption(self, entity, kind, value):
        climate = self._climate(entity)
        if not climate:
            return
        options = {"mode": ("modes", "set_hvac_mode", "hvac_mode"),
                   "fan": ("fan_modes", "set_fan_mode", "fan_mode"),
                   "swing": ("swing_modes", "set_swing_mode", "swing_mode"),
                   "horizontal": ("swing_horizontal_modes", "set_swing_horizontal_mode", "swing_horizontal_mode")}
        spec = options.get(kind)
        if spec and value in climate[spec[0]]:
            self._climate_action(entity, spec[1], {spec[2]: value})

    def _send(self, kind, path, body):
        request = QNetworkRequest(QUrl(self._base + path))
        request.setRawHeader(b"Authorization", ("Bearer " + self._token).encode("utf-8"))
        request.setRawHeader(b"Accept", b"application/json")
        request.setAttribute(QNetworkRequest.Attribute.RedirectPolicyAttribute, QNetworkRequest.RedirectPolicy.ManualRedirectPolicy)
        if body is None:
            reply = self._network.get(request)
        else:
            request.setHeader(QNetworkRequest.KnownHeaders.ContentTypeHeader, "application/json")
            reply = self._network.post(request, json.dumps(body).encode("utf-8"))
        reply.setReadBufferSize(256 * 1024)
        timer = QTimer(reply)
        timer.setSingleShot(True)
        state = {"kind": kind, "buffer": bytearray(), "timer": timer, "expired": False, "oversize": False}
        self._pending[reply] = state
        def timeout():
            state["expired"] = True
            reply.abort()
        timer.timeout.connect(timeout)
        reply.readyRead.connect(lambda:self._read(reply))
        reply.finished.connect(lambda:self._finish(reply))
        timer.start(10000)

    def _read(self, reply):
        state = self._pending.get(reply)
        if state is None or state["oversize"]:
            return
        state["buffer"].extend(bytes(reply.readAll()))
        if len(state["buffer"]) > _MAX_RESPONSE:
            state["oversize"] = True
            reply.abort()

    def _finish(self, reply):
        state = self._pending.get(reply)
        if state is None:
            return
        self._read(reply)
        if reply not in self._pending:
            return
        self._pending.pop(reply)
        state["timer"].stop()
        code = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
        error = reply.error()
        reply.deleteLater()
        kind = state["kind"]
        if kind == "action":
            self._busy = False
        if state["expired"] or state["oversize"] or error != QNetworkReply.NetworkError.NoError or code != 200:
            self._online = False
            if code in (401, 403):
                self._status = "Tilgang avslått. Kontroller Home Assistant-nøkkelen."
                self._timer.stop()
            elif code and 300 <= int(code) < 400:
                self._status = "Omdirigering ble avvist."
                self._timer.stop()
            else:
                self._status = "Home Assistant-data utilgjengelig. Kontroller tilkoblingen."
        elif kind == "states":
            try:
                raw = bytes(state["buffer"])
                self._lights, self._scenes = parse_entities(raw)
                self._sensors = parse_sensors(raw)
                self._weather = parse_weather(raw)
                self._climates = parse_climates(raw)
                if self._climate_selected and not any(x["id"] == self._climate_selected for x in self._climates):
                    self._climate_selected = ""
                if self._selected and not any(x["id"] == self._selected for x in self._lights):
                    self._selected = ""
                self._online = True
                self._status = "Oppdatert fra Home Assistant"
            except (ValueError, UnicodeDecodeError, OverflowError):
                self._online = False
                self._status = "Ugyldige data fra Home Assistant."
        else:
            # Do not assume a command succeeded on the device until state is re-read.
            self._status = "Kommando sendt – oppdaterer status …"
            self.refresh()
        if kind == "states" and self._refresh_pending:
            self._refresh_pending = False
            QTimer.singleShot(0, self.refresh)
        self.changed.emit()
