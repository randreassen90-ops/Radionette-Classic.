# Administratormeny og tilpasning av skjerm

Dette oppsettet er laget for den planlagte skjermen i Radionette. Selve skjermen og berøring er ennå ikke testet på Raspberry Pi; test med faktiske mål før permanent montering.

## Første skjermtilpasning

Dette er et separat verktøy, ikke en side som vises under vanlig radiobruk. Lukk Radionette før du bruker det, slik at endringene ikke overskrives av et annet åpent program.

1. På Windows: åpne prosjektmappen og dobbeltklikk `setup-screen-windows.bat`.
2. På Raspberry Pi: åpne Terminal i prosjektmappen og kjør `sh scripts/setup_display.sh --fullscreen`. Uten `--fullscreen` åpnes forhåndsvisningen i vindu. Installasjonen og fullskjerm på Pi må prøves når maskinen kommer.
3. Et kontrollvindu og en forhåndsvisning åpnes. På PC kan du trykke **F11** i forhåndsvisningen for å bytte fullskjerm.
4. Juster **Bredde**, **Høyde**, **Venstre / høyre** og **Opp / ned** til innholdet passer den synlige åpningen. Prosentene refererer til hele appvinduet: bredde/høyde 40–100 %, plassering −30 til +30 % av vinduets størrelse. Ulike verdier for bredde og høyde strekker bildet; prøv like verdier først for å bevare proporsjonene.
5. Trykk **Lagre og avslutt** når det passer. Innstillingene lagres på denne maskinen og brukes automatisk når Radionette starter. **Avbryt** lukker uten å lagre endringene. **Tilbakestill bilde** setter 100 %, 100 %, 0 %, 0 % i forhåndsvisningen; trykk deretter Lagre for å beholde tilbakestillingen.
6. Start Radionette igjen og kontroller hele skjermen, berøring, knapper og oppstartsbilde. Skjermens egne innstillinger, skjermdriver og eventuell separat kalibrering av berøringssensoren kan fortsatt være nødvendig.

## Administratormeny ved senere endringer

1. Bla til siste skjerm, **Om radioen / Identification**.
2. Trykk eller klikk **tre ganger innen to sekunder** på skjermbildet. Administratorinnloggingen åpnes.
3. Det midlertidige passordet er `admin`. Skriv det på skjermtastaturet eller et tilkoblet tastatur og trykk **Lås opp**.
4. Menyen har **Bilde** (bredde, høyde, plassering og tilbakestilling), **Skjermer** (velg og sorter), **Lysstyrke** og **Passord**. Endringer i menyen lagres automatisk. Trykk **Lukk** for å låse menyen igjen.
5. Bytt standardpassordet før radioen tas i vanlig bruk: velg **Passord**, skriv gjeldende passord, skriv et nytt passord på 8–128 tegn to ganger og trykk **Endre**. Du kan bruke skjermtastaturet ved å velge hvert felt før du skriver. Det egendefinerte passordet lagres som en saltet passordhash i radioens lokale database, ikke som klartekst.

Etter fem feil innloggingsforsøk må du vente 30 sekunder. Sperren gjelder lokalt i den kjørende appen og nullstilles når appen startes på nytt. Administratormenyen er en lokal sperre mot tilfeldig endring, ikke et fullstendig sikkerhetssystem for noen med tilgang til operativsystemet. Den erstatter ikke Home Assistant- eller Spotify-innlogging.

## Hvis administratorpassordet glemmes

Den som har lokal tilgang til operativsystemet kan tilbakestille det til den midlertidige standarden. Lukk Radionette først. Dette fjerner bare det lokale adminpassordet, ikke Home Assistant, Spotify eller andre radioinnstillinger. Bytt deretter passordet igjen.

- Windows PowerShell i prosjektmappen: `.\setup-screen-windows.bat --reset-admin --confirm-reset-admin`
- Raspberry Pi Terminal i prosjektmappen: `sh scripts/setup_display.sh --reset-admin --confirm-reset-admin`

Innstillingene ligger i `settings.sqlite3` under `%APPDATA%\Radionette` på Windows og normalt `~/Radionette` på Pi. De legges ikke i overføringspakken. Ikke legg databasen i GitHub.

## Hjem og automatisk bildelys

Trykk tre ganger på Om radioen og lås opp administrator. Under **Wi-Fi** velger du nettverk, og under **Scener** finner du scener fra Home Assistant eller en tydelig merket simulering. Begge ligger i administrator, ikke i smarthjemmenyen. Under **Hjem** finnes Home Assistant-tilkobling, sted, oppsett for nytt hjem og fjerning av smarthjemoppsettet. F12 inneholder fortsatt utviklingsvalg og sensoroppsett, men ikke Home Assistant-innloggingen.

Under **Lysstyrke** er automatisk bildedemping standard for nye installasjoner. Velg en faktisk Home Assistant-lyssensor som rapporterer lux; i mørke senkes bildelyset, i lyst rom økes det opp til valgt maksverdi. Valg av sensor lagres. Uten valgt sensor, ved nettverksbrudd eller ugyldig måling brukes den faste maks-/reserveverdien. Eksisterende oppsett beholder sitt lagrede auto-valg. Fjern avkryssingen for fast lysstyrke. Simulatorens lysverdi er ikke en fysisk sensor. Dette er programvaredemping av bildet, ikke styring av selve skjermens baklys. Sensoren må testes fysisk når skjerm og utstyr er på plass.
