"""Opt-in online station discovery; favorites remain available offline."""
import json
import re
from urllib.parse import urlsplit
from PySide6.QtCore import QObject, Property, Signal, Slot, QUrl, QUrlQuery
from PySide6.QtNetwork import QNetworkAccessManager, QNetworkRequest, QNetworkReply

API = 'https://de1.api.radio-browser.info/json/stations/search'
MAX_BODY = 1_000_000


def clean_station(value):
    if not isinstance(value, dict):
        return None
    ident = value.get('id') or value.get('stationuuid')
    name = value.get('name')
    url = value.get('url_resolved') or value.get('url')
    if not isinstance(ident, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,80}', ident):
        return None
    if not isinstance(name, str) or not name.strip() or len(name) > 120:
        return None
    if not isinstance(url, str) or len(url) > 2048:
        return None
    try:
        parts = urlsplit(url)
        if parts.scheme not in ('http', 'https') or not parts.hostname or parts.username or parts.password:
            return None
        _ = parts.port
    except ValueError:
        return None
    return {'id': ident, 'name': name.strip(), 'url': url}


def parse_results(data):
    if len(data) > MAX_BODY:
        raise ValueError('Svar fra kanalkatalogen er for stort.')
    try:
        raw = json.loads(data)
    except (ValueError, UnicodeDecodeError):
        raise ValueError('Kanalkatalogen sendte et ugyldig svar.') from None
    if not isinstance(raw, list):
        raise ValueError('Kanalkatalogen sendte et ugyldig svar.')
    result=[]
    seen=set()
    for item in raw[:100]:
        station=clean_station(item)
        if station and station['id'] not in seen:
            seen.add(station['id']); result.append(station)
    return result


class RadioCatalog(QObject):
    changed = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._manager=QNetworkAccessManager(self)
        self._reply=None
        self._results=[]
        self._status=''
        self._busy=False

    @Property('QVariantList', notify=changed)
    def results(self): return self._results

    @Property(str, notify=changed)
    def status(self): return self._status

    @Property(bool, notify=changed)
    def busy(self): return self._busy

    @Slot(str)
    def search(self, query):
        query=query.strip()
        if len(query)<2 or len(query)>80:
            self._status='Skriv mellom 2 og 80 tegn.'; self.changed.emit(); return
        if self._reply:
            old,self._reply=self._reply,None
            old.abort(); old.deleteLater()
        url=QUrl(API); params=QUrlQuery()
        for key,value in [('name',query),('hidebroken','true'),('limit','50'),('order','votes'),('reverse','true')]: params.addQueryItem(key,value)
        url.setQuery(params)
        request=QNetworkRequest(url)
        request.setRawHeader(b'User-Agent',b'Radionette/1.0 (station-search)')
        request.setTransferTimeout(10000)
        request.setAttribute(QNetworkRequest.Attribute.RedirectPolicyAttribute,QNetworkRequest.RedirectPolicy.NoLessSafeRedirectPolicy)
        reply=self._manager.get(request); self._reply=reply; self._busy=True
        self._status='Søker etter kanaler …'; self.changed.emit()
        reply.finished.connect(lambda:self._finish(reply))

    def _finish(self, reply):
        if reply is not self._reply:
            return
        self._reply=None; self._busy=False
        try:
            if reply.error() != QNetworkReply.NetworkError.NoError:
                self._status='Kunne ikke søke. Kontroller internett og prøv igjen.'
                self._results=[]
            else:
                self._results=parse_results(bytes(reply.readAll()))
                self._status='' if self._results else 'Ingen kanaler funnet.'
        except ValueError as exc:
            self._results=[]; self._status=str(exc)
        finally:
            reply.deleteLater(); self.changed.emit()
