"""MET Locationforecast for the configured Silsand default, without blocking the UI."""
import json
import math
import time
from email.utils import parsedate_to_datetime

from PySide6.QtCore import QObject, QTimer, QUrl, Signal
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest

URL = 'https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=69.245&lon=17.952'
AGENT = b'Radionette-Symfoni/1.0 (https://github.com/randreassen90-ops/Radionette-Classic.)'


def parse_forecast(raw):
    data = json.loads(raw)
    first = data['properties']['timeseries'][0]
    values = first['data']['instant']['details']
    def number(key):
        value = values.get(key)
        return float(value) if type(value) in (int, float) and math.isfinite(value) else None
    symbol = (first['data'].get('next_1_hours') or first['data'].get('next_6_hours') or {}).get('summary', {}).get('symbol_code', '')
    return {'id':'met.silsand', 'name':'Silsand', 'available':True,
            'temperature':number('air_temperature'), 'temperature_unit':'°C',
            'wind_speed':number('wind_speed'), 'wind_speed_unit':'m/s',
            'pressure':number('air_pressure_at_sea_level'), 'pressure_unit':'hPa',
            'condition':str(symbol).replace('_day','').replace('_night','').replace('_polartwilight',''),
            'updated':str(first.get('time') or '')[:40]}


class MetWeather(QObject):
    changed = Signal()
    def __init__(self, parent=None):
        super().__init__(parent)
        self.network = QNetworkAccessManager(self)
        self.data = {}; self.status = 'Venter på værdata'; self._reply = None
        self._next = 0.; self._modified = b''

    def refresh(self):
        if self._reply or time.time() < self._next: return
        request = QNetworkRequest(QUrl(URL))
        request.setRawHeader(b'User-Agent', AGENT)
        if self._modified: request.setRawHeader(b'If-Modified-Since', self._modified)
        request.setTransferTimeout(15000)
        self.status = 'Henter værvarsel fra MET'; self.changed.emit()
        self._reply = self.network.get(request)
        self._reply.finished.connect(self._finished)

    def _finished(self):
        reply = self._reply; self._reply = None
        # Copy the response before parsing: the owning Qt objects may be
        # destroyed while Python runs (for example while a window closes).
        try:
            code = reply.attribute(QNetworkRequest.Attribute.HttpStatusCodeAttribute)
            expires_raw = bytes(reply.rawHeader('Expires'))
            modified = bytes(reply.rawHeader('Last-Modified'))
            raw = bytes(reply.readAll()) if code == 200 else b''
            reply.deleteLater()
        except RuntimeError:
            return
        now = time.time(); self._next = now + 3600
        try:
            expires = expires_raw.decode('ascii')
            if expires: self._next = max(self._next, parsedate_to_datetime(expires).timestamp())
        except (ValueError, TypeError, UnicodeError, OverflowError): pass
        try:
            if code == 304 and self.data:
                self.status = 'MET · værvarsel'
            elif code == 200:
                if len(raw) > 2_000_000: raise ValueError('Svar for stort')
                self.data = parse_forecast(raw)
                self._modified = modified
                self.status = 'MET · værvarsel'
            else:
                self.status = 'MET utilgjengelig' + (' · viser siste varsel' if self.data else '')
                self._next = now + 900
        except (KeyError, ValueError, TypeError, IndexError, json.JSONDecodeError):
            self.status = 'Ugyldig værdata fra MET' + (' · viser siste varsel' if self.data else '')
            self._next = now + 900
        try:
            self.changed.emit()
        except RuntimeError:
            pass  # The owner was closed while this response was being parsed.
