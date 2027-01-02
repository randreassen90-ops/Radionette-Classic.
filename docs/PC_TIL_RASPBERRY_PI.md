# Fra Windows-PC til Raspberry Pi - detaljert installasjon

Samme installasjonstrinn som i PDF-manualen.

## Installasjon 01 - Start her

Denne delen tar deg fra Windows-PC til Radionette og Home Assistant på Raspberry Pi 5. Følg rekkefølgen første gang, og stopp når noe ikke stemmer med forventet resultat.

Du gjør arbeid på to ulike maskiner: WINDOWS betyr PC-en du bruker nå. PI betyr Raspberry Pi-skrivebordet på skjermen som er koblet til radioen. Telefonen brukes senere.

Eksempler i veiledningen: Pi-bruker **robert**, Pi-navn **radionette** og prosjektmappe **/home/robert/Radionette**. Velger du andre navn, må du bruke dine egne i stedet.

Pakken på denne Windows-PC-en er **D:/Robert/Apps/Radionette/output/Radionette-Pi-overforing.zip**. Dette er programfiler og veiledning; Raspberry Pi OS, Docker, Home Assistant og Python-pakker lastes ned separat.

**Viktig:** Dette er en førstegangsplan, ikke en ferdig testet installasjon. Raspberry Pi, GPIO, I²S, JAB6, Home Assistant og telefonappen er ennå ikke testet sammen på prosjektets fysiske utstyr.

## Installasjon 02 - Før du begynner

Finn frem Raspberry Pi 5 med aktiv kjøler, microSD-kort, kortleser til Windows, offisiell eller egnet 5 V / 5 A USB-C-forsyning, skjerm med strøm, mikro-HDMI-til-HDMI-kabel, USB-tastatur og mus. Nettverkskabel er valgfritt hvis Wi-Fi fungerer.

1. Sørg for at Windows-PC og Pi kan bruke samme hjemmenett. Finn nettverksnavn og Wi-Fi-passord. Ikke skriv passordene i manualen eller prosjektfilene.

2. På Windows: åpne Filutforsker, gå til D:/Robert/Apps/Radionette/output og se at Radionette-Pi-overforing.zip finnes. Hvis filen mangler, må pakken bygges i prosjektet før overføring.

3. Ha en midlertidig skjerm og en lydkilde tilgjengelig for oppstart. Ikke koble JAB6, encodere eller høyttalere til GPIO mens du installerer operativsystemet.

**Viktig:** Skriving av operativsystem sletter hele det valgte minnekortet. Ta vare på eventuelt innhold først og kontroller at det er riktig kort.

## Installasjon 03 - Installer programmer på Windows

1. WINDOWS: åpne nettleseren og gå til [raspberrypi.com/software/](https://www.raspberrypi.com/software/). Last ned Raspberry Pi Imager for Windows og installer programmet fra den nedlastede filen.

2. Åpne [winscp.net/eng/download.php](https://winscp.net/eng/download.php). Last ned og installer WinSCP. Det brukes til å kopiere ZIP-filen fra PC-en til Pi via hjemmenettet.

3. Åpne Start-menyen og bekreft at Raspberry Pi Imager og WinSCP finnes. Du trenger ikke åpne WinSCP før Pi er startet.

Skjermtekster kan variere med programversjon og språk. Denne guiden følger hovedrekkefølgen i Raspberry Pi Imager; se også [produsentens Imager-guide](https://www.raspberrypi.com/documentation/computers/imager.html).

**Viktig:** Installer fra produsentenes egne sider. Ikke last ned tilfeldige ferdigbygde installasjonsskript.

## Installasjon 04 - Velg Pi, operativsystem og kort

1. WINDOWS: sett microSD-kortet i kortleseren. Åpne Raspberry Pi Imager fra Start-menyen.

2. Under Device velger du **Raspberry Pi 5**. Trykk Next. Under Operating System velger du **Raspberry Pi OS (64-bit)** med grafisk skrivebord. Velg ikke Lite og ikke Home Assistant OS.

3. Under Storage velger du microSD-kortet. Kontroller kortets navn og størrelse nøye, og trykk Next. Hvis du ikke kan identifisere kortet sikkert, stopp her.

4. Imager viser deretter tilpasninger for datamaskinnavn, sted, bruker, Wi-Fi og fjernaksess. Fortsett til neste side i manualen før du starter skrivingen.

Forventet resultat: Raspberry Pi 5, 64-bit Raspberry Pi OS med skrivebord og riktig minnekort er valgt. Ingen filer er skrevet ennå.

## Installasjon 05 - Navn, bruker og nettverk

1. WINDOWS / Imager / Hostname: skriv **radionette**. Da kan Pi senere forsøkes funnet som radionette.local på nettverket.

2. Under Localisation: velg Norge/Oslo, tidssonen Europe/Oslo og norsk tastaturoppsett. Kontroller innstillingene før du går videre.

3. Under User: velg for eksempel brukernavn **robert** og lag et eget passord. Brukernavnet brukes i mappebaner og i WinSCP. Ta vare på passordet et trygt sted.

4. Under Wi-Fi: skriv nettverksnavn og passord til hjemmenettet hvis du ikke bruker nettverkskabel. Kontroller store og små bokstaver. Velg riktig Wi-Fi-land der programmet ber om det.

5. Under Remote access: slå på SSH hvis du vil bruke WinSCP. Velg passordinnlogging for dette førstegangsoppsettet. Ikke konfigurer portvideresending i ruteren.

**Viktig:** Raspberry Pi Imager kan huske innstillingene til senere bruk. På en delt PC bør du kontrollere og eventuelt fjerne lagrede opplysninger i programmets innstillinger.

## Installasjon 06 - Skriv minnekortet

1. WINDOWS / Imager: fullfør eventuelle øvrige valg. Ved oppsummeringen kontrollerer du en gang til at **lagringsenheten er microSD-kortet**.

2. Trykk på knappen for å skrive/installere, og bekreft sletting først når riktig kort er valgt. Vent mens programmet laster ned, skriver og kontrollerer kortet.

3. Når Imager sier at prosessen er ferdig, bruk Windows sin trygge fjerning og ta ut kortet. Avbryt ikke når skriving eller verifisering pågår.

Forventet resultat: microSD-kortet inneholder Raspberry Pi OS med de innstillingene du valgte. Hvis skriving eller kontroll feiler, noter meldingen og prøv et annet kort eller en annen kortleser.

## Installasjon 07 - Koble til og start Pi

1. PI: med strømmen frakoblet, sett microSD-kortet i Raspberry Pi. Koble skjermen til strøm. Bruk mikro-HDMI-utgangen nærmest Pi-ens USB-C-strømkontakt til skjermens HDMI-inngang.

2. Koble tastatur og mus til Pi-ens USB-porter. Koble eventuelt til nettverkskabel. Pi 5 har ingen innebygd 3,5 mm lydutgang.

3. Koble USB-C-strømforsyningen til Pi sist. Velg riktig HDMI-inngang på skjermen, og vent på Raspberry Pi-skrivebordet. Første oppstart kan ta tid.

4. Fullfør eventuelle spørsmål på Pi-skjermen og logg inn med Pi-brukeren du laget. Sjekk nettverksikonet og prøv å åpne en nettside i Pi-ens nettleser.

**Viktig:** Ikke koble til eller endre ledninger på GPIO mens Pi har strøm. JAB6 og strømforsyningen til den testes separat senere.

## Installasjon 08 - Finn Pi-adresse og kontroller SSH

1. PI: åpne Terminal fra skrivebordet. Skriv én linje om gangen, og trykk Enter etter hver:

```sh
uname -m
ldd --version
hostname -I
ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
```

2. Kontroller at første svar normalt er **aarch64**. Legg merke til glibc-versjonen fra ldd: den planlagte PySide6-pakken krever glibc 2.39 eller nyere. Ved avvik, stopp og noter svaret.

3. Noter IPv4-adressen, for eksempel 192.168.1.25. Noter også Pi-ens ED25519-fingeravtrykk med SHA256. Dine verdier er andre enn eksemplene.

4. Hvis SSH-kommandoen feiler fordi SSH ikke er på: åpne Raspberry Pi Configuration på Pi, finn Interfaces / SSH og aktiver SSH. Følg [Raspberry Pis fjernaksessguide](https://www.raspberrypi.com/documentation/computers/remote-access.html) hvis menynavnene er endret.

Forventet resultat: du har Pi-adresse, Pi-brukernavn og fingeravtrykk tilgjengelig før du åpner WinSCP.

## Installasjon 09 - Kopier ZIP fra Windows

1. WINDOWS: åpne WinSCP. Velg New Site, File protocol **SFTP**, Port **22**, Host name Pi-ens IP-adresse eller radionette.local, og User name robert eller ditt eget Pi-brukernavn. Oppgi Pi-passordet og trykk Login.

2. Ved første tilkobling sammenligner du ED25519/SHA256-fingeravtrykket i WinSCP med det du leste direkte fra Pi. Godkjenn bare dersom de stemmer. Ved endret eller ukjent nøkkel, stopp og undersøk.

3. I WinSCP: venstre side er Windows-PC-en, høyre side er Pi. Åpne D:/Robert/Apps/Radionette/output til venstre og /home/robert til høyre. Bruk ditt faktiske brukernavn dersom det er annerledes.

4. Dra Radionette-Pi-overforing.zip fra venstre til høyre. Vent til overføringen er ferdig. Se at filen vises i Pi-mappen.

**Viktig:** Hvis en mappe som heter /home/robert/Radionette allerede finnes, stopp før du pakker ut. Ikke overskriv et eksisterende oppsett eller kopier Windows-mappen .venv til Pi.

## Installasjon 10 - Installer Radionette på Pi

PI: åpne Terminal på Pi-skrivebordet. Dette forutsetter at ZIP-filen ligger i hjemmemappen og at Radionette-mappen ikke finnes fra før. Skriv hver linje, trykk Enter og vent på resultatet:

```sh
sudo apt update
sudo apt install unzip python3-venv python3-pip
cd ~
unzip Radionette-Pi-overforing.zip
cd ~/Radionette
python3 -m venv .venv
. .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Sudo kan be om Pi-passord. Ingen tegn vises mens du skriver. Dersom du får et ja/nei-spørsmål om installasjon, les det før du svarer. Nedlasting av Python-pakkene krever internett.

**Viktig:** Hvis én kommando viser feil, stopp og noter hele meldingen. Fortsett ikke automatisk med neste. Pi-installasjonen er ikke testet på fysisk maskin.

## Installasjon 11 - Start og kontroller appen

1. PI: med Terminal fortsatt i prosjektmappen og .venv aktivert, skriv:

```sh
python -m radionette.app
```

2. Vent på oppstarten. Radionette-vinduet skal vises på skjermen som er koblet til Pi. Pil opp/ned bytter skjerm; venstre/høyre endrer volum; F11 bytter fullskjerm; F12 åpner innstillinger.

3. Avslutt appen normalt. For å starte den igjen en annen gang, åpne Terminal på Pi-skrivebordet og kjør:

```sh
cd ~/Radionette
. .venv/bin/activate
python -m radionette.app
```

Forventet resultat: programmet åpner og du kan bla i skjermene. Ikke forvent at et vanlig SSH-vindu på Windows automatisk viser appen på Pi-skjermen.

**Viktig:** Automatisk start av Radionette er ikke ferdig testet. Dersom oppstarten feiler, noter meldingen; ikke endre GPIO eller lydoppsett for å omgå feilen.

## Installasjon 12 - Før Docker installeres

Home Assistant skal kjøre som en egen container ved siden av Radionette. Docker Engine og Compose er nødvendig. Dette avsnittet gjelder en **ny Pi uten eksisterende Docker**.

1. PI: åpne Terminal og kontroller systemet:

```sh
uname -m
cat /etc/os-release
sudo docker --version
ls /etc/apt/sources.list.d/
```

2. aarch64 og VERSION_CODENAME=trixie er forutsetningene for eksemplet på de neste sidene. Får du et Docker-versjonsnummer, har du Docker fra før: stopp og kontroller installasjonen før du gjør endringer.

3. Hvis docker.sources allerede finnes, eller du har en annen Debian-kodeversjon, stopp og følg [Dockers gjeldende Debian-veiledning](https://docs.docker.com/engine/install/debian/) for den faktiske installasjonen.

Docker oppgir at Raspberry Pi OS 64-bit bruker Debian arm64-pakkene. Ikke fjern gamle pakker eller data uten å undersøke og sikre dem først.

## Installasjon 13 - Legg til Dockers pakkekilde

1. PI: for en ny Trixie/arm64-installasjon uten eksisterende Docker-kilde, skriv disse linjene én om gangen:

```sh
sudo apt update
sudo apt install ca-certificates curl
sudo install -m 0755 -d /etc/apt/keyrings
radionette_docker_gpg=https://download.docker.com/linux/debian/gpg
sudo curl -fsSL "$radionette_docker_gpg" -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc
```

2. Åpne kildefilen i teksteditoren nano:

```sh
sudo nano /etc/apt/sources.list.d/docker.sources
```

3. Skriv linjene nedenfor nøyaktig. De gjelder bare etter at Trixie og arm64 er kontrollert:

```sh
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: trixie
Components: stable
Architectures: arm64
Signed-By: /etc/apt/keyrings/docker.asc
```

4. Trykk Ctrl+O, Enter og Ctrl+X. Hvis en fil allerede inneholder noe annet, ikke overskriv: avbryt og undersøk først.

Kilde: [Docker Engine på Debian](https://docs.docker.com/engine/install/debian/).

## Installasjon 14 - Installer og test Docker

1. PI: oppdater pakkelisten og installer Dockers pakker med Compose-plugin:

```sh
sudo apt update
sudo apt install docker-ce docker-ce-cli containerd.io
sudo apt install docker-buildx-plugin docker-compose-plugin
```

2. Les eventuelle spørsmål og bekreft bare når du forstår dem. Når installasjonen er ferdig, kontroller tjenesten og versjonene:

```sh
sudo systemctl enable --now docker
sudo systemctl status docker --no-pager
sudo docker --version
sudo docker compose version
```

3. Forvent at Docker-tjenesten er aktiv og at begge versjonskommandoene viser et svar. Hvis pakkene ikke finnes, nedlasting feiler eller tjenesten ikke starter, stopp og les feilen.

**Viktig:** Bruk ikke tidligere manualers kombinasjon docker.io / docker-compose sammen med denne Docker CE-oppskriften. Dersom Docker finnes fra før, følg Dockers migreringsveiledning før endringer.

## Installasjon 15 - Velg fast mappe for Home Assistant

1. PI: gå til den eksisterende Compose-mappen i prosjektet:

```sh
cd ~/Radionette/deploy/homeassistant
pwd
ls -la
```

2. Forvent at du ser compose.yaml, start.sh og status.sh. Hvis du allerede har .env eller Home Assistant-data, stopp: ikke opprett et nytt hjem over et eksisterende oppsett.

3. Bare ved ny installasjon: opprett en varig mappe for Home Assistant utenfor Git-klonen, og åpne en ny .env-fil:

```sh
mkdir -p "$HOME/.local/share/radionette/homeassistant"
nano .env
```

4. Skriv én linje som under dersom brukernavnet ditt er robert. Har du et annet brukernavn, erstatt robert med ditt faktiske brukernavn:

```sh
HA_CONFIG_DIR=/home/robert/.local/share/radionette/homeassistant
```

5. Lagre med Ctrl+O, Enter, deretter Ctrl+X. Filen skal inneholde en mappebane, ikke noe passord. Denne mappen inneholder senere private Home Assistant-data; sikkerhetskopier den separat.

## Installasjon 16 - Last ned og start Home Assistant

1. PI: kontroller at du fremdeles er i ~/Radionette/deploy/homeassistant. Kjør én linje om gangen:

```sh
sudo docker compose config
sudo docker compose pull
sudo docker compose up -d --pull never
sudo docker compose ps
sudo sh status.sh
```

2. Kontroller at Compose-konfigurasjonen peker til den valgte HA_CONFIG_DIR-mappen, og at homeassistant etter hvert står som kjørende. Nedlasting og første oppstart kan ta flere minutter.

3. Hvis status ikke er klar, vent og kjør sudo sh status.sh på nytt. Ved feil kan du se de siste logglinjene med kommandoen under. Logger kan inneholde private opplysninger.

```sh
sudo docker compose logs --tail=100 homeassistant
```

**Viktig:** Compose-filen er versjonsfestet. Kontroller ved installasjon at image-versjonen fortsatt finnes og er egnet. Containeren har ikke Home Assistant OS sin Supervisor/appbutikk. Ingen fysisk Pi-test er utført.

## Installasjon 17 - Opprett ditt eget hjem

1. PI: åpne nettleseren på Pi og skriv **http://127.0.0.1:8123/** i adressefeltet. Vent hvis Home Assistant fortsatt starter. Når appen er installert kan Administrator → Hjem → Oppsett for nytt hjem også åpne denne adressen.

2. På velkomstsiden velger du å opprette et nytt smarthjem. Skriv navn, eget brukernavn og passord når du blir bedt om det, og fullfør oppsettet for sted og øvrige valg. Du lager din egen eierkonto.

3. Åpne Innstillinger → Enheter og tjenester → Legg til integrasjon. Velg Philips Hue og følg instruksjonene, inkludert eventuell bekreftelse på Hue Bridge. Test ett lys i Home Assistant først.

Hue Bridge beholdes, og eksisterende Hue-app kan fortsatt brukes. Oppdagelse og navn i skjermbildene avhenger av enheter og Home Assistant-versjon. [Offisiell veiledning for første oppstart](https://www.home-assistant.io/getting-started/onboarding/).

**Viktig:** Hvis siden ber om en gammel eiers passord eller viser andres enheter, er ikke systemet klargjort for nytt hjem. Ikke slett data på måfå; avklar først.

## Installasjon 18 - Koble Radionette til hjemmet

1. I HOME ASSISTANT: åpne brukerprofil → Sikkerhet. Opprett en langvarig tilgangsnøkkel for Radionette og kopier den når den vises. Den er som et passord og må ikke deles.

2. PI / RADIONETTE: bla til Administrator → Hjem. Bruk http://127.0.0.1:8123 når Home Assistant kjører på samme Pi. Lim inn nøkkelen og trykk Koble til.

3. Hvis du velger Lagre nøkkel sikkert, les statusen. Automatisk tilkobling krever et fungerende og opplåst nøkkellager på Pi; dette er ikke testet på maskinvaren. Uten lagring må nøkkelen oppgis igjen etter omstart.

4. Åpne Smarthjem → Lys eller Sensorer og sammenlign én verdi med Home Assistant. Simulerte data er merket. En sensor som er utilgjengelig, er ikke en bekreftet levende måling.

Har du Home Assistant på en annen maskin, krever Radionettes klient HTTPS med gyldig sertifikat. Klargjør og verifiser den løsningen separat.

## Installasjon 19 - Home Assistant på telefonen

1. TELEFON: last ned den offisielle appen via [Home Assistants mobilappside](https://www.home-assistant.io/get-mobile-app/). Den finnes for Android og iPhone. Vi trenger ikke utvikle en egen app for smarthjemmet.

2. Start Home Assistant på Pi. Koble telefonen til samme hjemmenettverk, åpne appen og velg tilkobling til Home Assistant. Hvis serveren blir oppdaget, velg den.

3. Hvis den ikke oppdages: på Pi, skriv hostname -I i Terminal. I telefonappen oppgir du http://PI-ADRESSE:8123, for eksempel http://192.168.1.25:8123 hvis det faktisk er adressen Pi viser.

4. Logg inn med Home Assistant-brukernavnet og passordet du opprettet. Telefonappen bruker vanlig innlogging; den langvarige nøkkelen på forrige side er for Radionette.

**Viktig:** 127.0.0.1 på telefonen betyr telefonen selv, ikke Pi. Lokal HTTP er ukryptert; bruk et betrodd hjemmenett. Tilgang utenfra krever separat fjernaksess. Når Pi er av, er Home Assistant på den utilgjengelig.

## Installasjon 20 - Test lyd, omstart og neste steg

1. Test med en paret Bluetooth-høyttaler, HDMI-lyd eller en kompatibel USB-lydutgang. Se Bluetooth-kapittelet for paring. Sett nivået lavt. I Radionette: F12 → velg utgang → Velg testtone eller lydfil → Klargjør lyd → Spill. Testtonen er lav og varer tre sekunder.

2. Lukk panelet og bla til Equalizer. Prøv Q/A for bånd, W/S for nivå og E for på/av. Sammenlign mens den samme lyden spiller. Lokale filer og klargjort nettradio gjennom appens lydmotor påvirkes.

3. Avslutt Pi normalt fra skrivebordets meny, start igjen og vent på at Docker og Home Assistant er klare. Start Radionette manuelt hvis nødvendig. Kontroller en kjent sensor og lyd på nytt.

4. Sikkerhetskopier den valgte Home Assistant-datamappen på et beskyttet sted. Noter hvilke tester som faktisk fungerte, og ta vare på feilmeldinger uten passord eller tilgangsnøkler.

**Viktig:** GPIO, Waveshare-encodere, I²S og JAB6 må verifiseres mot de faktiske delene før tilkobling. Home Assistant, automatisk oppstart og fysisk lyd på Pi er ikke testet i prosjektet.

## Installasjon 21 - Hvis noe ikke virker

**Ingen skjerm:** kontroller skjermens strøm, riktig HDMI-inngang, mikro-HDMI-kabel og Pi-ens strømforsyning. Se etter at kortet er skrevet og verifisert.

**WinSCP finner ikke Pi:** kontroller at begge enheter er på samme nett, at Pi er på, at SSH er aktivert, og bruk IP fra hostname -I. Kontroller fingeravtrykket før du godkjenner.

**Appen starter ikke:** noter hele Terminal-feilen. Kontroller cd ~/Radionette, aktivering av .venv, aarch64/glibc og at pip-installasjonen lyktes. Ikke legg passord i feilmeldinger du deler.

**Home Assistant åpner ikke:** i deploy/homeassistant, kjør sudo docker compose ps og sudo sh status.sh. Kontroller nettverk og Docker-status. Første oppstart kan ta tid.

**Telefonen finner ikke serveren:** prøv Pi-ens faktiske IP med :8123 på samme nettverk. 127.0.0.1 på telefonen er feil adresse. Bruk egen konto, ikke Radionettes token.

**Ingen lyd:** kontroller riktig utgang, at filen er klargjort og spiller, og lavt men hørbart volum på hver enhet. Ikke begynn med JAB6 før separat kontroll.
