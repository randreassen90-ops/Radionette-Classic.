"""Simulation and persistence, independent of Qt and physical hardware."""
import json
import math
import re
import sqlite3
from copy import deepcopy
from datetime import datetime
from zoneinfo import ZoneInfo

import numpy as np

MODES = ("Clock", "Spectrum", "Now playing", None, "VU meters", None, "System", "Weather", "Smart home", "Equalizer")
# Keep saved screen IDs stable; slots 3 and 5 were the radio-scale and battery screens.
MODE_IDS = tuple(i for i, name in enumerate(MODES) if name is not None)
TRACKS = (("Nordlys", "SENJA", "Northern Lights"), ("Hav og Himmel", "SENJA", "Coastal sketches"), ("Midnight Sun", "SENJA", "Northern Lights"))
DEFAULTS = dict(mode=0, volume=55, bass=0, treble=0, light=55, temperature=42, connected=False, playing=True, bands=48, track=0, enabled_modes=list(MODE_IDS), brightness=100, night_mode=False, auto_brightness=False, location="Silsand", language="no", encoder_bindings=None, weather_temp=4.2, weather_wind=4.0, standby_seconds=0, default_mode=0, home_pages=["Lys","Kamera","Klima","Energi","Sensorer","Scener"], ha_last_camera="", ha_url="http://127.0.0.1:8123", ha_remember=False, ha_saved_url="", eq_enabled=True, eq_gains=[0.0]*10, eq_qs=[1.4]*10, eq_band=0, eq_profile="Flat", eq_user_profiles={}, eq_migrated=False, eq_dirty=False)
# The dial positions are station presets, not analogue broadcast frequencies.
RADIO_STATIONS = (
    {"name": "NRK P1 Troms", "region": "TROMS · NORGE", "url": "https://lyd.nrk.no/nrk_radio_p1_troms_mp3_h", "position": 0.22},
    {"name": "NRK P2", "region": "NORGE · RIKS", "url": "https://lyd.nrk.no/nrk_radio_p2_mp3_h", "position": 0.50},
    {"name": "NRK P3", "region": "NORGE · RIKS", "url": "https://lyd.nrk.no/nrk_radio_p3_mp3_h", "position": 0.78},
)
DEFAULTS["radio_station"] = 0
DEFAULTS["ha_energy_entities"] = {}

def eq_values(value, default, low, high):
    if not isinstance(value, list) or len(value) != 10:
        return [default]*10
    try:
        values = [float(v) for v in value]
        if not all(math.isfinite(v) for v in values):
            raise ValueError()
        return [clamp(v, low, high) for v in values]
    except (TypeError, ValueError):
        return [default]*10

def clamp(value, lower, upper):
    return min(upper, max(lower, value))

def oslo_clock(now=None):
    d = (now or datetime.now(ZoneInfo("Europe/Oslo"))).astimezone(ZoneInfo("Europe/Oslo"))
    weekdays = ("MANDAG", "TIRSDAG", "ONSDAG", "TORSDAG", "FREDAG", "LØRDAG", "SØNDAG")
    months = ("JANUAR", "FEBRUAR", "MARS", "APRIL", "MAI", "JUNI", "JULI", "AUGUST", "SEPTEMBER", "OKTOBER", "NOVEMBER", "DESEMBER")
    return d.strftime("%H:%M"), f"{weekdays[d.weekday()]} {d.day}. {months[d.month-1]}"

def demo_spectrum(t, bands=48, playing=True):
    """FFT of deterministic synthetic test tones; no audio hardware is used."""
    if not playing:
        return [0.0] * bands
    rate, length = 44100, 4096
    samples = np.arange(length) / rate
    signal = np.zeros(length)
    for i, frequency in enumerate((55, 110, 220, 440, 880, 1760, 3520, 7040, 12000)):
        amplitude = .08 + .14 * (1 + math.sin(t * (1.1 + i * .13) + i)) / 2
        signal += amplitude * np.sin(2 * np.pi * frequency * samples + t * (i + 1))
    magnitude = np.abs(np.fft.rfft(signal * np.hanning(length))) / (length / 2)
    frequencies = np.fft.rfftfreq(length, 1 / rate)
    edges = np.geomspace(20, 20000, bands + 1)
    values = []
    for i in range(bands):
        mask = (frequencies >= edges[i]) & (frequencies < edges[i + 1])
        peak = float(np.max(magnitude[mask])) if mask.any() else 0.0
        values.append(clamp((20 * math.log10(peak + 1e-7) + 65) / 60, 0, 1))
    return values

class Settings:
    def __init__(self, path):
        self.db = sqlite3.connect(str(path))
        self.db.execute("CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT NOT NULL)")
        self.db.commit()

    def load(self):
        values = deepcopy(DEFAULTS)
        for key, raw in self.db.execute("SELECT name, value FROM settings"):
            if key in values:
                try:
                    values[key] = json.loads(raw)
                except (ValueError, TypeError):
                    pass
        values["mode"] = int(clamp(int(values["mode"]), 0, len(MODES) - 1))
        values["radio_station"] = int(clamp(values["radio_station"], 0, len(RADIO_STATIONS)-1)) if type(values.get("radio_station")) is int else 0
        values["bands"] = values["bands"] if values["bands"] in (32, 48, 64) else 48
        enabled = values.get("enabled_modes")
        values["enabled_modes"] = [v for v in enabled if type(v) is int and v in MODE_IDS] if isinstance(enabled, list) else list(MODE_IDS)
        if not values.get("eq_migrated"):
            if 9 not in values["enabled_modes"]:
                values["enabled_modes"].append(9)
            values["eq_migrated"] = True
        values["eq_gains"] = eq_values(values.get("eq_gains"), 0, -6, 6)
        values["eq_qs"] = eq_values(values.get("eq_qs"), 1.4, .5, 3)
        values["eq_enabled"] = values.get("eq_enabled") if isinstance(values.get("eq_enabled"), bool) else True
        values["eq_dirty"] = values.get("eq_dirty") if isinstance(values.get("eq_dirty"), bool) else False
        values["eq_band"] = int(clamp(values.get("eq_band") if type(values.get("eq_band")) is int else 0, 0, 9))
        energy = values.get("ha_energy_entities")
        values["ha_energy_entities"] = {key: value for key, value in energy.items()
            if key in ("home_power", "charger_power", "charger_status", "charger_energy")
            and isinstance(value, str) and (not value or re.fullmatch(r"(?:sensor|binary_sensor)\.[a-z0-9_]+", value))} if isinstance(energy, dict) else {}
        from .equalizer import PROFILE_NAMES, USER_PROFILE_NAMES
        if values.get("eq_profile") not in PROFILE_NAMES:
            values["eq_profile"] = "Flat"
        raw_profiles = values.get("eq_user_profiles")
        values["eq_user_profiles"] = {}
        if isinstance(raw_profiles, dict):
            for name in USER_PROFILE_NAMES:
                profile = raw_profiles.get(name)
                if isinstance(profile, dict):
                    def tone(key):
                        try:
                            value = float(profile.get(key, 0))
                            return clamp(value, -10, 10) if math.isfinite(value) else 0
                        except (TypeError, ValueError):
                            return 0
                    values["eq_user_profiles"][name] = {"gains": eq_values(profile.get("gains"), 0, -6, 6), "qs": eq_values(profile.get("qs"), 1.4, .5, 3), "bass": tone("bass"), "treble": tone("treble")}
        if not values["enabled_modes"]:
            values["enabled_modes"] = [0]
        if values.get("default_mode") not in MODE_IDS:
            values["default_mode"] = values["enabled_modes"][0]
        if values["mode"] not in values["enabled_modes"]:
            values["mode"] = values["enabled_modes"][0]
        return values

    def save(self, values):
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO settings VALUES (?, ?)", ((k, json.dumps(v)) for k, v in values.items() if k in DEFAULTS))

    def close(self):
        self.db.close()
