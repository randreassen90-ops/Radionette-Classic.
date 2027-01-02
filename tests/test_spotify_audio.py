import unittest
import time
from unittest.mock import Mock, patch
import numpy as np
from PySide6.QtCore import QCoreApplication, QObject, QThread, Signal, Slot
from PySide6.QtMultimedia import QAudioFormat
from radionette.equalizer import Equalizer
from radionette.spotify_audio import PcmProcessor, SpotifyAudio, physical_output

class SpotifyAudioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def test_rejects_virtual_output_to_prevent_feedback(self):
        virtual = Mock()
        virtual.description.return_value = 'CABLE Input (VB-Audio Virtual Cable)'
        virtual.isNull.return_value = False
        with patch('radionette.spotify_audio.QMediaDevices') as devices:
            devices.defaultAudioOutput.return_value = virtual
            with self.assertRaises(ValueError):
                physical_output()

    def test_audio_engine_runs_and_shuts_down_on_own_thread(self):
        class FakeEngine(QObject):
            changed = Signal()
            def __init__(self, output_id, max_percent):
                super().__init__()
                self.available = True; self.status = 'ready'; self._received_any = False
                self.spectrum = (0.0,)*64; self.rms = (0.0, 0.0)
                self.configured_thread = None
            @Slot(object)
            def configure_from_tuple(self, values):
                self.configured_thread = QThread.currentThread()
            @Slot()
            def shutdown(self):
                self.close(); QThread.currentThread().quit()
            def close(self): self.available = False
        with patch('radionette.spotify_audio.cable_input'), patch('radionette.spotify_audio.physical_output'), \
             patch('radionette.spotify_audio._SpotifyAudioEngine', FakeEngine):
            bridge = SpotifyAudio()
            try:
                bridge.configure_equalizer([0]*10)
                deadline = time.monotonic()+3
                while time.monotonic()<deadline:
                    self.app.processEvents()
                    if bridge._thread.engine and bridge._thread.engine.configured_thread: break
                    time.sleep(.01)
                self.assertIsNotNone(bridge._thread.engine)
                self.assertIs(bridge._thread.engine.configured_thread, bridge._thread)
                self.assertNotEqual(bridge._thread, self.app.thread())
            finally:
                bridge.close()
            self.assertFalse(bridge._thread.isRunning())

    def test_spectrum_bands_match_multiresolution_reference(self):
        eq = Equalizer(); eq.set_volume(100)
        t = np.arange(12000) / 48000
        tone = .1*np.sin(2*np.pi*1000*t)
        eq.process(np.column_stack((tone, tone)))
        edges = np.geomspace(20, 20000, 65)
        reference = []
        for i in range(64):
            center = np.sqrt(edges[i]*edges[i+1])
            pcm = eq.analysis if center < 350 else eq.analysis[-2048:]
            mono = pcm.mean(axis=1)
            fft = np.abs(np.fft.rfft(mono*np.hanning(len(mono))))/(len(mono)/2)
            freqs = np.fft.rfftfreq(len(mono), 1/48000)
            band = fft[(freqs>=edges[i]) & (freqs<edges[i+1])]
            amplitude = float(np.max(band)) if len(band) else float(np.interp(center, freqs, fft))
            reference.append(float(np.clip((20*np.log10(amplitude+1e-7)+80)/75,0,1)))
        np.testing.assert_allclose(eq.spectrum, reference, atol=1e-12)

    def test_quiet_upper_frequencies_are_visible_without_invented_signal(self):
        edges = np.geomspace(20, 20000, 65)
        for frequency in (6000, 10000, 16000):
            with self.subTest(frequency=frequency):
                eq = Equalizer(); eq.set_volume(20)
                t = np.arange(24000) / 48000
                tone = .02 * np.sin(2*np.pi*frequency*t)
                eq.process(np.column_stack((tone, tone)))
                band = int(np.searchsorted(edges, frequency) - 1)
                self.assertGreater(eq.spectrum[band], .1)
                eq.process(np.zeros((18000, 2), dtype=np.float32))
                self.assertLess(eq.spectrum[band], .01)

    def test_spectrum_tracks_fast_high_frequency_transients(self):
        eq = Equalizer(); eq.set_volume(100)
        eq.process(np.zeros((24000, 2), dtype=np.float32))
        t = np.arange(2400)/48000
        tone = .2*np.sin(2*np.pi*4000*t)
        eq.process(np.column_stack((tone, tone)))
        edges = np.geomspace(20, 20000, 65)
        band = int(np.searchsorted(edges, 4000) - 1)
        active = eq.spectrum[band]
        self.assertGreater(active, .6)
        eq.process(np.zeros((2400, 2), dtype=np.float32))
        self.assertLess(eq.spectrum[band], active*.25)

    def test_opposite_phase_stereo_remains_visible(self):
        eq = Equalizer(); eq.set_volume(100)
        t = np.arange(10000)/48000
        tone = .15*np.sin(2*np.pi*1000*t)
        eq.process(np.column_stack((tone, -tone)))
        edges = np.geomspace(20, 20000, 65)
        band = int(np.searchsorted(edges, 1000) - 1)
        self.assertGreater(eq.spectrum[band], .5)

    def test_low_frequency_bands_use_measured_signal_not_empty_bins(self):
        eq = Equalizer(); eq.set_volume(100)
        t = np.arange(48000) / 48000
        tone = .2*np.sin(2*np.pi*45*t)
        eq.process(np.column_stack((tone, tone)))
        edges = np.geomspace(20, 20000, 65)
        nearby = [eq.spectrum[i] for i in range(64) if 38 <= np.sqrt(edges[i]*edges[i+1]) <= 53]
        self.assertGreater(len(nearby), 1)
        self.assertTrue(all(value > 0 for value in nearby))

    def test_pcm_is_equalized_and_feeds_meters(self):
        worker = PcmProcessor()
        try:
            gains = [0.0] * 10; gains[5] = 6
            worker.configure(gains, True, 0, 0, None, 0)
            t = np.arange(12000) / 48000
            tone = .1*np.sin(2*np.pi*1000*t)
            worker.submit(np.column_stack((tone,tone)).astype(np.float32).tobytes())
            raw, frames, signal, spectrum, rms, error = worker.output.get(timeout=3)
            output = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
            self.assertEqual(frames, len(tone))
            self.assertTrue(signal)
            self.assertEqual(error, '')
            self.assertGreater(max(rms), 0)
            self.assertGreater(max(spectrum), 0)
            self.assertLessEqual(float(np.max(np.abs(output))), .981)
            self.assertFalse(np.allclose(output[:, 0], tone))
        finally:
            worker.close()
        self.assertFalse(worker.thread.is_alive())

if __name__ == '__main__': unittest.main()
