import unittest
import numpy as np
from scipy.signal import sosfreqz
from radionette.equalizer import Equalizer, FREQUENCIES, PRESETS, coefficients

class EqualizerTests(unittest.TestCase):
    def test_each_band_has_its_requested_center_response(self):
        for i, frequency in enumerate(FREQUENCIES):
            gains = [0.0] * 10; gains[i] = 6
            sos = coefficients(gains)
            _, value = sosfreqz(sos, worN=[2*np.pi*frequency/48000])
            self.assertAlmostEqual(20*np.log10(abs(value[0])), 6, places=5)
            gains[i] = -6
            _, value = sosfreqz(coefficients(gains), worN=[2*np.pi*frequency/48000])
            self.assertAlmostEqual(20*np.log10(abs(value[0])), -6, places=5)

    def test_flat_shelves_and_presets(self):
        _, flat = sosfreqz(coefficients([0]*10), worN=1024)
        self.assertLess(np.max(np.abs(np.abs(flat)-1)), 1e-9)
        for gains in PRESETS.values():
            self.assertEqual(len(gains), 10)
            self.assertTrue(all(-6 <= v <= 6 for v in gains))
        _, bass = sosfreqz(coefficients([0]*10, bass=6), worN=[2*np.pi*30/48000,2*np.pi*10000/48000])
        self.assertGreater(abs(bass[0]), abs(bass[1])*1.7)
        _, treble = sosfreqz(coefficients([0]*10, treble=6), worN=[2*np.pi*30/48000,2*np.pi*16000/48000])
        self.assertGreater(abs(treble[1]), abs(treble[0])*1.7)

    def test_stream_processes_real_pcm_and_bounds_sample_peaks(self):
        eq=Equalizer(); eq.configure([6]*10, bass=10, treble=10); eq.set_volume(100)
        x=np.ones((12000,2),dtype=np.float32)
        output=eq.process(x)
        self.assertTrue(np.isfinite(output).all())
        self.assertLessEqual(np.max(np.abs(output)), .981)
        self.assertGreater(np.max(np.abs(output)), .01)
        self.assertEqual(len(eq.spectrum), 64)
        self.assertTrue(np.any(eq.rms > 0))

    def test_music_presets_color_actual_pcm_as_their_filters_predict(self):
        frequencies = np.array([200, 1000, 8000])
        t = np.arange(48000) / 48000
        mono = sum(.05 * np.sin(2*np.pi*f*t) for f in frequencies)
        pcm = np.column_stack((mono, mono)).astype(np.float32)
        for name in ("Pop", "Rock", "Jazz", "Klassisk", "Elektronisk", "Hip-hop", "Akustisk"):
            with self.subTest(preset=name):
                eq = Equalizer()
                eq.configure(PRESETS[name]); eq.set_volume(100)
                output = eq.process(pcm)[-12000:, 0]
                spectrum = np.abs(np.fft.rfft(output))
                actual = spectrum[(frequencies / 4).astype(int)]
                _, response = sosfreqz(coefficients(PRESETS[name]), worN=2*np.pi*frequencies/48000)
                measured_db = 20*np.log10(actual / actual[1])
                expected_db = 20*np.log10(np.abs(response / response[1]))
                np.testing.assert_allclose(measured_db, expected_db, atol=.15)

    def test_vu_meter_has_fast_attack_and_slower_release(self):
        eq = Equalizer(); eq.set_volume(100)
        sample = np.full((4800, 2), .4, dtype=np.float32)
        output = eq.process(sample)
        measured = np.sqrt(np.mean(output.astype(np.float64)**2, axis=0))
        self.assertTrue(np.all(eq.rms > measured*.65))
        before = eq.rms.copy()
        eq.process(np.zeros_like(sample))
        np.testing.assert_allclose(eq.rms / before, np.exp(-.1/.22), atol=1e-5)
        self.assertTrue(np.all(eq.rms < before))

    def test_volume_and_bypass_change_smoothly(self):
        eq=Equalizer(); eq.configure([6]*10); eq.set_volume(100)
        x=np.full((4096,2), .1, dtype=np.float32)
        first=eq.process(x)
        eq.configure([6]*10,enabled=False)
        second=eq.process(x)
        self.assertLess(abs(float(second[0,0]-first[-1,0])), .02)
        eq.set_volume(0)
        third=eq.process(x)
        self.assertLess(abs(float(third[0,0]-second[-1,0])), .02)
        self.assertLess(abs(float(third[-1,0])), abs(float(third[0,0])))

    def test_low_frequency_changes_do_not_create_large_discontinuities(self):
        eq=Equalizer(); eq.set_volume(100)
        n=np.arange(40000); signal=(.3*np.sin(2*np.pi*63*n/48000)).astype(np.float32)
        pcm=np.column_stack((signal,signal))
        out1=eq.process(pcm[:20000]); gains=[0.0]*10;gains[1]=6
        eq.configure(gains)
        out2=eq.process(pcm[20000:])
        output=np.concatenate((out1[:,0],out2[:,0]))
        self.assertLess(np.max(np.abs(np.diff(output))), .02)

if __name__ == "__main__": unittest.main()
