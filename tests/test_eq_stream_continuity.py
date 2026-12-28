"""End-to-end signal measurements; the physical output remains muted."""
import math
import tempfile
import time
import unittest
import wave
from pathlib import Path

import numpy as np
from PySide6.QtCore import QEventLoop, QTimer
from PySide6.QtGui import QGuiApplication
from radionette.audio import LocalAudio, list_outputs

RATE = 48000
DURATION = 8

def wait_until(predicate, timeout):
    end = time.monotonic() + timeout
    while time.monotonic() < end and not predicate():
        loop = QEventLoop()
        QTimer.singleShot(20, loop.quit)
        loop.exec()
    return predicate()

class StreamContinuityTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QGuiApplication.instance() or QGuiApplication([])

    def test_eq_volume_and_sink_continuity_on_decoded_audio(self):
        outputs = list_outputs()
        if not outputs:
            self.skipTest("Ingen Qt-lydutgang tilgjengelig")
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "measurement.wav"
            t = np.arange(RATE * DURATION) / RATE
            tone = (np.sin(2 * math.pi * 440 * t) * 0.25 * 32767).astype("<i2")
            samples = np.column_stack((tone, tone))
            with wave.open(str(path), "wb") as wav:
                wav.setnchannels(2); wav.setsampwidth(2); wav.setframerate(RATE)
                wav.writeframes(samples.tobytes())
            audio = LocalAudio([str(path)], outputs[0][0])
            audio.output.setVolume(0)  # Never change or unmute the system output.
            audio.set_volume(100)
            buffers, events, idle = [], {}, []
            count = [0]
            was_active = [False]
            last_state = [None]
            poll_count = [0]

            def poll_sink_state():
                state = audio.output.state()
                poll_count[0] += 1
                if state.name == "ActiveState":
                    was_active[0] = True
                elif state.name == "IdleState" and was_active[0] and last_state[0] != "IdleState":
                    idle.append(count[0])
                last_state[0] = state.name

            def got(block):
                buffers.append(block.copy())
                count[0] += len(block)
                if count[0] >= int(1.2 * RATE) and "cut" not in events:
                    gains = [0.0] * 10; gains[4] = -6
                    events["cut"] = count[0]
                    audio.configure_equalizer(gains)
                if count[0] >= int(2.6 * RATE) and "bypass" not in events:
                    events["bypass"] = count[0]
                    audio.configure_equalizer([0.0] * 10, enabled=False)
                if count[0] >= int(4.0 * RATE) and "half" not in events:
                    events["half"] = count[0]
                    audio.set_volume(50)
                if count[0] >= int(5.3 * RATE) and "full" not in events:
                    events["full"] = count[0]
                    audio.set_volume(100)
                if count[0] >= int(6.4 * RATE) and "boost" not in events:
                    events["boost"] = count[0]
                    audio.configure_equalizer([6, -6, 6, -6, 6, -6, 6, -6, 6, -6],
                                              enabled=True, bass=6, treble=-6, q_values=[3.0]*10)
                if count[0] >= int(7.1 * RATE) and "flat" not in events:
                    events["flat"] = count[0]
                    audio.configure_equalizer([0.0]*10, q_values=[1.4]*10)

            poll_timer = QTimer()
            poll_timer.setInterval(5)
            poll_timer.timeout.connect(poll_sink_state)
            poll_timer.start()
            audio.processed.connect(got)
            try:
                audio.toggle()
                self.assertTrue(wait_until(lambda: count[0] >= RATE * DURATION, 14), audio.status)
                self.assertTrue(wait_until(lambda: not audio._pending, 3), audio.status)
                output = np.concatenate(buffers)[:, 0]
                self.assertEqual(len(output), RATE * DURATION)
                self.assertEqual(audio.written_bytes, len(output) * audio.sink_format.bytesPerFrame())
                self.assertTrue(audio.available, audio.status)
                def rms(start, seconds=.5):
                    part = output[int(start):int(start + seconds * RATE)]
                    return float(np.sqrt(np.mean(part.astype(np.float64) ** 2)))
                flat = rms(.6 * RATE)
                cut = rms(events["cut"] + .5 * RATE)
                bypass = rms(events["bypass"] + .5 * RATE)
                half = rms(events["half"] + .5 * RATE)
                full = rms(events["full"] + .5 * RATE)
                cut_db = 20 * math.log10(cut / flat)
                bypass_db = 20 * math.log10(bypass / flat)
                half_db = 20 * math.log10(half / full)
                self.assertGreater(cut_db, -7)
                self.assertLess(cut_db, -4)
                self.assertLess(abs(bypass_db), .5)
                self.assertLess(abs(half_db + 6.02), .5)
                # Compare transition slopes with the natural slope of the 440 Hz input.
                baseline_step = float(np.max(np.abs(np.diff(output[int(.6*RATE):int(1.1*RATE)]))))
                transition_steps = []
                for index in events.values():
                    region = output[index-64:index+int(.35*RATE)]
                    transition_steps.append(float(np.max(np.abs(np.diff(region)))))
                self.assertLess(max(transition_steps), baseline_step * 2)
                self.assertLessEqual(float(np.max(np.abs(output))), .981)
                # Idle after data begins and before the final buffer indicates an underrun.
                underruns = [n for n in idle if 0 < n < RATE * DURATION - 4096]
                self.assertTrue(was_active[0], "Lydutgangen ble aldri observert som aktiv")
                self.assertGreater(poll_count[0], 100)
                print(f"\nEQ-måling: kutt={cut_db:.2f} dB, bypass={bypass_db:.2f} dB, halv volum={half_db:.2f} dB; "
                      f"prøver={len(output)}, største sprang/baseline={max(transition_steps)/baseline_step:.2f}, "
                      f"observerte utgangsavbrudd={len(underruns)}, statusmålinger={poll_count[0]}", flush=True)
                self.assertEqual(underruns, [], "Qt-lydutgangen gikk tom under avspilling")
            finally:
                poll_timer.stop()
                audio.close()
                wait_until(lambda: audio.player.mediaStatus().name == "NoMedia", 2)

if __name__ == "__main__": unittest.main()
