# Architecture

`radionette/model.py` contains simulation, synthetic-tone FFT, Oslo time and SQLite persistence. `radionette/app.py` exposes the state and commands to Qt and drives the animation timer. `qml/Main.qml` renders the startup, product displays and developer panel. Source images are in `design/reference`; runtime images are in `assets`. The UI scales a centered 1200×600 design space uniformly and letterboxes to preserve proportions.

This is a visual prototype, not a production hardware architecture. Audio capture, physical controls, power safety and source management need independent adapters and nonblocking services before hardware deployment. No direct amplifier or GPIO control is implemented.


## Videreutvikling 0.3

`encoders.py` klassifiserer rotasjon og trykk, avprelling og langtrykk. `EncoderRouter` bruker konfigurerbare bindinger, og F12-panelet sender hendelser til samme ruter. `hardware.py` definerer grenser for encoder og baklys; kun simulering er koblet til. Ingen GPIO-biblioteker eller pinnenummer er aktivert. Trykkvarighet og avprelling i ruterens hendelsesmodell er testet; fysisk innlesning og akselerasjon gjenstår.

`smarthome.py` definerer en leverandørkontrakt og en rent lokal `SimulatedHome`. Den opprinnelige leverandøren er bare simulert; den separate valgfrie Home Assistant-klienten beskrevet nedenfor leser kameraer og stillbilder. En fremtidig leverandør må gjøre I/O utenfor GUI-tråden, beskytte tilgangsnøkler, håndtere brudd/gjenoppkobling og stanse videostrømmer. `app.py` styrer navigasjon, simulert hvile og kompatibel lagring av nye nøkler i SQLite. Det er ingen destruktiv databaseskjemaendring.

Den nye værskjermen og alle smarthjemdata er simulerte. Qt-tegnet mørklegging endrer ikke lysstyrken på en HDMI-skjerm. Eksempelkonfigurasjonen og systemd-filen er ikke koblet til programmet.


## Home Assistant 0.4

`home_assistant.py` bruker Qt Network asynkront og leser kameraentiteter og autentiserte stillbilder via Home Assistant. Klienten starter ingen trafikk før brukeren velger tilkobling, avviser omdirigering, begrenser svarstørrelse og tid, og sender nøkkel i HTTP-header. HTTP tillates kun til loopback; andre adresser krever sertifikatverifisert HTTPS. Ingen tilgangsnøkkel skrives til SQLite eller prosjektfiler; valgfri lagring i operativsystemets nøkkellager ble lagt til i versjon 0.5. Et utilgjengelig oppsett prøves igjen etter 30 sekunder, men 401/403 og omdirigering retries ikke automatisk. Kameraforhåndsvisning stoppes og tømmes ved navigasjon bort.

`deploy/homeassistant` inneholder valgfri Compose-konfigurasjon og separate start-/stoppeskript. Ingenting er installert på Pi eller aktivert som en del av radiooppstarten. Docker starter eventuelt containeren ved senere omstart etter første manuelle oppstart. Home Assistants data ligger i en separat, Git-ignorert mappe.

Testserveren kontrollerer autentisering, API-oppdagelse, avvisning av omdirigering, gjentilkobling, Qt-bildevisning og avslutning. Livevideo, sikker varig nøkkellagring, faktisk maskinvare og Container-konfigurasjon på Pi gjenstår.


## Kamera og automatisk tilkobling 0.5

`live_camera.py` autentiserer mot Home Assistants WebSocket og ber om HLS for valgt kamera. Kun relative HLS-stier med forventet format godtas. `stream_proxy.py` gir Qt en kortlivet loopback-adresse, slik at Home Assistants midlertidige strømmetilgang ikke sendes til avspilleren eller dens logger. Mellomleddet begrenser responsstørrelse og samtidighet, avviser omdirigeringer og utrygge spillelisteadresser og stenger når visningen forlates. Qt kan likevel logge den midlertidige lokale proxyadressen. Filmen er lydløs i Radionette, og ved feil vises stillbilder med periodiske forsøk på video.

Ved eksplisitt samtykke lagrer `credential_vault.py` nøkkelen i plattformens nøkkellager via `keyring`. Det finnes ingen klartekstreserve. Nøkkellageroperasjoner utføres på en bakgrunnstråd, uten å skrive unntak eller nøkkel til logg. SQLite inneholder bare adresse, kameravalg og valget om å huske, ikke tilgangsnøkkelen. Manglende eller låst nøkkellager medfører manuell innlogging.

Windows-testene bruker falsk Home Assistant, falskt nøkkellager og en lokalt generert lydløs HLS-testvideo. De kontrollerer faktisk Qt-dekoding og lukking, men verifiserer ikke Home Assistants eller Reolinks reelle HLS-varianter eller Raspberry Pi-ytelse.

## Lys og scener 0.6

`lighting.py` bruker den valgfrie Home Assistant-sesjonen og Qt Network asynkront. Den leser tilgjengelige `light`- og `scene`-entiteter mens de aktuelle sidene er åpne, og oppdaterer omtrent hvert femte sekund. Grupperte Hue-rom vises som lys når de er aktivert i Home Assistant. Eksplisitte brukerhandlinger sendes til Home Assistants lystjenester eller sceneaktivering; det sendes ikke styrekommandoer ved oppdagelse. Tilgjengelige farge- og lysstyrkekontroller baseres på egenskapene som Home Assistant rapporterer. Løsningen er testet mot en lokal testserver, ikke fysisk Hue-maskinvare.

## Raspberry Pi GPIO og I²S 0.7

`pi_gpio.py` åpner innganger kun når `--gpio-config` er valgt. Den validerer unike BCM-pinner, finner RP1 via device-tree-kompatibilitet og bruker GPIO Zero/lgpio for kvadratur og trykk. En Qt-signalbro flytter hendelser fra GPIO-tråder til GUI-tråden; hendelsene bruker samme ruter som simulatoren. Ressurser frigjøres ved avslutning og delvis oppstartsfeil. `gpio_diagnostics.py` tester innganger uten å styre UI. `i2s_test_tone.py` lager et lavt signal uten automatisk avspilling; et manuelt overlay-eksempel endrer ingen OS-filer. Mock-tester verifiserer ikke elektriske forhold, Pi, fysisk encoder, DSP, lyd eller avslutning av strøm.

## Lokal lyd 0.8

I versjon 0.8 ble lokal filavspilling lagt til med en uttrykkelig valgt Qt-lydutgang, pauset oppstart, volum 0 og en konfigurerbar grense. Versjon 0.9 viderefører betjeningen og erstatter den direkte lydveien med den behandlede signalveien nedenfor. Systemmikseren og JAB6-DSP styres ikke.

## Digital equalizer 0.9

`audio.py` henter dekodet 48 kHz stereo PCM via `QAudioBufferOutput`. `QMediaPlayer` sin direkte utgang er dempet og brukes som klokke; `equalizer.py` filtrerer PCM før `QAudioSink` skriver det behandlede signalet til valgt utgang. Den begrensede køen avviser overflyt, og avspilling stoppes ved manglende dekoderdata eller feil. Filtrene har ti peaking-bånd med separat Q, bass-/diskanthyller, glatting, frekvensresponsbasert headroom og siste sample-begrensning. Dette er ikke true-peak- eller høyttalerbeskyttelse. Signalanalysen henter prøver etter programvolum og EQ, men før Qt-utgangens maksgrense. Lagring bruker nye SQLite-nøkler; migrering beholder tidligere verdier. Faktisk Pi-ytelse, avbruddsfri avspilling og JAB6 er ikke verifisert.
