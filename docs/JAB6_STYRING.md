# JAB6: forberedt automatisk styring

## Ønsket oppførsel og status

Når en lydkilde som Radionette kan følge begynner å spille, ber den forberedte logikken om å slå på forsterkeren. Når avspillingen stopper, starter en tidtaker på ti minutter. Ny avspilling nullstiller tidtakeren. Langt trykk på høyre encoder ber om hvile umiddelbart. Status er **kun simulert**: ingen fysisk GPIO-driver eller bryter er koblet til. Appen kan ikke bekrefte forsterkerens faktiske tilstand.

Lokal lyd og nettradio følges via Radionettes lydmotor. Spotify Soloist følges bare når tjenesten rapporterer at lokal enhet er aktiv og spiller; forsinkede statusmeldinger kan forekomme. Direkte analog AUX eller Bluetooth rett til JAB6 omgår denne registreringen. Disse kildene kan derfor ikke brukes sikkert sammen med automatisk avstenging uten ytterligere signaldeteksjon eller annen avklaring. Radiohvile stopper lokal strøm, mens Soloist mottar pause og deactivate.

## Hva vi fant i produsentens dokumentasjon

WONDOMs JAB6 Application Note viser en ekstern **SHDN**-inngang ved **J23, pinne 7**, og jord ved pinne 2. Ekstern kontroll på J23 avhenger av modulkonfigurasjon; dokumentet angir SW1 i S.S.-posisjon for ekstern styring med den omtalte standardkonfigurasjonen. Se [koblingsoversikt, side 4](https://www.manualslib.com/manual/4665404/Wondom-Jab6.html?page=4) og [applikasjonsnotat](https://www.manualslib.com/manual/4665404/Wondom-Jab6.html).

Dette er et mulig styringspunkt, ikke et ferdig koblingsskjema. Før en fysisk driver aktiveres må riktig kortrevisjon, modul, SW1-stilling, pinnetelling, polaritet, signalspenning, strøm og om signalet skal holdes eller pulseres bekreftes mot originaldokumentasjon og det faktiske kortet. Verifiser også om funksjonen gir standby eller faktisk strømutkobling, og test oppstart og lyd uten smell. Et egnet grensesnitt, for eksempel en korrekt dimensjonert isolert bryter, kan bli nødvendig. GPIO må ikke kobles direkte til en ukjent inngang eller til forsterkerens strømforsyning. En ledig GPIO må først sjekkes mot valgt skjerm, lyd og øvrig koblingsplan.

Kontinuerlig strøm til Raspberry Pi og Home Assistant er separat fra forsterkerens fremtidige styring. Ingen endringer gjøres i JAB6s SigmaStudio-DSP, delefiltre eller høyttalerbeskyttelse. Fysisk installasjon og funksjon er ikke testet.
