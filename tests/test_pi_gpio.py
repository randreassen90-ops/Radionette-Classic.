import copy
import json
import tempfile
import threading
import time
import unittest
from pathlib import Path

from PySide6.QtCore import QCoreApplication, QEventLoop, QTimer
from radionette.encoders import EncoderRouter
from radionette.pi_gpio import PiEncoderAdapter, find_rp1_chip, load_config

EXAMPLE = Path(__file__).resolve().parents[1] / "config" / "encoders.pi5.example.json"

class FakeDevice:
    made = []
    fail_at = 0
    def __init__(self, *args, **kwargs):
        if self.fail_at and len(self.made) == self.fail_at:
            raise RuntimeError("input busy")
        self.args, self.kwargs, self.closed = args, kwargs, False
        self.made.append(self)
    def close(self):
        self.closed = True

class PiGpioTests(unittest.TestCase):
    def setUp(self):
        FakeDevice.made = []
        FakeDevice.fail_at = 0
        self.config = load_config(EXAMPLE)

    def test_config_rejects_duplicates_i2s_pins_and_wrong_types(self):
        cases = []
        duplicate = copy.deepcopy(self.config); duplicate[1]["pin_a"] = duplicate[0]["pin_a"]; cases.append(duplicate)
        reserved = copy.deepcopy(self.config); reserved[0]["pin_a"] = 18; cases.append(reserved)
        duplicate_id = copy.deepcopy(self.config); duplicate_id[1]["id"] = 1; cases.append(duplicate_id)
        bad_bool = copy.deepcopy(self.config); bad_bool[0]["reverse"] = "false"; cases.append(bad_bool)
        for items in cases:
            with self.subTest(items=items), tempfile.TemporaryDirectory() as td:
                path = Path(td) / "config.json"; path.write_text(json.dumps({"encoders": items}))
                with self.assertRaises(ValueError): load_config(path)

    def test_chip_discovery_requires_unique_rp1_label(self):
        with tempfile.TemporaryDirectory() as td:
            root = Path(td); chip = root / "gpiochip4"; (chip / "of_node").mkdir(parents=True); (chip / "of_node" / "compatible").write_bytes(b"raspberrypi,rp1-gpio\0")
            self.assertEqual(find_rp1_chip(root), 4)
            other = root / "gpiochip9"; (other / "of_node").mkdir(parents=True); (other / "of_node" / "compatible").write_bytes(b"raspberrypi,rp1-gpio\0")
            with self.assertRaises(RuntimeError): find_rp1_chip(root)

    def test_rotation_buttons_and_close(self):
        self.config[0]["reverse"] = True
        self.config[0]["steps_per_event"] = 2
        events = []
        adapter = PiEncoderAdapter(self.config, lambda *v: events.append(("rotate", *v)),
                                   lambda *v: events.append(("button", *v)),
                                   backend=(FakeDevice, FakeDevice, object()), clock=lambda: 10.0)
        adapter.start()
        self.assertEqual(len(FakeDevice.made), 10)
        rotary, button = FakeDevice.made[:2]
        self.assertEqual(rotary.kwargs["max_steps"], 0)
        self.assertTrue(button.kwargs["pull_up"])
        rotary.when_rotated_clockwise(); rotary.when_rotated_clockwise()
        button.when_pressed(); button.when_released()
        self.assertEqual(events, [("rotate", 1, -1), ("button", 1, True, 10.0), ("button", 1, False, 10.0)])
        adapter.close()
        rotary.when_rotated_clockwise(); button.when_pressed()
        self.assertEqual(len(events), 3)
        self.assertTrue(all(d.closed for d in FakeDevice.made))
        adapter.close()

    def test_partial_start_failure_closes_all_open_inputs(self):
        FakeDevice.fail_at = 4
        adapter = PiEncoderAdapter(self.config, lambda *v: None, lambda *v: None,
                                   backend=(FakeDevice, FakeDevice, object()))
        with self.assertRaises(RuntimeError): adapter.start()
        self.assertEqual(len(FakeDevice.made), 4)
        self.assertTrue(all(d.closed for d in FakeDevice.made))

    def test_gpiozero_mock_quadrature_and_button(self):
        try:
            from gpiozero import Button, RotaryEncoder
            from gpiozero.pins.mock import MockFactory
        except ImportError:
            self.skipTest("gpiozero er en valgfri Raspberry Pi-avhengighet")
        factory = MockFactory(); events = []
        adapter = PiEncoderAdapter(self.config, lambda *v: events.append(("rotate", *v)),
                                   lambda *v: events.append(("button", v[0], v[1])),
                                   backend=(RotaryEncoder, Button, factory))
        try:
            adapter.start()
            a, b, switch = (factory.pin(n) for n in (17, 27, 22))
            a.drive_low(); b.drive_low(); a.drive_high(); b.drive_high()
            switch.drive_low(); time.sleep(.05); switch.drive_high(); time.sleep(.05)
            turns = [v for v in events if v[0] == "rotate"]
            self.assertEqual(len(turns), 1)
            self.assertEqual(turns[0][1], 1)
            self.assertIn(turns[0][2], (-1, 1))
            self.assertEqual([v for v in events if v[0] == "button"], [("button", 1, True), ("button", 1, False)])
        finally:
            adapter.close(); factory.close()

    def test_queued_gpio_events_reach_radio_thread_and_router(self):
        from PySide6.QtCore import QObject, Slot
        from radionette.app import GpioBridge
        app = QCoreApplication.instance() or QCoreApplication([])
        events, thread_ids = [], []
        class Receiver(QObject):
            def __init__(self):
                super().__init__()
                self.router = EncoderRouter(lambda *v: events.append(v))
            @Slot(int, str, int)
            def encoderEvent(self, n, kind, delta):
                thread_ids.append(threading.get_ident()); self.router.rotate(n, delta)
            @Slot(int, bool, float)
            def physicalButton(self, n, down, stamp):
                thread_ids.append(threading.get_ident()); self.router.button_edge(n, down, stamp)
        receiver = Receiver(); bridge = GpioBridge(receiver)
        worker = threading.Thread(target=lambda: (bridge.rotated.emit(1, "rotate", 1), bridge.button.emit(2, True, 1.0), bridge.button.emit(2, False, 2.0)))
        worker.start(); worker.join()
        loop = QEventLoop(); QTimer.singleShot(50, loop.quit); loop.exec()
        self.assertEqual(events, [("volume", 1)])  # encoder 2 long press has no configured action
        self.assertEqual(thread_ids, [threading.get_ident()] * 3)
        self.assertEqual(receiver.router.pressed, {})

if __name__ == "__main__": unittest.main()
