# Radiohvile, oppstart og strøm

## Bruk

Med standardoppsettet: **hold høyre vriknapp (nummer 5) inne** for å sette radioen i hvile. I Windows kan du trykke **F8**, eller åpne F12 og velge **Sett radio i hvile**.

Radionette stopper lokal lyd eller nettradio og lukker lydstrømmen. Valgt lokal kilde beholdes, men den starter ikke automatisk når radioen vekkes. Spotify Soloists dokumenterte grensesnitt har ingen egen `stop`-kommando: Radionette sender `pause` og deretter `deactivate` for å gi fra seg aktiv enhet. Dette er klargjort i programmet, men ikke testet med faktisk Spotify-konto eller Raspberry Pi.

Berør skjermen, trykk en tast, eller trykk/vri en av encoderne for å vekke radioen. Den første handlingen brukes bare til oppvåkning. Det gjelder også en kommando fra Radionettes fjernkontroll; statusavlesning vekker ikke radioen. Oppstartsbildet vises på nytt, deretter klokken. Er klokkesiden uttrykkelig slått av, brukes første aktiverte skjerm. Den lokale lydkilden kan startes på nytt med et nytt trykk på venstre vriknapp/mellomrom; ingenting startes automatisk.

På equalizerskjermen brukes nå **langt trykk på knapp 4** til å slå de ti EQ-båndene på/av. Langt trykk på knapp 5 setter også der radioen i hvile. Egendefinerte encoderbindinger beholdes og kan oppføre seg annerledes; i F12 kan `screen_sleep` tildeles et trykk. Den gamle standardfordelingen oppdateres automatisk.

## Hva er faktisk slått av?

I denne versjonen tegner appen et helt svart bilde. **Det er ikke bekreftet at skjermens baklys eller strøm slås av.** Raspberry Pi, Radionette-prosessen og en allerede kjørende Home Assistant fortsetter i bakgrunnen. Dette er ikke en full nedstenging av Pi-en.

Programvaren simulerer ønsket forsterker på ved avspilling, av etter 10 minutter uten avspilling og umiddelbar hvile når radioen slås av. Det finnes ennå ingen aktiv driver som setter JAB6 fysisk i standby eller bryter strømmen til forsterkeren. Automatisk forsterkerstyring må kontrolleres mot den faktiske JAB6-revisjonen, strømoppsettet og et egnet elektrisk grensesnitt før bruk. Ikke koble GPIO direkte til ukjente pinner eller spenninger. En fremtidig skjermdriver må også bekreftes for den skjermen som velges.

## Pi i kontinuerlig drift

Raspberry Pi 5 kan stå på for Home Assistant når strømforsyning, aktiv kjøler, lufting og strømopplegg er egnet. Raspberry Pi anbefaler en god 5 V / 5 A USB-C-forsyning. Test temperatur og stabilitet i det ferdige kabinettet. [Raspberry Pi 5](https://www.raspberrypi.com/products/raspberry-pi-5/) · [Active Cooler](https://www.raspberrypi.com/products/active-cooler/)

Home Assistant lagrer som standard historikk til disk, selv om du ikke lagrer musikk lokalt. [Home Assistant Recorder](https://www.home-assistant.io/integrations/recorder/) forklarer belastning på SD-kort og muligheter for å begrense historikken. Ta sikkerhetskopier og bruk kontrollert avslutning før strømmen kobles fra. Fysisk kontinuerlig drift er ikke testet på prosjektets Pi.

Eksempel på strømforbruk, ikke en måling av radioen: et gjennomsnitt på 5 W hele døgnet tilsvarer omtrent 43,8 kWh i året. Målt effekt og strømpris avgjør faktisk kostnad.

Se også [JAB6: forberedt automatisk styring](JAB6_STYRING.md) for kilder, begrensninger og hva som må kontrolleres før tilkobling.
