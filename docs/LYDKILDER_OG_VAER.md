# Nettradio, Spotify, vær og Spiller nå

Funksjonene kan prøves på Windows. Spotify Soloist og Windows-lydruten er prøvd med Spotify-konto og Jabra; Raspberry Pi og øvrig fysisk radioutstyr er ikke testet.

## Nettradio og favoritter

1. Åpne Radionette og bla med pil opp/ned eller skjermhjulet til **Nettradio**.
2. NRK P1 Troms, P2 og P3 ligger som startfavoritter. Trykk en favoritt med berøring/mus for å starte den. Med N/P på tastaturet velger du favoritt; venstre knott eller mellomrom styrer spill/pause. Velg eventuelt ønsket lydutgang i F12 først.
3. Skriv minst to tegn i søkefeltet og trykk **Søk**. Trykk på selve kanalnavnet for å spille uten å lagre. Trykk **+ Lagre** for å legge den til i favorittene. Berøringstastaturet vises når feltet får fokus; bruk **Ferdig**, Escape eller pil opp/ned for å gå videre. Resultatene hentes fra den eksterne, fellesskapsdrevne [Radio Browser-katalogen](https://www.radio-browser.info/); søkeord og nettverksadresse sendes dit.
4. Favorittene lagres lokalt i Radionettes database og er der også etter omstart. Trykk **Fjern** for å fjerne en favoritt; minst én må beholdes. Når du fjerner kanalen som er aktiv, stoppes avspillingen.

Søk og strømming krever internett. Katalogen er ikke eid av Radionette; kanalene kan endre adresse, forsvinne eller returnere feil, og formater varierer. Avspillingsstatus vises i appen. Ikke anta at alle strømmer virker før de er prøvd. Katalogsøket er testet mot en lokal simulert tjeneste, og lydmotorens strømbehandling med en lokal syntetisk testtone. Eksterne kanaler og katalogen er ikke ende-til-ende-verifisert her.

## Spotify Soloist

Radionette kan koble seg til en **allerede installert og startet** offisiell Spotify Soloist på samme maskin via den lokale WebSocket-adressen `127.0.0.1:9090`. Under **Smarthjem → Spotify** ligger en QR-kode til Spotifys offisielle veiledning og knappen **Koble til Soloist**. QR-koden åpner en nettside, ikke en innlogging.

1. Se [Spotify Soloist: komme i gang](https://developer.spotify.com/personal/documentation/soloist/tutorials/getting-started). Spotify oppgir at Premium kreves for å opprette Soloist-nøkkelen. Hver bruker må opprette sin egen nøkkel; ikke del den eller skriv den i prosjektfiler.
2. Last ned riktig Soloist-utgave fra Spotify selv og følg deres veiledning for å lagre nøkkelen. Soloist-programmet eller nøkkelen følger ikke med Radionette-pakken. Les leverandørens regler om personlig bruk og distribusjon. Spotify oppgir at utgavene utløper etter 90 dager og må erstattes med en nyere utgave.
3. Etter Spotifys førstegangsoppsett, start Soloist i samme brukerøkt med et valgfritt enhetsnavn og lokal kontroll, for eksempel `soloist --device-name "Radionette" --ws 127.0.0.1:9090`. Dersom programmet ikke ligger i PATH, bruk banen til den installerte kjørbare filen slik Spotify beskriver.
4. På telefonen: åpne Spotify på samme nett, åpne enhetslisten og velg Radionette. I Radionette: åpne **Smarthjem → Spotify → Koble til Soloist**. Spiller nå viser tittel, artist, varighet og omslag når Soloist sender dette. Venstre knott styrer avspilling og volum når Spotify er aktiv og lokal lyd ikke spiller. N/P hopper i Spotify utenfor nettradioskjermen.

**Viktig om lyden:** På Windows kan Soloist rutes gjennom Radionettes EQ og signalmålere via VB-CABLE. Dette må settes opp og aktiveres separat, se [Spotify-lyd på Windows](SPOTIFY_LYD_WINDOWS.md). Uten denne ruten går Soloist utenom EQ. Når lokal lyd eller nettradio klargjøres, avsluttes Spotify-EQ-ruten. På Pi må lydruting, installasjon, innlogging og utstyr fortsatt testes. Soloists lokale kontroll har ikke egen autentisering: bind bare til `127.0.0.1`, ikke til hjemmenettet eller internett. Radionette lagrer ikke Spotify-passord eller API-nøkkel.

## Bluetooth

Bluetooth i F12 er fortsatt bare **simulering**. Det finnes foreløpig ikke ferdig mottak fra telefon gjennom Radionettes lydmotor. Målet er telefon → Bluetooth-mottak på Pi → Radionettes EQ og volum → JAB6. Automatisk systemruting som går direkte til lydutgangen kan omgå EQ eller gi dobbelt lyd, og må ikke fremstilles som gjennomført. Dette må utvikles, konfigureres og testes på fysisk Pi med faktisk telefon og lydutgang før det kan kalles fungerende.

Dette gjelder **mottak fra telefon**, ikke lyd ut til en Bluetooth-høyttaler. Pi kan i prinsippet bruke en paret høyttaler som systemlydutgang, og lokal lyd/nettradio via Radionettes lydmotor vil da gå gjennom EQ. Følg [testveiledningen](BLUETOOTH_HOYTTALER_PI.md); funksjonen er ennå ikke testet på fysisk Pi. Spotify-ruting på Pi er ikke implementert.

## Spiller nå

Skjermen er generell. Med lokal lyd eller nettradio kan Qt vise tittel, artist, album og innebygd omslag som kilden faktisk leverer. Hvis tittel mangler, brukes filnavn eller kanalnavn; hvis omslag mangler, vises Radionettes reservebilde. Ingen automatisk nettbasert musikksøk eller lydgjenkjenning utføres. Med tilkoblet og aktiv Soloist kan tittel og artist vises fra Soloists lokale meldinger; Spotify-omslag kan vises når Soloist oppgir en støttet bildeadresse. Bluetooth-metadata er ikke implementert. Demoopplysninger er merket som simulert.

## Vær

I Home Assistant: sett hjemmets plassering, og legg til [Meteorologisk institutt (Met.no)](https://www.home-assistant.io/integrations/met/) under **Innstillinger → Enheter og tjenester**. Når Home Assistant er koblet til Radionette og akkurat én værkilde er tilgjengelig, velges den automatisk. Med flere kilder, åpne F12 og velg en under **Værkilde fra Home Assistant**. Værskjermen viser kildens navn, verdier, enheter og Home Assistants sist oppdatert-tid; utilgjengelige verdier vises som `--`. Dersom Home Assistant er koblet til men data ikke er tilgjengelige, vises ingen demotall som faktiske data. Met.no-verdier er varsel/modellverdier, ikke nødvendigvis målinger fra en lokal værstasjon.

En kompatibel værstasjon kan legges til i Home Assistant. Den vises i Radionettes sensorliste når den gir støttede sensorer; værskjermen kan også bruke en værentitet hvis integrasjonen tilbyr en. Individuell kobling av værstasjonens temperatursensor direkte til værskjermen finnes ikke ennå. Uten Home Assistant henter appen MET-varsel direkte for Silsand (69.245, 17.952). Andre stedsnavn endrer ikke koordinatene; for andre steder må en værkilde kobles til i Home Assistant. Uten data vises --; ved feil vises siste varsel med status hvis tilgjengelig. **Administrator → Hjem** lar deg endre stedsnavnet på klokke- og værskjermen; dette er et navn du oppgir, ikke GPS.
