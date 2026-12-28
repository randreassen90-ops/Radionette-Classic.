# Architecture

`radionette/model.py` contains simulation, synthetic-tone FFT, Oslo time and SQLite persistence. `radionette/app.py` exposes the state and commands to Qt and drives the animation timer. `qml/Main.qml` renders the startup, product displays and developer panel. Source images are in `design/reference`; runtime images are in `assets`. The UI scales a centered 1200×600 design space uniformly and letterboxes to preserve proportions.

This is a visual prototype, not a production hardware architecture. Audio capture, physical controls, power safety and source management need independent adapters and nonblocking services before hardware deployment. No direct amplifier or GPIO control is implemented.


## Videreutvikling 0.3

`encoders.py` klassifiserer rotasjon og trykk, avprelling og langtrykk. `EncoderRouter` bruker konfigurerbare bindinger, og F12-panelet sender hendelser til samme ruter. `hardware.py` definerer grenser for encoder og baklys; kun simulering er koblet til. Ingen GPIO-biblioteker eller pinnenummer er aktivert. Trykkvarighet og avprelling i ruterens hendelsesmodell er testet; fysisk innlesning og akselerasjon gjenstår.

`smarthome.py` definerer en leverandørkontrakt og en rent lokal `SimulatedHome`. Ingen implementasjon for Home Assistant eller annen nettverkstjeneste eksisterer. En fremtidig leverandør må gjøre I/O utenfor GUI-tråden, beskytte tilgangsnøkler, håndtere brudd/gjenoppkobling og stanse videostrømmer. `app.py` styrer navigasjon, simulert hvile og kompatibel lagring av nye nøkler i SQLite. Det er ingen destruktiv databaseskjemaendring.

Den nye værskjermen og alle smarthjemdata er simulerte. Qt-tegnet mørklegging endrer ikke lysstyrken på en HDMI-skjerm. Eksempelkonfigurasjonen og systemd-filen er ikke koblet til programmet.
