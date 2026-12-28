"""Opt-in OS credential storage, off the GUI thread. No file fallback."""
import queue
import sys
import threading

from PySide6.QtCore import QObject, Signal

_SERVICE = "Radionette.HomeAssistant"

def system_keyring():
    # Do not accept arbitrary third-party or plaintext keyring backends.
    if sys.platform == "win32":
        from keyring.backends.Windows import WinVaultKeyring
        backend = WinVaultKeyring()
    elif sys.platform.startswith("linux"):
        from keyring.backends.SecretService import Keyring
        backend = Keyring()
    elif sys.platform == "darwin":
        from keyring.backends.macOS import Keyring
        backend = Keyring()
    else:
        raise RuntimeError("Credential storage unavailable")
    if backend.priority <= 0:
        raise RuntimeError("Credential storage unavailable")
    return backend

class CredentialVault(QObject):
    completed = Signal(int, str, bool, object)

    def __init__(self, parent=None, backend_factory=system_keyring):
        super().__init__(parent)
        self._backend_factory = backend_factory
        self._queue = queue.Queue()
        self._lock = threading.Lock()
        self._running = False

    def request(self, ident, action, account, value=None):
        self._queue.put((ident, action, account, value))
        with self._lock:
            if not self._running:
                self._running = True
                threading.Thread(target=self._work, daemon=True).start()

    def _work(self):
        while True:
            with self._lock:
                try:
                    ident, action, account, value = self._queue.get_nowait()
                except queue.Empty:
                    self._running = False
                    return
            try:
                backend = self._backend_factory()
                if action == "save":
                    backend.set_password(_SERVICE, account, value)
                    result = None
                elif action == "load":
                    result = backend.get_password(_SERVICE, account)
                elif action == "delete":
                    # A missing password is already forgotten.
                    if backend.get_password(_SERVICE, account) is not None:
                        backend.delete_password(_SERVICE, account)
                    result = None
                else:
                    raise ValueError("Unknown action")
                try:
                    self.completed.emit(ident, action, True, result)
                except RuntimeError:
                    return
            except Exception:
                # Never log exceptions: keyring backends may include sensitive details.
                try:
                    self.completed.emit(ident, action, False, None)
                except RuntimeError:
                    return
