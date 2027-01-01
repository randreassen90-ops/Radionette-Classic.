# MELCloud og varmepumpe under Smarthjem

## Hva fungerer?

Radionette kobler seg til Home Assistant og viser tilgjengelige `climate`-enheter under **Smarthjem → Klima**. Velg enheten for å se romtemperatur, ønsket temperatur og rapportert modus. Funksjoner som enheten rapporterer, kan brukes til å endre temperatur, driftsmodus, vifte og vertikal/horisontal luftretning. Tilgjengelige valg avhenger av varmepumpen og Home Assistant-integrasjonen. Temperatur justeres bare hvis enheten rapporterer måltemperatur, temperaturgrenser og støtte for temperaturstyring. Slå av ved å velge driftsmodusen **Av** hvis den er tilgjengelig; velg en tilgjengelig modus for å starte igjen.

Dette er generisk Home Assistant-klimastyring, så listen kan også inneholde andre termostater. Appen kan ikke fastslå at en bestemt enhet er MELCloud bare ut fra `climate`-listen. Ingen innlogging eller MELCloud-passord håndteres av Radionette. Det sendes ingen endringer når listen hentes eller enheten velges; hvert valg er en aktiv brukerhandling. Ingen tidsplaner eller automatisk optimalisering legges inn.

## Prøv med to varmepumper uten tilkobling

Åpne **Smarthjem → Klima** og velg **Vis demo med to varmepumper** når Home Assistant ikke er tilkoblet. Velg en av enhetene, endre temperatur eller modus og bytt mellom dem. Skjermen er merket SIMULERING, endringer gjelder bare eksempelet og ingen kommandoer sendes. Eksempelet viser vifte 1–5 og separate valg for vertikalt og horisontalt spjeld. Når Home Assistant konfigureres, avsluttes demonstrasjonen. Senere viser listen alle tilgjengelige klimaenheter fra det faktiske hjemmet; velg én enhet før du endrer innstillinger. Navnene hentes fra Home Assistant og endres der; direkte navneendring i Radionette er ikke implementert.

## Oppsett steg for steg

1. Gjør varmepumpen klar i Mitsubishis app og kontroller at styringen fungerer der først.
2. Åpne Home Assistant i nettleseren. Velg **Innstillinger → Enheter og tjenester → Legg til integrasjon**.
3. Søk etter **MELCloud** eller **MELCloud Home**, avhengig av hvilken tjeneste og adapter du har. Følg Home Assistants veiledning og innlogging. Tilgjengelighet avhenger av installert Home Assistant-versjon og enhet. Se [MELCloud](https://www.home-assistant.io/integrations/melcloud/) og [MELCloud Home](https://www.home-assistant.io/integrations/melcloud_home/).
4. Bekreft at den riktige varmepumpen og dens klimaenhet finnes i Home Assistant. Hvis integrasjonen ikke finner den, følg feilsøkingen der før du fortsetter.
5. Koble Radionette til samme Home Assistant under **Administrator → Hjem**. Bruk en Home Assistant-bruker og tilgangsnøkkel som har tilgang til enhetene. Oppbevar nøkkelen som et passord. Se `docs/HOME_ASSISTANT.md`.
6. Gå til **Smarthjem → Klima**, velg varmepumpen, og kontroller at verdiene stemmer med Home Assistant. Trykk **+ / −** for å endre ønsket temperatur, eller hold inne for å endre flere trinn; kommandoen sendes når du slipper og velg driftsmodus, vifte eller spjeld der enheten rapporterer disse funksjonene. Sveip i kontrollområdet for flere valg.
7. Gjør én liten endring. Vent på oppdatert status og sjekk den også i Home Assistant og på varmepumpen. Sett den tilbake hvis du bare tester.

## Begrensninger

MELCloud og MELCloud Home bruker leverandørens skytjeneste, og trenger normalt internett; Home Assistant og Radionette gjør ikke skyforbindelsen lokal. Oppdateringer kan være forsinket eller utilgjengelige ved nettverksfeil. Status fra Home Assistant er ikke en uavhengig bekreftelse fra selve varmepumpen. Kommandoer vises ikke som bekreftet før Home Assistant oppdaterer sin status, og ulike modeller kan ha ulik funksjonalitet. Ved feil, kontroller varmepumpen i produsentens app og Home Assistant.

Testet med lokal simuleringsserver og Qt på Windows. Ikke testet mot ekte MELCloud-konto, varmepumpe, Home Assistant-installasjon eller Raspberry Pi. Hold produsentens app og fjernkontroll tilgjengelig til fysisk test er fullført. Programmet oppgir bare verdier fra Home Assistant og påstår ikke at det optimerer energiforbruket.
