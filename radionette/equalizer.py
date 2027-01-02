"""Streaming stereo equalizer for the local PCM path.

The filter runs on actual decoded samples. Hardware/DSP crossover protection is
outside this module. Digital sample limiting is not a true-peak limiter.
"""
import math
import numpy as np
from scipy.signal import sosfilt, sosfreqz

FREQUENCIES = (31.5, 63, 125, 250, 500, 1000, 2000, 4000, 8000, 16000)
PRESETS = {
    "Flat": [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],
    "Varm": [2, 3, 3, 2, 1, 0, 0, -1, -1, -1],
    "Detaljert": [-1, 0, 0, 0, 0, 1, 2, 3, 3, 2],
    "Tale": [-3, -3, -2, -1, 1, 3, 4, 3, 0, -2],
    "Natt": [-3, -2, -1, 0, 1, 1, 1, 0, -2, -3],
    "Pop": [1, 2, 1, 0, -1, 0, 1, 2, 2, 1],
    "Rock": [1, 2, 2, 0, -1, 0, 1, 2, 2, 1],
    "Jazz": [1, 1, 1, 1, 0, 1, 1, 1, 1, 0],
    "Klassisk": [0, 0, 0, 0, 0, 0, 1, 1, 1, 1],
    "Elektronisk": [2, 3, 2, 0, -1, 0, 1, 2, 2, 1],
    "Hip-hop": [2, 3, 2, 0, -1, 0, 1, 1, 1, 0],
    "Akustisk": [-1, 0, 0, 0, 1, 1, 2, 1, 1, 0],
}
USER_PROFILE_NAMES = ("Egen 1", "Egen 2", "Egen 3")
PROFILE_NAMES = (*PRESETS, *USER_PROFILE_NAMES)
RATE = 48000

def peaking(frequency, gain_db, q=1.4, rate=RATE):
    a = 10 ** (gain_db / 40)
    w = 2 * math.pi * frequency / rate
    alpha = math.sin(w) / (2 * q)
    c = math.cos(w)
    a0 = 1 + alpha / a
    return np.array([(1+alpha*a)/a0, -2*c/a0, (1-alpha*a)/a0, 1., -2*c/a0, (1-alpha/a)/a0])

def shelf(frequency, gain_db, high=False, rate=RATE):
    a = 10 ** (gain_db / 40)
    w = 2 * math.pi * frequency / rate
    c = math.cos(w)
    beta = math.sqrt(2 * a) * math.sin(w)
    if high:
        b0 = a*((a+1)+(a-1)*c+beta); b1 = -2*a*((a-1)+(a+1)*c); b2 = a*((a+1)+(a-1)*c-beta)
        a0 = (a+1)-(a-1)*c+beta; a1 = 2*((a-1)-(a+1)*c); a2 = (a+1)-(a-1)*c-beta
    else:
        b0 = a*((a+1)-(a-1)*c+beta); b1 = 2*a*((a-1)-(a+1)*c); b2 = a*((a+1)-(a-1)*c-beta)
        a0 = (a+1)+(a-1)*c+beta; a1 = -2*((a-1)+(a+1)*c); a2 = (a+1)+(a-1)*c-beta
    return np.array([b0/a0, b1/a0, b2/a0, 1., a1/a0, a2/a0])

def coefficients(gains, bass=0., treble=0., q=1.4, rate=RATE, mid=0.):
    widths = [q] * 10 if np.isscalar(q) else q
    if len(gains) != 10 or len(widths) != 10:
        raise ValueError("Ti bånd kreves")
    return np.stack([shelf(120, bass, rate=rate), *[peaking(f, g, width, rate) for f, g, width in zip(FREQUENCIES, gains, widths)], shelf(8000, treble, high=True, rate=rate), peaking(1000, mid, .7, rate)])

class Equalizer:
    """Stateful two-channel IIR with smoothed controls and sample peak ceiling."""
    def __init__(self, rate=RATE):
        self.rate = rate
        self.target = np.zeros(13, dtype=np.float64)
        self.current = self.target.copy()
        self.target_q = np.full(10, 1.4)
        self.current_q = self.target_q.copy()
        self.zi = np.zeros((13, 2, 2), dtype=np.float64)
        self.volume = 0.0
        self.target_volume = 0.0
        self.preamp = 10 ** (-3 / 20)
        self.analysis = np.zeros((0, 2), dtype=np.float32)
        self.rms = np.zeros(2, dtype=np.float64)
        self.spectrum = [0.0] * 64
        self.limited = False
        self._grid = 2 * np.pi * np.geomspace(10, self.rate * .499, 512) / self.rate
        self._cached_parameters = None
        self._cached_sos = None
        self._cached_preamp = 10 ** (-3 / 20)
        self._analysis_since_update = 0
        self._spectrum_layout = {}

    def configure(self, gains, enabled=True, bass=0, treble=0, q_values=None, mid=0):
        if len(gains) != 10 or not all(math.isfinite(float(v)) for v in gains):
            raise ValueError("Equalizeren krever ti gyldige båndverdier")
        if not all(math.isfinite(float(v)) for v in (bass, mid, treble)):
            raise ValueError("Ugyldig tonekontroll")
        if q_values is not None:
            if len(q_values) != 10 or not all(math.isfinite(float(v)) for v in q_values):
                raise ValueError("Ti gyldige Q-verdier kreves")
            self.target_q = np.clip(q_values, .5, 3).astype(np.float64)
        self.target = np.array([np.clip(bass, -10, 10), *np.clip(gains if enabled else [0]*10, -6, 6), np.clip(treble, -10, 10), np.clip(mid, -10, 10)], dtype=np.float64)

    def set_volume(self, percent):
        self.target_volume = float(np.clip(percent, 0, 100)) / 100

    def reset_stream(self):
        self.zi.fill(0)
        self.volume = 0.0
        self.analysis = np.zeros((0, 2), dtype=np.float32)
        self.rms.fill(0)
        self.spectrum = [0.0] * 64
        self._analysis_since_update = 0

    def process(self, samples):
        x = np.asarray(samples, dtype=np.float64)
        if x.ndim != 2 or x.shape[1] != 2:
            raise ValueError("Forventet stereo PCM")
        x = np.clip(np.nan_to_num(x, nan=0., posinf=0., neginf=0.), -4, 4)
        result = np.empty_like(x)
        self.limited = False
        for start in range(0, len(x), 256):
            chunk = x[start:start+256]
            n = len(chunk)
            smoothing = 1 - math.exp(-n / (0.05 * self.rate))
            self.current += (self.target - self.current) * smoothing
            self.current_q += (self.target_q - self.current_q) * smoothing
            # Snap to the target after smoothing has converged, allowing the
            # steady-state coefficients and headroom estimate to be reused.
            if np.max(np.abs(self.current - self.target)) < 1e-5:
                self.current[:] = self.target
            if np.max(np.abs(self.current_q - self.target_q)) < 1e-5:
                self.current_q[:] = self.target_q
            parameters = np.concatenate((self.current, self.current_q))
            if self._cached_parameters is None or not np.array_equal(parameters, self._cached_parameters):
                self._cached_sos = coefficients(self.current[1:11], self.current[0], self.current[11], q=self.current_q, rate=self.rate, mid=self.current[12])
                # Recalculate headroom whenever filters change; retain the dense
                # grid so narrow boosts remain included in the estimate.
                _, response = sosfreqz(self._cached_sos, worN=self._grid)
                peak = max(1.0, float(np.max(np.abs(response))))
                self._cached_preamp = 10 ** (-3 / 20) / peak
                self._cached_parameters = parameters.copy()
            target_preamp = self._cached_preamp
            filtered, self.zi = sosfilt(self._cached_sos, chunk, axis=0, zi=self.zi)
            ramp = 1 - np.exp(-np.arange(1, n+1) / (0.05 * self.rate))
            preamps = self.preamp + (target_preamp - self.preamp) * ramp
            volumes = self.volume + (self.target_volume - self.volume) * ramp
            self.preamp, self.volume = float(preamps[-1]), float(volumes[-1])
            output = filtered * (preamps * volumes)[:, None]
            self.limited = self.limited or bool(np.any(np.abs(output) > .98))
            result[start:start+n] = np.clip(output, -.98, .98)
        out = result.astype(np.float32)
        if len(out):
            measured = np.sqrt(np.mean(out.astype(np.float64)**2, axis=0))
            # Quicker attack makes the needles respond promptly; slower release
            # keeps them readable without changing the audio signal.
            times = np.where(measured > self.rms, .05, .22)
            weight = np.exp(-len(out) / (self.rate * times))
            self.rms = weight*self.rms + (1-weight)*measured
            self.analysis = np.concatenate((self.analysis, out))[-16384:]
            self._analysis_since_update += len(out)
            if len(self.analysis) >= 2048 and self._analysis_since_update >= self.rate // 20:
                self._analysis_since_update = 0
                # Long window resolves bass; short window makes mids and treble
                # respond quickly instead of waiting for the full bass window.
                low = self._spectrum_amplitudes(self.analysis)
                high = self._spectrum_amplitudes(self.analysis[-2048:])
                edges = np.geomspace(20, 20000, 65)
                centers = np.sqrt(edges[:-1] * edges[1:])
                values = np.where(centers < 350, low, high)
                # Show weaker real signals at normal listening levels. This is
                # display scaling only; the samples sent to the output are unchanged.
                self.spectrum = np.clip((20*np.log10(values + 1e-7)+80)/75, 0, 1).tolist()
        return out

    def _spectrum_amplitudes(self, samples):
        """Logarithmic bands from real stereo PCM, including narrow bass bins."""
        size = len(samples)
        cached = self._spectrum_layout.get(size)
        if cached is None:
            freqs = np.fft.rfftfreq(size, 1/self.rate)
            edges = np.geomspace(20, 20000, 65)
            bounds = np.searchsorted(freqs, edges)
            nonempty = np.flatnonzero(bounds[1:] > bounds[:-1])
            empty = np.flatnonzero(bounds[1:] == bounds[:-1])
            cached = (np.hanning(size)[:, None], freqs, edges, bounds, nonempty, empty)
            if len(self._spectrum_layout) >= 10:
                self._spectrum_layout.clear()
            self._spectrum_layout[size] = cached
        window, freqs, edges, bounds, nonempty, empty = cached
        transformed = np.fft.rfft(samples * window, axis=0)
        # Combine channel energy so opposite-phase stereo does not disappear.
        fft = np.sqrt(np.mean(np.abs(transformed)**2, axis=1)) / (size/2)
        values = np.zeros(64)
        if len(nonempty):
            starts = bounds[nonempty]
            ends = bounds[nonempty + 1]
            values[nonempty] = np.maximum.reduceat(fft, np.r_[starts, ends[-1]])[:-1]
        if len(empty):
            centers = np.sqrt(edges[empty] * edges[empty + 1])
            values[empty] = np.interp(centers, freqs, fft)
        return values
