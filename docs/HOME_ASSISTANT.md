# Home Assistant, Philips Hue og Reolink – valgfri funksjon

Status: HLS-videoforhandling, Qt-avspilling og automatisk innlogging er testet på Windows med lokale testtjenester og en syntetisk, lydløs testvideo. **Ikke installert på Raspberry Pi og ikke testet mot en ekte Home Assistant-instans eller Reolink-kamera ennå.** Det er ikke en ferdig plug-and-play-integrasjon.

## Hva som er lagt til

- En valgfri [Home Assistant Container](https://www.home-assistant.io/installation/linux/) som kan kjøres ved siden av Radionette på Raspberry Pi OS 64-bit. Den starter ikke når Radionette installeres eller åpnes; man må selv starte den første gang.
- En valgfri klient som henter kameraentiteter fra Home Assistants [REST-API](https://developers.home-assistant.io/docs/api/rest/), ber om en HLS-strøm via WebSocket og spiller av video når strøm og kodek støttes. Kameraet må først konfigureres i Home Assistant. Hvis forhandling eller avspilling mislykkes, vises stillbilder omtrent hvert femte sekund og video forsøkes på nytt etter omtrent ett minutt. Ulike kameraer og HLS-formater kan oppføre seg forskjellig. Ingen lyd spilles fra kameraet.
- Lokal simulator fungerer fremdeles uten Home Assistant. Radioen er ikke avhengig av at containeren kjører. Nettverksforespørsler er asynkrone og avbrytes ved tidsavbrudd; et feilet tilkoblingsforsøk forsøkes igjen etter 30 sekunder. Avvist tilgang og omdirigering forsøkes ikke automatisk om igjen.
- Radionette stopper videoavspilling, lokalt videomellomledd, stillbilder og nye forsøk når man forlater kameravisningen, velger en annen side eller kobler fra. Home Assistant kan holde sin egen kameratilkobling åpen til dens interne tidsavbrudd; dette må kontrolleres for batterikameraer.
- Sist valgte kamera huskes uten å lagre bilde eller kameranøkkel i SQLite. Dersom nøyaktig ett kamera er tilgjengelig, velges det automatisk når kamerafanen åpnes. Har man flere, velges sist valgte tilgjengelige kamera; ellers velger brukeren selv. Kameraer åpnes ikke bare fordi appen starter.

## Først når Raspberry Pi er klar

Følg Home Assistants offisielle [Linux-veiledning](https://www.home-assistant.io/installation/linux/) for støttet Docker Engine og Docker Compose på en 64-bit installasjon. Ikke installer Home Assistant OS over Raspberry Pi OS dersom Pi-en også skal kjøre Radionette.

Eksempelkonfigurasjonen ligger i `deploy/homeassistant/compose.yaml`. Den er ikke aktivert automatisk, bruker et versjonsfestet image og lagrer Home Assistants konfigurasjon i `deploy/homeassistant/data/`. Denne mappen kan inneholde sensitive opplysninger og er utelatt fra Git. Image-versjonen er et utgangspunkt som må verifiseres mot ønsket Home Assistant-versjon før installasjon.

Fra prosjektmappen på Pi-en, etter at Docker er installert og konfigurert, kan oppsettet kontrolleres og imaget lastes ned på et nett med tilstrekkelig datakvote:

```sh
cd deploy/homeassistant
docker compose config
docker pull ghcr.io/home-assistant/home-assistant:2026.12.3
sh start.sh
```

`start.sh` krever at imaget allerede finnes lokalt og laster ikke ned et nytt image. Etter første manuelle start forsøker Docker å starte containeren igjen ved omstart, med mindre den er stoppet manuelt. Oppdateringer må planlegges manuelt; automatisk oppdatering er ikke konfigurert. Når Home Assistant er klart, foreta førstegangsoppsettet i nettleser på Pi-en via `http://127.0.0.1:8123`.

Containeren bruker vertsnettverk, og Home Assistants webgrensesnitt kan derfor også bli tilgjengelig på lokalnettet. Bruk et betrodd nettverk; HTTP utenfor Pi-en krypterer ikke innloggingen. Ikke gjør tjenesten tilgjengelig direkte fra internett. For Radionettes API-klient tillates HTTP bare til localhost; andre adresser krever HTTPS med gyldig sertifikat.

Home Assistant Container har ikke Home Assistant OS sin innebygde appbutikk/Supervisor. Reolink er en integrasjon i Home Assistant; eventuelle separate tillegg må vurderes og driftes separat. Når radioens Pi er helt avslått, stopper Home Assistant og tilhørende automatiseringer. Test Pi-ens minnebruk, varme og lyd/skjermytelse før dette regnes som egnet for permanent drift.

## Legg til et Reolink-kamera

1. Fullfør kameraets nettverksoppsett i Reolinks app, og kontroller modell og eventuelt behov for Home Hub/NVR i [Reolinks integrasjonsdokumentasjon](https://www.home-assistant.io/integrations/reolink/).
2. I Home Assistant: **Innstillinger → Enheter og tjenester → Legg til integrasjon → Reolink**. Følg veiledningen og kontroller at kameraet faktisk vises i Home Assistant. Kameraet kan i noen tilfeller bli oppdaget automatisk.
3. Opprett en langvarig tilgangsnøkkel i Home Assistants **brukerprofil → Sikkerhet**, som beskrevet i [Home Assistants autentiseringsdokumentasjon](https://www.home-assistant.io/docs/authentication/). Behandle nøkkelen som et passord. Ikke send den i chat, legg den i filer eller commit den.
4. Åpne Radionette, trykk **F12**, og finn «Home Assistant · valgfritt» øverst. Bruk `http://127.0.0.1:8123` når begge programmene kjører på samme Pi. Skriv inn nøkkelen og velg **Koble til**. Kryss eventuelt av for **Lagre nøkkelen sikkert** først. Bruk **Oppdater** etter at nye kameraer er lagt til.
5. Åpne **Smarthjem → Kamera** med skjermvelgeren. Velg et kamera hvis det ikke velges automatisk. Status angir om video eller stillbilder vises; hvis du kobler fra, er simulatoren tilgjengelig igjen.

Uten avkrysning holdes nøkkelen bare i minnet og må oppgis etter omstart. Med avkrysning forsøker programmet å lagre den i Windows Credential Locker, Linux Secret Service eller macOS Keychain via [keyring](https://keyring.readthedocs.io/en/stable/), først etter vellykket pålogging. Ved senere oppstart forsøkes automatisk tilkobling. Nøkkelen lagres ikke i SQLite eller Git, og det finnes ingen reserve i klartekst. Hvis nøkkellageret ikke finnes, er låst eller feiler, varsles brukeren og tilkoblingen gjelder bare denne økten. På Raspberry Pi må Secret Service og en opplåst nøkkelring være tilgjengelig i den grafiske brukerøkten; dette er ikke testet på Pi.

## Philips Hue

Bruk den eksisterende Hue Bridge og Hue-appen. Home Assistant kobles til bridgen, og Radionette henter tilgjengelige lys og scener fra Home Assistant. Se [Hue-veiledningen](PHILIPS_HUE.md) for oppsett av rom, scener og styring. Ingen ekte Hue Bridge er testet med løsningen ennå.

Bruk **Glem lagret nøkkel** i F12-panelet for å stoppe tilkoblingen og slette den fra nøkkellageret. Hvis slettingen feiler, gis beskjed og automatisk innlogging slås av; prøv slettingen igjen når nøkkellageret er tilgjengelig. Glem først gammel nøkkel før lagret tilkoblingsadresse endres. Man kan ikke garantere automatisk oppdagelse eller kompatibilitet før den aktuelle kameramodellen er testet.

## Zigbee og SMLight SLZB-06M

SLZB-06M er planlagt som Zigbee-koordinator via LAN. Brukerens Hue Bridge og Hue-nettverk beholdes. Se [installasjon og testing](SMLIGHT_SLZB_06M.md). I Radionette kan **Smarthjem → Sensorer** vise Home Assistants sensor og binary_sensor, inkludert kompatible Zigbee-sensorer. Listen er kun for avlesning og omfatter også sensorer fra andre integrasjoner. Ingen faktisk SLZB-06M, sensor eller Pi er testet.

## Stoppe eller fjerne funksjonen

For å stoppe bare Home Assistant og beholde konfigurasjonen:

```sh
cd deploy/homeassistant
sh stop.sh
```

Radionette kan fortsatt brukes som før. Ikke slett `data/` dersom oppsettet skal beholdes; ta en sikkerhetskopi av den separat på et beskyttet sted. For å stanse kameratilkoblingen i Radionette, velg **Koble fra** i F12-panelet. En lagret nøkkel huskes fortsatt; velg **Glem lagret nøkkel** hvis automatisk tilkobling og lagret nøkkel også skal fjernes. Prosjektets lokale simuleringsdata påvirkes ikke.

Før produksjonsbruk gjenstår ende-til-ende-test på Pi 5, Home Assistant og aktuell Reolink-modell, oppkobling av systemets nøkkellager ved kioskstart, kameraoppsett fra produktets vanlige grensesnitt, og verifisering av bildeforsinkelse, ytelse, batterikameraer, hub/NVR og nettverksbrudd.

Videostrømmens Home Assistant-adresse inneholder en midlertidig tilgangssti. Radionette gir den ikke direkte til Qt-avspilleren: et kortlivet mellomledd lytter kun på 127.0.0.1, avviser omdirigering og utrygge spillelisteadresser, og lukkes når visningen avsluttes. Qt/FFmpeg kan likevel skrive mellomleddets midlertidige lokale adresse til prosessloggen. Andre lokale prosesser som får tilgang til adressen mens avspillingen pågår, kan potensielt se videoen; kioskbrukeren og tilgang til logger må derfor sikres. Ingen videostrøm, nøkkel eller opptak lagres av Radionette.
