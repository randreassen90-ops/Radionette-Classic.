"""Explicitly run input-only Pi 5 GPIO diagnostics outside the UI."""
import argparse
import sys
from threading import Event
from .pi_gpio import PiEncoderAdapter, load_config

def main():
    parser = argparse.ArgumentParser(description="Vis encoderhendelser uten å styre radioen.")
    parser.add_argument("config", help="JSON-konfigurasjon med fem encodere")
    args = parser.parse_args()
    adapter = None
    try:
        adapter = PiEncoderAdapter(load_config(args.config),
            lambda n, d: print(f"Encoder {n}: {'medurs' if d > 0 else 'moturs'}", flush=True),
            lambda n, down, t: print(f"Encoder {n}: {'trykket' if down else 'sluppet'}", flush=True))
        adapter.start()
        print("GPIO-test aktiv. Drei og trykk; avslutt med Ctrl+C.", flush=True)
        Event().wait()
    except KeyboardInterrupt:
        return 0
    except (OSError, ImportError, RuntimeError, ValueError) as exc:
        print(f"GPIO-test feilet: {exc}", file=sys.stderr)
        return 2
    finally:
        if adapter is not None:
            adapter.close()

if __name__ == "__main__":
    raise SystemExit(main())
