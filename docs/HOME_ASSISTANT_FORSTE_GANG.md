# Home Assistant på Radionette – første gang

Dette er oppskriften for **din egen** Raspberry Pi 5. Du trenger ikke ha brukt Home Assistant før. Den beskriver et planlagt oppsett og må prøves når Pi-en er kommet; ingen av trinnene er allerede utført på Pi-en.

## Slik henger det sammen

- **Raspberry Pi OS** er operativsystemet på radioen.
- **Radionette** er programmet du ser på radioskjermen. Lokal lyd kan brukes uten Home Assistant.
- **Home Assistant Container** er et eget program som kjører i bakgrunnen på samme Pi og kobler seg til utstyr som Hue Bridge og Zigbee-koordinatoren.
- **Telefon eller PC** kan åpne Home Assistants webside for oppsett. Telefonen trenger ikke stå på for at Home Assistant skal kjøre.

Når Pi er avslått, stopper også Home Assistant og automatiseringene. Denne varianten har ikke Home Assistant OS sin Supervisor og appbutikk. Behold Philips Hue Bridge og Hue-appen; de må ikke nullstilles.

## 1. Klargjør Pi og app

1. Følg PC-til-Pi-kapitlene i PDF-manualen for å skrive **Raspberry Pi OS 64-bit med skrivebord** til minnekortet, starte Pi, koble til nettverk og overføre Radionette. Ikke installer Home Assistant OS over dette kortet: Pi skal kjøre begge programmene.
2. Start Radionette lokalt og bekreft at skjermen fungerer. Koble tastatur og mus til Pi til å begynne med. En fysisk berøringsskjerm og maskinvaren er ikke testet ennå.
3. Kontroller at Pi har internett under installasjonen. Hjemmenettverket brukes til å finne kompatible enheter.

## 2. Installer Docker på Pi

Docker er programmet som holder Home Assistant i gang i en egen container. På Pi åpner du nettleseren og følg Docker sin [installasjonsveiledning for Debian](https://docs.docker.com/engine/install/debian/). Docker opplyser at **64-bit Raspberry Pi OS bruker Debian arm64-pakkene**, ikke 32-bit Raspberry Pi OS-pakkene. Følg veiledningen for den OS-versjonen du faktisk har installert. Hvis du allerede har Docker, ikke installer det en gang til uten å kontrollere eksisterende oppsett.

Etter installasjon åpner du **Terminal** på Pi, skriver disse linjene og trykker Enter etter hver:

```sh
uname -m
sudo docker --version
sudo docker compose version
sudo systemctl status docker --no-pager
```

Forvent normalt `aarch64` på 64-bit Pi, versjonsinformasjon for Docker og Compose, og at Docker-tjenesten er aktiv. Stopp hvis noe feiler. `sudo` kan be om passordet til din Pi-bruker; når du skriver det, vises vanligvis ingen tegn. Disse kommandoene installerer ikke Home Assistant.

## 3. Sett opp trygg lagring og start Home Assistant

1. I Terminal, gå til prosjektmappen du overførte. Eksemplet under forutsetter at den heter `Radionette` i hjemmemappen. Bytt banen hvis du valgte noe annet:

```sh
cd ~/Radionette/deploy/homeassistant
pwd
```

2. For en **ny installasjon**, lag en fast mappe utenfor prosjektet, og åpne en lokal innstillingsfil:

```sh
mkdir -p "$HOME/.local/share/radionette/homeassistant"
nano .env
```

Skriv én linje i nano. Bytt `robert` med ditt faktiske Pi-brukernavn:

```text
HA_CONFIG_DIR=/home/robert/.local/share/radionette/homeassistant
```

Trykk **Ctrl+O**, Enter og **Ctrl+X** for å lagre og avslutte. Har du allerede en `.env` eller en Home Assistant-installasjon, ikke overskriv den eller bytt datamappe uten å undersøke først. En ny tom mappe ser ut som et helt nytt hjem. Filen inneholder her bare en bane, ikke passord.

3. Kontroller konfigurasjonen, last ned den versjonen som står i `compose.yaml`, og start:

```sh
sudo docker compose config
sudo docker compose pull
sudo docker compose up -d --pull never
sudo docker compose ps
sudo sh status.sh
```

Les resultatene. Første nedlasting krever internett og kan ta tid. Vent noen minutter hvis Home Assistant fortsatt starter, og prøv `sudo sh status.sh` igjen. Hvis et trinn gir feil, stopp og noter meldingen. Utdata fra logger kan inneholde private opplysninger.

Docker-konfigurasjonen er ment å forsøke å starte Home Assistant igjen ved omstart, forutsatt at Docker-tjenesten starter og containeren ikke ble stoppet manuelt. Dette må testes når Pi er her. Det er ikke det samme som at Radionettes egen automatiske oppstart er ferdig installert.

## 4. Lag ditt eget hjem i Home Assistant

1. På Pi, åpne nettleseren og skriv **http://127.0.0.1:8123/**. Knappen **Administrator → Hjem → Oppsett for nytt hjem → Åpne Home Assistant på radioen** åpner samme lokale adresse. Knappen installerer eller starter ikke Home Assistant.
2. Når velkomstsiden vises, velg opprettelse av et nytt hjem. Velg navn, brukernavn og et eget sterkt passord, og følg Home Assistants oppsett for sted og øvrige valg. Ikke send passordet til noen.
3. Velg **Innstillinger → Enheter og tjenester → Legg til integrasjon**. Start med for eksempel Philips Hue, følg instruksjonene og trykk eventuelt på knappen på bridgen når Home Assistant ber om det. Eksisterende Hue-app skal fortsatt fungere. Du kan legge til andre integrasjoner senere.
4. Hvis du heller vil bruke PC/telefon i samme hjemmenett: finn Pi-adressen på Pi med `hostname -I`, og åpne `http://PI-ADRESSE:8123/` på den andre enheten. Adressen 127.0.0.1 på telefonen betyr telefonen selv, ikke radioen. Lokal HTTP er ukryptert: bruk bare et betrodd hjemmenett og åpne ikke porten mot internett.

Offisiell guide med bilder: [Home Assistants førstegangsoppsett](https://www.home-assistant.io/getting-started/onboarding/).

## 5. Koble Home Assistant til Radionette

1. I Home Assistant: åpne din **brukerprofil → Sikkerhet**, finn langvarige tilgangsnøkler og opprett en for Radionette. Kopier nøkkelen når Home Assistant viser den. Den er som et passord og må ikke deles.
2. Åpne Radionette, bla til **Om radioen**, trykk tre ganger, lås opp administrator, og velg **Hjem**. La adressen være `http://127.0.0.1:8123` når Home Assistant kjører på samme Pi.
3. Lim inn nøkkelen og trykk **Koble til**. Velg **Lagre nøkkel sikkert** hvis du vil prøve automatisk tilkobling, og kontroller statusmeldingen. Det krever et fungerende og opplåst nøkkellager i den grafiske Pi-økten; dette er ikke testet på Pi. Uten lagring må nøkkelen oppgis igjen etter omstart.
4. Gå til **Lys** eller **Sensorer** og kontroller én faktisk enhet. Er Home Assistant ikke tilkoblet, kan enkelte sider vise tydelig merkede simulerte data.

Hvis du senere bruker en Home Assistant-installasjon på en annen maskin, krever Radionettes klient HTTPS med gyldig sertifikat. Fullfør i så fall oppsettet der og bruk dens egen adresse og nøkkel.

## Home Assistant på telefonen

Home Assistant har en egen offisiell app for både Android og iPhone. Du trenger ikke utvikle en app for å betjene smarthjemmet. Last den ned via [Home Assistants offisielle mobilappside](https://www.home-assistant.io/get-mobile-app/). Appen er et grensesnitt; selve Home Assistant fortsetter å kjøre på Raspberry Pi i radioen.

1. Start Home Assistant på Pi og opprett eierkontoen som beskrevet over. Sett telefonen på samme hjemmenettverk.
2. Åpne Home Assistant-appen og velg å koble til en Home Assistant-server. Appen kan finne serveren automatisk på nettverket, men det er ikke garantert.
3. Hvis den ikke finner serveren, skriv inn `http://PI-ADRESSE:8123`, der `PI-ADRESSE` er adressen du finner med `hostname -I` på Pi. Ikke bruk `127.0.0.1` på telefonen; det betyr telefonen selv. Bruk lokal HTTP bare på et betrodd nettverk.
4. Logg inn med Home Assistant-brukernavnet og passordet du opprettet. Følg appens valg for enhetsnavn og eventuelle tillatelser. Appen bruker vanlig innlogging; tilgangsnøkkelen ovenfor er for Radionette.
5. Prøv ett lys eller en sensor. Behold Hue-appen hvis du ønsker det; Hue Bridge og telefonens Hue-tilkobling skal ikke nullstilles.

Hjemme kan telefonen bruke hjemmenettverket. For tilgang når du er borte kreves et separat oppsett for fjernaksess, for eksempel det private Tailscale-nettverket beskrevet i `FJERNHJELP_OG_EIERSKIFTE.md` eller Home Assistants egen fjernaksessløsning. Dette må settes opp og testes separat; ikke åpne Home Assistant-porten direkte i ruteren. Hvis radioen/Pi er slått av, er Home Assistant på den utilgjengelig. Se [Home Assistant Companion: komme i gang](https://companion.home-assistant.io/docs/getting_started/).

## 6. Test etter omstart og ta sikkerhetskopi

Start Pi på nytt når du er klar. Vent til både skrivebord, Docker og Home Assistant er klare. Start Radionette hvis det ikke starter av seg selv, og kontroller om Home Assistant kobles til og en kjent enhet vises. Test også hva som skjer uten nettverk. Lag en beskyttet sikkerhetskopi av Home Assistants datamappe og følg [Home Assistants sikkerhetskopiveiledning](https://www.home-assistant.io/common-tasks/container/). Sjekk også hvordan du gjenoppretter før du er avhengig av automatiseringer.

Før salg må både Home Assistant-data, kontoer, Wi-Fi, VPN og andre persondata fjernes. Knappen i Radionette nullstiller bare dens Home Assistant-tilkobling. Se `FJERNHJELP_OG_EIERSKIFTE.md`.
