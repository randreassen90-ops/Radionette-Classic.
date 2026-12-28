import math
import struct
import tempfile
import unittest
import wave
from pathlib import Path
from radionette.i2s_test_tone import write_tone

class ToneTests(unittest.TestCase):
    def test_quiet_stereo_format_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "tone.wav"
            write_tone(path)
            with wave.open(str(path), "rb") as wav:
                self.assertEqual((wav.getnchannels(), wav.getsampwidth(), wav.getframerate(), wav.getnframes()), (2, 2, 48000, 144000))
                samples = struct.unpack("<" + "h" * (144000 * 2), wav.readframes(144000))
                self.assertLessEqual(max(map(abs, samples)), 328)
                self.assertGreater(max(map(abs, samples)), 300)
                self.assertEqual(samples[::2], samples[1::2])
            with self.assertRaises(FileExistsError): write_tone(path)

if __name__ == "__main__": unittest.main()
