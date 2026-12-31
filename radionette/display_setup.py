"""One-time display setup with a live, non-destructive preview."""
import argparse
from copy import deepcopy
import json
import os
from pathlib import Path
import sqlite3
import sys

from PySide6.QtCore import QObject, Property, Signal, Slot, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine

from .app import Radio, ROOT
from .model import Settings

KEYS = ("display_width", "display_height", "display_x", "display_y")


class PreviewSettings:
    """Radio writes only to this copy until the user explicitly saves."""
    def __init__(self, source):
        self.db = sqlite3.connect(":memory:")
        self.values = deepcopy(source.load())
        self.values["ha_remember"] = False
        self.values["ha_saved_url"] = ""

    def load(self): return deepcopy(self.values)
    def save(self, values): self.values = deepcopy(values)


class SetupController(QObject):
    statusChanged = Signal()
    def __init__(self, store, radio):
        super().__init__()
        self.store, self.radio, self._status = store, radio, ""

    @Property(str, notify=statusChanged)
    def status(self): return self._status

    @Slot(result=bool)
    def save(self):
        try:
            with self.store.db:
                self.store.db.executemany(
                    "INSERT OR REPLACE INTO settings VALUES (?, ?)",
                    [(key, json.dumps(self.radio.state[key])) for key in KEYS])
        except sqlite3.Error:
            self._status = "Kunne ikke lagre. Lukk den andre appen og prøv igjen."
            self.statusChanged.emit()
            return False
        return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fullscreen", action="store_true", help="Vis forhåndsvisningen i fullskjerm")
    parser.add_argument("--reset-admin", action="store_true", help="Tilbakestill lokalt administratorpassord til midlertidig standard")
    parser.add_argument("--confirm-reset-admin", action="store_true", help="Bekreft tilbakestilling av administratorpassord")
    args = parser.parse_args()
    data_dir = Path(os.environ.get("APPDATA", Path.home())) / "Radionette"
    data_dir.mkdir(parents=True, exist_ok=True)
    store = Settings(data_dir / "settings.sqlite3")
    if args.reset_admin:
        if not args.confirm_reset_admin:
            print("Tilbakestilling krever også --confirm-reset-admin.", file=sys.stderr)
            store.close(); return 2
        with store.db:
            store.db.execute("CREATE TABLE IF NOT EXISTS admin_credentials (id INTEGER PRIMARY KEY CHECK(id=1), salt TEXT NOT NULL, digest TEXT NOT NULL, iterations INTEGER NOT NULL)")
            store.db.execute("DELETE FROM admin_credentials WHERE id=1")
        print("Administratorpassordet er tilbakestilt til den midlertidige standarden.")
        store.close(); return 0
    app = QGuiApplication(sys.argv[:1])
    preview_store = PreviewSettings(store)
    radio = Radio(preview_store)
    controller = SetupController(store, radio)
    engine = QQmlApplicationEngine()
    engine.rootContext().setContextProperty("radio", radio)
    engine.rootContext().setContextProperty("radioBridge", radio)
    engine.rootContext().setContextProperty("setupController", controller)
    engine.rootContext().setContextProperty("skipStartup", True)
    engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "Main.qml")))
    if not engine.rootObjects():
        store.close(); return 1
    preview = engine.rootObjects()[0]
    if args.fullscreen:
        preview.showFullScreen()
    engine.load(QUrl.fromLocalFile(str(ROOT / "qml" / "DisplaySetup.qml")))
    if len(engine.rootObjects()) < 2:
        radio.timer.stop(); store.close(); return 1
    try:
        return app.exec()
    finally:
        radio.timer.stop(); radio.ha.disconnectFrom(); preview_store.db.close(); store.close()


if __name__ == "__main__":
    sys.exit(main())
