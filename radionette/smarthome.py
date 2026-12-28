"""Offline simulator and replaceable smart-home provider contract.

No real devices are controlled by this module.
"""
from abc import ABC, abstractmethod
from copy import deepcopy

class SmartHomeProvider(ABC):
    @abstractmethod
    def snapshot(self): ...
    @abstractmethod
    def command(self, action, value=None): ...
    def close(self):
        pass

class SimulatedHome(SmartHomeProvider):
    def __init__(self):
        self.online = True
        self.lights = {"Stue": True, "Kjøkken": False, "Soverom": False}
        self.brightness = 65
        self.scene = "Hjemme"
        self.camera_active = False
        self.camera = "Inngang"
        self.indoor = 21.4
        self.power = 0.84
        self.door_open = False

    def snapshot(self):
        return {"simulated": True, "online": self.online, "lights": deepcopy(self.lights),
                "brightness": self.brightness, "scene": self.scene,
                "camera": self.camera, "camera_active": self.camera_active,
                "indoor": self.indoor, "outdoor": 4.2, "humidity": 44,
                "power": self.power, "today": 12.6, "door": "Åpen" if self.door_open else "Lukket", "motion": "Ingen bevegelse"}

    def command(self, action, value=None):
        if action == "network":
            self.online = bool(value)
        elif action == "simulate_indoor":
            self.indoor = max(-20., min(50., float(value)))
        elif action == "simulate_power":
            self.power = max(0., min(20., float(value)))
        elif action == "simulate_door":
            self.door_open = bool(value)
        elif action == "leave_camera":
            self.camera_active = False
        elif not self.online:
            return False
        elif action == "light" and value in self.lights:
            self.lights[value] = not self.lights[value]
        elif action == "brightness":
            self.brightness = max(0, min(100, int(value)))
        elif action == "scene" and value in ("Hjemme", "Borte", "Kveld", "Natt"):
            self.scene = value
        elif action == "camera":
            self.camera = str(value)
            self.camera_active = True
        else:
            return False
        return True

    def close(self):
        self.camera_active = False

class UnavailableHome(SmartHomeProvider):
    """Fail-closed placeholder for a future asynchronous integration."""
    def snapshot(self):
        return {"simulated": False, "online": False}
    def command(self, action, value=None):
        return False
