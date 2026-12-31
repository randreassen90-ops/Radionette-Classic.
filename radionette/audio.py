"""Opt-in local audio playback through a specifically selected Qt audio device."""
from pathlib import Path
import time
import numpy as np
from PySide6.QtCore import QObject, Signal, QUrl, QTimer, QByteArray, QBuffer, QIODevice, Qt
from PySide6.QtMultimedia import QAudioBufferOutput, QAudioFormat, QAudioOutput, QAudioSink, QMediaDevices, QMediaPlayer, QMediaMetaData
from PySide6.QtGui import QImage, QPixmap
from .equalizer import Equalizer, RATE

def metadata_fields(metadata):
    """Use metadata supplied by the current source; do not look up artwork online."""
    def text(key):
        value = metadata.value(key)
        if isinstance(value, (list, tuple)):
            value = ", ".join(str(v) for v in value if v)
        return str(value).strip()[:120] if value is not None else ""
    title = text(QMediaMetaData.Key.Title)
    artist = text(QMediaMetaData.Key.ContributingArtist) or text(QMediaMetaData.Key.AlbumArtist)
    album = text(QMediaMetaData.Key.AlbumTitle)
    image = metadata.value(QMediaMetaData.Key.CoverArtImage)
    if not isinstance(image, (QImage, QPixmap)):
        image = metadata.value(QMediaMetaData.Key.ThumbnailImage)
    if isinstance(image, QPixmap): image = image.toImage()
    art = ""
    if isinstance(image, QImage) and not image.isNull():
        image = image.scaled(512,512,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation)
        data=QByteArray(); buffer=QBuffer(data); buffer.open(QIODevice.OpenModeFlag.WriteOnly)
        if image.save(buffer,"PNG") and data.size() <= 2_000_000:
            art = "data:image/png;base64," + bytes(data.toBase64()).decode("ascii")
        buffer.close()
    return title, artist, album, art

def list_outputs():
    return [(bytes(device.id()).hex(), device.description()) for device in QMediaDevices.audioOutputs()]

class LocalAudio(QObject):
    changed = Signal()
    processed = Signal(object)

    def __init__(self, files, device_hex, max_percent=20, parent=None, stations=None):
        super().__init__(parent)
        self.stations = list(stations or [])
        self.is_radio = bool(self.stations)
        if not files and not self.is_radio:
            raise ValueError("Velg minst én lokal lydfil.")
        self.files = []
        for name in files:
            path = Path(name).expanduser().resolve()
            if not path.is_file():
                raise ValueError(f"Lydfil finnes ikke: {path}")
            self.files.append(path)
        if not isinstance(device_hex, str) or not device_hex:
            raise ValueError("Velg en lydutgang.")
        try:
            selected_id = bytes.fromhex(device_hex)
        except ValueError:
            raise ValueError("Ugyldig lydutgang. Oppdater og velg på nytt.") from None
        if not selected_id or not 1 <= max_percent <= 100:
            raise ValueError("Ugyldig utgang eller maksimal lydstyrke (1–100).")
        devices = QMediaDevices.audioOutputs()
        match = next((device for device in devices if bytes(device.id()) == selected_id), None)
        if match is None:
            raise ValueError("Valgt lydutgang er ikke tilgjengelig. Oppdater utgangene.")
        self.device_id = selected_id
        self.device_name = match.description()
        self.max_percent = max_percent
        self.index = 0
        self.available = True
        self.status = "Klar"
        self._meta_title = self._meta_artist = self._meta_album = self._meta_art = ""
        self.monitor = QMediaDevices(self)
        self.eq = Equalizer()
        self.pcm_format = QAudioFormat()
        self.pcm_format.setSampleRate(RATE)
        self.pcm_format.setChannelCount(2)
        self.pcm_format.setSampleFormat(QAudioFormat.SampleFormat.Float)
        self.sink_format = QAudioFormat(self.pcm_format)
        if not match.isFormatSupported(self.sink_format):
            self.sink_format.setSampleFormat(QAudioFormat.SampleFormat.Int16)
        if not match.isFormatSupported(self.sink_format):
            raise ValueError("Lydutgangen støtter ikke 48 kHz stereo float eller 16-bit PCM.")
        # QMediaPlayer drives a muted clock stream; only the processed sink is audible.
        self.clock_output = QAudioOutput(match, self)
        self.clock_output.setVolume(0.0)
        self.output = QAudioSink(match, self.sink_format, self)
        self.output.setVolume(self.max_percent / 100.0)
        self.output.setBufferSize(int(RATE * self.sink_format.bytesPerFrame() * .2))
        self._device = None
        self._pending = bytearray()
        self._started = False
        self._source_needs_reload = False
        self.written_bytes = 0
        self._received_any = False
        self._last_buffer_at = time.monotonic()
        self._pump_timer = QTimer(self)
        self._pump_timer.setInterval(10)
        self._pump_timer.timeout.connect(self._pump)
        self.player = QMediaPlayer(self)
        self.player.setAudioOutput(self.clock_output)
        self.buffer_output = QAudioBufferOutput(self.pcm_format, self)
        self.player.setAudioBufferOutput(self.buffer_output)
        self.buffer_output.audioBufferReceived.connect(self._on_audio_buffer)
        self.player.playbackStateChanged.connect(self._state_changed)
        self.player.positionChanged.connect(self._position_changed)
        self.player.durationChanged.connect(self._position_changed)
        self.player.metaDataChanged.connect(self._metadata_changed)
        self.player.mediaStatusChanged.connect(self._media_status)
        self.player.errorOccurred.connect(self._error)
        self.monitor.audioOutputsChanged.connect(self._outputs_changed)
        self.player.setSource(self._source())

    def _source(self):
        return QUrl(self.stations[self.index]["url"]) if self.is_radio else QUrl.fromLocalFile(str(self.files[self.index]))

    @property
    def playing(self):
        return self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState

    @property
    def title(self):
        return self._meta_title or (self.stations[self.index]["name"] if self.is_radio else self.files[self.index].stem)

    @property
    def artist(self): return self._meta_artist

    @property
    def album(self): return self._meta_album

    @property
    def cover(self): return self._meta_art

    def _metadata_changed(self):
        self._meta_title, self._meta_artist, self._meta_album, self._meta_art = metadata_fields(self.player.metaData())
        self.changed.emit()

    @property
    def progress(self):
        duration = self.player.duration()
        return max(0.0, min(1.0, self.player.position() / duration)) if duration > 0 else 0.0

    @property
    def duration_text(self):
        seconds = max(0, self.player.duration() // 1000)
        return f"{seconds // 60}:{seconds % 60:02d}" if seconds else "--:--"

    def set_volume(self, value):
        # Sample-level ramp; the sink retains the configured hard output cap.
        if self.available:
            self.eq.set_volume(value)

    def configure_equalizer(self, gains, enabled=True, bass=0, treble=0, q_values=None, mid=0):
        self.eq.configure(gains, enabled, bass, treble, q_values, mid)

    def toggle(self):
        if not self.available:
            self.changed.emit(); return
        if self.playing:
            self.player.pause()
            self.output.suspend()
            self._pump_timer.stop()
        else:
            if self._source_needs_reload:
                self.player.setSource(self._source())
                self._source_needs_reload = False
            if not self._started:
                self._device = self.output.start()
                if self._device is None:
                    self._fail("Kunne ikke åpne behandlet lydutgang")
                    return
                self._started = True
            else:
                self.output.resume()
            self._last_buffer_at = time.monotonic()
            self._pump_timer.start()
            self.player.play()

    def stop(self):
        """Stop and reset the stream while retaining the selected source."""
        self._pump_timer.stop()
        self._started = False
        self.output.stop()
        self.player.stop()
        self.player.setSource(QUrl())
        self._source_needs_reload = True
        self._pending.clear()
        self._received_any = False
        self.eq.reset_stream()
        self._meta_title = self._meta_artist = self._meta_album = self._meta_art = ""
        if self.available:
            self.status = "Stoppet"
        self.changed.emit()

    def navigate(self, direction):
        if not self.available:
            return
        was_playing = self.playing
        self.player.stop()
        self.output.stop()
        self._pump_timer.stop()
        self._pending.clear()
        self._started = False
        self._received_any = False
        self.eq.reset_stream()
        self.index = (self.index + direction) % len(self.stations if self.is_radio else self.files)
        self._meta_title = self._meta_artist = self._meta_album = self._meta_art = ""
        self.player.setSource(self._source())
        self._source_needs_reload = False
        if was_playing:
            self.toggle()
        self.changed.emit()

    def _on_audio_buffer(self, buffer):
        if not self.available or not self._started or not buffer.isValid():
            return
        try:
            fmt = buffer.format()
            if fmt.sampleRate() != RATE or fmt.channelCount() != 2 or fmt.sampleFormat() != QAudioFormat.SampleFormat.Float:
                raise ValueError("Dekoderen leverte ikke 48 kHz stereo float PCM")
            pcm = np.frombuffer(bytes(buffer.data()), dtype=np.float32).reshape(-1, 2)
            if not len(pcm):
                return
            first_buffer = not self._received_any
            self._received_any = True
            if first_buffer and self.is_radio:
                self.status = "Spiller"
                self.changed.emit()
            result = self.eq.process(pcm)
            self._last_buffer_at = time.monotonic()
            if self.sink_format.sampleFormat() == QAudioFormat.SampleFormat.Int16:
                raw = np.round(result * 32767).astype(np.int16).tobytes()
            else:
                raw = result.tobytes()
            if len(self._pending) + len(raw) > RATE * self.sink_format.bytesPerFrame() * 2:
                raise RuntimeError("Lydbehandlingens kø er full")
            self._pending.extend(raw)
            self.processed.emit(result)
            self._pump()
        except Exception as exc:
            self._fail("Lydbehandling feilet: " + str(exc))

    def _pump(self):
        if self.available and self.playing and time.monotonic() - self._last_buffer_at > (20 if self.is_radio else 5):
            self._fail("Ingen dekodede lydprøver fra Qt; kontroller lydformat og backend")
            return
        if not self.available or not self._device or not self._pending:
            return
        frame_bytes = self.sink_format.bytesPerFrame()
        free = self.output.bytesFree()
        count = min(len(self._pending), free - (free % frame_bytes))
        if count > 0:
            written = self._device.write(bytes(self._pending[:count]))
            if written < 0:
                self._fail("Kunne ikke skrive til lydutgangen")
            elif written:
                self.written_bytes += written
                del self._pending[:written]

    def _fail(self, message):
        if not self.available:
            return
        self.available = False
        self.output.setVolume(0.0)
        self.output.stop()
        self._pump_timer.stop()
        self._pending.clear()
        self.player.stop()
        self.status = message
        self.changed.emit()

    def _state_changed(self, state):
        if self.available:
            self.status = ("Kobler til · venter på lyd" if self.is_radio and not self._received_any else "Spiller") if self.playing else "Pauset / stoppet"
        self.changed.emit()

    def _media_status(self, status):
        if status == QMediaPlayer.MediaStatus.EndOfMedia and self._started and not self._received_any:
            self._fail("Ingen dekodede lydprøver fra Qt; kontroller lydformat og backend")

    def _position_changed(self, *_):
        self.changed.emit()

    def _error(self, error, message):
        if error != QMediaPlayer.Error.NoError:
            self._fail("Lydfeil: " + (message or str(error)))

    def _outputs_changed(self):
        if self.available and not any(bytes(device.id()) == self.device_id for device in QMediaDevices.audioOutputs()):
            self._fail("Lydutgang frakoblet · start på nytt")

    def close(self):
        self.available = False
        self.output.setVolume(0.0)
        self.output.stop()
        self._pump_timer.stop()
        self._pending.clear()
        self.player.stop()
        self.player.setSource(QUrl())
