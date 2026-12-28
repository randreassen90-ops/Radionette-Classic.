# Home Assistant og Reolink – valgfri funksjon

Status: Forberedt og testet på Windows mot en lokal testserver. **Ikke installert på Raspberry Pi og ikke testet med Home Assistant eller Reolink-maskinvare ennå.** Det er ikke en ferdig plug-and-play-integrasjon.

## Hva som er lagt til

- En valgfri [Home Assistant Container](https://www.home-assistant.io/installation/linux/) som kan kjøres ved siden av Radionette på Raspberry Pi OS 64-bit. Den starter ikke når Radionette installeres eller åpnes; man må selv starte den første gang.
- En valgfri klient i Radionette. Den henter kameraentiteter fra Home Assistants [REST-API](https://developers.home-assistant.io/docs/api/rest/) og viser stillbilder fra et valgt kamera. Det er **ikke direktestrømming**; bildet oppdateres omtrent hvert femte sekund mens kameravisningen er åpen. Kameraene opprettes og konfigureres først i Home Assistant.
- Lokal simulator fungerer fremdeles uten Home Assistant. Radioen er ikke avhengig av at containeren kjører. Nettverksforespørsler er asynkrone og avbrytes ved tidsavbrudd; et feilet tilkoblingsforsøk forsøkes igjen etter 30 sekunder. Avvist tilgang og omdirigering forsøkes ikke automatisk om igjen.
- Kamerabildet fjernes og nye bildeforespørsler stoppes når man forlater kameravisningen, velger en annen side eller kobler fra.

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
4. Åpne Radionette, trykk **F12**, og finn «Home Assistant · valgfritt» øverst. Bruk `http://127.0.0.1:8123` når begge programmene kjører på samme Pi. Skriv inn nøkkelen og velg **Koble til**. Bruk **Oppdater** etter at nye kameraer er lagt til.
5. Åpne **Smarthjem → Kamera** med skjermvelgeren. Velg et kamera fra listen. Ekte kameraer og stillbildevisning er merket med Home Assistant; hvis du kobler fra, er simulatoren tilgjengelig igjen.

Nøkkelen holdes bare i programmets minne og må oppgis igjen etter omstart. Den lagres ikke i prosjektets SQLite-innstillinger eller Git. Automatisk innlogging og sikker systembasert nøkkellagring gjenstår. Ingen påstand om full automatisk oppdagelse eller kompatibilitet kan gis før den aktuelle kameramodellen er testet.

## Stoppe eller fjerne funksjonen

For å stoppe bare Home Assistant og beholde konfigurasjonen:

```sh
cd deploy/homeassistant
sh stop.sh
```

Radionette kan fortsatt brukes som før. Ikke slett `data/` dersom oppsettet skal beholdes; ta en sikkerhetskopi av den separat på et beskyttet sted. For å deaktivere kameratilkoblingen i Radionette, velg **Koble fra** i F12-panelet. Prosjektets lokale simuleringsdata påvirkes ikke.

Før produksjonsbruk gjenstår test på Pi 5 og aktuell Reolink-modell, ekte videostrøm, automatisk sikker pålogging, kameraoppsett fra produktets vanlige grensesnitt, og verifisering av kompatibilitet med batterikameraer, hub/NVR og nettverksbrudd.
