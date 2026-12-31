"""Manual pages for the planned five-encoder G469 setup."""
import json
from pathlib import Path
from reportlab.graphics.shapes import Drawing, Rect, String, Line
from reportlab.lib import colors
from reportlab.lib.units import mm

ROOT = Path(__file__).resolve().parent.parent
PHYSICAL = {4:7, 5:29, 6:31, 7:26, 8:24, 9:21, 13:33, 16:36, 17:11,
            22:15, 23:16, 24:18, 25:22, 26:37, 27:13}
LABEL = {7:"CE1", 8:"CE0", 9:"MISO"}
GROUNDS = (9, 14, 20, 25, 30)


def diagram(configs):
    """Functional map, not a physical G469 layout."""
    d = Drawing(475, 235)
    gold = colors.HexColor('#a96e20')
    dark = colors.HexColor('#2c211b')
    background = colors.HexColor('#f7f1e7')
    d.add(String(6, 219, 'SIGNALER: HVER ENKODER TIL SINE EGNE G469-KLEMMER', fontName='ArialBold', fontSize=8, fillColor=dark))
    for n, c in enumerate(configs):
        x = 3 + n * 94
        d.add(Rect(x, 103, 88, 105, rx=4, ry=4, fillColor=background, strokeColor=gold, strokeWidth=0.8))
        d.add(String(x+6, 192, f'ENKODER {c["id"]}', fontName='ArialBold', fontSize=8, fillColor=dark))
        for j, (signal, key) in enumerate((('SIA','pin_a'), ('SIB','pin_b'), ('SW','button_pin'))):
            pin = c[key]
            dest = LABEL.get(pin, str(pin))
            d.add(String(x+6, 173-j*17, f'{signal}  >  {dest}', fontName='Arial', fontSize=8, fillColor=dark))
        d.add(String(x+6, 118, f'GND > GND ({GROUNDS[n]})', fontName='Arial', fontSize=7, fillColor=dark))
        d.add(Line(x+44, 102, x+44, 91, strokeColor=gold, strokeWidth=0.8))
        d.add(String(x+21, 79, 'VCC', fontName='ArialBold', fontSize=7, fillColor=dark))
    d.add(String(6, 55, '3V3 pinne 1 > fordeler A > VCC 1 og 2', fontName='Arial', fontSize=8, fillColor=dark))
    d.add(String(6, 39, '3V3 pinne 17 > fordeler B > VCC 3, 4 og 5', fontName='Arial', fontSize=8, fillColor=dark))
    d.add(String(6, 19, 'Tall i parentes ved GND = fysisk GPIO-pinne, ikke GND-nummer.', fontName='Arial', fontSize=7.5, fillColor=dark))
    return d


def g469_flowables(title, sub, P, table, page):
    configs = json.loads((ROOT / 'config' / 'encoders.pi5.example.json').read_text(encoding='utf-8'))['encoders']
    names = ['1 Volum', '2 Bass / EQ-bånd', '3 Mellomtone / EQ-nivå', '4 Diskant', '5 Skjerm']
    rows = [['Enkoder', 'SIA til G469', 'SIB til G469', 'SW til G469', 'GND fysisk']]
    for c, name, gnd in zip(configs, names, GROUNDS):
        def target(key):
            pin = c[key]
            label = LABEL.get(pin, str(pin))
            return f'{label} / {pin} ({PHYSICAL[pin]})' if pin in LABEL else f'{pin} ({PHYSICAL[pin]})'
        rows.append([name, target('pin_a'), target('pin_b'), target('button_pin'), f'GND ({gnd})'])
    return [
        page(), title('G469 - alle fem Waveshare-enkoderne'),
        P('Prinsippskjema: G469 sitter på Pi 5 sin 40-pinners GPIO-kontakt. Illustrasjonen viser sammenhengene, ikke nøyaktig fysisk plassering eller ledningsfarger. Forhøyeren er planlagt brukt med aktiv kjøler; kontroller faktisk passform og at alle 40 kontakter sitter ordentlig.'),
        diagram(configs),
        P('3V3-fordeler A og B er separate koblingsklemmer. Koble én leder fra riktig G469 3V3-klemme til hver fordeler og derfra videre til modulenes VCC. Alle GND-klemmer er felles jord. Én GND-klemme per modul er valgt i eksemplet; behold GND på fysisk pinne 6 til planlagt I²S.', 'SmallR'),
        sub('Eksakt klemmeplan - GPIO (fysisk pinne)'),
        table(rows, [42*mm, 31*mm, 31*mm, 31*mm, 33*mm]),
        P('Eksempel: CE1 / 7 (26) betyr klemmen som kan være merket CE1, GPIO 7, på fysisk pinne 26. CE0 = GPIO 8 og MISO = GPIO 9. En GND-klemme er identifisert ved fysisk pinne fordi flere klemmer har samme GND-merking.', 'SmallR'),
        P('Følg merkingen på faktisk G469 og verifiser pinne 1 med produsentens tegning. Blå og lilla versjon har ulike monteringsanvisninger. Ikke koble etter bilder eller farger alene. G469 beskytter ikke mot 5 V, kortslutning eller feilkobling.', 'WarnR'),
        page(), title('G469 - montering og ledning for ledning'),
        sub('1. Monter uten strøm'),
        P('Slå av Pi og trekk ut USB-C-strømmen. Monter den offisielle kjøleren, deretter 2 x 20-forhøyeren og G469. Kontroller at pinnene er rette, ingen er forskjøvet én rad, og at kjøler eller vifte ikke berøres. Identifiser pinne 1 på Pi og G469 og kontroller etiketten mot riktig kortrevisjon før all kabling.'),
        P('Bruk avstandsstykker kun der hullene faktisk passer og mål den ferdig sammenkoblede høyden først. M2-deler i handlekurven krever M2-skruer; de har klaring i Pi-hullene. Ikke bruk skruer for å trekke et skjevt kort på plass.'),
        sub('2. Fordel 3,3 V og GND'),
        P('Fra G469-klemmen for 3V3/fysisk 1: én leder til fordeler A, og to ledere videre til VCC på modul 1 og 2. Fra 3V3/fysisk 17: én leder til fordeler B, og tre videre til VCC på modul 3, 4 og 5. Velg kontakter som godtar den faktiske tynne lederen; ikke klem flere ledere i én skruklemme uten at klemmen er beregnet for det.'),
        P('Koble GND på modul 1-5 til G469s GND-klemmer som svarer til fysiske pinner 9, 14, 20, 25 og 30. Verifiser fysisk pinne mot merkingen. Jord til I²S er planlagt på fysisk pinne 6. Sjekk at hver ledning sitter mekanisk godt og at ingen kordeller står utenfor.'),
        sub('3. Koble hvert signal'),
        P('Koble SIA, SIB og SW fra hver modul etter tabellen på forrige side. Ledningene som følger med Waveshare har hunnkontakter; undersøk om de passer på G469s åpne pinnelist eller om den ene enden må tilpasses til skruklemme. Ikke klipp før nødvendige ledningslengder og kontakter er kontrollert.'),
        P('Dersom kablene må forlenges, bruk dimensjonerte skjøtekontakter, isoler hver leder og gi strekkavlastning. Kontroller kontinuitet og at naboledere ikke kortsluttes med strømmen frakoblet. Kontroller 3V3, GND og alle signaler før tilkobling av strøm.'),
        P('Test én modul først med GPIO-testen på de følgende sidene, deretter de andre fire. Koble fra strøm før hver ny modul. Fysisk montering, kontaktplassering, GPIO og I²S er ennå ikke verifisert på prosjektets Pi 5.', 'WarnR'),
        P('Kilder: <link href="https://wiki.geekworm.com/G469" color="#8f5a16">Geekworm G469 og versjoner</link> · <link href="https://www.raspberrypi.com/documentation/computers/raspberry-pi.html" color="#8f5a16">Raspberry Pi GPIO</link> · <link href="https://www.waveshare.com/wiki/Rotation_Sensor" color="#8f5a16">Waveshare Rotation Sensor</link>.', 'SmallR'),
    ]
