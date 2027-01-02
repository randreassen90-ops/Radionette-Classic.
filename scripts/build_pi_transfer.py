"""Build a curated application snapshot for a fresh Raspberry Pi installation."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'output' / 'Radionette-Pi-overforing.zip'
FILES = [
    'README.md', 'requirements.txt',
    'config/encoders.pi5.example.json', 'config/hardware.example.json',
    'deploy/homeassistant/compose.yaml', 'deploy/homeassistant/start.sh',
    'deploy/homeassistant/stop.sh', 'deploy/homeassistant/status.sh', 'deploy/pi5/i2s-config.txt.example',
    'deploy/radionette.service.example',
    'docs/PC_TIL_RASPBERRY_PI.md', 'docs/PI_FORSTE_OPPSTART.md', 'docs/BLUETOOTH_HOYTTALER_PI.md',
    'docs/HOME_ASSISTANT.md', 'docs/HOME_ASSISTANT_FORSTE_GANG.md', 'docs/SMLIGHT_SLZB_06M.md',
    'docs/SPOTIFY_LYD_WINDOWS.md', 'docs/LYDAVSPILLING.md', 'docs/EQUALIZER.md', 'docs/PHILIPS_HUE.md', 'docs/LYDKILDER_OG_VAER.md', 'docs/ADMIN_OG_SKJERM.md', 'docs/RADIO_HVILE.md', 'docs/JAB6_STYRING.md', 'docs/MELCLOUD.md',
    'docs/REOLINK.md', 'docs/RASPBERRY_PI_GPIO_I2S.md',
    'docs/ANDROID_FJERNKONTROLL.md', 'docs/FJERNHJELP_OG_EIERSKIFTE.md',
    'scripts/remote_update.py', 'scripts/setup_display.sh',
    'output/pdf/Radionette_installasjon_og_tilkobling_v33.pdf',
]
for directory, patterns in [('radionette', ('*.py',)), ('qml', ('*.qml',)), ('assets', ('*.png', '*.jpg', '*.jpeg', '*.svg'))]:
    for pattern in patterns:
        FILES.extend(p.relative_to(ROOT).as_posix() for p in (ROOT / directory).rglob(pattern) if p.is_file() and not p.is_symlink())
FILES = sorted(set(FILES))
for name in FILES:
    source = ROOT / name
    if not source.is_file() or source.is_symlink():
        raise SystemExit(f'Missing or unsafe input: {name}')
OUT.parent.mkdir(parents=True, exist_ok=True)
with ZipFile(OUT, 'w', ZIP_DEFLATED, compresslevel=9) as archive:
    archive.writestr('Radionette/OVERFORING.txt', 'Radionette: kuratert oyeblikksbilde laget ' + datetime.now(timezone.utc).isoformat() + '\nIngen database, personlige konfigurasjoner eller passord er med. Android-kildekode og Git-historikk er ikke med.\n')
    for name in FILES:
        archive.write(ROOT / name, 'Radionette/' + name)
print(f'{OUT}: {len(FILES)} files, {OUT.stat().st_size} bytes')
