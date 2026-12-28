# Architecture

`radionette/model.py` contains simulation, synthetic-tone FFT, Oslo time and SQLite persistence. `radionette/app.py` exposes the state and commands to Qt and drives the animation timer. `qml/Main.qml` renders the startup, product displays and developer panel. Source images are in `design/reference`; runtime images are in `assets`. The UI scales a centered 1200×600 design space uniformly and letterboxes to preserve proportions.

This is a visual prototype, not a production hardware architecture. Audio capture, physical controls, power safety and source management need independent adapters and nonblocking services before hardware deployment. No direct amplifier or GPIO control is implemented.


## Videreutvikling 0.3

`encoders.py` klassifiserer rotasjon og trykk, avprelling og langtrykk. `EncoderRouter` bruker konfigurerbare bindinger, og F12-panelet sender hendelser til samme ruter. `hardware.py` definerer grenser for encoder og baklys; kun simulering er koblet til. Ingen GPIO-biblioteker eller pinnenummer er aktivert. Trykkvarighet og avprelling i ruterens hendelsesmodell er testet; fysisk innlesning og akselerasjon gjenstår.

`smarthome.py` definerer en leverandørkontrakt og en rent lokal `SimulatedHome`. Den opprinnelige leverandøren er bare simulert; den separate valgfrie Home Assistant-klienten beskrevet nedenfor leser kameraer og stillbilder. En fremtidig leverandør må gjøre I/O utenfor GUI-tråden, beskytte tilgangsnøkler, håndtere brudd/gjenoppkobling og stanse videostrømmer. `app.py` styrer navigasjon, simulert hvile og kompatibel lagring av nye nøkler i SQLite. Det er ingen destruktiv databaseskjemaendring.

Den nye værskjermen og alle smarthjemdata er simulerte. Qt-tegnet mørklegging endrer ikke lysstyrken på en HDMI-skjerm. Eksempelkonfigurasjonen og systemd-filen er ikke koblet til programmet.


## Home Assistant 0.4

`home_assistant.py` bruker Qt Network asynkront og leser kameraentiteter og autentiserte stillbilder via Home Assistant. Klienten starter ingen trafikk før brukeren velger tilkobling, avviser omdirigering, begrenser svarstørrelse og tid, og sender nøkkel i HTTP-header. HTTP tillates kun til loopback; andre adresser krever sertifikatverifisert HTTPS. Ingen nøkkel skrives til database eller filer. Et utilgjengelig oppsett prøves igjen etter 30 sekunder, men 401/403 og omdirigering retries ikke automatisk. Kameraforhåndsvisning stoppes og tømmes ved navigasjon bort.

`deploy/homeassistant` inneholder valgfri Compose-konfigurasjon og separate start-/stoppeskript. Ingenting er installert på Pi eller aktivert som en del av radiooppstarten. Docker starter eventuelt containeren ved senere omstart etter første manuelle oppstart. Home Assistants data ligger i en separat, Git-ignorert mappe.

Testserveren kontrollerer autentisering, API-oppdagelse, avvisning av omdirigering, gjentilkobling, Qt-bildevisning og avslutning. Livevideo, sikker varig nøkkellagring, faktisk maskinvare og Container-konfigurasjon på Pi gjenstår.
