"""Create a quiet, finite stereo measurement tone; does not play audio."""
import argparse
import math
import struct
import wave
from pathlib import Path

RATE, DURATION, FREQ, AMPLITUDE = 48000, 3, 440, 0.01  # -40 dBFS; not a volume safety guarantee

def write_tone(path):
    path = Path(path)
    # Exclusive creation protects the user's existing files.
    with path.open("xb") as raw:
        with wave.open(raw, "wb") as wav:
            wav.setnchannels(2); wav.setsampwidth(2); wav.setframerate(RATE)
            frames = bytearray()
            for n in range(RATE * DURATION):
                fade = min(1.0, n / (RATE * .05), (RATE * DURATION - 1 - n) / (RATE * .05))
                value = round(32767 * AMPLITUDE * fade * math.sin(2 * math.pi * FREQ * n / RATE))
                frames.extend(struct.pack("<hh", value, value))
            wav.writeframes(frames)

def main():
    parser = argparse.ArgumentParser(description="Lager et lavt, tre sekunders 48 kHz stereo testsignal uten å spille det av.")
    parser.add_argument("output", help="Ny WAV-fil; eksisterende filer overskrives ikke")
    args = parser.parse_args()
    write_tone(args.output)
    print(f"Lagret {args.output}. Ingen avspilling ble startet.")

if __name__ == "__main__": main()
