"""Screen dimming from a selected Home Assistant illuminance sensor."""
import math


def display_brightness(settings, sensors, online):
    maximum = max(5, min(100, int(settings.get("brightness", 100))))
    if not settings.get("auto_brightness"):
        return maximum, "Manuell lysstyrke"
    ident = settings.get("ha_light_sensor", "")
    if not ident:
        return maximum, "Automatisk: velg en lyssensor. Bruker fast lysstyrke inntil da."
    entry = next((item for item in sensors if item.get("id") == ident), None) if online else None
    if not entry or not entry.get("available") or not (entry.get("device_class") == "illuminance" or entry.get("unit", "").lower() in ("lx", "lux")):
        return maximum, "Lyssensor utilgjengelig. Bruker fast lysstyrke."
    try:
        lux = float(entry.get("state"))
        if not math.isfinite(lux) or not 0 <= lux <= 200000:
            raise ValueError()
    except (ValueError, TypeError, OverflowError):
        return maximum, "Ugyldig sensorverdi. Bruker fast lysstyrke."
    auto = round(15 + 85 * min(1, math.log1p(lux) / math.log1p(500)))
    return min(maximum, auto), "Automatisk fra " + entry.get("name", ident) + " (" + format(lux, "g") + " lx)"
