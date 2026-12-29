# Radionette Classic Edition

A Windows development prototype for Robert Andreassen's restored Radionette. The primary application is Python/PySide6/Qt Quick. It runs offline after its dependencies are installed and does not require radio hardware.

Smarthjem → Wi-Fi lar deg søke etter og koble til synlige åpne eller WPA/WPA2-personlige nettverk via NetworkManager på Raspberry Pi OS (WPA-passord på 8–63 ASCII-tegn eller 64 heksadesimale sifre). Funksjonen er ikke fysisk testet; Windows viser utilgjengelig. Nettverksprofil og passord kan lagres av operativsystemet, ikke i Radionettes database. Skjulte nettverk, 802.1X og rene WPA3-nettverk settes opp i Raspberry Pi OS.

En detaljert guide fra Windows til Pi finnes i [PC til Raspberry Pi](docs/PC_TIL_RASPBERRY_PI.md). Overføringspakken er et lokalt øyeblikksbilde, og kan bygges på nytt med `python scripts/build_pi_transfer.py` etter kodeendringer.

## Norsk installasjons- og tilkoblingsmanual

[Åpne PDF-manualen](output/pdf/Radionette_installasjon_og_tilkobling_v19.pdf) for Windows, Raspberry Pi 5, tilkoblingsforslag for Bourns PEC11R-4215F-S0024 og WONDOM JAB6, Home Assistant, Hue, Reolink, Zaptec og testing. Radioen er planlagt uten batteri. Manualen inneholder skjematiske illustrasjoner og en konseptillustrasjon basert på det opplastede Radionette-kabinettet. Maskinvareforslaget er ikke verifisert på fysisk utstyr. Manualen kan oppdateres med `docs/build_manual.py` på Windows med ReportLab og Pillow installert separat; de skjematiske bildene genereres av `docs/build_wiring_images.py`.

[Første oppstart på Raspberry Pi](docs/PI_FORSTE_OPPSTART.md) beskriver installasjon og test av Home Assistant, lyd, EQ og Zaptec steg for steg. Brukerveiledningen finnes også i PDF-manualens kapittel 15–19.

En valgfri Pi 5 GPIO-driver for fem encodere og et eksperimentelt I²S-testoppsett er forberedt. [Pi-veiledningen](docs/RASPBERRY_PI_GPIO_I2S.md) beskriver installasjon, eksplisitt aktivering og tester. Ingen pinner åpnes ved vanlig oppstart. Løsningen er testet med simulerte GPIO-enheter, ikke på fysisk Raspberry Pi eller JAB6. Uten aktivert lokal lydadapter er appens lyd- og volumfunksjoner simulert.

En valgfri adapter spiller lokale lydfiler via en valgt Qt-lydutgang, med programvarestyrt volum fra volumencoderen. Avspillingen starter pauset på volum 0. Se [lydveiledningen](docs/LYDAVSPILLING.md) for oppsett og testing. Funksjonen er testet på Windows med stille testutgang, men ikke på fysisk Raspberry Pi, I²S eller JAB6.

For å prøve selv: Dobbeltklikk `run-windows.bat`, trykk **F12**, velg lydutgang og **Velg lydfil(er)**, og trykk **Klargjør lyd**. Trykk **Spill** og øk volumet forsiktig. Lukk panelet med × og bla til Equalizer med pil opp/ned. Q/A velger bånd, W/S justerer, E slår EQ på/av og R nullstiller. Ingen avspilling starter automatisk.

Lokale filer og nettradio går gjennom en ti-bånds digital equalizer og separate bass- og diskantfiltre. EQ-skjermen betjenes uten berøring og har profiler og tre brukerplasser. Etter oppdatering, installer nye avhengigheter med `python -m pip install -r requirements.txt` i prosjektets virtuelle miljø. Se [equalizerveiledningen](docs/EQUALIZER.md) for kontroller, signalvei, kilder og begrensninger. Pi-ytelse og lyd på faktisk JAB6 er ikke verifisert.

På Equalizer-skjermen velger du profil med N/P på tastaturet eller et kort trykk på bassencoderens knapp. Musikkprofilene Pop, Rock, Jazz, Klassisk, Elektronisk, Hip-hop og Akustisk er justerbare utgangspunkt. Sørg for at EQ viser PÅ; valg av profil endrer ikke på/av-innstillingen.

## Zigbee: SMLight SLZB-06M

Planlagt LAN-koordinator for Zigbee er **SMLight SLZB-06M** med antennen plassert inne i radiokabinettet. Oppsett, strøm, ZHA, sensortest og begrensninger beskrives i [SLZB-06M-veiledningen](docs/SMLIGHT_SLZB_06M.md). Radionette viser Home Assistants sensorer under Smarthjem → Sensorer. LAN-oppsettet bruker eksisterende Home Assistant Container og krever ikke USB-videresending eller Zigbee2MQTT. Installasjon og fysisk rekkevidde er ikke testet.

## Home Assistant, Philips Hue og Reolink – valgfri funksjon 0.6

Radionette kan vise og styre lys, grupperte romlys og scener som er tilgjengelige i Home Assistant. Den eksisterende Hue Bridge og Hue-appen beholdes. Se [Hue-veiledningen](docs/PHILIPS_HUE.md) for oppsett og begrensninger. Løsningen er testet mot en lokal testserver på Windows, men ikke med en ekte Hue Bridge eller Home Assistant.

Et valgfritt Home Assistant Container-oppsett er forberedt for Raspberry Pi. I F12-panelet kan Radionette kobles til Home Assistant og forsøke HLS-direktevideo fra kameraer som først er lagt til der. Stillbilder brukes som reserve. Sist valgte kamera og adressen kan huskes; etter brukerens uttrykkelige valg kan tilgangsnøkkelen lagres i operativsystemets nøkkellager for automatisk tilkobling. Uten et fungerende nøkkellager lagres den bare i minnet. Simulatoren fungerer fortsatt uten nettverk.

HLS-avspilling og innloggingsflyten er testet på Windows med lokale testtjenester, en lydløs testvideo og et falskt nøkkellager, men **ikke med ekte Home Assistant, Reolink eller Raspberry Pi**. Ferdig plug-and-play kan derfor ikke garanteres. Oppstart, stopp, sikkerhet og gjenstående arbeid er beskrevet i [Home Assistant-veiledningen](docs/HOME_ASSISTANT.md).

## Videreutvikling 0.3 – status

Åpne programmet ved å dobbeltklikke `run-windows.bat`. De eksisterende radio- og oppstartsskjermene er beholdt. Pil opp/ned blar sirkulært gjennom tilgjengelige skjermbilder; neste visning glir inn horisontalt. Volum er tilgjengelig med venstre/høyre også i smarthjemmet.

Trykk **F12** for Windows-simulatoren. Rull ned til «Fem simulerte encodere» for å prøve rotasjon og korte/lange trykk og velge funksjoner. Utgangspunktet er encoder 1 volum, 2 bass, 3 diskant, 4 skjermvalg og 5 mediekontroll. Dette er endringsbare simuleringsvalg, ikke en fastlagt GPIO-fordeling. Endring av volum- eller skjermencoderen bytter plass med den tidligere funksjonen, slik at begge fortsatt er dedikerte. Panelet kan også aktivere/deaktivere skjermbilder og smarthjemsider, simulere nettverksfeil, endre vær og sensorer, og stille lysstyrke, nattmodus og automatisk retur til en standardskjerm. Null sekunder slår automatisk retur av.

Smarthjemsiden betjenes med mus eller berøring. Uten Home Assistant vises simulerte lamper, kamera, klima, sensorer og scener; energisiden viser ingen faktiske verdier. Med Home Assistant tilkoblet brukes reelle tilgjengelige lys, scener, kameraer og sensorer på de respektive sidene. Sensorer er kun avlesning; værskjermen og øvrige smarthjemdata er simulerte; sted og enkelte verdier kan endres i F12-panelet. Klassiske skjermbilder har ingen berøringsnavigasjon; F12-panelet er et utviklerunntak.

**Dette er ikke ferdig maskinvareintegrasjon.** Home Assistant-klienten støtter lys og scener, kameraoversikt, forsøksvis HLS-video og valgfri systembasert nøkkellagring. Energisiden kan vise eksplisitt valgte Home Assistant-sensorer for bolig og lader, kun for avlesning; ukjente verdier er ikke simulerte. Zaptec-laderen krever egen Home Assistant-integrasjon, og direkte Sense HAN-data er ikke bekreftet støttet. Ekte Hue, Reolink, Zaptec og kameravideo er ikke verifisert. Tapo, strømpriser, historikk, værkilde og termostatstyring er ikke integrert. Den øvrige smarthjemleverandøren er fortsatt en lokal simulator; øvrige lokale funksjoner er ikke avhengige av nettverket; nettradio krever internett. En valgfri GPIO-driver er lagt til, men ikke testet på Pi. Lysdiode, skjermens faktiske baklys, fysisk I²S/JAB6, Bluetooth, Spotify, AUX, lydutgang og kontrollert avslutning er ikke integrert eller testet. Ingen DSP-parametere styres. Lysstyrken i simulatoren er et grafisk overlegg. Raspberry Pi er ikke testet; `config/hardware.example.json` og `deploy/radionette.service.example` er dokumentasjonseksempler som ikke lastes eller installeres.

Nye valg lagres i den eksisterende SQLite-databasen uten å slette ukjente eller tidligere lagrede verdier. Gjenopprettingspunktet og gjennomgangen er beskrevet i `EXISTING_REVIEW.md`. Første versjon av signaturanimasjonen er fremdeles et bildeavsløringsfilter, ikke vektorstreker.

## Run on this Windows PC

Double-click [run-windows.bat](run-windows.bat), or run:

```powershell
.\.venv\Scripts\python.exe -m radionette.app
```

The project-local environment on this machine uses the installed Codex Python runtime; recreate it if that runtime is removed or moved.

## Set up on another Windows PC

Install Python 3.12 (64-bit) from python.org, then from this directory:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\run-windows.bat
```

To prepare for travel, on a connected machine of the same OS, architecture and Python version, run `py -3.12 -m pip download -r requirements.txt -d wheelhouse`. Transfer the wheelhouse and install with `.\.venv\Scripts\python.exe -m pip install --no-index --find-links wheelhouse -r requirements.txt`. Keep a copy of the matching Python installer as well. No background downloads or automatic updates are performed by the app.

## Controls

Up/Down change display; Left/Right change volume; Q/A bass; W/S treble; Space play/pause; N/P next/previous; B Bluetooth simulation; F11 fullscreen; F12 opens the developer simulator; Escape closes it; F5 replays the startup. On the EQ screen Q/A selects a band, W/S adjusts, T changes dB/Q, N/P selects a profile, Y saves, E toggles EQ and R resets Flat. The simulator panel also allows mouse adjustment of ambient light, temperature, Bluetooth state and band count. Settings are stored in SQLite at `%APPDATA%\Radionette\settings.sqlite3`.

## Testing and visual review

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py"
.\capture-windows.bat
```

The capture script generates screenshots of all ten screens at 16:9 and 8:3 aspect ratios, plus the startup. The command supports `--window-size WIDTHxHEIGHT`, `--capture-all DIRECTORY`, `--skip-startup`, and `--screenshot FILE --capture-delay MILLISECONDS`.

## Current scope and limitations

The startup uses the supplied reference artwork, preserving its signature and proportions; the system screen reuses a transparent raster extraction of that signature. Its reveal is a left-to-right image mask, **not** a true stroke-by-stroke vector animation. A hand-traced vector and independently animated logo, scale and lettering are still needed. The other screens are original Qt renderings inspired by the reference, not exact reproductions. Typography depends on locally installed system fonts; licensed portable fonts have not yet been bundled. The clock is not as thin as the approved illustration. Album artwork is a placeholder. Screen changes do not yet crossfade.

With local audio active, the spectrum and RMS-style VU displays analyze the processed signal before the output cap. Without the local audio adapter, the spectrum and VU are simulated. Bluetooth and sensor readings remain simulated. The opt-in local playback adapter uses an explicitly selected output; its EQ, bass and treble affect only this software stream. GPIO and audio have not been verified on Raspberry Pi or JAB6. Bluetooth, Spotify, and Raspberry Pi deployment remain future work.

The legacy browser files remain for comparison; they are not the primary application.


### Nettradio

Åpne F12, velg NRK P1 Troms, NRK P2 eller NRK P3 under Nettradio og trykk Klargjør nettradio. Trykk Spill og øk volumet forsiktig. Mediehjulet eller N/P velger kanal når nettradio er aktiv; trykk mediahjulet eller mellomrom for spill/pause. P1 er Troms-distriktet; P2 og P3 er riksdekkende. Første gang uten valgt lydutgang brukes første tilgjengelige utgang, med volum 0 og maksimalt 20 % utgangsnivå. Volumet kan justeres som vanlig. Velg lokale filer og trykk Klargjør lyd i F12 for å gå tilbake til lokal avspilling.

Nettradio krever internett, fungerende NRK-strøm og en Qt-backend som leverer dekodet lyd til behandlingsmotoren. Strømmen behandles av samme programvare-equalizer og volumkontroll som lokale filer; spektrum og VU viser behandlet signal når lyd mottas. Ved feil vises status i F12 og avspillingsvisningen. Offline fungerer øvrige lokale funksjoner fortsatt. NRK kan endre strømadressene. Kanalbytte kan medføre buffering og kort avbrudd.

### Android-fjernkontroll

En første utviklingsversjon av lokal fjernstyring finnes på Android-grenen. Se [oppsett og begrensninger](docs/ANDROID_FJERNKONTROLL.md). Tjenesten er avslått som standard og er ikke testet på Raspberry Pi eller Android-telefon.
