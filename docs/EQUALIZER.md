# Equalizer og digital signalbehandling

Radionette behandler den dekodede stereostrømmen fra lokale filer før den sendes til valgt Qt-lydutgang. De ti grafiske båndene er 31,5 Hz, 63 Hz, 125 Hz, 250 Hz, 500 Hz, 1 kHz, 2 kHz, 4 kHz, 8 kHz og 16 kHz. Hvert bånd kan justeres fra -6 til +6 dB i trinn på 0,5 dB. Q kan justeres separat fra 0,5 til 3,0; høyere Q gir smalere virkning. Lydmotoren behandler 48 kHz stereo og krever at valgt utgang støtter stereo i 48 kHz float eller 16-bit PCM.

Dette er testet med syntetiske signaler og dekoding mot en dempet Windows-lydutgang. Raspberry Pi, Qt-backend på Pi, JAB6 og faktisk opplevd lyd er ikke testet. Jevne endringer er implementert og kontrollert matematisk, men det er ikke mulig å garantere fravær av klikk eller avbrudd på uprøvd maskinvare eller ved høy belastning.

## Betjening

Bruk skjermvelgeren til å velge **Equalizer**. Skjermbildet har ikke berøringsstyring. Med standard encoderfordeling:

| Encoder | Drei | Kort trykk | Langt trykk |
|---|---|---|---|
| 1, volum | Volum, alltid tilgjengelig | Etter valgt binding | Etter valgt binding |
| 2, bass | Velg ett av de ti båndene | Neste profil | Lagre som valgt Egen-profil, eller Egen 1 |
| 3, diskant | Juster valgt bånd | Bytt mellom dB og Q | Flat: nullstill EQ, Q, bass og diskant |
| 4, skjerm | Bytt hovedskjerm | Etter valgt binding | Etter valgt binding |
| 5, media | Neste/forrige lydfil | Avspilling/pause | Slå equalizeren av/på |

Betjeningen følger funksjonene som er tilordnet encoderne. Hvis de er byttet i F12, følger EQ-kontrollene bindingene for bass, diskant og media. Utenfor EQ-skjermen justerer bass- og diskantencoderne lydens lave og høye frekvenser. Ved valgt lokal lyd påvirker de lydstrømmen; uten lokal lydadapter er de simulerte innstillinger.

Fabrikkprofilene er **Flat, Varm, Detaljert, Tale, Natt, Pop, Rock, Jazz, Klassisk, Elektronisk, Hip-hop og Akustisk**, i tillegg til **Egen 1–3**. Musikkprofilene er moderate utgangspunkt for forskjellig klang, ikke en automatisk måling av rom, høyttalere eller innspilling. Prøv profilene med din egen musikk og juster etter smak. Når EQ står på AV, påvirker ikke de ti båndene lyden før EQ slås på igjen.

Velg en Egen-plass ved å bla gjennom profilene, juster bånd og Q, og hold bassencoderens knapp inne for å lagre. En lagring fra en fabrikkprofil går til Egen 1. Brukerprofilen lagrer bånd, Q, bass og diskant. Fabrikkprofiler setter bass og diskant til null. `*` viser at innstillingene er endret siden valgt profil. Lagrede verdier, aktiv/av og valgt profil ligger i eksisterende SQLite-database og beholdes ved omstart.

På/av gjelder de ti EQ-båndene; separate bass- og diskantinnstillinger er fortsatt virksomme. Velg eller nullstill til Flat for å sette både bånd og bass/diskant til null.

For tastaturtest på EQ-skjermen: Q/A velger bånd, W/S justerer verdi, T bytter mellom dB og Q, N/P velger profil, Y lagrer Egen-profil, E slår EQ av/på og R nullstiller til Flat. Piltastene bytter hovedskjerm og justerer volum som tidligere. Mellomrom spiller/pauser.

På Windows: Åpne prosjektmappen og dobbeltklikk `run-windows.bat`. Bruk pil opp/ned til **Equalizer** vises. Hvis skjermen er slått av, trykk F12 og slå på **Equalizer** under «Aktive skjermbilder». Lukk F12-panelet før du bruker tastene. Vanlig oppstart viser simulatoren; for å høre EQ-effekten må du også velge en lydutgang og en lokal fil som beskrevet i [lydveiledningen](LYDAVSPILLING.md).

Volumvisningen blir stående en kort stund etter justering. Den forsvinner umiddelbart når du bytter hovedskjerm.

## Signalvei og beskyttelse

For avspilling som er aktivert med `--audio-file` og `--audio-device` går signalet: lokal fil → Qt-dekoding til 48 kHz stereo float → ti peaking-filtre samt bass- og diskantfiltre → beregnet digital headroom → utjevnet programvolum → valgt Qt-lydutgang. Qt-avspillerens direkte utgang er dempet; kun det behandlede signalet sendes til den hørbare utgangen. Om dekoderen ikke leverer forventede lydprøver, eller utgangen feiler, stoppes/dempes avspillingen. Se [lydoppsettet](LYDAVSPILLING.md).

Denne løsningen bruker én dempet Qt-strøm som avspillingsklokke og én behandlet utgangsstrøm på samme valgte enhet. Lydsystemet må støtte begge samtidig, og Qt-backenden må levere dekodede buffere i ønsket format. Eksklusiv lydenhet, manglende støtte eller høy belastning kan hindre avspilling; dette må prøves på Pi. Det finnes ingen automatisk reserve som spiller ubehandlet lyd utenom EQ.

Filterkoeffisienter, nivå og headroom glattes over tid. Beregnet headroom inkluderer minst 3 dB i tillegg til kompensasjon for beregnet filtertopp; en siste sample-begrenser holder digitale prøver innenfor ±0,98. Begrenseren kan gi forvrengning hvis den griper inn. Dette er **ikke** en true-peak-begrenser, en garanti mot klipping i senere ledd eller en beskyttelse for høyttalere. Prøv først med lav fysisk forsterkning. Maksgrensen for Qt-utgangen er fortsatt separat konfigurerbar ved oppstart.

Spektrum og de to VU-visningene bruker analyserte prøver fra den behandlede lokale lydstrømmen før utgangens maksgrense. VU-verdien er en glattet RMS-indikator, ikke et kalibrert standard VU-meter. Uten aktiv lokal lydkilde vises simulerte data, merket i grensesnittet; når en reell kilde er valgt men ikke spiller, vises ikke aktive signalverdier.

EQ, bass og diskant påvirker bare lokale filer som spilles gjennom Radionettes lydadapter. Direkte Bluetooth/AUX til JAB6, lyd fra andre programmer og fremtidige lydkilder som ikke er koblet til denne adapteren, går utenom. Kameravisningen er lydløs og går ikke gjennom lydadapteren. Radionette endrer ikke JAB6s interne DSP, delefiltre, kanalnivåer eller beskyttelse; slike innstillinger må konfigureres separat i SigmaStudio.

## Test på utstyret

Installer oppdaterte pakker med `python -m pip install -r requirements.txt`. Følg [lydveiledningen](LYDAVSPILLING.md) og [Pi-veiledningen](RASPBERRY_PI_GPIO_I2S.md). Start med en kjent lokal testfil, volum 0 og lav fysisk forsterkning. Prøv alle bånd, Q, bass/diskant, på/av, profil og lagring. Sammenlign spektrum/VU med faktisk avspilling og stopp. Test lange filer, raske justeringer, belastning, pause, filbytte og frakobling. Kontroller Pi-ens CPU, temperatur og eventuelle utfall før permanent bruk.
