"""Optional NetworkManager Wi-Fi adapter. No credentials enter argv or SQLite."""
import re
import shutil
import sys
import uuid

from PySide6.QtCore import QObject, Property, QProcess, QTimer, Signal, Slot

_BSSID = re.compile(r'^(?:[0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}$')

def _fields(line):
    parts, field, escaped = [], [], False
    for c in line:
        if escaped:
            field.append(c)
            escaped = False
        elif c == '\\':
            escaped = True
        elif c == ':':
            parts.append(''.join(field)); field = []
        else:
            field.append(c)
    if escaped: field.append('\\')
    parts.append(''.join(field))
    return parts

def parse_scan(output):
    result = []
    for line in output.splitlines():
        f = _fields(line)
        if len(f) != 5: continue
        active, ssid, signal, security, bssid = f
        if not ssid or not _BSSID.fullmatch(bssid): continue
        try: strength = max(0, min(100, int(signal)))
        except ValueError: continue
        result.append({'name': ssid, 'signal': strength, 'security': security or '--',
                       'id': bssid.upper(), 'active': active == '*'})
    return sorted(result, key=lambda x: (not x['active'], -x['signal'], x['name'].casefold()))

class WifiManager(QObject):
    changed = Signal()
    def __init__(self, parent=None, program=None, enabled=None, process_factory=QProcess):
        super().__init__(parent)
        self._program = program or shutil.which('nmcli')
        self._available = (sys.platform.startswith('linux') if enabled is None else enabled) and bool(self._program)
        self._factory = process_factory
        self._items = []
        self._busy = False
        self._status = ('Trykk Søk etter nettverk.' if self._available else
                        'Wi-Fi-oppsett krever Raspberry Pi OS med NetworkManager. Ikke tilgjengelig på denne enheten.')
        self._proc = None
        self._phase = ''
        self._pending = None
        self._timeout = QTimer(self)
        self._timeout.setSingleShot(True)
        self._timeout.timeout.connect(self._timed_out)

    @Property(bool, notify=changed)
    def available(self): return self._available
    @Property(bool, notify=changed)
    def busy(self): return self._busy
    @Property(str, notify=changed)
    def status(self): return self._status
    @Property('QVariantList', notify=changed)
    def networks(self): return self._items

    def _run(self, phase, args, stdin=None):
        self._phase = phase
        proc = self._factory(self)
        self._proc = proc
        proc.setProgram(self._program)
        proc.setArguments(args)
        if stdin is not None:
            # The secret is delivered via an anonymous pipe; never argv or a file.
            proc.started.connect(lambda: (proc.write(stdin), proc.closeWriteChannel()))
        else:
            proc.started.connect(proc.closeWriteChannel)
        proc.finished.connect(self._finished)
        proc.errorOccurred.connect(self._process_error)
        self._timeout.start(45000)
        proc.start()

    @Slot()
    def scan(self):
        if not self._available or self._busy: return
        self._busy = True
        self._status = 'Søker etter nettverk …'
        self._items = []
        self.changed.emit()
        self._run('scan', ['-t', '-e', 'yes', '-f', 'IN-USE,SSID,SIGNAL,SECURITY,BSSID',
                           'device', 'wifi', 'list', '--rescan', 'yes'])

    @Slot(str, str)
    def connectNetwork(self, bssid, password):
        if not self._available or self._busy: return
        network = next((x for x in self._items if x['id'] == bssid and _BSSID.fullmatch(bssid)), None)
        if not network:
            self._status = 'Velg et nettverk fra den oppdaterte listen.'; self.changed.emit(); return
        security = network['security'].upper()
        supported = security in ('', '--') or ('WPA' in security and '802.1X' not in security and ('WPA3' not in security or 'WPA2' in security))
        if not supported:
            self._status = 'Dette nettverket støttes ikke her. Bruk nettverksmenyen i Raspberry Pi OS.'; self.changed.emit(); return
        if password and (not ((8 <= len(password) <= 63 and all(32 <= ord(c) <= 126 for c in password)) or re.fullmatch(r'[0-9A-Fa-f]{64}', password))):
            self._status = 'Bruk 8–63 ASCII-tegn eller en 64-sifret heksadesimal WPA-nøkkel.'; self.changed.emit(); return
        if security in ('', '--') and password:
            self._status = 'Dette er et åpent nettverk. La passordet være tomt.'; self.changed.emit(); return
        self._busy = True
        self._status = 'Kobler til. Nettverket kan bli midlertidig avbrutt …'
        self.changed.emit()
        if not password:
            self._run('existing', ['--wait', '35', 'device', 'wifi', 'connect', bssid])
            return
        profile = str(uuid.uuid4())
        self._pending = {'uuid': profile, 'bssid': bssid, 'secret': password.encode('ascii')}
        self._run('create', ['--wait', '15', 'connection', 'add', 'type', 'wifi', 'ifname', '*',
                             'con-name', 'Radionette-' + profile[:8], 'ssid', network['name'],
                             'connection.uuid', profile, 'wifi-sec.key-mgmt', 'wpa-psk'])

    def _finished(self, exit_code, exit_status):
        proc = self._proc
        if proc is None: return
        self._timeout.stop()
        phase = self._phase
        output = bytes(proc.readAllStandardOutput()).decode('utf-8', 'replace') if phase == 'scan' else ''
        proc.readAllStandardError()  # Never expose untrusted output or credentials.
        self._proc = None
        proc.deleteLater()
        ok = exit_code == 0 and exit_status == QProcess.ExitStatus.NormalExit
        if phase == 'scan':
            self._items = parse_scan(output) if ok else []
            self._finish('Velg et nettverk.' if self._items else ('Ingen nettverk funnet.' if ok else 'Kunne ikke søke. Kontroller Wi-Fi, NetworkManager og tilgang.'))
        elif phase == 'create' and ok:
            pending = self._pending
            secret = pending.pop('secret')
            self._run('connect', ['--wait', '35', 'connection', 'up', 'uuid', pending['uuid'],
                                  'ap', pending['bssid'], 'passwd-file', '/dev/stdin'],
                      b'802-11-wireless-security.psk:' + secret + b'\n')
        elif phase in ('create', 'connect') and not ok:
            self._run('cleanup', ['--wait', '10', 'connection', 'delete', 'uuid', self._pending['uuid']])
        elif phase == 'cleanup':
            self._pending = None
            self._finish('Tilkoblingen mislyktes. Sjekk passord, signal og tillatelser i Raspberry Pi OS.')
        else:
            self._pending = None
            self._finish('Tilkobling opprettet. Søk på nytt for å oppdatere status; internett er ikke kontrollert.' if ok else
                         'Tilkoblingen mislyktes. Kontroller passord, signal og tillatelser i Raspberry Pi OS.')

    def _finish(self, status):
        self._busy = False
        self._status = status
        self.changed.emit()

    def _process_error(self, error):
        if error == QProcess.ProcessError.FailedToStart:
            self._timeout.stop()
            if self._proc: self._proc.deleteLater()
            self._proc = None
            if self._phase == 'connect' and self._pending:
                self._run('cleanup', ['--wait', '10', 'connection', 'delete', 'uuid', self._pending['uuid']])
            else:
                self._pending = None
                self._finish('NetworkManager kunne ikke startes. Kontroller Raspberry Pi OS.')

    def _timed_out(self):
        if self._proc: self._proc.kill()
