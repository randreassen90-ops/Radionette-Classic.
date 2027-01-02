# Radionette Symfoni Super DX

Modellbetegnelsen er foreløpig og må bekreftes mot merkingen på radioen.

A Windows development prototype for Robert Andreassen's restored Radionette. The primary application is Python/PySide6/Qt Quick. It runs offline after its dependencies are installed and does not require radio hardware.

Administrator → Wi-Fi lar deg søke etter og koble til synlige åpne eller WPA/WPA2-personlige nettverk via NetworkManager på Raspberry Pi OS (WPA-passord på 8–63 ASCII-tegn eller 64 heksadesimale sifre). Funksjonen er ikke fysisk testet; Windows viser utilgjengelig. Nettverksprofil og passord kan lagres av operativsystemet, ikke i Radionettes database. Skjulte nettverk, 802.1X og rene WPA3-nettverk settes opp i Raspberry Pi OS.

En detaljert guide fra Windows til Pi finnes i [PC til Raspberry Pi](docs/PC_TIL_RASPBERRY_PI.md). Overføringspakken er et lokalt øyeblikksbilde, og kan bygges på nytt med `python scripts/build_pi_transfer.py` etter kodeendringer.

## Finn frem i prosjektet

- `run-windows.bat` starter appen på PC, og `Start-Spotify-EQ.bat` starter det separate Spotify-oppsettet.
- `output/pdf/` inneholder gjeldende PDF-manual. `output/Radionette-Pi-overforing.zip` er pakken for første installasjon på Pi.
- `docs/` inneholder detaljerte veiledninger, `radionette/` programkoden, `qml/` skjermbildene og `tests/` testene.
- Tidligere manualutgaver som fantes på denne PC-en er arkivert i `backups/eldre-manualer/`. Arkivet er lokalt og lastes ikke opp til GitHub; tidligere versjoner som var med i Git kan også hentes fra historikken.

Mappen `tmp/spotify-soloist/` kan inneholde den lokale Spotify-installasjonen som oppstartsskriptet bruker. Ikke slett hele `tmp/` uten først å kontrollere Spotify-oppsettet. Egne bilder, sikkerhetskopier og innstillinger ligger separat.

## Norsk installasjons- og tilkoblingsmanual

[Åpne PDF-manualen](output/pdf/Radionette_installasjon_og_tilkobling_v33.pdf) for Windows, Raspberry Pi 5, tilkoblingsforslag for Waveshare 9533, Geekworm G469 og WONDOM JAB6, Home Assistant, Hue, Reolink, Zaptec og testing. Radioen er planlagt uten batteri. Manualen inneholder kildeangitte produktbilder, et delt referansebilde av radiokabinettet og skjematiske koblingsillustrasjoner. Maskinvareforslaget er ikke verifisert på fysisk utstyr. Manualen kan oppdateres med `docs/build_manual.py` på Windows med ReportLab og Pillow installert separat; de skjematiske bildene genereres av `docs/build_wiring_images.py`.

Før forsterkeren er på plass kan en paret Bluetooth-høyttaler brukes som planlagt lydutgang: se [stegvis oppsett og testing](docs/BLUETOOTH_HOYTTALER_PI.md). F12 har en testtone som ikke trenger internett. Bluetooth-utgang på fysisk Pi må fortsatt verifiseres; mottak fra telefon er en separat, foreløpig simulert funksjon.

[Første oppstart på Raspberry Pi](docs/PI_FORSTE_OPPSTART.md) beskriver installasjon og test av Home Assistant, lyd, EQ og Zaptec steg for steg. Brukerveiledningen finnes også i PDF-manualens kapittel 15–19.

En valgfri Pi 5 GPIO-driver for fem encodere og et eksperimentelt I²S-testoppsett er forberedt. [Pi-veiledningen](docs/RASPBERRY_PI_GPIO_I2S.md) beskriver installasjon, eksplisitt aktivering og tester. Ingen pinner åpnes ved vanlig oppstart. Løsningen er testet med simulerte GPIO-enheter, ikke på fysisk Raspberry Pi eller JAB6. Uten aktivert lokal lydadapter er appens lyd- og volumfunksjoner simulert.

En valgfri adapter spiller lokale lydfiler via en valgt Qt-lydutgang, med programvarestyrt volum fra volumencoderen. Avspillingen starter pauset på volum 0. Se [lydveiledningen](docs/LYDAVSPILLING.md) for oppsett og testing. Funksjonen er testet på Windows med stille testutgang, men ikke på fysisk Raspberry Pi, I²S eller JAB6.

For å prøve selv: Dobbeltklikk `run-windows.bat`, trykk **F12**, velg lydutgang og **Velg lydfil(er)**, og trykk **Klargjør lyd**. Trykk **Spill** og øk volumet forsiktig. Lukk panelet med × og bla til Equalizer med pil opp/ned. Q/A velger bånd, W/S justerer, E slår EQ på/av og R nullstiller. Ingen avspilling starter automatisk.

Lokale filer og nettradio går gjennom en ti-bånds digital equalizer og separate bass-, mellomtone- og diskantfiltre. EQ-skjermen betjenes uten berøring og har profiler og tre brukerplasser. Etter oppdatering, installer nye avhengigheter med `python -m pip install -r requirements.txt` i prosjektets virtuelle miljø. Se [equalizerveiledningen](docs/EQUALIZER.md) for kontroller, signalvei, kilder og begrensninger. Pi-ytelse og lyd på faktisk JAB6 er ikke verifisert.

På Equalizer-skjermen velger du profil med N/P på tastaturet eller et kort trykk på bassencoderens knapp. Musikkprofilene Pop, Rock, Jazz, Klassisk, Elektronisk, Hip-hop og Akustisk er justerbare utgangspunkt. Sørg for at EQ viser PÅ; valg av profil endrer ikke på/av-innstillingen.

Nybegynnerveiledning: [Sett opp Home Assistant for første gang](docs/HOME_ASSISTANT_FORSTE_GANG.md).

## Fjernhjelp, oppdatering og eierskifte

Valgfri fjernhjelp er forberedt med Tailscale SSH. Et manuelt oppdateringsverktøy kontrollerer Git-kilde og krever en bestemt gjennomgått revisjon; det installerer ikke avhengigheter eller starter appen på nytt. Se [stegvis veiledning](docs/FJERNHJELP_OG_EIERSKIFTE.md). Dette er ikke testet på fysisk Raspberry Pi, og fjernhjelp er ikke automatisk aktivert.

Under **Administrator → Hjem** kan du koble til et annet Home Assistant-hjem eller bekrefte fjerning av smarthjemoppsettet. Kontroll av nøkkellagerets resultat og separat sletting av Wi-Fi, VPN og andre persondata er nødvendig før overlevering.

## Zigbee: SMLight SLZB-06M

Planlagt LAN-koordinator for Zigbee er **SMLight SLZB-06M** med antennen plassert inne i radiokabinettet. Oppsett, strøm, ZHA, sensortest og begrensninger beskrives i [SLZB-06M-veiledningen](docs/SMLIGHT_SLZB_06M.md). Radionette viser Home Assistants sensorer under Smarthjem → Sensorer. LAN-oppsettet bruker eksisterende Home Assistant Container og krever ikke USB-videresending eller Zigbee2MQTT. Installasjon og fysisk rekkevidde er ikke testet.

## Home Assistant, Philips Hue og Reolink – valgfri funksjon 0.6

Radionette kan vise og styre lys, grupperte romlys og scener som er tilgjengelige i Home Assistant. Den eksisterende Hue Bridge og Hue-appen beholdes. Se [Hue-veiledningen](docs/PHILIPS_HUE.md) for oppsett og begrensninger. Løsningen er testet mot en lokal testserver på Windows, men ikke med en ekte Hue Bridge eller Home Assistant.

Et valgfritt Home Assistant Container-oppsett er forberedt for Raspberry Pi. Under Administrator → Hjem kan Radionette kobles til Home Assistant og forsøke HLS-direktevideo fra kameraer som først er lagt til der. Stillbilder brukes som reserve. Sist valgte kamera og adressen kan huskes; etter brukerens uttrykkelige valg kan tilgangsnøkkelen lagres i operativsystemets nøkkellager for automatisk tilkobling. Uten et fungerende nøkkellager lagres den bare i minnet. Simulatoren fungerer fortsatt uten nettverk.

HLS-avspilling og innloggingsflyten er testet på Windows med lokale testtjenester, en lydløs testvideo og et falskt nøkkellager, men **ikke med ekte Home Assistant, Reolink eller Raspberry Pi**. Ferdig plug-and-play kan derfor ikke garanteres. Oppstart, stopp, sikkerhet og gjenstående arbeid er beskrevet i [Home Assistant-veiledningen](docs/HOME_ASSISTANT.md).

## Videreutvikling 0.3 – status

Åpne programmet ved å dobbeltklikke `run-windows.bat`. De eksisterende radio- og oppstartsskjermene er beholdt. Pil opp/ned blar gjennom skjermbildene og stopper ved første og siste. Standardrekkefølgen er Klokke, Spiller nå, Nettradio, Spektrum, VU-meter, Equalizer, Vær, Smarthjem og Om radioen. I Smarthjem → Skjermer kan du velge hvilke som vises og endre rekkefølgen; valgene lagres automatisk. Smarthjem kan ikke slås av fra denne siden. Volum er tilgjengelig med venstre/høyre også i smarthjemmet.

Oppstart begynner på klokken når den er aktivert. Hold høyre vriknapp inne, eller trykk F8 på PC, for radiohvile: lokal lyd/nettradio stoppes og bildet blir svart. Berøring, tast eller encoder vekker med oppstartsbildet og klokken uten automatisk avspilling. Spotify Soloist får pause og deaktivering fordi det ikke tilbyr en stop-kommando. Dette slår ikke Pi-en av og er foreløpig ikke fysisk styring av skjermens baklys eller JAB6. Se [radiohvile](docs/RADIO_HVILE.md).

Skjermens bredde, høyde og plassering kan stilles inn med det separate engangsverktøyet `setup-screen-windows.bat` på PC eller `sh scripts/setup_display.sh --fullscreen` på Pi. For senere endringer: trykk tre ganger på **Om radioen** for administratormenyen. Det midlertidige passordet er `admin` og bør endres før vanlig bruk. Menyen har også skjermvalg, lysstyrke og passordbytte. Se [admin- og skjermveiledningen](docs/ADMIN_OG_SKJERM.md) for lagring, passord og gjenoppretting. Fysisk skjerm og berøring på Pi er ikke testet.

Trykk **F12** for Windows-simulatoren. Rull ned til «Fem simulerte encodere» for å prøve rotasjon og korte/lange trykk og velge funksjoner. Utgangspunktet er encoder 1 volum/spill-pause, 2 bass, 3 mellomtone, 4 diskant og 5 skjermvalg/forsterkerknapp. Forsterkerknappen viser foreløpig «Ikke tilkoblet»; fysisk JAB6-styring er ikke implementert. Dette er endringsbare valg. Endring av volum- eller skjermencoderen bytter plass med den tidligere funksjonen, slik at begge fortsatt er dedikerte. Panelet kan også aktivere/deaktivere skjermbilder og smarthjemsider, simulere nettverksfeil, endre vær og sensorer, og stille lysstyrke, nattmodus og automatisk retur til en standardskjerm. Null sekunder slår automatisk retur av.

Smarthjemsiden betjenes med mus eller berøring. Uten Home Assistant vises simulerte lamper, kamera og sensorer; scener ligger i administratormenyen; på Klima kan en tydelig merket demonstrasjon med to varmepumper aktiveres; energisiden viser ingen faktiske verdier. Med Home Assistant tilkoblet brukes reelle tilgjengelige lys, scener, kameraer og sensorer på de respektive sidene. Sensorer er kun avlesning; vær kan hentes fra en valgt Home Assistant-værentitet. Uten Home Assistant er værdata simulert. Stedsnavn kan endres i Administrator → Hjem. Nettradio- og smarthjembildene støtter berøring.

**Dette er ikke ferdig maskinvareintegrasjon.** Home Assistant-klienten støtter lys og scener, kameraoversikt, forsøksvis HLS-video og valgfri systembasert nøkkellagring. Energisiden kan vise eksplisitt valgte Home Assistant-sensorer for bolig og lader, kun for avlesning; ukjente verdier er ikke simulerte. Zaptec-laderen krever egen Home Assistant-integrasjon, og direkte Sense HAN-data er ikke bekreftet støttet. Ekte Hue, Reolink, Zaptec og kameravideo er ikke verifisert. Tapo, strømpriser og historikk er ikke integrert. Klimastyring er forberedt via Home Assistant og krever test på faktisk utstyr. Den øvrige smarthjemleverandøren er fortsatt en lokal simulator; øvrige lokale funksjoner er ikke avhengige av nettverket; nettradio krever internett. En valgfri GPIO-driver er lagt til, men ikke testet på Pi. Lysdiode, skjermens faktiske baklys, fysisk I²S/JAB6, Bluetooth-mottak, AUX og kontrollert avslutning er ikke integrert eller fysisk testet. På Windows kan Spotify Soloist rutes via VB-CABLE gjennom appens EQ og signalmålere; oppsettet krever separat installasjon og aktivering. Raspberry Pi-lydruting er ikke testet. Ingen DSP-parametere styres. Lysstyrken i simulatoren er et grafisk overlegg. Raspberry Pi er ikke testet; `config/hardware.example.json` og `deploy/radionette.service.example` er dokumentasjonseksempler som ikke lastes eller installeres.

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

The startup uses the supplied reference artwork, preserving its signature and proportions; the system screen reuses a transparent raster extraction of that signature. Its reveal is a left-to-right image mask, **not** a true stroke-by-stroke vector animation. A hand-traced vector and independently animated logo, scale and lettering are still needed. The other screens are original Qt renderings inspired by the reference, not exact reproductions. Typography depends on locally installed system fonts; licensed portable fonts have not yet been bundled. The clock is not as thin as the approved illustration. Album artwork is shown only when embedded in source metadata; otherwise a placeholder remains. Screen changes do not yet crossfade.

With local audio active, the spectrum and RMS-style VU displays analyze the processed signal before the output cap. Without the local audio adapter, the spectrum and VU are simulated. Bluetooth remains simulated; Home Assistant sensors can provide real readings when connected. The opt-in local playback adapter uses an explicitly selected output; its EQ, bass and treble affect only this software stream. GPIO and audio have not been verified on Raspberry Pi or JAB6. Bluetooth reception and Raspberry Pi deployment remain future work. Windows Spotify routing through VB-CABLE is an opt-in, separately installed path.

The legacy browser files remain for comparison; they are not the primary application.


### Nettradio, Spotify og vær

Bla til **Nettradio** for å søke i Radio Browser og lagre favoritter. Strømmer gjennom Radionettes lydmotor går gjennom programvarens EQ. **Smarthjem → Spotify** har Soloist-oppsett; **Spiller nå** viser tilgjengelige Spotify-metadata og omslag. På Windows kan Soloist rutes gjennom Radionettes EQ via en separat installert VB-CABLE. Se [Spotify-lyd på Windows](docs/SPOTIFY_LYD_WINDOWS.md) for oppsett og begrensninger. Bluetooth er fortsatt simulert. **Vær** bruker en Home Assistant-værentitet eller METs direkte varsel for Silsand. Andre steder krever foreløpig Home Assistant; endring av stedsnavn endrer ikke koordinatene.

Se [lydkilder og vær](docs/LYDKILDER_OG_VAER.md) for betjening, installasjon og begrensninger. Spotify Soloist og Windows-lydruten er prøvd på PC; Pi, Bluetooth-mottak, ekstern katalog og Home Assistant-værkilde er ikke verifisert på prosjektets utstyr.

### Android-fjernkontroll

En første utviklingsversjon av lokal fjernstyring finnes på Android-grenen. Se [oppsett og begrensninger](docs/ANDROID_FJERNKONTROLL.md). Tjenesten er avslått som standard og er ikke testet på Raspberry Pi eller Android-telefon.

MELCloud og andre kompatible klimaenheter kan styres under **Smarthjem → Klima** via Home Assistant. Se [oppsett og begrensninger](docs/MELCLOUD.md). Dette er testet med en lokal testserver, ikke med en faktisk varmepumpe.

Administrator åpnes ved å trykke tre ganger på Om radioen og låse opp. Under Lysstyrke kan automatisk bildedemping bruke en valgt Home Assistant-lyssensor; uten tilgjengelig sensor brukes fast lysstyrke. Fysisk baklys styres ikke.
