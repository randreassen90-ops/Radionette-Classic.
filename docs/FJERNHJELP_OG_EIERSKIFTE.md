# Fjernhjelp og oppdatering på Raspberry Pi

Dette er en valgfri, brukeraktivert løsning. Den består av Tailscale, Tailscale SSH og et enkelt oppdateringsverktøy. Ingen fjernhjelp er påslått av Radionette selv, og det finnes ingen automatisk oppdatering eller skjult tilgang. Pi-en er ikke tilgjengelig ennå, så oppsettet må prøves på faktisk utstyr.

## 1. Sett opp privat tilgang

1. Installer Raspberry Pi OS og test Radionette lokalt først. Du trenger skjerm/tastatur eller annen lokal tilgang for førstegangsoppsett.
2. Opprett en Tailscale-konto og installer Tailscale på både PC-en og Raspberry Pi. Bruk produsentens [Windows-veiledning](https://tailscale.com/download/windows) og [installasjon for Linux](https://tailscale.com/docs/install/linux). Følg gjeldende instruksjoner, ikke tilfeldige nedlastinger.
3. På Pi: logg inn på tailnet ved å følge installasjonsveiledningen. Aktiver deretter Tailscale SSH med `sudo tailscale set --ssh`. Godkjenn eventuelle forespørsler fra Tailscale. Pi-brukeren og tilgangsreglene må tillate forbindelsen.
4. Sjekk Pi-adressen med `tailscale ip -4`. På PC åpner du PowerShell og skriver `ssh robert@<Piens-Tailscale-adresse>`. Bytt `robert` med faktisk Pi-brukernavn. Kontroller vertsidentiteten ved første tilkobling etter leverandørens instruksjon.
5. Test fra et annet nettverk, for eksempel PC på telefonens hotspot. Tilgangen går via det private nettverket. Ikke åpne SSH, Home Assistant, fjernkontroll-API eller andre porter i ruteren.

Tailscale krever konto og enheter som er godkjent i ditt nettverk; tilkobling, nøkkelfornyelse og tjenestens tilgjengelighet må testes. SSH gir den tilkoblede brukeren bred tilgang på Pi-en. Gi bare en navngitt hjelper tilgang ved behov og begrens tilgangsreglene. Fjern tilgang etterpå i administrasjonskonsollen. Tailscale SSH kan slås av på Pi med `sudo tailscale set --ssh=false`. Vanlig SSH kan fortsatt være aktivert separat og må håndteres separat.

Detaljer: [Tailscale SSH](https://tailscale.com/docs/features/tailscale-ssh) og [Raspberry Pi fjernaksess](https://www.raspberrypi.com/documentation/computers/remote-access.html).

## 2. Klargjør en Git-basert installasjon

Oppdateringsverktøyet virker bare fra en egen Git-klone av riktig prosjekt, på en gren med samme navn på `origin`. Den eldre ZIP-installasjonen er ikke en Git-klone. Ikke pakk ut eller klon over en eksisterende installasjon. Ta sikkerhetskopi av appens SQLite-innstillinger og av Home Assistants data på et sikkert sted før endringer. Disse dataene er ikke med i Git-oppdateringen.

Når GitHub-adressen og riktig gren er bekreftet, kan en ny klone opprettes i en egen mappe. For eksempel:

```sh
sudo apt update
sudo apt install git python3-venv
cd ~
git clone https://github.com/randreassen90-ops/Radionette-Classic..git Radionette-git
cd ~/Radionette-git
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -m radionette.app
```

Hvis GitHub krever innlogging, følg GitHubs egen veiledning og legg ikke tilgangsnøkler i kommandohistorikk eller prosjektfiler. Kontroller med `git branch --show-current` at riktig gren er aktiv. Test appen lokalt før du tar denne installasjonen i bruk. Verktøyet godtar bare `https://github.com/randreassen90-ops/Radionette-Classic..git` som origin. Repository-navnet slutter faktisk med punktum; det ekstra punktumet før `.git` er derfor riktig.

## 3. Sjekk og installer en gjennomgått oppdatering

1. Koble til Pi med SSH over Tailscale og gå til Git-klonen, for eksempel `cd ~/Radionette-git`.
2. Kjør `python3 scripts/remote_update.py check`. Les kildeadressen, grenen, endringslisten og hele revisjons-ID-en. Gå gjennom endringene på GitHub før du godkjenner dem.
3. Ta sikkerhetskopi. Sørg for at du kan avbryte avspilling og starte appen på nytt lokalt ved problemer. Verktøyet avslår endringer hvis arbeidsmappen har lokale endringer eller usporede filer.
4. Kjør `python3 scripts/remote_update.py apply --commit <hele-revisjons-ID-en-fra-sjekken>`. Verktøyet henter på nytt og avslår hvis tilgjengelig versjon er endret, historikken ikke kan fremoverspoles, eller `requirements.txt` er endret. Ved endrede avhengigheter: stopp og test en ny installasjon i en egen mappe først.
5. Start Radionette på nytt manuelt. Kontroller skjerm, lyd, EQ og smarthjem. Verktøyet starter ikke maskinen eller appen på nytt og endrer ikke Home Assistant, Pi OS, Wi-Fi eller DSP. Oppdater disse separat etter deres egne rutiner.

Dette er ingen signaturverifisering av hver versjon eller garanti for at en GitHub-konto ikke er kompromittert. Oppdater bare revisjoner du stoler på og har gjennomgått. Verktøyet utfører Git-endringer lokalt; det er ikke et oppdateringspanel i appen. Hvis noe stopper: ikke slett lokale filer for å omgå kontrollen. Noter meldingen og undersøk først.

## 4. Ved eierskifte

I Radionette åpner du **Administrator → Hjem → Fjern smarthjemoppsett** og bekrefter. Vent på status om at lagret nøkkel er fjernet; hvis nøkkellageret melder feil, prøv igjen og kontroller systemets nøkkellager. Tilbakekall også den gamle tilgangsnøkkelen i Home Assistant. Den nye eieren oppretter sin egen Home Assistant-tilkobling og velger sine egne sensorer.

Dette er ikke en full fabrikktilbakestilling: Wi-Fi-passord, Tailscale-medlemskap, OS-brukere, filer, appens øvrige innstillinger og eventuell lokal Home Assistant-installasjon kan fortsatt inneholde persondata. Fjern enheten fra Tailscale og andre kontoer, sikkerhetskopier det du vil beholde, og slett/installer lagringsmediet på nytt før overlevering. Ny eier må selv opprette nye kontoer og installere ønskede integrasjoner. Hue Bridge, kameraer og andre enheter tilhører det opprinnelige hjemmet og overføres ikke automatisk.


## 5. Første oppstart for ny eier

Dette forutsetter at selger har levert en ren, fungerende installasjon av Raspberry Pi OS, Radionette og Home Assistant Container, uten tidligere brukeres data. Å reinstallere lagringsmediet fjerner også programmene: selger må derfor installere og teste dem på nytt før overlevering. Prosjektet har foreløpig ingen automatisert, testet fabrikktilbakestilling eller ferdig gjenopprettingsimage.

1. Start radioen, koble til tastatur, og velg eget nettverk under **Administrator → Wi-Fi**.
2. Velg **Administrator → Hjem → Oppsett for nytt hjem**. Trykk **Åpne Home Assistant på radioen**. Knappen åpner den lokale adressen i systemets nettleser, men installerer eller starter ikke Home Assistant. Hvis siden ikke vises, kontroller først at containeren er startet og klar.
3. I Home Assistant velger du opprettelse av nytt hjem og lager din egen eierkonto. Hvis du allerede har en bruker på denne installasjonen, logger du inn. Legg til ønskede integrasjoner under Innstillinger → Enheter og tjenester.
4. Opprett en langvarig tilgangsnøkkel under brukerprofil → Sikkerhet i Home Assistant. Gå tilbake til Radionette, lim inn nøkkelen, velg eventuelt sikker lagring og trykk **Koble til**. Nøkkelen er som et passord og må ikke deles. Automatisk tilkobling avhenger av fungerende og opplåst nøkkellager.
5. Kontroller et lys eller en sensor. Dersom enheter ikke oppdages, følg integrasjonens egne oppsettsanvisninger. Enheter fra tidligere eiers hjem er ikke automatisk tilgjengelige.

En kjøper som allerede har Home Assistant et annet sted kan i stedet bruke sin egen adresse og nøkkel. Andre maskiner enn localhost krever HTTPS med gyldig sertifikat i Radionettes nåværende klient. Veiviseren er et første steg, ikke full automatisk klargjøring av Pi og Home Assistant. Se Home Assistants [førstegangsoppsett](https://www.home-assistant.io/getting-started/onboarding/).
