# Changelog

## 0.9.6

- La til valgfrie Home Assistant-målepunkter for laderstatus, laderens effekt og energi samt boligens effekt, kun for avlesning. Manglende sensorer og databrudd vises som utilgjengelig.
- La til førsteoppstartsguide for Raspberry Pi, Home Assistant, lyd og equalizer, samt dokumentasjon av Zaptec Sense HAN-begrensningen.

## 0.9.5

- La til prinsippskjema for separate nettstrømforsyninger og JAB6 J21 uten batteri, og oppdaterte manualen med produsentreferanser.
- Fjernet også volumoverlegget når gjeldende skjerm blir slått av i innstillingene, og testet skjermbytte.

## 0.9.4

- Fjernet batteriskjermen og tilhørende simulerte målinger og ladekontroller. Eksisterende skjermvalg beholdes med stabile ID-er; tidligere batterivalg erstattes trygt.

## 0.9.3

- La til syv musikkprofiler for equalizeren og beholdt eksisterende profiler og brukerinnstillinger. Testet lagring og faktisk påvirkning på digitale lydprøver.

## 0.9.2

- La til valg av lokal lydfil og lydutgang, avspilling og volum i F12-panelet. Nye valg starter pauset med volum 0.
- Testet QML-knappen og behandling av dekodet lyd på Windows med dempet utgang. Oppdaterte lydveiledning og PDF-manual.

## 0.9.1

- Lukker volum- og andre midlertidige overlegg straks hovedskjermen byttes, samtidig som vanlig tidsavbrudd beholdes.
- La til en åttesekunders måling av faktisk dekodet og behandlet lyd, volumoverganger og status på dempet Qt-lydutgang. Pi og JAB6 er ikke testet.

## 0.9.0

- La til ti-bånds parametriserbar EQ, bass-/diskantfilter, profiler, brukerplasser og lagring i SQLite.
- Behandler dekodet lokal lyd før utgang; spektrum og RMS-visning bruker behandlet signal. Bruker fortsatt simulering uten lokal lydkilde.
- La til glatting, digital headroom og sample-begrenser. Testet filterrespons, prøveflyt og kontroller på Windows; faktisk Pi, JAB6, ytelse og hørbar kvalitet er ikke testet.

## 0.8.0

- La til valgfri avspilling av lokale lydfiler via en uttrykkelig valgt Qt-lydutgang, med programvarestyrt volum fra volumencoderen.
- Startet avspilling pauset med volum 0 og en konfigurerbar grense for lydstrømmen; ved feil eller mistet enhet stoppes og dempes avspillingen.
- Testet lyddekoding og kontroller på Windows med stille testutgang. Fysisk Raspberry Pi, I²S og JAB6 er ikke testet; bass, diskant, spektrum og VU er fortsatt simulerte.

## 0.7.0

- La til valgfri Raspberry Pi 5 GPIO-driver for fem encodere, eksplisitt konfigurasjon og separat inngangstest.
- Forberedte et manuelt, eksperimentelt I²S-testoppsett og en lav testtone som ikke spilles av automatisk.
- Testet GPIO med simulerte pinner og oppdaterte manualen. Fysisk Pi, JAB6, lyd og strømstyring er ikke testet.

## 0.6.0

- Forberedte styring av Home Assistant-lys, grupperte lys og scener, inkludert lysstyrke og farge der enheten støtter det.
- Testet kontrollene og feiltilstander på Windows mot en lokal testserver. Ekte Hue Bridge, Home Assistant og Raspberry Pi er ikke testet.

## 0.5.0

- Forberedte HLS-video via Home Assistant, med stillbilder og senere nytt forsøk ved feil.
- La til lokalt videomellomledd, automatisk valg av tilgjengelig kamera og valgfri sikker nøkkellagring.
- Testet videoforhandling, faktisk Qt-avspilling av en lydløs lokal testvideo, nøkkellager og feilscenarier.
- Ekte Home Assistant, Reolink og Raspberry Pi er fortsatt ikke testet.

## 0.4.0

- Forberedte valgfri Home Assistant Container for senere Raspberry Pi-testing.
- La til asynkron, valgfri kameraoversikt og stillbilder via Home Assistant, med tilgangsnøkkel kun i minnet.
- Testet klient og Qt-visning mot lokal testserver, inkludert tilgangsfeil og gjenoppkobling.
- Ekte Home Assistant, Reolink, direktestrømming og Raspberry Pi er fortsatt ikke verifisert.

## 0.3.0

- Bevarte utgangspunktet i lokal sikkerhetskopi og beholdt eksisterende SQLite-verdier.
- La til simulerte encodere, tilordning, sirkulær navigasjon og innskyving av skjermer.
- La til simulerte smarthjem- og værskjermer, kontekstuell berøring, nettverksfeil og kameratilstand.
- La til simulerte skjerminnstillinger, hviletid, tester og dokumentasjon for videre maskinvarearbeid.
- Ingen fysiske enheter eller nettjenester er integrert.

## 0.2.0

- Added a Windows PySide6/Qt Quick application and SQLite settings.
- Added the supplied startup image and a transparent signature extraction.
- Added seven scalable display modes, simulated controls and a developer panel.
- Added deterministic FFT analysis of generated tones and automated model/UI tests.
- Added Windows screenshots and a repeatable capture script.

## 0.1.0

Initial offline browser visual prototype.
