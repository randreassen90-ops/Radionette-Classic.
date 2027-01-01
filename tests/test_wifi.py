import tempfile
import unittest
from pathlib import Path
from PySide6.QtCore import QObject, QProcess, QTimer, Signal, QUrl, Qt, QPoint
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtTest import QTest
from radionette.wifi import WifiManager, parse_scan
from radionette.app import Radio, ROOT
from radionette.model import Settings

class FakeProcess(QObject):
    started = Signal()
    finished = Signal(int, object)
    errorOccurred = Signal(object)
    outcomes = []
    calls = []
    def __init__(self, parent=None):
        super().__init__(parent); self.args=[]; self.written=b''; self.out=b''
    def setProgram(self, program): self.program=program
    def setArguments(self, args): self.args=args
    def start(self): QTimer.singleShot(0, self._complete)
    def _complete(self):
        self.started.emit()
        code, self.out = self.outcomes.pop(0)
        self.calls.append((self.args[:], self.written))
        self.finished.emit(code, QProcess.ExitStatus.NormalExit)
    def write(self, data): self.written += data
    def closeWriteChannel(self): pass
    def readAllStandardOutput(self): return self.out
    def readAllStandardError(self): return b''
    def kill(self): pass

def find_item(item, name):
    if item.objectName()==name: return item
    for child in item.childItems():
        found=find_item(child,name)
        if found: return found
    return None

def wait_until(predicate):
    for _ in range(200):
        if predicate(): return True
        QTest.qWait(5)
    return False

class WifiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.app=QGuiApplication.instance() or QGuiApplication([])
    def setUp(self): FakeProcess.calls=[]; FakeProcess.outcomes=[]
    def manager(self): return WifiManager(program='nmcli', enabled=True, process_factory=FakeProcess)
    def scan(self, wifi):
        FakeProcess.outcomes.append((0, b'*:Home\\:Lab:72:WPA2:AA\\:BB\\:CC\\:DD\\:EE\\:FF\n'))
        wifi.scan(); self.assertTrue(wait_until(lambda:not wifi.busy))
    def test_scan_handles_escaped_names_and_malformed_records(self):
        rows=parse_scan('*:Home\\:Lab:72:WPA2:AA\\:BB\\:CC\\:DD\\:EE\\:FF\n:broken:no:WPA2:bad')
        self.assertEqual(len(rows),1); self.assertEqual(rows[0]['name'],'Home:Lab'); self.assertTrue(rows[0]['active'])
        self.assertEqual(rows[0]['id'],'AA:BB:CC:DD:EE:FF')
    def test_connection_uses_pipe_and_never_places_password_in_arguments(self):
        wifi=self.manager(); self.scan(wifi)
        FakeProcess.outcomes.extend([(0,b''),(0,b'')])
        wifi.connectNetwork('AA:BB:CC:DD:EE:FF','testpass123')
        self.assertTrue(wait_until(lambda:not wifi.busy))
        self.assertIn('Tilkobling opprettet',wifi.status)
        create_args, _ = FakeProcess.calls[1]
        up_args, secret = FakeProcess.calls[2]
        self.assertIn('Home:Lab',create_args); self.assertIn('passwd-file',up_args)
        self.assertEqual(secret,b'802-11-wireless-security.psk:testpass123\n')
        self.assertNotIn('testpass123',' '.join(create_args+up_args))
    def test_failed_connection_deletes_only_created_profile(self):
        wifi=self.manager(); self.scan(wifi)
        FakeProcess.outcomes.extend([(0,b''),(1,b''),(0,b'')])
        wifi.connectNetwork('AA:BB:CC:DD:EE:FF','testpass123')
        self.assertTrue(wait_until(lambda:not wifi.busy))
        create=FakeProcess.calls[1][0]; cleanup=FakeProcess.calls[3][0]
        self.assertEqual(cleanup[-1],create[create.index('connection.uuid')+1])
        self.assertIn('mislyktes',wifi.status)
    def test_reject_invalid_and_unsupported_networks(self):
        wifi=self.manager(); self.scan(wifi)
        before=len(FakeProcess.calls)
        wifi.connectNetwork('not-a-bssid','testpass123'); self.assertEqual(len(FakeProcess.calls),before)
        wifi.connectNetwork('AA:BB:CC:DD:EE:FF','short'); self.assertEqual(len(FakeProcess.calls),before)
        wifi._items[0]['security']='WPA2 802.1X'
        wifi.connectNetwork('AA:BB:CC:DD:EE:FF','testpass123'); self.assertIn('støttes ikke',wifi.status)
    def test_touch_select_and_password_keyboard(self):
        wifi=self.manager(); self.scan(wifi)
        with tempfile.TemporaryDirectory() as tmp:
            store=Settings(Path(tmp)/'settings.sqlite')
            radio=Radio(store); radio._wifi=wifi
            engine=QQmlApplicationEngine()
            engine.rootContext().setContextProperty('radio',radio)
            engine.rootContext().setContextProperty('skipStartup',True)
            engine.load(QUrl.fromLocalFile(str(ROOT/'qml'/'Main.qml')))
            self.assertTrue(engine.rootObjects())
            window=engine.rootObjects()[0]
            radio.setValue('mode',8); window.setProperty('adminVisible',True); radio.admin.unlock('admin'); window.findChild(QObject,'admin-panel').setProperty('page','Wi-Fi'); QTest.qWait(100)
            def click(name):
                item=find_item(window.contentItem(),name)
                self.assertIsNotNone(item,name)
                point=item.mapToScene(item.boundingRect().center())
                QTest.mouseClick(window,Qt.MouseButton.LeftButton,Qt.KeyboardModifier.NoModifier,QPoint(round(point.x()),round(point.y())))
                QTest.qWait(20)
            click('wifi-network-AA:BB:CC:DD:EE:FF')
            click('wifiPassword')
            click('wifi-key-a')
            password=find_item(window.contentItem(),'wifiPassword')
            self.assertEqual(password.property('text'),'a')
            window.findChild(QObject,'admin-panel').setProperty('page','Bilde'); QTest.qWait(20)
            self.assertEqual(password.property('text'),'')
            window.close(); radio.timer.stop(); store.close(); QTest.qWait(20)

    def test_windows_unavailable_and_tab_visible(self):
        unavailable=WifiManager(program='nmcli',enabled=False)
        self.assertFalse(unavailable.available); self.assertIn('Ikke tilgjengelig',unavailable.status)
        with tempfile.TemporaryDirectory() as tmp:
            store=Settings(Path(tmp)/'settings.sqlite')
            radio=Radio(store); engine=QQmlApplicationEngine()
            engine.rootContext().setContextProperty('radio',radio)
            engine.rootContext().setContextProperty('skipStartup',True)
            engine.load(QUrl.fromLocalFile(str(ROOT/'qml'/'Main.qml')))
            self.assertTrue(engine.rootObjects())
            window=engine.rootObjects()[0]
            radio.setValue('mode',8); window.setProperty('adminVisible',True); radio.admin.unlock('admin'); window.findChild(QObject,'admin-panel').setProperty('page','Wi-Fi'); QTest.qWait(50)
            self.assertIn('ikke tilgjengelig', window.findChild(QObject,'wifiStatus').property('text').lower())
            self.assertFalse(window.findChild(QObject,'wifiScan').property('enabled'))
            window.close(); radio.timer.stop(); store.close(); QTest.qWait(20)

if __name__=='__main__': unittest.main()
