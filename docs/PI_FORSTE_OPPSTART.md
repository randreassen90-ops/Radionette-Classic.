# Første oppstart: Raspberry Pi, Home Assistant og lyd

For nøyaktig oppsett fra Windows, med filstier, skjermvalg og WinSCP, følg først [PC til Raspberry Pi](PC_TIL_RASPBERRY_PI.md). Dette er en plan for første praktiske test. Pi 5, JAB6, I²S, GPIO, Home Assistant Container og faktisk Zaptec-utstyr er **ikke testet sammen i dette prosjektet**. Stopp ved feil og noter hele feilmeldingen. Radioen bruker ikke batteri.

## 1. Klargjør Pi og skjerm

1. Bruk Raspberry Pi 5 4 GB med aktiv kjøler, 64 GB microSD, egnet 27 W USB-C-forsyning, skjerm, tastatur og mus. Velg skjermkabel etter skjermens tilkobling. Pi 5 har ingen innebygd analog hodetelefonkontakt; bruk for eksempel en kompatibel USB-lydenhet eller HDMI-skjerm med lyd til første test.
2. På en annen datamaskin: installer [Raspberry Pi Imager](https://www.raspberrypi.com/documentation/computers/imager.html). Velg Raspberry Pi 5 og Raspberry Pi OS **64-bit med skrivebord**, basert på Debian 13/Trixie eller nyere. Sjekk at du velger riktig minnekort: skriving sletter innholdet. Sett brukernavn, passord og nettverk i Imager. Ved ferdigforhåndsinstallert kort: kontroller først at det er 64-bit og har skrivebord.
3. Sett inn kortet, koble til skjerm og utstyr, koble til Pi-forsyningen og fullfør oppstarten. Kontroller nettverk og skrivebord. Start uten JAB6- eller GPIO-kabling til første programtest.
4. Åpne Terminal på Pi og kontroller `uname -m` (forventet `aarch64`) og `ldd --version`. Prosjektets PySide6 6.8.3-pakker for ARM64 krever glibc 2.39 eller nyere; eldre Bookworm er ikke et verifisert alternativ. Trixie er et startpunkt, men hele pakkekombinasjonen er ikke testet på Pi. Se [PySide6 6.8.3-pakkene](https://pypi.org/project/PySide6/6.8.3/).

## 2. Installer og start Radionette

Overfør `D:/Robert/Apps/Radionette/output/Radionette-Pi-overforing.zip` til `/home/robert/` via WinSCP som beskrevet i den detaljerte guiden. Erstatt `robert` med ditt faktiske brukernavn. Kontroller først at `~/Radionette` ikke finnes; ikke pakk ut over eksisterende arbeid. Åpne Terminal på Pi-skrivebordet og kjør én linje om gangen:

```sh
sudo apt update
sudo apt install unzip python3-venv python3-pip
cd ~
unzip Radionette-Pi-overforing.zip
cd ~/Radionette
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m radionette.app
```

Forvent Radionette på skjermen. Bla med pil opp/ned. Start med tastatur uten GPIO. Hvis installasjon eller Qt starter med feil, noter feilen og stopp; Pi-pakker, grafikk og Qt Multimedia må verifiseres for aktuell OS-versjon. F11 bytter fullskjerm, F12 åpner innstillinger. Avslutt med vinduets lukkeknapp.

For fysiske encodere senere: følg [GPIO- og I²S-veiledningen](RASPBERRY_PI_GPIO_I2S.md), inkludert pakker, kompatibelt virtuelt miljø og separat diagnostikk. Ikke kopier et Windows-`.venv` til Pi.

## 3. Home Assistant i bakgrunnen

Raspberry Pi OS skal fortsatt være operativsystemet. Vi bruker **Home Assistant Container**, ikke Home Assistant OS. Container har ikke Home Assistant OS sin Supervisor eller innebygde appbutikk. Pi må være på for at Home Assistant skal virke; Hue Bridge og telefonens Hue-app brukes fortsatt separat.

Følg installasjonsdel 12–16 i [den detaljerte Windows-til-Pi-veiledningen](PC_TIL_RASPBERRY_PI.md). Den beskriver Docker Engine og Compose-plugin, en fast mappe for Home Assistant-data og trinnvis kontroll. Dette er ikke prøvd på fysisk Pi. Ikke installer den eldre pakken `docker-compose` som erstatning for Compose-plugin uten å kontrollere kompatibiliteten.

Når Docker og datamappen er klargjort, kan du bruke:

```sh
cd ~/Radionette/deploy/homeassistant
sudo docker compose config
sudo docker compose pull
sudo docker compose up -d --pull never
sudo docker compose ps
sudo sh status.sh
```

Forvent at tjenesten `homeassistant` er startet. Første nedlasting krever internett. `compose.yaml` er versjonsfestet til `2026.12.3`; kontroller kompatibilitet og tilgjengelighet ved senere installasjon. Åpne `http://127.0.0.1:8123` på Pi-en og fullfør førstegangsoppsettet. Opprett en langvarig tilgangsnøkkel under brukerprofilens sikkerhetsinnstillinger. Åpne Radionette → Administrator → Hjem, bruk samme adresse og nøkkel og trykk **Koble til**. Velg sikker lagring bare hvis systemets nøkkellager virker. Gi aldri nøkkelen til andre.

Installer Philips Hue-integrasjonen i Home Assistant og bekreft at lys og rom reagerer der først. I Radionette velg Smarthus → Lys. Hue Bridge beholdes; telefonappen skal fortsatt virke. Sikkerhetskopier valgt `HA_CONFIG_DIR` (eller standardmappen `deploy/homeassistant/data`) beskyttet: mappen kan inneholde sensitive data. Stopp tjenesten med `sudo docker compose stop` fra samme mappe; dette sletter ikke konfigurasjonen. Følg [Home Assistants Container-veiledning](https://www.home-assistant.io/installation/linux/) ved problemer.

### Zigbee: SMLight SLZB-06M

Følg [SLZB-06M-veiledningen](SMLIGHT_SLZB_06M.md) for LAN, separat 5 V USB-C eller kompatibel PoE, ZHA og sensorer. Enhetens antenne er påmontert, men er planlagt inne i radiokabinettet. Velg EZSP/Silicon Labs for 06M med normal fastvare, ikke ZNP for den vanlige 06-modellen. Ingen Zigbee-koordinator eller Home Assistant på Pi er testet fysisk.

## 4. Test lyd og equalizer

**Enkleste første lydtest:** Bruk en Bluetooth-høyttaler og følg [Bluetooth-høyttaler på Pi](BLUETOOTH_HOYTTALER_PI.md). Du kan velge testtone direkte i F12 uten kommandoer. USB-lyd og HDMI-lyd er andre muligheter. Fysisk Pi-test gjenstår.

1. Koble til en fungerende lokal USB-lydutgang eller HDMI-lyd og bekreft den først i Raspberry Pi OS. Start Radionette og trykk F12. Velg riktig lydutgang.
2. Velg en lokal lydfil med **Velg lydfil(er)**. Alternativt kan du opprette et lavt tresekunders testsignal med `python -m radionette.i2s_test_tone ~/radionette-test.wav` fra aktivert prosjektmiljø. Kommandoen spiller ikke av og overskriver ikke eksisterende fil.
3. Trykk **Klargjør lyd**, så **Spill**, og øk appvolumet forsiktig. Kontrollér riktig lydutgang, systemvolum, pause og avspilling. Ved klargjøring starter appen pauset på volum 0. Utgangsgrensen er 20 % av Qt-strømmens lineære nivå som standard, ikke en garanti for trygt lydnivå.
4. Lukk F12 med ×, bla til Equalizer med pil opp/ned, kontroller **PÅ**. Trykk N/P for profil, Q/A for bånd, W/S for nivå, E for på/av og R for Flat. Sammenlign lyd og spektrum; automatisert headroom kan endre samlet nivå ved profilbytte. EQ påvirker lokale filer som går gjennom Radionettes lydmotor, ikke direkte Bluetooth/AUX til JAB6 eller andre programmer.
5. Test minst 15 minutter og bytt skjerm og profil mens lyd spilles. Lytt etter klikk/avbrudd og noter CPU, temperatur og minne. Aktiver deretter Home Assistant og gjenta. Dette er en praktisk test, ikke en garanti mot alle feil.
6. Test JAB6 først separat og lavt, deretter I²S etter [koblingsveiledningen](RASPBERRY_PI_GPIO_I2S.md). Kontaktorientering, spenning, GPIO-konflikter og JAB6-oppsett må verifiseres på faktisk maskinvare. I²S-overlay, Qt-lydutgang og fysisk volumrespons er foreløpig uprøvd; ikke anta at Pi-lyd er rutet til JAB6 bare fordi en lydenhet vises.

## 5. Zaptec-lader og Zaptec Sense HAN

1. Sett opp laderen og **Zaptec Sense HAN** via Zaptecs egne instruksjoner. HAN-porten må eventuelt åpnes av nettselskapet. Kontroller i Zaptec-appen at Sense er tilkoblet og lastbalansering virker. Følg installatør og netteiers anvisninger; ikke endre sikringsverdier eller deaktiver lastbalansering for å få en avlesning.
2. Laderdata kan tilbys gjennom [fellesskapets Zaptec-integrasjon for Home Assistant](https://github.com/custom-components/zaptec), som bruker Zaptecs skytjeneste og krever kompatibel Home Assistant-versjon og Zaptec-konto. Den er ikke del av Radionette og installeres/oppdateres separat. Home Assistant Container har ingen Supervisor-appbutikk. En eventuell HACS-installasjon er et separat tredjepartsvalg; følg [HACS' installasjonsveiledning](https://hacs.xyz/docs/use/download/download/) og ta sikkerhetskopi først. Med HACS tilgjengelig: søk etter **Zaptec**, last ned integrasjonen, start Home Assistant på nytt, og velg Innstillinger → Enheter og tjenester → Legg til integrasjon → Zaptec. Logg inn der etter integrasjonens veiledning. Alternativ manuell installasjon er beskrevet av integrasjonens utviklere. Gi aldri Zaptec-passord til Radionette.
3. Sjekk først i Home Assistant hvilke laderentiteter som faktisk finnes og hva de betyr. I Radionette: F12 → **Zaptec og energi**, velg sensorer for laderens status, effekt og ladet energi. Åpne Smarthus → Energi. Data er kun avlesning; Radionette endrer ikke lading, strømgrenser eller Sense.
4. **Sense HAN er ikke bekreftet støttet av den samme laderintegrasjonen.** Vedlikeholderne oppgir at direkte Sense-avlesning ikke er planlagt der; se [deres svar](https://github.com/custom-components/zaptec/issues/349). Hvis Home Assistant ikke tilbyr en egnet bolig-effektsensor fra en kompatibel kilde, velg ingen sensor: Radionette viser «Ikke valgt» eller «Utilgjengelig». Ikke kjøp ekstra utstyr eller bruk en HAN-splitter før vi har bekreftet måler, kompatibilitet, strømforsyning og installasjon med netteier/leverandør. Ikke bruk påstått sanntidsverdi før den er bekreftet mot kilden.
5. Når en passende sensor faktisk finnes i Home Assistant, kan den velges som **Boligens effekt**. Verdien beholder enheten fra Home Assistant og sist oppdatert-tid vises når den er tilgjengelig. Oppdateringer fra Zaptecs sky kan være forsinket; sammenlign med Zaptec-appen og test frakobling. Endre navn/enheter i Home Assistant ved behov.

## 6. Hvis noe ikke virker

- **Appen starter ikke:** Kontroller `aarch64`, OS-versjon, `ldd --version` og meldingen fra pip/Qt. Ta vare på feilen før vi endrer noe.
- **Home Assistant starter ikke:** Kontroller `sudo docker compose ps` og `sudo docker compose logs --tail=100 homeassistant` i `~/Radionette/deploy/homeassistant`. Logger kan inneholde sensitiv informasjon; fjern den før deling.
- **Ingen lyd:** Bekreft lydutgang i OS og F12, filformat, pause, begge volumer og forsterkerens inngang. Les status i F12. Start alltid lavt.
- **Ingen Zaptec/Sense-sensor:** Bekreft tilstanden i Zaptec og Home Assistant først; en tilkoblet lader betyr ikke at Sense-data er tilgjengelige. Radionette viser ikke simulerte tall som ekte data.
- **Når Pi slås av:** Avslutt først Raspberry Pi OS normalt. Home Assistant på samme Pi stopper, mens Hue Bridge/telefonappen fortsatt fungerer uavhengig.
