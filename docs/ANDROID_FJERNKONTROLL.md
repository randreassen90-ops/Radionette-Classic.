# Android-fjernkontroll: første utviklingsversjon

Den separate Android-appen i `android/` styrer en kjørende Radionette over
lokalnett. Første versjon viser status og valgt kanal og styrer volum,
spill/pause og de eksisterende NRK-kanalene. Når ingen lydkilde er aktiv,
forsøker Spill å klargjøre nettradio med radioens eksisterende lydoppsett.
Appen overfører ikke lyd til telefonen. Ingen internettforbindelse kreves for
selve fjernstyringen; nettradio krever internett.

Dette er en utviklingsversjon: automatisk oppdagelse, paring på radioskjermen,
lagrede enheter, EQ, oppsett og smarthjem er ikke implementert. Adresse,
fingeravtrykk og nøkkel må legges inn manuelt ved hver appstart. Raspberry Pi,
faktisk lyd og Android-telefon er ikke verifisert. Lokalprogrammet virker som
før når fjernstyring ikke er aktivert.

## Klargjør sikker lokal forbindelse

Serveren er avslått som standard. Følgende eksempel kjøres på Pi i
prosjektmappen med OpenSSL og Python tilgjengelig. Sørg for at Pi har riktig
dato og klokkeslett slik at sertifikatet er gyldig på telefonen.

```sh
mkdir -p remote-secrets
chmod 700 remote-secrets
openssl req -x509 -newkey rsa:3072 -sha256 -nodes -days 365   -keyout remote-secrets/key.pem -out remote-secrets/cert.pem   -subj "/CN=Radionette"
chmod 600 remote-secrets/key.pem
python3 -c "import secrets; from pathlib import Path; Path('remote-secrets/token').write_text(secrets.token_urlsafe(32), encoding='utf-8')"
chmod 600 remote-secrets/token
openssl x509 -in remote-secrets/cert.pem -noout -fingerprint -sha256
```

Noter fingeravtrykket fra siste kommando. Les tilgangsnøkkelen lokalt fra
`remote-secrets/token` og legg den inn i appen. Overfør nøkkelen og
fingeravtrykket via en betrodd kanal. De må ikke legges i Git eller deles med
andre som ikke skal kunne styre radioen. Mappen er lagt i `.gitignore`.
Sertifikatet og nøkkelen må oppbevares sikkert; ved sertifikatbytte må nytt
fingeravtrykk oppgis på telefonen. Bytt tilgangsnøkkel for å sperre tidligere
tilgang; denne første versjonen har én felles nøkkel, ikke separate enheter.

Start radioen, og erstatt adressen med Pi-ens lokale IPv4-adresse:

```sh
python3 -m radionette.app --remote-host 192.168.1.20 --remote-port 8765   --remote-cert remote-secrets/cert.pem --remote-key remote-secrets/key.pem   --remote-token-file remote-secrets/token
```

Standard lytteadresse er `127.0.0.1`, som ikke er tilgjengelig fra telefonen.
Ikke åpne porten mot internett. Telefonen trenger tilgang til samme nettverk,
og brannmur eller klientisolering kan blokkere forbindelsen. Telefonen
kontrollerer det manuelt oppgitte SHA-256-fingeravtrykket på serverens
sertifikat før tilgangsnøkkelen sendes. Det gir sikker forbindelse bare hvis
fingeravtrykket ble innhentet på en betrodd måte.

## Android-bygg

Åpne `android/` som prosjekt i Android Studio, installer foreslått Android
SDK 35 og la Gradle synkronisere. Bygg og installer debug-appen på en Android
8.0-telefon eller nyere. Første synkronisering trenger de aktuelle
byggeverktøyene og avhengighetene tilgjengelig; appen bruker ingen skytjeneste
under drift. Fyll inn `IP-adresse:8765`, fingeravtrykk og tilgangsnøkkel,
og velg **Koble til**. Serveren må allerede kjøre.

Prosjektet inneholder ikke Gradle-wrapper eller ferdig APK. Bygget og
telefonopplevelsen må verifiseres med Android SDK og fysisk telefon.

## Tester

```sh
python -m unittest discover -s tests -p "test_remote.py" -v
```

Testene bruker lokal TLS, en midlertidig database og en ekte Qt-modell. OpenSSL
kreves for å opprette et kortlivet testsertifikat. De verifiserer
tilgangskontroll, status, volum, kanalvalg, lagring og avvisning av ugyldige
kommandoer. De verifiserer ikke Android-klienten eller fysisk maskinvare.
