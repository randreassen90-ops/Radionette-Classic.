# SMLight SLZB-06M og sensorer i Radionette

Dette er en forberedelse for Raspberry Pi 5 med Raspberry Pi OS, Home Assistant Container og Radionette. SLZB-06M, Pi, ZHA og ekte sensorer er **ikke testet sammen**. Oppkobling og plassering må verifiseres med faktisk maskinvare.

## Hva gjør enheten?

SLZB-06M er en Zigbee-koordinator med nettverkstilkobling. I dette oppsettet brukes radioen til Zigbee; Wi-Fi, Bluetooth, Z-Wave og Thread-enheter kan ikke kobles til den som Zigbee-sensorer. Home Assistant kan likevel samle ulike teknologier via egne integrasjoner.

Zigbee-enheter → SLZB-06M → kablet hjemmenettverk → Home Assistant på Pi → Radionette.

Enheten har en **ekstern, avtakbar Zigbee-antenne**. Den skal være påmontert under bruk. Brukerens ønske er at hele enheten *inkludert antennen* plasseres inne i radiokabinettet. Prøv den nær en trevegg, med avstand til skjerm, metalldeler, Pi, forsterker og strømforsyninger. Radiodekning og interferens kan ikke garanteres før testing; ingen hull eller antenne utenfor kabinettet er planlagt.

Hue Bridge og eksisterende Hue-lys beholdes i sitt nettverk. Home Assistant kobles til bridgen via Hue-integrasjonen, og telefonappen beholdes. Hue-lamper på bridgen inngår ikke automatisk som rutere i SLZB-06M sitt Zigbee-nettverk. Nullstill eller flytt dem ikke.

## Fysisk oppkobling

1. Monter antennen. Plasser koordinatoren midlertidig inne i kabinettet uten å dekke til elektronikk eller blokkere kjøling.
2. Anbefalt: koble SLZB-06M til samme kablede hjemmenettverk som Home Assistant via ruter/svitsj. Pi kan ha nett via Ethernet eller Wi-Fi; begge enheter må kunne nå hverandre. Pi har bare én Ethernet-port: bruk en svitsj hvis både Pi og SLZB-06M skal ha kabel. En direkte kabel mellom dem er ikke automatisk et fungerende hjemmenettverk.
3. Gi SLZB-06M strøm med **enten** kompatibel aktiv IEEE 802.3af PoE på nettverkskabelen **eller** egnet 5 V USB-C-forsyning etter produsentens veiledning. En vanlig ikke-PoE-ruter leverer ikke strøm. Tilgjengelig USB-strøm fra Pi må undersøkes før den brukes; bruk separat passende strømforsyning om nødvendig.
4. Ikke bruk Zigbee-porten eller webgrensesnittet via internett eller portvideresending. Bruk et pålitelig lokalnett og enhetens tilgjengelige innloggingsbeskyttelse. Sjekk riktig fremgangsmåte i aktuell fastvare.

Se [SMLight: oppstart](https://smlight.tech/manual/slzb-06/guide/getting-started), [SLZB-06M produkt](https://smlight.tech/product/slzb-06m) og [produsentens installasjon](https://smlight.tech/manual/slzb-06/guide/installation).

## Home Assistant: første oppsett

1. Fullfør først Home Assistant Container i docs/PI_FORSTE_OPPSTART.md. Containeren er forberedt med vertsnettverk; LAN-bruk av SLZB-06M krever normalt ingen USB-videresending eller egen MQTT-tjeneste.
2. Finn SLZB-06M sin lokale IP-adresse i ruteren eller i produsentens oppdagelsesløsning. Gi den gjerne en DHCP-reservasjon i ruteren etter behov. Ingen adresse eller nøkkel er forhåndsinnstilt i Radionette.
3. Åpne koordinatorens lokale webgrensesnitt. Bekreft **Zigbee coordinator** og **Zigbee-to-Ethernet**. Bruk enhetens konfigurering for å se faktisk adresse, port, fastvare og radiotype. Opprett ikke nytt nettverk over eksisterende konfigurasjon uten backup.
4. I Home Assistant: Innstillinger → Enheter og tjenester → Legg til integrasjon → **Zigbee Home Automation (ZHA)**. Godta oppdaget SLZB-06M dersom tilgjengelig, ellers velg manuelt oppsett.
5. For standard SLZB-06M med ordinær Silicon Labs-fastvare velges **EZSP / Silicon Labs**. Andre SLZB-06-modeller og alternativ fastvare kan kreve en annen radiotype; kontroller koordinatorens egen ZHA-konfigurasjonsvisning. Eksempel på adresse: socket://192.168.1.50:6638. IP-adressen er bare et eksempel, ikke den faktiske adressen. Standardport 6638 kan være endret. Følg gjeldende veiledning og skjermbildene.
6. Velg nytt Zigbee-nettverk bare når du oppretter et nytt oppsett. Legg til én kompatibel sensor i ZHA og følg sensorens instruks for paringsmodus. Kontroller at navngitt sensor viser korrekt verdi, enhet og oppdatering i Home Assistant. Ikke koble ZHA og Zigbee2MQTT til koordinatorens radio samtidig.

Se [SMLights veiledning for ZHA](https://smlight.tech/manual/slzb-06/guide/installation) og [Home Assistant ZHA](https://www.home-assistant.io/integrations/zha/).

## Vis sensorer i Radionette

1. I Radionette, åpne F12 → Home Assistant. Bruk http://127.0.0.1:8123 når Home Assistant kjører på samme Pi, og koble til med din egen tilgangsnøkkel. Lagre den bare i operativsystemets nøkkellager dersom du ønsker det. Aldri del nøkkelen i chat eller lagre den i prosjektfiler.
2. Gå til **Smarthjem → Sensorer**. Listen viser tilgjengelige sensor og binary_sensor fra Home Assistant, ikke bare Zigbee-enheter. Navn, verdi, eventuell enhet og Home Assistants oppdateringstid vises. Bla med berøring. Ukjente/utilgjengelige verdier er merket.
3. Listen oppdateres normalt omtrent hvert femte sekund når siden er aktiv. Home Assistants oppdateringstid er ikke en garanti for at selve sensoren nylig har målt. Når forbindelsen er nede skjules gamle verdier og siden viser at forbindelsen mangler. Uten tilkoblet Home Assistant vises den eksisterende simulatoren tydelig merket.
4. For boligens strømforbruk må en kompatibel målekilde først levere sensor til Home Assistant. Velg den i F12 → Zaptec og energi → Boligens effekt, og åpne Smarthjem → Energi. SLZB-06M alene leser ikke HAN-porten og erstatter ikke Zaptec Sense eller lastbalansering.

## Test når utstyret kommer

- Test først Home Assistant og sensor mens SLZB-06M er midlertidig plassert i trekabinettet og JAB6 er av. Kontroller paring og faktisk måling.
- Slå på skjerm, Pi, forsterker og øvrige komponenter én om gangen. Kontroller at sensoren fortsatt oppdateres og er stabil over tid. Flytt koordinatoren inne i kabinettet ved problemer.
- Trekk nettverkskabelen til koordinatoren midlertidig og kontroller hvordan Home Assistant og sensoren reagerer. Home Assistant kan fortsatt være tilgjengelig og beholde siste sensorverdi som tilgjengelig inntil sensoren blir markert utilgjengelig; Radionette kan ikke oppdage alle foreldede verdier selv. Kontroller oppdateringstid mot sensoren, koble til igjen og kontroller gjenoppretting. Test også brudd mellom Radionette og Home Assistant: da skjules listen og forbindelsen merkes utilgjengelig. Sensorer kan rapportere sjeldnere enn fem sekunder.
- Zigbee-mesh kan utvides med kompatible fast strømtilkoblede Zigbee-rutere som er paret til samme Zigbee-nettverk. Batterisensorer er vanligvis ikke rutere. Ikke legg til utstyr før dekningen er testet.
- Sikkerhetskopier Home Assistant og Zigbee-nettverksdata på en sikker plass etter oppsett. Følg produsentens prosedyre før fastvareendring eller flytting.
