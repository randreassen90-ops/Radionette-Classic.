# Lokal lydavspilling og volum

Denne veiledningen gjelder den valgfrie lydadapteren. Den er testet på Windows med en stille testutgang, men er ikke verifisert på Raspberry Pi eller WONDOM JAB6.

## Før du begynner

Følg [Pi-veiledningen](RASPBERRY_PI_GPIO_I2S.md) for installasjon, kontroll av JAB6-kabler og eksperimentelt I²S-oppsett. Bekreft først at Pi, valgt lydenhet, forsterker og høyttalere fungerer sammen. `hifiberry-dac` i veiledningen er et eksperimentelt ALSA-kortoppsett, ikke en JAB6-driver. På Raspberry Pi OS må Qt kunne se en utgang gjennom lydsystemet, for eksempel PipeWire med PulseAudio-kompatibilitet; en ALSA-enhet i `aplay -l` vises ikke nødvendigvis automatisk som en Qt-utgang. Endre ikke systemets standardlydenhet bare for å prøve Radionette.

For lokal avspilling bruker du en lydfil som du har tilgang til. Nettradio krever internett og velges i F12-panelet. For et kort testsignal kan du bruke `python -m radionette.i2s_test_tone /tmp/radionette-test.wav` fra prosjektets virtuelle Python-miljø. Kommandoen spiller ikke av noe og overskriver ikke en eksisterende fil. Kodek- og formatstøtte avhenger av Qt Multimedia og systemets installerte avspillingskomponenter.

## Velg lydutgang og start

På Windows: Dobbeltklikk `run-windows.bat` i prosjektmappen. Etter oppstartsbildet trykker du **F12** og velger ønsket lydutgang i listen. Trykk **Velg lydfil(er)** og velg én eller flere lokale filer. Trykk **Klargjør lyd**, deretter **Spill**, og øk volumet forsiktig med glidebryteren. Lukk panelet med × og bruk pil opp/ned til Equalizer. Q/A velger bånd, W/S justerer, E slår EQ på/av og R nullstiller. Når du trenger panelet igjen, trykk F12. Filene behandles av den samme EQ-motoren som ved kommandolinjevalg. Velg utgangen som faktisk er tilkoblet; bruk Oppdater lydutganger dersom den ikke vises.

Ved bytte av fil eller utgang trer nye valg i kraft først når du trykker **Klargjør lyd**. Dette stopper den gamle strømmen og starter den nye pauset med volum 0. Ingen fil eller utgang velges automatisk ved neste programstart. Filformatstøtte avhenger av Qt og systemets kodeker. Dersom en fil ikke kan dekodes, viser panelet lydfeilen.

### Alternativt: kommandolinje

Med grafisk skrivebord startet og virtuelt miljø aktivert, kjør fra prosjektmappen:

```sh
python -m radionette.app --list-audio-devices
```

På Windows kan du i stedet åpne PowerShell i prosjektmappen og bruke:

```powershell
.\run-windows.bat --list-audio-devices
.\run-windows.bat --audio-device UTGANGENS_HEX_ID --audio-file "C:\sti\til\lydfil.wav"
```

Erstatt hex-ID og filsti med en utgang fra listen og en lokal fil. Deretter kan du åpne Equalizer med pil opp/ned. Starter du uten parametere, kan lokal lyd aktiveres i F12-panelet.

Finn den faktiske utgangen som er koblet via I²S til JAB6, og kopier dens lange hex-ID. Undersøk rutingen i lydsystemet på Pi; et generisk navn eller et lydkort med navnet HiFiBerry er ikke bevis for at JAB6 er riktig koblet. Start deretter appen, og erstatt plassholderne med dine egne verdier:

```sh
python -m radionette.app --gpio-config config/encoders.local.json \
  --audio-device UTGANGENS_HEX_ID --audio-file /sti/til/lydfil.wav
```

For å prøve uten fysiske vribrytere, utelat `--gpio-config`. Flere lokale filer kan angis ved å gjenta `--audio-file /sti/til/neste-fil`. Oppstart med lokal lyd krever både fil og en spesifikk utgangs-ID. Uten begge lydvalgene fortsetter appen med simulert avspilling. Feil fil eller utilgjengelig utgang avviser oppstarten.

Avspillingen starter **pauset med appens volum på 0**. Trykk mellomrom eller bruk volumencoderens korte trykk for avspilling/pause. Vri den dedikerte volumencoderen opp forsiktig; pil venstre/høyre gjør det samme. Standardoppsettet bruker encoder 1 til volum og spill/pause. N/P bytter mellom filene som ble angitt. Kontrollene kan være endret i F12-panelets encoderoppsett.

Programvolumet 0-100 skaleres til maksimalt **20 % av Qt-lydstrømmens lineære nivå** som standard. Grensen kan velges eksplisitt ved oppstart med for eksempel `--audio-max-percent 10`; gyldig område er 1-100. Dette endrer ikke operativsystemets volum, JAB6s forsterkning eller DSP, og er ingen garanti for et trygt lydnivå. Bruk egnede testhøyttalere og start med lav fysisk forsterkning. Qt/lydsystemet kan ha egen miksing og ruting.

## Test og feilsøk

1. Kontroller at riktig utgang vises i Qt-listen og er rutet til JAB6. Bekreft JAB6s inngangsvalg, strøm og høyttalertilkoblinger med strøm frakoblet før endringer.
2. Start med en kjent lokal fil og appens volum 0. Start avspilling, øk forsiktig og kontroller at lyd følger volumencoderen. Kontroller også pause og filbytte.
3. Ved en lydfeil eller hvis den valgte utgangen forsvinner, skal adapteren dempe og stoppe avspillingen. Velg utgangen på nytt i F12-panelet og trykk Klargjør lyd; automatisk gjenopptakelse er ikke implementert. Dette må verifiseres på aktuell Pi og lydserver.
4. Test etter omstart, ved feil fil, uteblitt lyd, frakoblet lydutgang og ulike filformater. Kontroller faktisk I²S-klokke og 24-bit/48 kHz-kompatibilitet ved behov. Avspillingsstatus i Qt er ikke bevis for at lyd når høyttaleren.

Når lokal lyd er aktiv, behandles strømmen av digital EQ, bass, mellomtone og diskant, og spektrum og VU viser den behandlede strømmen før utgangsgrensen. Uten lokal lyd er disse visningene simulert. Se [equalizerveiledningen](EQUALIZER.md). JAB6s DSP, Bluetooth og Spotify styres ikke av denne adapteren. Nettradio behandles av samme lydmotor når den er valgt. Musikkfilen og lydutgangen aktiveres bare etter eksplisitt valg i appen eller ved oppstart; ingen avspilling starter automatisk.

En paret Bluetooth-høyttaler kan brukes som systemlydutgang dersom Pi og Qt støtter den; se [Bluetooth-test](BLUETOOTH_HOYTTALER_PI.md). Dette er noe annet enn Bluetooth-mottak fra telefon, som ikke er implementert. Pi-lydutgangen er ikke fysisk testet.


## Nettradio

Åpne F12, velg NRK P1 Troms, P2 eller P3 under Nettradio, og trykk Klargjør nettradio. Trykk Spill og øk volumet forsiktig. Når nettradio er aktiv, velger N/P eller berøring kanal. Mellomrom eller trykk på venstre knott starter eller pauser. Valgt kanal lagres, men avspilling starter ikke automatisk ved programstart. Velg ønsket lydutgang i F12; ellers brukes første tilgjengelige. Første kilde starter med volum 0. For å bytte tilbake til lokale filer bruker du Klargjør lyd i F12. NRK-strømmer krever internett; adresser og Qt-kodekstøtte kan endres. Kanalbytte kan medføre buffering. NRK-avspilling er ikke verifisert her, og Pi/JAB6 er ikke fysisk testet.
