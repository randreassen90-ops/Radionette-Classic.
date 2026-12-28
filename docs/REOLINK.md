# Reolink-kameraer – undersøkelse og videre integrasjon

Status: Kameraoversikt, HLS-video, sikker valgfri nøkkellagring og stillbilder som reserve er lagt til og testet med lokale testtjenester. **Tilkobling til fysisk Reolink-kamera og faktisk Home Assistant er ikke testet eller ferdigstilt.** Se [Home Assistant-veiledningen](HOME_ASSISTANT.md).

## Aktuelle løsninger

1. **Home Assistant:** Den innebygde [Reolink-integrasjonen](https://www.home-assistant.io/integrations/reolink/) støtter automatisk oppdagelse og oppretter kameraentiteter og relevante sensorer for kompatible enheter. Integrasjonen er godkjent av Reolink. Dette passer den planlagte smarthjemarkitekturen og kan også samle andre kameramerker.
2. **Direkte Reolink:** [reolink-aio](https://github.com/starkillerOG/reolink_aio) er et asynkront Python-bibliotek som kan koble til kompatible kameraer, Home Hub og NVR. Det er MIT-lisensiert og prosjektet oppgir at det er godkjent av Reolink. Automatisk oppdagelse, konfigurering og visning i Radionette må utvikles og verifiseres separat.

Ingen av alternativene er garantert plug-and-play for alle modeller. Et nytt kamera må settes opp på nettverket med lokale innloggingsopplysninger. Valg mellom løsningene krever opplysninger om kameramodeller, hvordan de er koblet til, og om Home Assistant finnes.

## Modellbegrensninger

- Home Assistants dokumentasjon lister modeller som kan kobles direkte, modeller som trenger kompatibel Home Hub/NVR, og modeller som ikke støttes, blant annet LTE-modeller. Kontroller den aktuelle modellen og fastvaren.
- [Reolinks egen oversikt over protokollstøtte](https://support.reolink.com/articles/900000617826-Which-Reolink-Products-Support-CGI-RTSP-ONVIF/) skiller mellom kameratyper og strømtilførsel. Flere batterimodeller trenger hub/NVR for tredjepartsprotokoller; enkelte nyere modeller har egne unntak. Ikke anta at RTSP eller ONVIF er tilgjengelig.
- Kontinuerlig direktevisning kan holde batterikameraer våkne og redusere batteritiden. Strømmen skal derfor bare være aktiv mens visningen faktisk brukes.

## Krav før funksjonen kan kalles ferdig

- Veiledet oppsett og lokal oppdagelse der modellen støtter det, med eksplisitt manuell reserve.
- Sikker lagring av tilgangsopplysninger tilpasset Windows og Raspberry Pi; ingen passord i Git, logger eller SQLite i klartekst.
- Hente kamerastatus og flere kameraer uten å blokkere grensesnittet, vise utilgjengelighet tydelig og håndtere tilkoblingsbrudd og gjenoppkobling.
- Velge videostrøm som kamera og avspillingsplattform støtter. Qt Multimedia bruker ulike mediebiblioteker og støtter ikke nødvendigvis identiske formater på alle plattformer; se [Qt 6.8 Multimedia](https://doc.qt.io/qt-6.8/qtmultimedia-index.html). Dekoding og ressursbruk må testes på Raspberry Pi 5 og Windows.
- Avslutte avspilling og frigjøre tilkoblinger når brukeren forlater kameravisningen, bytter kamera, mister nettverk eller lukker programmet.
- Automatisk test med realistiske feil og avspilling, samt praktisk test på de aktuelle Reolink-enhetene og på målmaskinvaren. Resultater må oppgis per modell.
- Radio, lokalt grensesnitt og simulator skal virke selv om nettverket eller smarthjemtjenesten er nede.

Ikke eksponer kameraer eller administrasjonsgrensesnitt direkte mot internett. Sikkerhetskrav, produktlisensiering og eventuelle kodekkrav må vurderes før en kommersiell distribusjon.
