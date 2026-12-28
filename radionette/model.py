"""Simulation and persistence, independent of Qt and physical hardware."""
import json
import math
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

import numpy as np

MODES = ("Clock", "Spectrum", "Now playing", "Radio scale", "VU meters", "Battery", "System", "Weather", "Smart home")
TRACKS = (("Nordlys", "SENJA", "Northern Lights"), ("Hav og Himmel", "SENJA", "Coastal sketches"), ("Midnight Sun", "SENJA", "Northern Lights"))
DEFAULTS = dict(mode=0, volume=55, bass=0, treble=0, voltage=25.4, current=1.2, light=55, temperature=42, charging=False, connected=False, playing=True, bands=48, track=0, enabled_modes=list(range(9)), brightness=100, night_mode=False, auto_brightness=False, location="Silsand", language="no", encoder_bindings=None, weather_temp=4.2, weather_wind=4.0, standby_seconds=0, default_mode=0, home_pages=["Lys","Kamera","Klima","Energi","Sensorer","Scener"], ha_last_camera="", ha_url="http://127.0.0.1:8123", ha_remember=False, ha_saved_url="")

def clamp(value, lower, upper):
    return min(upper, max(lower, value))

def charge_estimate(voltage):
    return round(clamp((voltage - 23.6) / 2.4 * 100, 0, 100))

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
        values = {key: (value.copy() if isinstance(value, list) else value) for key, value in DEFAULTS.items()}
        for key, raw in self.db.execute("SELECT name, value FROM settings"):
            if key in values:
                try:
                    values[key] = json.loads(raw)
                except (ValueError, TypeError):
                    pass
        values["mode"] = int(clamp(int(values["mode"]), 0, len(MODES) - 1))
        values["bands"] = values["bands"] if values["bands"] in (32, 48, 64) else 48
        enabled = values.get("enabled_modes")
        values["enabled_modes"] = [v for v in enabled if isinstance(v, int) and 0 <= v < len(MODES)] if isinstance(enabled, list) else list(range(len(MODES)))
        if not values["enabled_modes"]:
            values["enabled_modes"] = [0]
        if values["mode"] not in values["enabled_modes"]:
            values["mode"] = values["enabled_modes"][0]
        return values

    def save(self, values):
        with self.db:
            self.db.executemany("INSERT OR REPLACE INTO settings VALUES (?, ?)", ((k, json.dumps(v)) for k, v in values.items() if k in DEFAULTS))

    def close(self):
        self.db.close()
