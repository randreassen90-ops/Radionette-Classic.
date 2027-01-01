"""Launch a separately installed Spotify Soloist on the VB-CABLE endpoint."""
import subprocess
import sys
from pathlib import Path
from PySide6.QtCore import QCoreApplication
from PySide6.QtMultimedia import QMediaDevices
from .spotify_audio import is_virtual_cable


def main():
    if len(sys.argv) != 2 or not Path(sys.argv[1]).is_file():
        print('Oppgi plasseringen til den offisielt installerte soloist.exe.')
        return 2
    app = QCoreApplication(sys.argv[:1])
    devices = [d for d in QMediaDevices.audioOutputs()
               if is_virtual_cable(d) and d.description().casefold().startswith('cable input')]
    if len(devices) != 1:
        print('Fant ikke én CABLE Input fra VB-Audio. Kontroller installasjonen.')
        return 2
    try:
        endpoint = bytes(devices[0].id()).decode('utf-8')
    except UnicodeDecodeError:
        print('Kunne ikke lese Windows-identifikatoren til lydkabelen.')
        return 2
    print('Starter Radionette PC med lyd til VB-CABLE. La dette vinduet stå åpent.', flush=True)
    return subprocess.call([sys.argv[1], '--device-name', 'Radionette PC', '--audio-device', endpoint,
                            '--ws', '127.0.0.1:9090', '--initial-volume', '5'])

if __name__ == '__main__':
    sys.exit(main())
