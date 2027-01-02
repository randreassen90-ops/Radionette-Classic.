# Test Radionette med Bluetooth-høyttaler på Raspberry Pi

Dette er for **lyd ut fra Pi til en Bluetooth-høyttaler**, før JAB6 og høyttalere er montert. Raspberry Pi og Bluetooth-lydruten er ikke prøvd fysisk i dette prosjektet. Bruk Raspberry Pi OS 64-bit med skrivebord, og følg først [første oppstart](PI_FORSTE_OPPSTART.md). Du trenger en pareklar Bluetooth-høyttaler, skjerm og helst mus og tastatur. Du trenger ikke JAB6, I²S eller encoderne til denne testen.

## Koble til høyttaleren

1. Slå på høyttaleren og sett den i paringsmodus etter høyttalerens bruksanvisning. Koble den eventuelt fra telefonen først.
2. På Pi-skrivebordet klikker du Bluetooth-symbolet på oppgavelinjen. Velg å legge til en enhet, velg høyttaleren i listen og bekreft paring og tilkobling. Navn og menyvalg kan variere med OS-versjonen.
3. Klikk høyttalersymbolet på oppgavelinjen og velg Bluetooth-høyttaleren som lydutgang hvis den ikke allerede er valgt. Start med lavt systemvolum. Kontroller gjerne lyd fra en annen app først.
4. Start Radionette og trykk **F12**. Under **Lokal lyd og equalizer**, trykk **Oppdater lydutganger** og velg høyttaleren. Dersom høyttaleren ikke vises, velg systemets standardutgang hvis tilgjengelig og kontroller at den er satt til Bluetooth-høyttaleren.
5. Trykk **Velg testtone**, deretter **Klargjør lyd** og **Spill**. Øk appens volum forsiktig. Testtonen varer tre sekunder og er med vilje svært lav. Den opprettes midlertidig og spilles ikke automatisk. Hvis den er vanskelig å høre, prøv en egen lydfil eller nettradio.
6. Lukk panelet med × og bla til equalizer, spektrum og VU med pil opp/ned. For musikk: F12 → velg en fil → **Klargjør lyd** → **Spill**, eller velg og klargjør en nettradiokanal. Test mens du bytter skjerm.

Lokal lyd og nettradio via Radionettes lydmotor går gjennom EQ også når valgt utgang er Bluetooth. Målerne viser den behandlede digitale strømmen før utgangen; de måler ikke lyden etter Bluetooth-overføring. Bluetooth kan gi merkbar forsinkelse. Spotify Soloists lydrute gjennom EQ på Pi er ikke implementert eller testet. Bluetooth-**mottak fra telefon** er fortsatt simulert og er en annen funksjon enn utgang til en høyttaler.

## Hvis det er stille

- Kontroller at høyttaleren er tilkoblet Pi og ikke en annen enhet. Velg den igjen i OS-lydmenyen.
- Kontroller systemvolum, høyttalerens volum og Radionettes volum; klargjøring starter på 0. Testtonen er kort og lav.
- Trykk **Oppdater lydutganger**, velg utgangen på nytt og **Klargjør lyd**. Enheten må støtte lydformatet som Qt tilbyr; kompatibilitet er ikke bekreftet på Pi.
- Prøv en lokal fil og nettverksradio hver for seg. Nettradio trenger internett. Testtonen trenger ikke internett.
- Hvis det hakker: hold Pi kjølig, prøv kort avstand til høyttaleren, og test mens andre tunge tjenester er avslått. Bluetooth og Wi-Fi kan påvirke hverandre. Noter utstyrsmodell, OS-versjon og eventuell feiltekst.

[Raspberry Pis dokumentasjon om lyd og Bluetooth](https://pip-assets.raspberrypi.com/categories/1259-audio-camera-and-display/documents/RP-008124-WP-1-Choosing%20an%20Audio%20option.pdf) beskriver paring og valg av lydutgang. Eksakte menyer og praktisk funksjon må kontrolleres på din Pi.
