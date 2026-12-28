"""Hardware boundaries; no pins or power controls are assumed."""
from abc import ABC, abstractmethod

class EncoderAdapter(ABC):
    @abstractmethod
    def start(self): ...
    @abstractmethod
    def close(self): ...

class SimulatedEncoderAdapter(EncoderAdapter):
    def __init__(self, router):
        self.router = router
    def start(self):
        pass
    def close(self):
        pass

class DisplayBacklight(ABC):
    @abstractmethod
    def set_level(self, percent): ...

class NoHardwareBacklight(DisplayBacklight):
    def set_level(self, percent):
        # The GUI can simulate brightness; HDMI backlight is display-specific.
        pass
