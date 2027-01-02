"""Qt bridge and application entry point."""
import argparse
import math
import os
import re
import sys
import tempfile
import time
from pathlib import Path

from PySide6.QtCore import QObject, Property, QTimer, Signal, Slot, QUrl, Qt
from PySide6.QtGui import QGuiApplication, QDesktopServices
from PySide6.QtQml import QQmlApplicationEngine, QJSValue
from PySide6.QtQuick import QQuickWindow
from PySide6.QtMultimedia import QMediaDevices

from .model import MODES, MODE_IDS, TRACKS, Settings, clamp, demo_spectrum, oslo_clock, eq_values, RADIO_STATIONS
from .encoders import EncoderRouter, DEFAULT_BINDINGS
from .equalizer import FREQUENCIES, PROFILE_NAMES, PRESETS
from .smarthome import SimulatedHome
from .radio_catalog import RadioCatalog
from .soloist import Soloist
from .met_weather import MetWeather
from .admin import AdminGate
from .amplifier import AmplifierPolicy
from .brightness import display_brightness
from .wifi import WifiManager
from .home_assistant import HomeAssistant, validate_base_url

ROOT = Path(__file__).resolve().parent.parent

class Radio(QObject):
    changed = Signal()
    frameChanged = Signal()
    overlayChanged = Signal()
    modeNavigated = Signal(int)
    screenSleepingChanged = Signal()
    screenWoken = Signal()

    def __init__(self, store):
        super().__init__()
        self.store, self.state = store, store.load()
        # Startup always begins at the clock when it is enabled. The separate
        # default_mode setting controls idle return, not the last viewed page.
        self.state["mode"] = 0 if 0 in self.state["enabled_modes"] else self.state["enabled_modes"][0]
        self._admin = AdminGate(store.db, self)
        self.home = SimulatedHome()
        self._wifi = WifiManager(self)
        self._radio_catalog = RadioCatalog(self)
        self._soloist = Soloist(self)
        self._soloist.changed.connect(self.changed)
        self._met = MetWeather(self)
        self._met.changed.connect(self.changed)
        self._ha = HomeAssistant(self)
        self._ha.lighting.changed.connect(self.changed)
        self._ha.setPreferredCamera(self.state.get("ha_last_camera", ""))
        self._ha.cameraSelected.connect(self._remember_camera)
        self._ha.rememberChanged.connect(self._remember_vault)
        self._ha.setSavedBase(self.state.get("ha_saved_url", ""))
        if self.state.get("ha_remember") and self.state.get("ha_saved_url"):
            saved_url = self.state["ha_saved_url"]
            QTimer.singleShot(0, lambda: self._ha.restoreSaved(saved_url))
        self.encoders = EncoderRouter(self.encoder_action, self.state.get("encoder_bindings") or DEFAULT_BINDINGS)
        self.encoders.on_press = self._encoder_press
        self.audio = None
        self._spotify_audio = None
        self._spotify_audio_status = "Spotify-EQ er ikke aktivert."
        self._audio_files = []
        self._test_audio_temp = None
        self._audio_device = ""
        self._audio_max_percent = 20
        self._audio_outputs = []
        self._audio_setup_status = "Velg lydutgang og minst én lokal lydfil."
        self._radio_error = ""
        self._temporary_station = None
        self._screen_sleeping = False
        self._screen_wake_buttons = set()
        self._amp_waiting_for_spotify_idle = False
        self._amplifier = AmplifierPolicy(parent=self)
        self._audio_monitor = QMediaDevices(self)
        self._audio_monitor.audioOutputsChanged.connect(self.refreshAudioOutputs)
        self.refreshAudioOutputs()
        self.eq_edit_q = False
        self.started = time.monotonic()
        self.last_activity = self.started
        self.idle_applied = False
        self.elapsed = 0
        self._overlay = ""
        self._until = 0
        self._spectrum = [0.] * self.state["bands"]
        self._peaks = [0.] * self.state["bands"]
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(33)
        if self.state["mode"] == 7:
            QTimer.singleShot(0, self._refresh_met)

    def _refresh_met(self):
        if self.state.get("location", "").strip().casefold() == "silsand":
            self._met.refresh()

    @Slot(bool, str)
    def _remember_vault(self, enabled, base):
        self.state["ha_remember"] = enabled
        self.state["ha_saved_url"] = base
        self.store.save(self.state)
        self.changed.emit()

    @Slot(str)
    def _remember_camera(self, entity):
        self.state["ha_last_camera"] = entity
        self.store.save(self.state)
        self.changed.emit()

    @Property(QObject, constant=True)
    def soloist(self):
        return self._soloist

    @Property(QObject, constant=True)
    def admin(self):
        return self._admin

    @Property(QObject, constant=True)
    def amplifier(self):
        return self._amplifier

    @Property(bool, notify=screenSleepingChanged)
    def screenSleeping(self):
        return self._screen_sleeping

    @Slot()
    def sleepScreen(self):
        if not self._screen_sleeping:
            if self.audio:
                self.audio.stop()
            if self._soloist.connected and self._soloist.active:
                self._amp_waiting_for_spotify_idle = self._soloist.playing
                if self._soloist.playing:
                    self._soloist.command("pause")
                self._soloist.command("deactivate")
            self.setValue("playing", False)
            self._screen_sleeping = True
            self._amplifier.update(False, standby=True)
            self.screenSleepingChanged.emit()

    @Slot()
    def wakeScreen(self):
        if self._screen_sleeping:
            self._screen_sleeping = False
            self.activity()
            target = 0 if 0 in self.state["enabled_modes"] else self.state["enabled_modes"][0]
            self.setValue("mode", target)
            self._clear_overlay()
            self.screenSleepingChanged.emit()
            self.screenWoken.emit()

    @Property(QObject, constant=True)
    def radioCatalog(self):
        return self._radio_catalog

    @Slot(str)
    def addRadioFavorite(self, ident):
        station = next((item for item in self._radio_catalog.results if item["id"] == ident), None)
        favorites = self.state["radio_favorites"]
        if not station or len(favorites) >= 100 or any(item["id"] == ident for item in favorites):
            return
        favorites.append(dict(station))
        if self.audio and self.audio.is_radio and not self._temporary_station:
            self.audio.stations = list(favorites)
        self.store.save(self.state)
        self.changed.emit()

    @Slot(int)
    def removeRadioFavorite(self, index):
        favorites = self.state["radio_favorites"]
        if len(favorites) <= 1 or not 0 <= index < len(favorites):
            return
        selected = self.state["radio_station"]
        del favorites[index]
        if self.audio and self.audio.is_radio and not self._temporary_station:
            if index == selected:
                self.closeAudio()
            else:
                self.audio.stations = list(favorites)
        self.state["radio_station"] = min(selected - (1 if index < selected else 0), len(favorites)-1)
        if self.audio and self.audio.is_radio and not self._temporary_station:
            self.audio.index = self.state["radio_station"]
        self.store.save(self.state)
        self.changed.emit()

    @Slot()
    def playRadio(self):
        self.activity()
        if not self.audio or not self.audio.is_radio or not self.audio.available:
            if not self.prepare_radio():
                return
        self.audio.toggle()

    @Property(QObject, constant=True)
    def wifi(self):
        return self._wifi

    @Property(QObject, constant=True)
    def ha(self):
        return self._ha

    @Property("QVariantList", constant=True)
    def availableModes(self):
        return [{"id": i, "name": MODES[i]} for i in MODE_IDS]

    @Slot(str)
    def setBrightnessSensor(self, entity):
        if entity and not any(item["id"] == entity and (item.get("device_class") == "illuminance" or item.get("unit", "").lower() in ("lx", "lux")) for item in self.ha.lighting.sensors):
            return
        self.state["ha_light_sensor"] = entity
        self.store.save(self.state)
        self.changed.emit()

    @Slot(str)
    def setWeatherEntity(self, entity):
        if entity and not any(item["id"] == entity for item in self.ha.lighting.weather):
            return
        self.state["ha_weather_entity"] = entity
        self.store.save(self.state)
        self.changed.emit()

    @Slot(str, str)
    def setEnergyEntity(self, role, entity):
        if role not in ("home_power", "charger_power", "charger_status", "charger_energy"):
            return
        if entity and (not re.fullmatch(r"(?:sensor|binary_sensor)\.[a-z0-9_]+", entity) or
                       not any(item["id"] == entity for item in self.ha.lighting.sensors)):
            return
        mappings = dict(self.state.get("ha_energy_entities") or {})
        mappings[role] = entity
        self.state["ha_energy_entities"] = mappings
        self.store.save(self.state)
        self.changed.emit()

    @Property("QVariantList", notify=changed)
    def audioOutputs(self):
        return self._audio_outputs

    @Property(str, notify=changed)
    def selectedAudioOutput(self):
        return self._audio_device

    @Property("QStringList", notify=changed)
    def selectedAudioFiles(self):
        return [Path(path).name for path in self._audio_files]

    @Property(str, notify=changed)
    def audioSetupStatus(self):
        return self._audio_setup_status

    @Slot()
    def refreshAudioOutputs(self):
        from .audio import list_outputs
        self._audio_outputs = [{"id": device_id, "name": name} for device_id, name in list_outputs()]
        if self._audio_device and not any(device["id"] == self._audio_device for device in self._audio_outputs):
            self._audio_device = ""
            self._audio_setup_status = "Lydutgangen er ikke tilgjengelig. Velg en utgang på nytt."
        self.changed.emit()

    @Slot(str)
    def selectAudioOutput(self, device_id):
        selected = device_id if any(device["id"] == device_id for device in self._audio_outputs) else ""
        if selected != self._audio_device and self._spotify_audio:
            self.stopSpotifyAudio()
        self._audio_device = selected
        self._audio_setup_status = "Trykk Klargjør lyd for å bruke valgene."
        self.changed.emit()

    @Slot("QVariant")
    def selectAudioFiles(self, urls):
        if isinstance(urls, QJSValue):
            urls = urls.toVariant()
        paths = []
        for item in urls or []:
            url = item if isinstance(item, QUrl) else QUrl(str(item))
            if not url.isLocalFile() or not Path(url.toLocalFile()).is_file():
                self._audio_setup_status = "Velg eksisterende lokale lydfiler."
                self.changed.emit()
                return
            paths.append(str(Path(url.toLocalFile()).resolve()))
        if paths:
            self._audio_files = paths
            self._audio_setup_status = "Trykk Klargjør lyd for å bruke valgene."
            self.changed.emit()

    @Slot()
    def selectTestTone(self):
        """Create a quiet test file in an app-owned temporary directory."""
        try:
            from .i2s_test_tone import write_tone
            if self._test_audio_temp is None:
                self._test_audio_temp = tempfile.TemporaryDirectory(prefix="radionette-test-")
            path = Path(self._test_audio_temp.name) / "testtone.wav"
            if not path.exists():
                write_tone(path)
            self._audio_files = [str(path)]
            self._audio_setup_status = "Testtone valgt. Velg lydutgang og trykk Klargjør lyd."
        except OSError as exc:
            self._audio_setup_status = f"Kunne ikke lage testtone: {exc}"
        self.changed.emit()

    def cleanupTestTone(self):
        if self._test_audio_temp is not None:
            self._test_audio_temp.cleanup()
            self._test_audio_temp = None

    @Property(str, notify=changed)
    def spotifyAudioStatus(self):
        return self._spotify_audio.status if self._spotify_audio else self._spotify_audio_status

    @Slot()
    def startSpotifyAudio(self):
        if self._spotify_audio and self._spotify_audio.available:
            return
        try:
            from .spotify_audio import SpotifyAudio
            selected = bytes.fromhex(self._audio_device) if self._audio_device else b''
            bridge = SpotifyAudio(selected, self._audio_max_percent, self)
            if self._spotify_audio:
                self._spotify_audio.close()
                self._spotify_audio.deleteLater()
            self._spotify_audio = bridge
            if self.audio and self.audio.playing:
                self.audio.stop()
            bridge.changed.connect(self.changed)
            self._sync_audio_eq()
            self._spotify_audio_status = bridge.status
        except (ValueError, OSError) as exc:
            self._spotify_audio_status = str(exc)
        self.changed.emit()

    @Slot()
    def stopSpotifyAudio(self):
        if self._spotify_audio:
            self._spotify_audio.close()
            self._spotify_audio.deleteLater()
            self._spotify_audio = None
        self._spotify_audio_status = "Spotify-EQ er avslått."
        self.changed.emit()

    def configure_audio(self, files, device_id, max_percent=20):
        from .audio import LocalAudio
        candidate = LocalAudio(files, device_id, max_percent, self)
        if self._spotify_audio:
            self.stopSpotifyAudio()
        if self.audio:
            self.audio.changed.disconnect(self.changed)
            self.audio.close()
            self.audio.deleteLater()
        self.audio = candidate
        self._temporary_station = None
        self._audio_files = [str(path) for path in candidate.files]
        self._audio_device = device_id
        self._audio_max_percent = max_percent
        self.state["volume"] = 0
        self._sync_audio_eq()
        self.audio.changed.connect(self.changed)
        self._audio_setup_status = "Klar, pauset og med volum 0. Trykk Spill og øk volumet."
        self.changed.emit()

    @Slot()
    def prepareAudio(self):
        try:
            self.configure_audio(self._audio_files, self._audio_device, self._audio_max_percent)
        except (ValueError, OSError) as exc:
            self._audio_setup_status = str(exc)
            self.changed.emit()

    def prepare_radio(self, temporary_station=None):
        from .audio import LocalAudio
        self._radio_error = ""
        device = self._audio_device or (self._audio_outputs[0]["id"] if self._audio_outputs else "")
        try:
            stations = [temporary_station] if temporary_station else self.state["radio_favorites"]
            candidate = LocalAudio([], device, self._audio_max_percent, self, stations=stations)
            candidate.index = 0 if temporary_station else self.state["radio_station"]
            candidate.player.setSource(candidate._source())
        except (ValueError, OSError) as exc:
            self._audio_setup_status = str(exc)
            self._radio_error = str(exc)
            self.flash("NETTRADIO", "LYDUTGANG MANGLER")
            self.changed.emit()
            return False
        if self._spotify_audio:
            self.stopSpotifyAudio()
        if self.audio:
            self.audio.changed.disconnect(self.changed)
            self.audio.close()
            self.audio.deleteLater()
        else:
            self.state["volume"] = 0
        self.audio = candidate
        self._temporary_station = dict(temporary_station) if temporary_station else None
        self._audio_device = device
        self._sync_audio_eq()
        self.audio.set_volume(self.state["volume"])
        self.audio.changed.connect(self.changed)
        self._audio_setup_status = "Nettradio er klargjort."
        self.changed.emit()
        return True

    @Slot(str)
    def playSearchStation(self, ident):
        """Play a validated search result without adding it to favorites."""
        self.activity()
        station = next((item for item in self._radio_catalog.results if item["id"] == ident), None)
        if station and self.prepare_radio(station):
            self.audio.toggle()

    @Slot()
    def prepareRadio(self):
        """Prepare the selected internet station without starting playback."""
        self.activity()
        if self.prepare_radio():
            if 2 in self.state["enabled_modes"]:
                self.setValue("mode", 2)

    @Slot(int)
    def setRadioStation(self, index):
        if 0 <= index < len(self.state["radio_favorites"]):
            self.activity()
            if index != self.state["radio_station"] or self._temporary_station:
                self.select_radio_station(index - self.state["radio_station"])

    @Slot(int)
    def playFavoriteStation(self, index):
        if not 0 <= index < len(self.state["radio_favorites"]):
            return
        self.setRadioStation(index)
        if not self.audio or not self.audio.is_radio or not self.audio.available:
            if not self.prepare_radio():
                return
        if not self.audio.playing:
            self.audio.toggle()

    def select_radio_station(self, direction):
        station = (self.state["radio_station"] + int(direction)) % len(self.state["radio_favorites"])
        old_station = self.state["radio_station"]
        self.state["radio_station"] = station
        if self._temporary_station:
            was_playing = bool(self.audio and self.audio.playing)
            if not self.prepare_radio():
                self.state["radio_station"] = old_station
                return
            if was_playing:
                self.audio.toggle()
            self.store.save(self.state)
            self.changed.emit()
            return
        if self.audio and self.audio.is_radio and self.audio.available:
            self.audio.navigate(direction)
        self.store.save(self.state)
        self.changed.emit()

    @Slot()
    def toggleAudio(self):
        """Toggle the active source without changing it when using the setup panel."""
        self.activity()
        if self.audio:
            self.audio.toggle()

    @Slot()
    def closeAudio(self):
        if self.audio:
            self.audio.changed.disconnect(self.changed)
            self.audio.close()
            self.audio.deleteLater()
            self.audio = None
        self._temporary_station = None
        self._audio_setup_status = "Lokal lyd er avsluttet. Simulering er aktiv."
        self.changed.emit()

    @Property("QVariantMap", notify=changed)
    def stateMap(self):
        result = dict(self.state)
        result["effectiveBrightness"], result["brightnessStatus"] = display_brightness(self.state, self._ha.lighting.sensors, self._ha.lighting.online)
        result["modeName"] = MODES[result["mode"]]
        result["radioStations"] = list(self.state["radio_favorites"])
        result["radioActive"] = bool(self.audio and self.audio.is_radio)
        result["radioTemporary"] = bool(self._temporary_station and result["radioActive"])
        result["radioTemporaryId"] = self._temporary_station["id"] if result["radioTemporary"] else ""
        result["radioStatus"] = self.audio.status if result["radioActive"] else self._radio_error
        weather = self._ha.lighting.weather if self._ha.lighting.online else []
        selected = self.state.get("ha_weather_entity", "")
        result["weatherData"] = next((dict(item) for item in weather if item["id"] == selected), {})
        if not selected and len(weather) == 1:
            result["weatherData"] = dict(weather[0])
        result["weatherConnected"] = bool(self._ha.configured)
        result["weatherSource"] = "HOME ASSISTANT" if result["weatherData"] else "VELG VÆRKILDE I HOME ASSISTANT"
        if not result["weatherData"].get("available") and self.state.get("location", "").strip().casefold() == "silsand":
            result["weatherData"] = dict(self._met.data)
            result["weatherSource"] = self._met.status
        result["home"] = self.home.snapshot()
        result["encoder_bindings"] = self.encoders.bindings
        result["trackInfo"] = list(TRACKS[result["track"] % len(TRACKS)])
        result["coverUrl"] = ""
        result["spotifyActive"] = self._spotify_selected()
        result["displayRealMedia"] = bool(self.audio)
        result.update(audioActive=bool(self.audio), audioAvailable=bool(self.audio and self.audio.available), audioProgress=0.0, audioDuration="3:24", audioStatus="Simulert avspilling", audioLimit=0)
        result["eqFrequencies"] = list(FREQUENCIES)
        result["eqEditQ"] = self.eq_edit_q
        result["eqDirty"] = self.state["eq_dirty"]
        result["signalLive"] = bool(self.audio and self.audio.playing and self.audio.available and self.audio._received_any)
        result["vuLevels"] = [0.0, 0.0]
        if self.audio:
            result["trackInfo"] = [self.audio.title[:80], self.audio.artist or ("NETTRADIO" if self.audio.is_radio else "LOKAL FIL"), self.audio.album or self.audio.device_name[:45]]
            result["coverUrl"] = self.audio.cover
            result["playing"] = self.audio.playing
            result["audioProgress"] = self.audio.progress
            result["audioDuration"] = self.audio.duration_text
            result["audioStatus"] = self.audio.status
            result["audioLimit"] = self.audio.max_percent
            result["vuLevels"] = [float(clamp((20*math.log10(float(v)+1e-7)+50)/50, 0, 1)) for v in self.audio.eq.rms]
        result["clock"], result["date"] = oslo_clock()
        if self._spotify_selected():
            bridge = self._spotify_audio
            live = bool(bridge and bridge.available and bridge._received_any and self._soloist.playing)
            result["signalLive"] = live
            if live:
                result["vuLevels"] = [float(clamp((20*math.log10(float(v)+1e-7)+50)/50, 0, 1)) for v in bridge.rms]
            result["trackInfo"] = [self._soloist.track or "Spotify", self._soloist.artist or "SPOTIFY SOLOIST", self._soloist.album or "Spotify Connect"]
            result["playing"] = self._soloist.playing
            result["audioProgress"] = self._soloist.progress
            result["audioDuration"] = self._soloist.duration_text
            result["audioStatus"] = self._soloist.status
            result["displayRealMedia"] = True
            result["coverUrl"] = self._soloist.cover
            result["radioActive"] = False
        return result

    def _spotify_selected(self):
        return bool(self._soloist.connected and self._soloist.active and (not self.audio or not self.audio.playing))

    @Property("QVariantList", notify=frameChanged)
    def spectrum(self):
        return self._spectrum

    @Property("QVariantList", notify=frameChanged)
    def peaks(self):
        return self._peaks

    @Property(float, notify=frameChanged)
    def phase(self):
        return self.elapsed

    @Property(str, notify=overlayChanged)
    def overlay(self):
        return self._overlay

    @Slot()
    def tick(self):
        self.elapsed = time.monotonic() - self.started
        spotify_playing = bool(self._soloist.connected and self._soloist.active and self._soloist.playing)
        if self._amp_waiting_for_spotify_idle and not spotify_playing:
            self._amp_waiting_for_spotify_idle = False
        playing = bool((self.audio and self.audio.available and self.audio.playing) or
                       (spotify_playing and not self._amp_waiting_for_spotify_idle))
        self._amplifier.update(playing, standby=self._screen_sleeping)
        if self.state["mode"] == 7 and time.time() >= self._met._next:
            self._refresh_met()
        timeout = self.state["standby_seconds"]
        if timeout and not self.idle_applied and time.monotonic() - self.last_activity >= timeout:
            self.idle_applied = True
            target_mode = self.state["default_mode"]
            if target_mode in self.state["enabled_modes"] and self.state["mode"] != target_mode:
                self.setValue("mode", target_mode)
                self.modeNavigated.emit(1)
        if self._spotify_selected() and self._spotify_audio and self._spotify_audio.available:
            raw = self._spotify_audio.spectrum if self._soloist.playing and self._spotify_audio._received_any else [0.] * 64
            count = self.state["bands"]
            target = [raw[min(63, int(i*64/count))] for i in range(count)]
        elif self.audio:
            raw = self.audio.eq.spectrum if self.audio.playing and self.audio.available else [0.] * 64
            count = self.state["bands"]
            target = [raw[min(63, int(i*64/count))] for i in range(count)]
        elif self._spotify_selected():
            target = [0.] * self.state["bands"]
        else:
            target = demo_spectrum(self.elapsed, self.state["bands"], self.state["playing"])
        if len(target) != len(self._spectrum):
            self._spectrum, self._peaks = [0.] * len(target), [0.] * len(target)
        for i, v in enumerate(target):
            self._spectrum[i] += (v - self._spectrum[i]) * (.85 if v > self._spectrum[i] else .35)
            self._peaks[i] = max(self._spectrum[i], self._peaks[i] - .025)
        if self._overlay and time.monotonic() > self._until:
            self._overlay = ""
            self.overlayChanged.emit()
        self.frameChanged.emit()

    def flash(self, title, value):
        self._overlay = title.upper() + "|" + str(value)
        self._until = time.monotonic() + 3
        self.overlayChanged.emit()

    def _clear_overlay(self):
        if self._overlay:
            self._overlay = ""
            self._until = 0
            self.overlayChanged.emit()

    @Slot(str, "QVariant")
    def setValue(self, key, value):
        if isinstance(value, QJSValue):
            value = value.toVariant()
        if key in ("display_width", "display_height", "display_x", "display_y"):
            try:
                if isinstance(value, bool) or not math.isfinite(float(value)):
                    return
            except (TypeError, ValueError, OverflowError):
                return
        limits = {"display_width": (40, 100), "display_height": (40, 100), "display_x": (-30, 30), "display_y": (-30, 30), "mode": (0, len(MODES)-1), "brightness": (5, 100), "standby_seconds": (0, 3600), "default_mode": (0, len(MODES)-1), "weather_temp": (-50., 50.), "weather_wind": (0., 80.), "volume": (0, 100), "bass": (-10, 10), "mid": (-10, 10), "treble": (-10, 10), "light": (0, 100), "temperature": (10, 90), "track": (0, 2)}
        if key in limits:
            value = clamp(float(value), *limits[key])
            if key not in ("weather_temp", "weather_wind"):
                value = int(value)
            if key in ("mode", "default_mode") and value not in MODE_IDS:
                return
        elif key in ("connected", "playing", "night_mode", "auto_brightness", "eq_enabled"):
            value = bool(value)
        elif key in ("eq_gains", "eq_qs"):
            value = eq_values(value, 0 if key == "eq_gains" else 1.4, -6 if key == "eq_gains" else .5, 6 if key == "eq_gains" else 3)
        elif key == "enabled_modes":
            selected = {int(v) for v in value if isinstance(v, (int, float)) and int(v) in MODE_IDS}
            value = [mode for mode in self.state["mode_order"] if mode in selected]
            if not value:
                return
        elif key == "mode_order":
            if not isinstance(value, list) or len(value) != len(MODE_IDS) or any(type(v) is not int for v in value) or set(value) != set(MODE_IDS):
                return
        elif key == "home_pages":
            allowed = ("Lys", "Kamera", "Klima", "Energi", "Sensorer", "Scener")
            value = [v for v in allowed if v in value]
            if not value:
                return
            if "Kamera" not in value:
                self.home.close()
                self._ha.stopPreview()
        elif key == "encoder_bindings":
            if not isinstance(value, dict):
                return
            value = {str(k): dict(v) for k, v in value.items() if str(k) in ("1","2","3","4","5") and isinstance(v, dict)}
            rotates = [binding.get("rotate") for binding in value.values()]
            if rotates.count("volume") != 1 or rotates.count("display") != 1:
                return
            self.encoders.bindings = value
        elif key == "ha_url":
            try:
                value = validate_base_url(str(value))
            except ValueError:
                return
        elif key in ("location", "language"):
            value = str(value)[:80]
            if key == "language" and value not in ("no", "en"):
                return
        elif key == "bands":
            value = int(value)
            if value not in (32, 48, 64):
                return
        else:
            return
        old_mode = self.state["mode"]
        if key == "mode" and value not in self.state["enabled_modes"]:
            return
        if key == "mode" and value != old_mode:
            self._clear_overlay()
        if key == "mode" and old_mode == 8 and value != 8:
            self.home.close()
            self._ha.stopPreview()
        if key in ("bass", "mid", "treble") and value != self.state[key]:
            self.state["eq_dirty"] = True
        self.state[key] = value
        if key == "mode" and value == 7 or key == "location" and self.state["mode"] == 7:
            self._refresh_met()
        if key == "mode_order":
            self.state["enabled_modes"] = [mode for mode in value if mode in self.state["enabled_modes"]]
        if key == "volume" and self.audio:
            self.audio.set_volume(value)
        if key in ("eq_gains", "eq_qs", "eq_enabled", "bass", "mid", "treble"):
            self._sync_audio_eq()
        if key == "enabled_modes" and self.state["mode"] not in value:
            self._clear_overlay()
            if self.state["mode"] == 8:
                self.home.close()
                self._ha.stopPreview()
            self.state["mode"] = value[0]
        self.store.save(self.state)
        self.changed.emit()

    @Slot()
    def resetDisplayCalibration(self):
        self.state.update(display_width=100, display_height=100, display_x=0, display_y=0)
        self.store.save(self.state)
        self.changed.emit()

    @Slot(result=bool)
    def openLocalHomeAssistant(self):
        """Open only this device's Home Assistant setup page in the system browser."""
        return QDesktopServices.openUrl(QUrl("http://127.0.0.1:8123/"))

    @Slot()
    def resetHomeSetup(self):
        # The vault reports deletion success or failure asynchronously.
        self.home.close()
        self._ha.forgetCredentials()
        self._ha.setPreferredCamera("")
        self.state["ha_url"] = "http://127.0.0.1:8123"
        self.state["ha_last_camera"] = ""
        self.state["ha_energy_entities"] = {}
        self.state["ha_weather_entity"] = ""
        self.state["ha_light_sensor"] = ""
        self.store.save(self.state)
        self.changed.emit()

    @Slot(int, int)
    def moveMode(self, mode, direction):
        order = list(self.state["mode_order"])
        if mode not in order or direction not in (-1, 1):
            return
        index = order.index(mode)
        other = index + direction
        if 0 <= other < len(order):
            order[index], order[other] = order[other], order[index]
            self.setValue("mode_order", order)

    @Slot(int)
    def toggleMode(self, mode):
        # Keep the page containing this control reachable.
        if mode not in MODE_IDS or mode == 8:
            return
        enabled = list(self.state["enabled_modes"])
        if mode in enabled:
            enabled.remove(mode)
        else:
            enabled.append(mode)
        self.setValue("enabled_modes", enabled)

    @Slot()
    def resetModeOrder(self):
        self.setValue("mode_order", list(MODE_IDS))

    @Slot(int, str, int)
    def encoderEvent(self, number, kind, delta):
        self.activity()
        if self._screen_sleeping:
            self.wakeScreen()
            return
        if kind == "rotate":
            if self.state["mode"] == 9:
                action = self.encoders.bindings.get(str(number), {}).get("rotate")
                if action == "bass":
                    self.eq_action("band", delta); return
                if action == "mid" or (action == "treble" and not any(b.get("rotate") == "mid" for b in self.encoders.bindings.values())):
                    self.eq_action("adjust", delta); return
            self.encoders.rotate(number, delta)
        elif kind in ("short", "long"):
            self._encoder_press(number, kind)

    def _encoder_press(self, number, kind):
        if self.state["mode"] == 9:
            action = self.encoders.bindings.get(str(number), {}).get("rotate")
            if action == "bass":
                self.eq_action("profile" if kind == "short" else "save", 1); return
            if action == "mid" or (action == "treble" and not any(b.get("rotate") == "mid" for b in self.encoders.bindings.values())):
                self.eq_action("edit" if kind == "short" else "flat", 1); return
            if action == "treble" and kind == "long" and self.encoders.bindings.get(str(number), {}).get("long", "none") == "none" and any(b.get("rotate") == "mid" for b in self.encoders.bindings.values()):
                self.eq_action("toggle", 1); return
            if action in ("display", "media") and kind == "long" and self.encoders.bindings.get(str(number), {}).get("long") != "screen_sleep":
                self.eq_action("toggle", 1); return
        self.encoders.press(number, kind)

    def _sync_audio_eq(self):
        if self.audio:
            self.audio.configure_equalizer(self.state["eq_gains"], self.state["eq_enabled"], self.state["bass"], self.state["treble"], self.state["eq_qs"], self.state["mid"])
        if self._spotify_audio:
            self._spotify_audio.configure_equalizer(self.state["eq_gains"], self.state["eq_enabled"], self.state["bass"], self.state["treble"], self.state["eq_qs"], self.state["mid"])

    def eq_action(self, action, delta=1):
        state = self.state
        if action == "band":
            state["eq_band"] = (state["eq_band"] + int(delta)) % 10
        elif action == "adjust":
            key = "eq_qs" if self.eq_edit_q else "eq_gains"
            values = state[key].copy(); index = state["eq_band"]
            values[index] = round(clamp(values[index] + int(delta) * (.1 if self.eq_edit_q else .5), .5 if self.eq_edit_q else -6, 3 if self.eq_edit_q else 6), 2)
            state[key] = values; state["eq_dirty"] = True
        elif action == "toggle":
            state["eq_enabled"] = not state["eq_enabled"]
        elif action == "edit":
            self.eq_edit_q = not self.eq_edit_q
        elif action == "flat":
            state["eq_gains"] = [0.0]*10; state["eq_qs"] = [1.4]*10; state["bass"] = 0; state["mid"] = 0; state["treble"] = 0; state["eq_profile"] = "Flat"; state["eq_dirty"] = False
        elif action == "profile":
            i = PROFILE_NAMES.index(state["eq_profile"])
            name = PROFILE_NAMES[(i + int(delta)) % len(PROFILE_NAMES)]
            selected = state["eq_user_profiles"].get(name, {})
            state["eq_gains"] = list(PRESETS[name]) if name in PRESETS else list(selected.get("gains", [0.0]*10))
            state["eq_qs"] = [1.4]*10 if name in PRESETS else list(selected.get("qs", [1.4]*10))
            state["bass"] = 0 if name in PRESETS else selected.get("bass", 0)
            state["mid"] = 0 if name in PRESETS else selected.get("mid", 0)
            state["treble"] = 0 if name in PRESETS else selected.get("treble", 0)
            state["eq_profile"] = name; state["eq_dirty"] = False
        elif action == "save":
            name = state["eq_profile"] if state["eq_profile"].startswith("Egen ") else "Egen 1"
            profiles = dict(state["eq_user_profiles"])
            profiles[name] = {"gains": state["eq_gains"].copy(), "qs": state["eq_qs"].copy(), "bass": state["bass"], "mid": state["mid"], "treble": state["treble"]}
            state["eq_user_profiles"] = profiles; state["eq_profile"] = name; state["eq_dirty"] = False
        else:
            return
        self._sync_audio_eq()
        self.store.save(state)
        self.changed.emit()

    @Slot(int, bool, float)
    def physicalButton(self, number, down, timestamp):
        self.activity()
        if number in self._screen_wake_buttons:
            if not down:
                self._screen_wake_buttons.discard(number)
            return
        if self._screen_sleeping:
            if down:
                self._screen_wake_buttons.add(number)
                self.wakeScreen()
            return
        self.encoders.button_edge(number, down, timestamp)

    def encoder_action(self, action, delta):
        if action == "volume" and self._spotify_selected():
            if self._soloist.connected:
                self._soloist.setVolume(int(clamp(self._soloist.volume + delta * 2, 0, 100)))
                self.flash("Spotify volum", str(int(clamp(self._soloist.volume + delta * 2, 0, 100))) + "%")
            return
        if action in ("volume", "bass", "mid", "treble"):
            self.setValue(action, self.state[action] + delta * (2 if action == "volume" else 1))
            self.flash("Mellomtone" if action == "mid" else action, str(self.state[action]) + ("%" if action == "volume" else " dB"))
        elif action == "display":
            direction = 1 if delta > 0 else -1
            for _ in range(abs(delta)):
                self.navigate(direction)
        elif action == "media":
            self.command("n" if delta > 0 else "p")
        elif action == "play_pause":
            if self._spotify_selected():
                self._soloist.toggle()
            else:
                self.command("space")
        elif action in ("reset_bass", "reset_mid", "reset_treble"):
            self.setValue(action.split("_")[1], 0)
        elif action == "amplifier":
            self.flash("Forsterker", "Ikke tilkoblet")
        elif action == "screen_sleep":
            self.sleepScreen()

    def navigate(self, direction):
        modes = self.state["enabled_modes"]
        index = modes.index(self.state["mode"]) if self.state["mode"] in modes else 0
        target = modes[int(clamp(index + direction, 0, len(modes) - 1))]
        if target != self.state["mode"]:
            self.setValue("mode", target)
            self.modeNavigated.emit(direction)

    @Slot(str, "QVariant")
    def homeCommand(self, action, value):
        self.activity()
        self.home.command(action, value)
        if action == "leave_camera":
            self._ha.stopPreview()
        self.changed.emit()

    @Slot()
    def activity(self):
        self.last_activity = time.monotonic()
        self.idle_applied = False

    @Slot(str)
    def command(self, key):
        self.activity()
        s = self.state
        if s["mode"] == 9:
            eq_keys = {"q": ("band", -1), "a": ("band", 1), "w": ("adjust", 1), "s": ("adjust", -1), "n": ("profile", 1), "p": ("profile", -1), "eq_toggle": ("toggle", 1), "eq_flat": ("flat", 1), "eq_edit": ("edit", 1), "eq_save": ("save", 1)}
            if key in eq_keys:
                self.eq_action(*eq_keys[key]); return
        if self._spotify_selected() and s["mode"] != 10:
            if key in ("left", "right"):
                self.encoder_action("volume", 1 if key == "right" else -1)
                return
            if key == "space":
                if self._soloist.connected: self._soloist.toggle()
                return
            if key in ("n", "p"):
                if self._soloist.connected: self._soloist.command("skip_next" if key == "n" else "skip_prev")
                return
        if key in ("left", "right"):
            self.setValue("volume", s["volume"] + (2 if key == "right" else -2))
            self.flash("Volume", f'{s["volume"]}%')
        elif key in ("q", "a", "w", "s"):
            control = "bass" if key in ("q", "a") else "treble"
            self.setValue(control, s[control] + (1 if key in ("q", "w") else -1))
            self.flash(control, f'{s[control]:+d} dB')
        elif key in ("up", "down"):
            self.navigate(1 if key == "down" else -1)
        elif key == "space":
            if s["mode"] == 10:
                self.playRadio()
            elif self.audio:
                self.audio.toggle()
            else:
                self.setValue("playing", not s["playing"])
                self.flash("Playback", "Playing" if s["playing"] else "Paused")
        elif key in ("n", "p"):
            if s["mode"] == 10 or (self.audio and self.audio.is_radio):
                self.select_radio_station(1 if key == "n" else -1)
                return
            if self.audio:
                self.audio.navigate(1 if key == "n" else -1)
            else:
                self.setValue("track", (s["track"] + (1 if key == "n" else -1)) % len(TRACKS))
            self.setValue("mode", 2)
        elif key == "b":
            self.setValue("connected", not s["connected"])
            self.flash("Bluetooth simulert", "On" if s["connected"] else "Off")

class GpioBridge(QObject):
    rotated = Signal(int, str, int)
    button = Signal(int, bool, float)

    def __init__(self, radio):
        super().__init__(radio)
        self.rotated.connect(radio.encoderEvent, Qt.ConnectionType.QueuedConnection)
        self.button.connect(radio.physicalButton, Qt.ConnectionType.QueuedConnection)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip-startup", action="store_true")
    parser.add_argument("--smoke-test", action="store_true")
    parser.add_argument("--screenshot")
    parser.add_argument("--capture-delay", type=int, default=1800)
    parser.add_argument("--capture-all", help="Directory for screenshot QA")
    parser.add_argument("--window-size", default="1200x650")
    parser.add_argument("--gpio-config", help="Opt in to Pi 5 encoders using this JSON pin configuration")
    parser.add_argument("--list-audio-devices", action="store_true", help="List explicit Qt audio output IDs")
    parser.add_argument("--audio-device", help="Hex ID of explicitly selected Qt audio output")
    parser.add_argument("--audio-file", action="append", default=[], help="Local audio file; repeat for a playlist")
    parser.add_argument("--audio-max-percent", type=int, default=20, help="Maximum per-stream gain, 1-100 (default 20)")
    parser.add_argument("--remote-cert", help="PEM certificate for the opt-in HTTPS remote")
    parser.add_argument("--remote-key", help="PEM private key for the opt-in HTTPS remote")
    parser.add_argument("--remote-token-file", help="File containing the remote access token")
    parser.add_argument("--remote-host", default="127.0.0.1", help="Remote listen address (default loopback)")
    parser.add_argument("--remote-port", type=int, default=8765)
    args = parser.parse_args()
    app = QGuiApplication(sys.argv[:1])
    app.setApplicationName("Radionette Symfoni Super DX")
    if args.list_audio_devices:
        from .audio import list_outputs
        for device_id, description in list_outputs():
            print(f"{device_id}  {description}")
        return 0
    if bool(args.audio_device) != bool(args.audio_file):
        print("Bruk både --audio-device og minst én --audio-file.", file=sys.stderr)
        return 2
    data_dir = Path(os.environ.get("APPDATA", Path.home())) / "Radionette"
    data_dir.mkdir(parents=True, exist_ok=True)
    store = Settings(data_dir / "settings.sqlite3")
    radio = Radio(store)
    if args.audio_file:
        try:
            radio.configure_audio(args.audio_file, args.audio_device, args.audio_max_percent)
        except (ValueError, OSError) as exc:
            print(f"Kunne ikke starte lyd: {exc}", file=sys.stderr)
            store.close()
            return 2
    app.aboutToQuit.connect(radio.stopSpotifyAudio)
    app.aboutToQuit.connect(radio.closeAudio)
    app.aboutToQuit.connect(radio.cleanupTestTone)
    app.aboutToQuit.connect(radio.ha.disconnectFrom)
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("radio", radio)
    engine.rootContext().setContextProperty("skipStartup", args.skip_startup or args.smoke_test)
    engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
    if not engine.rootObjects():
        store.close()
        return 1
    remote_server = None
    remote_options = (args.remote_cert, args.remote_key, args.remote_token_file)
    if any(remote_options):
        if not all(remote_options):
            print("Fjernstyring krever sertifikat, privat nøkkel og nøkkelfil.", file=sys.stderr)
            store.close()
            return 2
        try:
            from .remote import RemoteServer
            token = Path(args.remote_token_file).read_text(encoding="utf-8").strip()
            remote_server = RemoteServer(radio, args.remote_host, args.remote_port,
                                         args.remote_cert, args.remote_key, token)
            remote_server.start()
            app.aboutToQuit.connect(remote_server.close)
            print(f"Fjernstyring aktiv på {args.remote_host}:{remote_server.port}.", file=sys.stderr)
        except (OSError, ValueError) as exc:
            print(f"Kunne ikke starte fjernstyring: {exc}", file=sys.stderr)
            store.close()
            return 2
    window = engine.rootObjects()[0]
    try:
        width, height = (int(v) for v in args.window_size.lower().split("x"))
        window.resize(width, height)
    except (ValueError, TypeError):
        print("Expected --window-size WIDTHxHEIGHT", file=sys.stderr)
        store.close()
        return 2
    gpio_adapter = None
    if args.gpio_config:
        try:
            from .pi_gpio import PiEncoderAdapter, load_config
            bridge = GpioBridge(radio)
            gpio_adapter = PiEncoderAdapter(load_config(args.gpio_config),
                lambda number, delta: bridge.rotated.emit(number, "rotate", delta), bridge.button.emit)
            gpio_adapter.start()
            app.aboutToQuit.connect(gpio_adapter.close)
            print("Pi 5 GPIO-encodere aktivert.", file=sys.stderr)
        except (OSError, ImportError, RuntimeError, ValueError) as exc:
            print(f"Kunne ikke starte GPIO-encodere: {exc}", file=sys.stderr)
            store.close()
            return 2
    if args.capture_all:
        directory = Path(args.capture_all)
        directory.mkdir(parents=True, exist_ok=True)
        radio.timer.stop()
        index = [0]
        def capture_next():
            if index[0] == len(MODE_IDS):
                app.quit()
                return
            n = MODE_IDS[index[0]]
            radio.state["mode"] = n
            radio.elapsed = 2.0
            radio._spectrum = demo_spectrum(2.0, radio.state["bands"])
            radio._peaks = radio._spectrum.copy()
            radio.changed.emit()
            radio.frameChanged.emit()
            def save_one():
                image = window.grabWindow()
                path = directory / (str(n) + "-" + MODES[n].lower().replace(" ", "-") + ".png")
                if image.isNull() or not image.save(str(path)):
                    print("Screenshot capture failed:", path, file=sys.stderr)
                    app.exit(2)
                    return
                print("Saved", path)
                index[0] += 1
                QTimer.singleShot(200, capture_next)
            QTimer.singleShot(350, save_one)
        QTimer.singleShot(1000, capture_next)
    elif args.screenshot:
        def capture():
            image = window.grabWindow()
            if image.isNull() or not image.save(args.screenshot):
                print("Screenshot capture failed", file=sys.stderr)
                app.exit(2)
            else:
                print("Screenshot saved:", args.screenshot)
                app.quit()
        QTimer.singleShot(args.capture_delay, capture)
    elif args.smoke_test:
        QTimer.singleShot(1500, app.quit)
    result = app.exec()
    store.close()
    return result

if __name__ == "__main__":
    raise SystemExit(main())
