from reportlab.lib.units import mm


def shopping_flowables(title, sub, P, table, page):
    link = lambda url, label: f'<link href="{url}" color="#8f5a16">{label}</link>'
    return [
        title("Innkjøpsliste - deler og valg"),
        P("Arbeidsliste for Radionette. Kryss av etter hvert som delene faktisk er bestilt eller mottatt. Avklart betyr valgt i prosjektet, ikke nødvendigvis kjøpt. Priser, lager og frakt kan endres."),
        table([
            ["Status", "Del og antall", "Hva du trenger / kontroller"],
            ["Avklart", "Raspberry Pi 5 Model B, 4 GB - 1 stk", "Hovedmaskin for app og planlagt Home Assistant. Kontroller at kortet er mottatt."],
            ["Valgt", "Raspberry Pi 5 Active Cooler - 1 stk", "Offisiell aktiv kjøler. Kobles til Pi 5 sin egen viftekontakt."],
            ["Valgt", "microSD-kort, 64 GB A2 - 1 stk", "Til Raspberry Pi OS, Radionette og Home Assistant. Kontroller at kapasitet og korttype stemmer med det du kjøper."],
            ["Trengs", "USB-C-strømforsyning til Pi 5 - 1 stk", "Anbefalt offisiell Raspberry Pi 27 W / 5,1 V 5 A. Ikke forveksle med JAB6-forsyningen."],
            ["Valgt løsning", "WONDOM JAB6 - 1 stk", "Forsterker. Avklar faktisk modell, revisjon, tilkoblingssett og behov for programmeringsutstyr."],
            ["Avklares", "JAB6 DC-strømforsyning - 1 stk", "Spenningsområde, effekt, ledninger, kontakter og sikring må dimensjoneres mot faktisk kort og høyttalere. Kapittel 13-14."],
            ["Avklares", "Berøringsskjerm - 1 stk", "Mål åpning og dybde i originalkabinettet først. Bekreft Pi 5-kompatibilitet, signal, berøring, strøm og feste."],
            ["Avklares", "Høyttalere og høyttalerkabel", "Antall, elementer, impedans og plass bestemmes etter kabinettmåling og forsterkeroppsett."],
        ], [28*mm, 58*mm, 82*mm]),
        P("Radioen er planlagt uten batteri og lader. Kontroller at strømforsyninger og innbygging er egnede for det ferdige kabinettet.", "WarnR"),
        page(), title("Innkjøpsliste - vribrytere og kabling"),
        table([
            ["Status", "Del og antall", "Hva du trenger / kontroller"],
            ["Kandidat", "Waveshare Rotation Sensor - 5 stk", "Forhåndsmontert encoder med trykk. Kabel og festemutter varierer mellom forhandlere; kontroller pakkens innhold, kabellengde, skaft og plass til originalknappene. Ikke bekreftet bestilt."],
            ["Alternativ", "Bourns PEC11R-4215F-S0024 - 5 stk", "Passiv encoder med trykk. Krever ledningstilkobling, normalt lodding. Velg ett av encoderalternativene, ikke begge."],
            ["Handlekurv", "Geekworm G469 - 1 stk", "40-pinners termineringskort. Selgers bilde viser behov for ekstra GPIO-kontakt sammen med offisiell aktiv kjøler. Ikke bekreftet bestilt."],
            ["Handlekurv", "GPIO-forhøyer, 2 x 20 - 1 stk", "Ekstra høy hunn-til-hann stacking-header. Sjekk pinnelengde, full kontakt og klaring til kjøleren på faktisk Pi og kort."],
            ["Handlekurv", "M2 avstandsstykker - 1 sett", "Handlekurven viser M2, ikke M2,5. M2 kan passe gjennom Pi-hullene med mer klaring; bruk M2-skruer og muttere sammen. Bekreft lengder og G469-festehull."],
            ["Alternativ", "M2,5 avstandsstykker og skruer", "Bruk M2,5 som alternativ dersom hull og lengder passer. Ikke bland M2- og M2,5-gjenger."],
            ["Trengs", "Koblingsklemmer og ledninger", "Fordel 3,3 V til modulene med klemmer beregnet for ledningstykkelsen. GND kan fordeles til separate klemmer. Sjekk lengder, avisolering og strekkavlastning."],
            ["Trengs", "I²S-signalkabel / JAB6-kontakt", "Velg etter faktisk JAB6-revisjon og J6-kontakt. Kontroller BCLK, LRCLK, data, GND, logikknivå og kabelens orientering."],
        ], [28*mm, 58*mm, 82*mm]),
        P("Waveshare-modulene forsynes med Pi 3,3 V, ikke 5 V. G469 gir tilgang til samme GPIO-pinner, ikke ekstra innganger. Bourns-koblingen i kapittel 4 gjelder passive encodere; den er ikke en ferdig koblingsoppskrift for Waveshare-modulen. Programvare og trykkfunksjon må verifiseres på faktisk modul.", "WarnR"),
        page(), title("Innkjøpsliste - smarthjem og oppstart"),
        table([
            ["Status", "Del og antall", "Hva du trenger / kontroller"],
            ["Finnes", "Philips Hue Bridge", "Bruk eksisterende bridge og behold telefonstyringen. Ingen ny bridge trengs for planlagt oppsett."],
            ["Planlagt", "SMLight SLZB-06M - 1 stk", "Zigbee-koordinator, med passende strøm / nettverkstilgang og antenne. Antennen ønskes inne i kabinettet; test rekkevidde der den skal stå."],
            ["Eksisterende / bestilt", "Zaptec-lader, Sense HAN og målermodul", "Behold lastbalansering. Kontroller måler og HAN-modul ved levering. Ekstra HAN-leser eller splitter er ikke bekreftet kompatibel; vent med videre kjøp."],
            ["Valgfritt", "Reolink-kamera og nettverk", "Bruk eksisterende kompatibelt kamera. Strøm, nettverk og livevisning avhenger av faktisk modell og må testes."],
            ["Til oppstart", "PC, microSD-kortleser, tastatur og mus", "Bruk eksisterende utstyr hvis tilgjengelig. Raspberry Pi Imager og skjerm for første oppsett."],
            ["Etter behov", "Skjermkabler, nettverkskabel og fester", "Micro-HDMI / DSI / USB og strømtilkobling avhenger av skjermen. Velg braketter og avstandsstykker etter oppmåling."],
        ], [28*mm, 58*mm, 82*mm]),
        sub("Lenker til valgte produkter og dokumentasjon"),
        P(link("https://www.joom.com/nb/products/6b09c884753cf40175fb36e9?variant_id=6b09c884753cf4c075fb36eb", "G469 på Joom") + " · " + link("https://www.joom.com/nb/products/6b100c1496ce1a019c345b27", "GPIO-forhøyer på Joom") + " · " + link("https://wiki.geekworm.com/G469", "Geekworm G469") + ".", "SmallR"),
        P(link("https://www.waveshare.com/wiki/Rotation_Sensor", "Waveshare Rotation Sensor") + " · " + link("https://files.waveshare.com/upload/2/25/Rotation-Sensor-Schematic.pdf", "koblingsskjema") + " · " + link("https://www.bourns.com/docs/product-datasheets/pec11r.pdf", "Bourns datablad") + ".", "SmallR"),
        P(link("https://www.raspberrypi.com/products/27w-power-supply/", "Raspberry Pi 27 W strømforsyning") + " · " + link("https://www.home-assistant.io/installation/", "Home Assistant installasjon") + ".", "SmallR"),
        P("Ingen av de aktuelle Pi-, GPIO-, JAB6- eller smarthjemkombinasjonene er bekreftet ved fysisk test i prosjektet. Ta vare på kvitteringer og mål de faktiske delene før endelig montering.", "WarnR"),
        page(),
    ]
