# JAB6: undersøkelse av automatisk vekking

## Status

Radionette har **simulert logikk**, ikke aktiv fysisk forsterkerstyring. Den ber om på når avspilleren rapporterer avspilling og ber om hvile etter 10 minutter uten avspilling eller straks ved langtrykk på høyre encoder. Ingen GPIO, relé eller strømforsyning er aktivert av denne logikken. Fysisk tilstand er ukjent.

## Førstevalg: JAB6s egen shutdown-inngang

WONDOMs [JAB6 External Control, AN-JAB6-Rev1 v1.10](https://www.audiophonics.fr/en/index.php?controller=attachment&id_attachment=100134), side 2 og 4, beskriver J23 som en 12-pinners PHD-2 mm-kontakt. **Pinne 7 er SHDN og pinne 2 er GND.** Produsenten oppgir at shutdown er aktiv-lav og viser en holdende bryter mellom SHDN og GND. Med standardmodulene MAT-ADAU1701 og MAT-BM83 må SW1 på DSP-modulen stå i **S.S.** for dette grensesnittet. Funksjoner kan være annerledes med andre moduler eller egen DSP-konfigurasjon. Produsentens figur viser kontaktorienteringen; bekreft alltid mot selve kortet.

Dette gjør en Pi-styrt bryter mulig i prinsippet. En kandidat er et passende **potensialfritt relé** med normalt lukket kontakt mellom de to styrepunktene: når reléet ikke er aktivert er shutdown-kontakten lukket; når Pi ber om avspilling åpnes den. Relémodul, spenning, kontaktstrøm, eventuelle beskyttelseskretser og modulens oppførsel ved oppstart må velges og testes mot målt JAB6. Ikke koble reléspole direkte til GPIO, ikke koble en ukjent styrespenning til Pi, og ikke bruk JAB6s 5 V-utgang som inngang på GPIO. [Raspberry Pi GPIO er 3,3 V og ikke 5 V-tolerant](https://www.raspberrypi.com/documentation/computers/raspberry-pi.html). En optokobler kan også vurderes etter måling av inngangens polaritet, spenning, lekkasje og strøm.

**Ikke et ferdig, fysisk verifisert koblingsskjema:** Bekreft at lavt faktisk gir ønsket standby på aktuell kortrevisjon, hvilken del av JAB6 som forblir aktiv, om Bluetooth fortsatt kan koble til, hvor rask oppvåkning er og om det er lyd ved overgang. Kontroller sikker starttilstand både under Pi-oppstart, programkrasj, omstart og strømbortfall. En normalt lukket relékontakt alene garanterer ikke riktig starttilstand hvis relédriveren aktiveres av flytende GPIO. Inngangen slår ikke nødvendigvis av strømforsyningen; mål faktisk hvileforbruk.

## Alternativ: fjernstyrt strømforsyning

En strømforsyning med dedikert remote-on/off kan være et alternativ hvis man ønsker å slå av 48 V-utgangen. Som **teknisk eksempel**, ikke en anbefalt eller valgt strømforsyning, beskriver [MEAN WELL RSP-750-48](https://www.meanwell.com/Upload/PDF/RSP-750/RSP-750-SPEC.PDF) en potensialfri fjernkontroll der lukket kontakt starter utgangen og åpen kontakt stopper den. Signalet bruker strømforsyningens egen 12 V-hjelpespenning og må ikke legges direkte på Pi-GPIO. Ifølge databladet leveres fjernstyringskontakten normalt med en fabrikkmontert lask som må tas hensyn til i et senere oppsett. Strømforsyningen har fortsatt nettilkobling og eget hvileforbruk når utgangen er av. Hjelpeutgangen er ikke dimensjonert for å drive en Pi 5; Pi/Home Assistant trenger en separat egnet og kontinuerlig 5 V-forsyning. RSP-750 er fysisk stor, vifteavkjølt og ikke dimensjonert for dette prosjektet ennå. Effektbehov, støy, lufting, tomgangsforbruk, kabinett, sikring og elektrisk installasjon må avklares før produkt velges. Fast nettilkobling og nettspenningssiden håndteres av kvalifisert installatør.

I WONDOMs separate [I²S-veiledning for JAB6](https://www.audiophonics.fr/en/index.php?controller=attachment&id_attachment=100135) vises Raspberry Pi med egen strømforsyning og JAB6 i slave-modus ved hjelp av SW2. Dette er en annen bryter enn SW1 for S.S.-modusen til J23. Lydkobling og riktig signalflyt må fortsatt testes på de faktiske kortene.

JAB6-inngangen er foreløpig den mest nærliggende løsningen fordi produsenten viser en ekstern lavspentbryter. Strømforsyningens remote-funksjon kan vurderes hvis standbyforbruket er for høyt eller om hele 48 V-utgangen ønskes av. Bryting av nettspenning eller 48 V-last med en tilfeldig modul er ikke en ferdig løsning.

## Forventet funksjon etter fysisk integrasjon

1. På en eksplisitt avspillingsforespørsel ber programmet grensesnittet vekke forsterkeren.
2. Programmet venter på en dokumentert eller målt oppstartstid og starter deretter lyden med myk innfasing. Faktisk forsinkelse og eventuell bekreftelse må måles; systemet har foreløpig ingen slik fysisk sekvens.
3. Stopp/pause starter en 10-minutters timer. Ny avspilling avbryter timeren. Langt trykk setter radioen straks i hvile og ber om standby; Pi og Home Assistant fortsetter.
4. Ved ukjent tilstand eller feil vises feilen. Funksjonen må testes for sikker oppstart, nedkobling, strømbortfall, nettverksbrudd og manglende kilde før normal bruk.

Dagens simulator følger **avspillerstatus**, ikke fysisk bekreftet hørbart signal: en strøm som står som spiller kan holde timeren aktiv selv ved stillhet. Lokal lyd og nettradio kan følges via Radionette. Spotify Soloist kan følges når lokal enhet er aktiv og rapporterer avspilling, men Spotify-lyden går foreløpig utenom Radionettes EQ. Direkte AUX eller Bluetooth til JAB6 omgår appens deteksjon og vil ikke vekke forsterkeren automatisk med dagens plan. Velg felles lydruting eller separat pålitelig signalregistrering før slike kilder forventes å virke automatisk.

Endringene krever ikke å endre de planlagte delefiltrene, kanalnivåene eller høyttalerbeskyttelsen i JAB6s SigmaStudio-DSP. Verifiser likevel at valgt firmware beholder nødvendige funksjoner og inngangsvalg. Ingen fysisk testing av JAB6, Raspberry Pi eller strømforsyning er utført.
