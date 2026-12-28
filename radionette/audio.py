"""Opt-in local audio playback through a specifically selected Qt audio device."""
from pathlib import Path
from PySide6.QtCore import QObject, Signal, QUrl
from PySide6.QtMultimedia import QAudioOutput, QMediaDevices, QMediaPlayer

def list_outputs():
    return [(bytes(device.id()).hex(), device.description()) for device in QMediaDevices.audioOutputs()]

class LocalAudio(QObject):
    changed = Signal()

    def __init__(self, files, device_hex, max_percent=20, parent=None):
        super().__init__(parent)
        if not files:
            raise ValueError("Velg minst én lokal lydfil.")
        self.files = []
        for name in files:
            path = Path(name).expanduser().resolve()
            if not path.is_file():
                raise ValueError(f"Lydfil finnes ikke: {path}")
            self.files.append(path)
        if not isinstance(device_hex, str) or not device_hex:
            raise ValueError("Velg en lydutgang med --audio-device.")
        try:
            selected_id = bytes.fromhex(device_hex)
        except ValueError:
            raise ValueError("Lydutgangens ID må være hex fra --list-audio-devices.") from None
        if not selected_id or not 1 <= max_percent <= 100:
            raise ValueError("Ugyldig utgang eller maksimal lydstyrke (1–100).")
        devices = QMediaDevices.audioOutputs()
        match = next((device for device in devices if bytes(device.id()) == selected_id), None)
        if match is None:
            raise ValueError("Valgt lydutgang er ikke tilgjengelig. List utgangene på nytt.")
        self.device_id = selected_id
        self.device_name = match.description()
        self.max_percent = max_percent
        self.index = 0
        self.available = True
        self.status = "Klar · volum 0"
        self.monitor = QMediaDevices(self)
        self.output = QAudioOutput(match, self)
        self.output.setVolume(0.0)
        self.player = QMediaPlayer(self)
        self.player.setAudioOutput(self.output)
        self.player.playbackStateChanged.connect(self._state_changed)
        self.player.positionChanged.connect(self._position_changed)
        self.player.durationChanged.connect(self._position_changed)
        self.player.errorOccurred.connect(self._error)
        self.monitor.audioOutputsChanged.connect(self._outputs_changed)
        self.player.setSource(QUrl.fromLocalFile(str(self.files[0])))

    @property
    def playing(self):
        return self.player.playbackState() == QMediaPlayer.PlaybackState.PlayingState

    @property
    def title(self):
        return self.files[self.index].stem

    @property
    def progress(self):
        duration = self.player.duration()
        return max(0.0, min(1.0, self.player.position() / duration)) if duration > 0 else 0.0

    @property
    def duration_text(self):
        seconds = max(0, self.player.duration() // 1000)
        return f"{seconds // 60}:{seconds % 60:02d}" if seconds else "--:--"

    def set_volume(self, value):
        # Per-stream linear gain; no mixer, amplifier or system volume changes.
        if self.available:
            self.output.setVolume(max(0, min(100, int(value))) / 100.0 * self.max_percent / 100.0)

    def toggle(self):
        if not self.available:
            self.changed.emit(); return
        if self.playing:
            self.player.pause()
        else:
            self.player.play()

    def navigate(self, direction):
        if not self.available:
            return
        was_playing = self.playing
        self.player.stop()
        self.index = (self.index + direction) % len(self.files)
        self.player.setSource(QUrl.fromLocalFile(str(self.files[self.index])))
        if was_playing:
            self.player.play()
        self.changed.emit()

    def _state_changed(self, state):
        if self.available:
            self.status = "Spiller" if self.playing else "Pauset / stoppet"
        self.changed.emit()

    def _position_changed(self, *_):
        self.changed.emit()

    def _error(self, error, message):
        if error != QMediaPlayer.Error.NoError:
            self.available = False
            self.output.setVolume(0.0)
            self.player.stop()
            self.status = "Lydfeil: " + (message or str(error))
            self.changed.emit()

    def _outputs_changed(self):
        if self.available and not any(bytes(device.id()) == self.device_id for device in QMediaDevices.audioOutputs()):
            self.available = False
            self.output.setVolume(0.0)
            self.player.stop()
            self.status = "Lydutgang frakoblet · start på nytt"
            self.changed.emit()

    def close(self):
        self.available = False
        self.output.setVolume(0.0)
        self.player.stop()
        self.player.setSource(QUrl())
