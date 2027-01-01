"""Opt-in realtime PCM bridge from a virtual audio cable to a physical output."""
import queue
import threading
import numpy as np
from PySide6.QtCore import QObject, Signal, Slot, QThread, QTimer
from PySide6.QtMultimedia import QAudio, QAudioFormat, QAudioSink, QAudioSource, QMediaDevices
from .equalizer import Equalizer, RATE


def is_virtual_cable(device):
    name = device.description().casefold()
    return 'vb-audio' in name or 'vb audio' in name


def cable_input():
    matches = [d for d in QMediaDevices.audioInputs()
               if is_virtual_cable(d) and 'cable output' in d.description().casefold()]
    if len(matches) != 1:
        raise ValueError('Fant ikke én entydig CABLE Output fra VB-Audio. Kontroller driveren.')
    return matches[0]


def physical_output(selected_id=b''):
    outputs = QMediaDevices.audioOutputs()
    if selected_id:
        output = next((d for d in outputs if bytes(d.id()) == selected_id), None)
        if output is None:
            raise ValueError('Valgt lydutgang er ikke tilgjengelig.')
    else:
        output = QMediaDevices.defaultAudioOutput()
    if output.isNull() or is_virtual_cable(output):
        raise ValueError('Velg en fysisk høyttalerutgang før du aktiverer Spotify-EQ.')
    return output


class PcmProcessor:
    """Single ordered worker; bounded queues prevent unbounded latency or memory."""
    def __init__(self, is_int16=False):
        self.is_int16 = is_int16
        self.eq = Equalizer()
        self.eq.set_volume(100)
        self.lock = threading.Lock()
        self.input = queue.Queue(maxsize=64)
        self.output = queue.Queue(maxsize=64)
        self.stop_event = threading.Event()
        self.thread = threading.Thread(target=self._run, name='Spotify-EQ', daemon=True)
        self.thread.start()

    def configure(self, *args):
        with self.lock:
            self.eq.configure(*args)

    def submit(self, raw):
        self.input.put_nowait(raw)

    def _run(self):
        while not self.stop_event.is_set():
            try:
                raw = self.input.get(timeout=.05)
            except queue.Empty:
                continue
            try:
                if self.is_int16:
                    pcm = np.frombuffer(raw, dtype=np.int16).reshape(-1, 2).astype(np.float32) / 32768.0
                else:
                    pcm = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
                has_signal = bool(np.any(np.abs(pcm) > 1e-6))
                with self.lock:
                    result = self.eq.process(pcm)
                    spectrum = tuple(self.eq.spectrum)
                    rms = tuple(float(v) for v in self.eq.rms)
                encoded = np.round(result * 32767).astype(np.int16).tobytes() if self.is_int16 else result.tobytes()
                self.output.put_nowait((encoded, len(result), has_signal, spectrum, rms, ''))
            except Exception as exc:
                try:
                    self.output.put_nowait((b'', 0, False, (), (), str(exc)))
                except queue.Full:
                    pass
                self.stop_event.set()

    def close(self):
        self.stop_event.set()
        self.thread.join(timeout=2)


class _SpotifyAudioEngine(QObject):
    changed = Signal()

    def __init__(self, output_id=b'', max_percent=20, parent=None):
        super().__init__(parent)
        if not 1 <= max_percent <= 100:
            raise ValueError('Ugyldig maksimal lydstyrke.')
        source_device = cable_input()
        output_device = physical_output(output_id)
        self.input_id = bytes(source_device.id())
        self.output_id = bytes(output_device.id())
        self.device_name = output_device.description()
        self.available = False
        self._received_any = False
        self._input_pending = bytearray()
        self._output_pending = bytearray()
        self.received_frames = 0
        self.written_bytes = 0
        self.underruns = 0
        self._primed = False
        self._sink_was_active = False
        self.spectrum = (0.0,) * 64
        self.rms = (0.0, 0.0)
        self.status = 'Klargjør Spotify-lyd'
        self.format = QAudioFormat()
        self.format.setSampleRate(RATE)
        self.format.setChannelCount(2)
        self.format.setSampleFormat(QAudioFormat.SampleFormat.Float)
        if not source_device.isFormatSupported(self.format) or not output_device.isFormatSupported(self.format):
            self.format.setSampleFormat(QAudioFormat.SampleFormat.Int16)
        if not source_device.isFormatSupported(self.format) or not output_device.isFormatSupported(self.format):
            raise ValueError('Kabel og høyttaler må støtte 48 kHz stereo float eller 16-bit PCM.')
        self.source = QAudioSource(source_device, self.format, self)
        self.sink = QAudioSink(output_device, self.format, self)
        self.sink.setVolume(max_percent / 100.0)
        self.source.setBufferSize(int(RATE * self.format.bytesPerFrame() * .8))
        self.sink.setBufferSize(int(RATE * self.format.bytesPerFrame() * .8))
        self._prebuffer_bytes = int(RATE * self.format.bytesPerFrame() * .4)
        self.processor = PcmProcessor(self.format.sampleFormat() == QAudioFormat.SampleFormat.Int16)
        self.monitor = QMediaDevices(self)
        self.monitor.audioInputsChanged.connect(self._check_devices)
        self.monitor.audioOutputsChanged.connect(self._check_devices)
        self.timer = QTimer(self)
        self.timer.setInterval(5)
        self.timer.timeout.connect(self._pump)
        self._sink_device = self.sink.start()
        if self._sink_device is None:
            self.processor.close()
            raise ValueError('Kunne ikke åpne høyttalerutgangen.')
        self._source_device = self.source.start()
        if self._source_device is None:
            self.sink.stop()
            self.processor.close()
            raise ValueError('Kunne ikke åpne den virtuelle lydkabelen.')
        self.available = True
        self._source_device.readyRead.connect(self._read)
        self.timer.start()
        self.status = 'Spotify-EQ aktiv · venter på lyd'

    def configure_equalizer(self, gains, enabled=True, bass=0, treble=0, q_values=None, mid=0):
        self.processor.configure(gains, enabled, bass, treble, q_values, mid)

    @Slot(object)
    def configure_from_tuple(self, settings):
        self.configure_equalizer(*settings)

    @Slot()
    def shutdown(self):
        self.close()
        QThread.currentThread().quit()

    def _read(self):
        if not self.available:
            return
        self._input_pending.extend(bytes(self._source_device.readAll()))
        frame_size = self.format.bytesPerFrame()
        count = len(self._input_pending) // frame_size * frame_size
        if not count:
            return
        raw = bytes(self._input_pending[:count])
        del self._input_pending[:count]
        try:
            self.processor.submit(raw)
        except queue.Full:
            self._fail('Lydbehandlingen rekker ikke å behandle signalet.')

    def _pump(self):
        if not self.available:
            return
        errors = (self.source.error(), self.sink.error())
        if any(error not in (QAudio.Error.NoError, QAudio.Error.UnderrunError) for error in errors):
            self._fail('Den virtuelle lydkabelen eller høyttalerutgangen feilet: ' + ', '.join(error.name for error in errors))
            return
        try:
            while True:
                raw, frames, signal, spectrum, rms, error = self.processor.output.get_nowait()
                if error:
                    self._fail('Spotify-lydfeil: ' + error)
                    return
                self.received_frames += frames
                self.spectrum, self.rms = spectrum, rms
                if signal and not self._received_any:
                    self._received_any = True
                    self.status = 'Spotify-lyd via equalizer'
                    self.changed.emit()
                self._output_pending.extend(raw)
                if len(self._output_pending) > RATE * self.format.bytesPerFrame():
                    self._fail('Lydutgangen rekker ikke å spille av signalet.')
                    return
        except queue.Empty:
            pass
        sink_state = self.sink.state()
        if sink_state == QAudio.State.ActiveState:
            self._sink_was_active = True
        elif self._primed and self._sink_was_active and sink_state == QAudio.State.IdleState:
            self.underruns += 1
            self._primed = False
            self._sink_was_active = False
        if not self._primed:
            if len(self._output_pending) < self._prebuffer_bytes:
                return
            self._primed = True
        frame_size = self.format.bytesPerFrame()
        count = min(len(self._output_pending), self.sink.bytesFree())
        count -= count % frame_size
        if count:
            written = self._sink_device.write(bytes(self._output_pending[:count]))
            if written < 0:
                self._fail('Kunne ikke skrive Spotify-lyd til høyttaleren.')
            elif written:
                del self._output_pending[:written]
                self.written_bytes += written

    def _check_devices(self):
        if (not any(bytes(d.id()) == self.input_id for d in QMediaDevices.audioInputs()) or
                not any(bytes(d.id()) == self.output_id for d in QMediaDevices.audioOutputs())):
            self._fail('Spotify-lydenhet frakoblet.')

    def _fail(self, message):
        self.close()
        self.status = message
        self.changed.emit()

    def close(self):
        self.available = False
        self.timer.stop()
        self.source.stop()
        self.sink.setVolume(0)
        self.sink.stop()
        self.processor.close()
        self._input_pending.clear()
        self._output_pending.clear()
        self._received_any = False
        self.spectrum = (0.0,) * 64
        self.rms = (0.0, 0.0)


class _SpotifyAudioThread(QThread):
    ready = Signal()
    failed = Signal(str)
    updated = Signal()
    configure_requested = Signal(object)
    stop_requested = Signal()

    def __init__(self, output_id, max_percent, parent=None):
        super().__init__(parent)
        self.output_id, self.max_percent = output_id, max_percent
        self.engine = None

    def run(self):
        try:
            engine = _SpotifyAudioEngine(self.output_id, self.max_percent)
            self.engine = engine
            self.configure_requested.connect(engine.configure_from_tuple)
            self.stop_requested.connect(engine.shutdown)
            engine.changed.connect(self.updated.emit)
            if self.isInterruptionRequested():
                engine.close()
                return
            self.ready.emit()
            self.exec()
            if engine.available:
                engine.close()
        except Exception as exc:
            self.failed.emit(str(exc))


class SpotifyAudio(QObject):
    """GUI-facing adapter; all Qt audio I/O and DSP run off the UI thread."""
    changed = Signal()

    def __init__(self, output_id=b'', max_percent=20, parent=None):
        super().__init__(parent)
        if not 1 <= max_percent <= 100:
            raise ValueError('Ugyldig maksimal lydstyrke.')
        # Validate synchronously so a bad output never starts a background path.
        cable_input()
        physical_output(output_id)
        self._status = 'Starter Spotify-EQ …'
        self._failed = False
        self._closed = False
        self._pending_config = None
        self._thread = _SpotifyAudioThread(output_id, max_percent, self)
        self._thread.ready.connect(self._on_ready)
        self._thread.updated.connect(self.changed)
        self._thread.failed.connect(self._on_failed)
        self._thread.start()

    @property
    def available(self):
        engine = self._thread.engine
        return not self._closed and not self._failed and (engine is None or engine.available)

    @property
    def status(self):
        engine = self._thread.engine
        return engine.status if engine is not None and not self._failed and not self._closed else self._status

    @property
    def _received_any(self):
        engine = self._thread.engine
        return bool(engine and engine._received_any and engine.available)

    @property
    def spectrum(self):
        engine = self._thread.engine
        return engine.spectrum if engine else (0.0,) * 64

    @property
    def rms(self):
        engine = self._thread.engine
        return engine.rms if engine else (0.0, 0.0)

    @property
    def received_frames(self):
        engine = self._thread.engine
        return engine.received_frames if engine else 0

    @property
    def written_bytes(self):
        engine = self._thread.engine
        return engine.written_bytes if engine else 0

    @property
    def underruns(self):
        engine = self._thread.engine
        return engine.underruns if engine else 0

    @Slot()
    def _on_ready(self):
        if self._closed:
            return
        if self._pending_config is not None:
            self._thread.configure_requested.emit(self._pending_config)
        self.changed.emit()

    @Slot(str)
    def _on_failed(self, message):
        self._failed = True
        self._status = message
        self.changed.emit()

    def configure_equalizer(self, gains, enabled=True, bass=0, treble=0, q_values=None, mid=0):
        self._pending_config = (list(gains), enabled, bass, treble, list(q_values) if q_values is not None else None, mid)
        if self._thread.engine is not None:
            self._thread.configure_requested.emit(self._pending_config)

    def close(self):
        if self._closed:
            return
        self._closed = True
        self._status = 'Spotify-EQ er avslått.'
        self._thread.requestInterruption()
        self._thread.stop_requested.emit()
        if not self._thread.wait(4000):
            self._status = 'Lydtråden kunne ikke avsluttes.'
