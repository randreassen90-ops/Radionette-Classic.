import tempfile
import unittest
import json
from pathlib import Path

import numpy as np
from scipy.signal import sosfreqz
from PySide6.QtGui import QGuiApplication

from radionette.app import Radio
from radionette.encoders import DEFAULT_BINDINGS, LEGACY_BINDINGS
from radionette.equalizer import Equalizer, coefficients
from radionette.model import Settings
from radionette.met_weather import MetWeather, parse_forecast


class FiveControlsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])

    def test_controls_profiles_and_migration(self):
        with tempfile.TemporaryDirectory() as td:
            store = Settings(Path(td) / "settings.sqlite3")
            state = store.load(); state["encoder_bindings"] = LEGACY_BINDINGS
            store.save(state)
            radio = Radio(store)
            try:
                self.assertEqual(radio.encoders.bindings, DEFAULT_BINDINGS)
                for number, key in ((2, "bass"), (3, "mid"), (4, "treble")):
                    radio.encoderEvent(number, "rotate", 3)
                    self.assertEqual(radio.state[key], 3)
                    radio.encoderEvent(number, "short", 0)
                    self.assertEqual(radio.state[key], 0)
                radio.encoderEvent(3, "rotate", 4)
                radio.eq_action("save")
                self.assertEqual(store.load()["eq_user_profiles"]["Egen 1"]["mid"], 4)
                radio.eq_action("flat")
                self.assertEqual(radio.state["mid"], 0)
                radio.encoderEvent(5, "short", 0)
                self.assertIn("Ikke tilkoblet", radio.overlay)
                radio.encoderEvent(5, "rotate", 1)
                self.assertNotEqual(radio.state["mode"], 0)
                custom = {k: dict(v) for k, v in LEGACY_BINDINGS.items()}
                custom["2"]["long"] = "play_pause"
                radio.setValue("encoder_bindings", custom)
                self.assertEqual(store.load()["encoder_bindings"], custom)
            finally:
                radio.timer.stop(); store.close()

    def test_mid_filter_response_and_stream_safety(self):
        frequencies = np.array([60, 1000, 12000])
        _, response = sosfreqz(coefficients([0]*10, mid=6), worN=2*np.pi*frequencies/48000)
        self.assertGreater(abs(response[1]), abs(response[0])*1.7)
        self.assertGreater(abs(response[1]), abs(response[2])*1.7)
        eq = Equalizer(); eq.set_volume(100)
        signal = .2*np.sin(2*np.pi*1000*np.arange(48000)/48000)
        stereo = np.column_stack((signal, signal))
        before = eq.process(stereo[:24000])
        eq.configure([0]*10, mid=6)
        after = eq.process(stereo[24000:])
        self.assertEqual(after.shape, (24000, 2))
        self.assertTrue(np.isfinite(after).all())
        self.assertLessEqual(np.max(np.abs(after)), .981)
        self.assertLess(abs(after[0, 0]-before[-1, 0]), .1)

    def test_spotify_unified_display_and_controls(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as td:
            store = Settings(Path(td) / 'settings.sqlite3'); radio = Radio(store)
            try:
                solo = radio.soloist; solo._connected = True
                solo._on_message(json.dumps({'type':'playback_state','status':'playing','is_active':True,
                    'position':{'position_ms':30000,'speed':0}, 'volume':40,
                    'item':{'decorations':{'identity':{'name':'Test'},'playback':{'duration_ms':120000},
                    'visual_identity':{'cover':[{'url':'https://i.scdn.co/image/test'}]},
                    'creators':[{'entity':{'decorations':{'identity':{'name':'Artist'}}}}]}}}))
                self.assertEqual(radio.stateMap['trackInfo'][:2], ['Test','Artist'])
                self.assertEqual(radio.stateMap['coverUrl'], 'https://i.scdn.co/image/test')
                self.assertAlmostEqual(radio.stateMap['audioProgress'], .25)
                with patch.object(solo, 'toggle') as toggle, patch.object(solo, 'setVolume') as volume:
                    radio.encoderEvent(1, 'short', 0); toggle.assert_called_once()
                    radio.encoderEvent(1, 'rotate', 1); volume.assert_called_once_with(42)
                    radio.command('left')
                    volume.assert_called_with(38)
                    self.assertEqual(radio.overlay, 'SPOTIFY VOLUM|38%')
                    radio.setValue('mode', 10)
                    radio.encoderEvent(1, 'short', 0)
                    self.assertEqual(toggle.call_count, 2)
                    self.assertIsNone(radio.audio)
                self.assertNotIn(11, radio.state['enabled_modes'])
            finally:
                radio.timer.stop(); store.close()

    def test_spotify_does_not_produce_simulated_spectrum(self):
        with tempfile.TemporaryDirectory() as td:
            store = Settings(Path(td) / 'settings.sqlite3'); radio = Radio(store)
            try:
                radio.soloist._connected = True
                radio.soloist._active = True
                radio.soloist._playing = True
                radio.tick()
                self.assertTrue(radio.stateMap['spotifyActive'])
                self.assertFalse(radio.stateMap['signalLive'])
                self.assertTrue(all(value == 0 for value in radio.spectrum))
            finally:
                radio.timer.stop(); store.close()

    def test_spotify_picks_largest_valid_artwork(self):
        from radionette.soloist import Soloist
        solo = Soloist()
        solo._on_message(json.dumps({'type': 'track_changed', 'item': {'decorations': {
            'visual_identity': {'cover': [
                {'size': 'small', 'url': 'https://i.scdn.co/image/small'},
                {'size': 'xlarge', 'url': 'https://evil.example/image/fake'},
                {'size': 'large', 'url': 'https://i.scdn.co/image/large'},
                {'size': 'xlarge', 'url': 'https://i.scdn.co/image/xlarge'},
                {'size': 'default', 'url': 'https://i.scdn.co/image/default'},
            ]}}}}))
        self.assertEqual(solo.cover, 'https://i.scdn.co/image/xlarge')

    def test_met_forecast_maps_missing_values_without_fabrication(self):
        data = {'properties':{'timeseries':[{'time':'2026-01-01T12:00:00Z','data':{
            'instant':{'details':{'air_temperature':2.5,'wind_speed':3.2}},
            'next_1_hours':{'summary':{'symbol_code':'partlycloudy_day'}}}}]}}
        value = parse_forecast(json.dumps(data).encode())
        self.assertEqual(value['temperature'], 2.5)
        self.assertEqual(value['condition'], 'partlycloudy')
        self.assertIsNone(value['pressure'])

    def test_met_response_and_cached_not_modified(self):
        from unittest.mock import Mock
        body = json.dumps({'properties': {'timeseries': [{'time':'2026-01-01T12:00:00Z',
            'data': {'instant': {'details': {'air_temperature': 2.5}}}}]}}).encode()
        weather = MetWeather()
        reply = Mock(); reply.attribute.return_value = 200; reply.readAll.return_value = body
        reply.rawHeader.side_effect = lambda name: b'Wed, 01 Jan 2025 12:00:00 GMT' if name == 'Last-Modified' else b''
        weather._reply = reply; weather._finished()
        self.assertEqual(weather.data['temperature'], 2.5)
        self.assertEqual(weather.status, 'MET · værvarsel')
        self.assertTrue(weather._modified)
        cached = weather.data.copy()
        reply = Mock(); reply.attribute.return_value = 304; reply.rawHeader.return_value = b''
        weather._reply = reply; weather._finished()
        self.assertEqual(weather.data, cached)

    def test_closed_weather_reply_is_ignored(self):
        from unittest.mock import Mock
        weather = MetWeather()
        reply = Mock(); reply.attribute.side_effect = RuntimeError('Qt object deleted')
        weather._reply = reply
        weather._finished()
        self.assertEqual(weather.data, {})

    def test_unavailable_home_assistant_weather_falls_back_to_met(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as td:
            store = Settings(Path(td) / 'settings.sqlite3'); radio = Radio(store)
            try:
                radio._met.data = {'id': 'met.silsand', 'available': True, 'temperature': 2}
                unavailable = [{'id': 'weather.home', 'available': False}]
                with patch.object(type(radio.ha.lighting), 'online', new_callable=lambda: property(lambda self: True)), \
                     patch.object(type(radio.ha.lighting), 'weather', new_callable=lambda: property(lambda self: unavailable)):
                    self.assertEqual(radio.stateMap['weatherData']['id'], 'met.silsand')
            finally:
                radio.timer.stop(); store.close()

if __name__ == "__main__":
    unittest.main()
