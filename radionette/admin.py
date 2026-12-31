"""Local administration gate; independent from remote and Home Assistant logins."""
import hashlib
import hmac
import secrets
import sqlite3
import time

from PySide6.QtCore import QObject, Property, Signal, Slot

ITERATIONS = 600_000


class AdminGate(QObject):
    changed = Signal()

    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.db.execute("CREATE TABLE IF NOT EXISTS admin_credentials (id INTEGER PRIMARY KEY CHECK(id=1), salt TEXT NOT NULL, digest TEXT NOT NULL, iterations INTEGER NOT NULL)")
        self.db.commit()
        self._unlocked = False
        self._status = ""
        self._failures = 0
        self._blocked_until = 0.0

    @Property(bool, notify=changed)
    def unlocked(self): return self._unlocked

    @Property(bool, notify=changed)
    def temporary(self):
        return self.db.execute("SELECT 1 FROM admin_credentials WHERE id=1").fetchone() is None

    @Property(str, notify=changed)
    def status(self): return self._status

    def _matches(self, password):
        row = self.db.execute("SELECT salt, digest, iterations FROM admin_credentials WHERE id=1").fetchone()
        if row is None:
            return hmac.compare_digest(password.encode("utf-8"), b"admin")
        try:
            salt, expected, iterations = row
            if not 100_000 <= int(iterations) <= 2_000_000: return False
            actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt), int(iterations))
            return hmac.compare_digest(actual, bytes.fromhex(expected))
        except (ValueError, TypeError, OverflowError):
            return False

    @Slot(str, result=bool)
    def unlock(self, password):
        if time.monotonic() < self._blocked_until:
            self._status = "For mange forsøk. Vent 30 sekunder."
        elif len(password) <= 128 and self._matches(password):
            self._unlocked = True; self._failures = 0; self._status = ""
            self.changed.emit(); return True
        else:
            self._failures += 1; self._status = "Feil passord."
            if self._failures >= 5:
                self._blocked_until = time.monotonic() + 30; self._failures = 0
                self._status = "For mange forsøk. Vent 30 sekunder."
        self.changed.emit(); return False

    @Slot(str, str, str, result=bool)
    def changePassword(self, old, new, confirmation):
        if not self._unlocked:
            self._status = "Lås opp administratormenyen først."
        elif not self._matches(old):
            self._status = "Gjeldende passord er feil."
        elif len(new) < 8 or len(new) > 128:
            self._status = "Velg et nytt passord med 8–128 tegn."
        elif new != confirmation:
            self._status = "De nye passordene er ikke like."
        else:
            salt = secrets.token_bytes(16)
            digest = hashlib.pbkdf2_hmac("sha256", new.encode("utf-8"), salt, ITERATIONS)
            try:
                with self.db:
                    self.db.execute("INSERT OR REPLACE INTO admin_credentials VALUES (1, ?, ?, ?)", (salt.hex(), digest.hex(), ITERATIONS))
            except sqlite3.Error:
                self._status = "Kunne ikke lagre passordet. Prøv igjen."
                self.changed.emit(); return False
            self._status = "Passordet er endret."
            self.changed.emit(); return True
        self.changed.emit(); return False

    @Slot()
    def lock(self):
        self._unlocked = False; self._status = ""; self.changed.emit()
