"""Clear, sourced product references and logical wiring figures for the manual."""
from pathlib import Path
import json
from reportlab.graphics.shapes import Drawing, Rect, Circle, Line, String
from reportlab.lib import colors
from reportlab.lib.units import mm
from reportlab.platypus import Image, Table, TableStyle, Spacer

ROOT = Path(__file__).resolve().parent.parent
HW = ROOT / 'docs' / 'images' / 'hardware'
INK = colors.HexColor('#29221d')
GOLD = colors.HexColor('#a16a24')
PAPER = colors.HexColor('#f8f4ed')
GREEN = colors.HexColor('#23685f')
COLORS = [colors.HexColor(c) for c in ('#a35d1a','#276879','#79528c','#8b4851','#444b51')]


def source(url, text):
    return f'<link href="{url}" color="#875919">{text}</link>'


def photo_card(file, caption, detail, url, P):
    img = Image(str(HW / file), width=74*mm, height=51*mm, kind='proportional')
    img.hAlign = 'CENTER'
    return [img, Spacer(1, 2*mm), P(caption, 'PhotoTitleR'), P(detail, 'SmallR'), P(source(url, 'Bildekilde og produktinformasjon'), 'SmallR')]


def hardware_pages(title, P, page):
    tiles = [
        photo_card('raspberry_pi_5.webp', '01  Raspberry Pi 5', 'Planlagt hovedmaskin. Produktbilde fra Raspberry Pi.', 'https://www.raspberrypi.com/products/raspberry-pi-5/', P),
        photo_card('waveshare.webp', '02  Waveshare 9533', 'Rotasjonsenkoder med trykknapp og kabel. Produktfoto fra MrSmart.', 'https://mrsmart.no/waveshare-rotasjonsenkodermodul-trykknapp-20-trinn-id1671', P),
        photo_card('g469.jpg', '03  Geekworm G469', 'Koblingsbrett, vist i blå versjon. Produktfoto fra Geekworm.', 'https://wiki.geekworm.com/G469', P),
        photo_card('jab6.jpg', '04  WONDOM JAB6', 'Planlagt forsterker AA-JA33288. Produktbilde fra Audiophonics.', 'https://www.audiophonics.fr/en/amplifier-boards/wondom-aa-ja33288-jab6-p-22461.html', P),
    ]
    grid = Table([[tiles[0],tiles[1]],[tiles[2],tiles[3]]], colWidths=[84*mm,84*mm], hAlign='LEFT')
    grid.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BACKGROUND',(0,0),(-1,-1),colors.white),('BOX',(0,0),(-1,-1),.55,colors.HexColor('#ded3c3')),('INNERGRID',(0,0),(-1,-1),.55,colors.HexColor('#ded3c3')),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
    image_cooler = Image(str(HW / 'g469_kjoler.jpg'), width=151*mm, height=151*mm, kind='proportional')
    return [
        title('Bli kjent med utstyret'),
        P('Dette er bilder av de aktuelle produktene, ikke fotografier av en ferdig montert radio. Utførelse og kortrevisjon kan variere.'),
        grid,
        P('Utstyret er ikke fysisk testet sammen. Følg alltid merkingen og dokumentasjonen for delene som faktisk leveres.', 'WarnR'),
        page(),
        title('Slik monteres G469 med kjøler'),
        P('Produsentens sammenligning viser G469 direkte på Pi til venstre og Pi 5 med offisiell aktiv kjøler og ekstra GPIO-forhøyer til høyre.'),
        image_cooler,
        P('Produktillustrasjon: Geekworm. Bildet viser montering på modellnivå, ikke ditt faktiske eksemplar. Se ', 'SmallR') ,
        P(source('https://wiki.geekworm.com/G469','Geekworms G469-veiledning og versjoner') + '. Verifiser orientering, avstand, kontakt og viftefritt rom på ditt kort.', 'SmallR'),
        P('Koble fra strøm under montering. Den ekstra GPIO-forhøyeren følger ikke med G469 ifølge illustrasjonen.', 'WarnR'),
        page(),
    ]


def dot(d,x,y,col):
    d.add(Circle(x,y,3,strokeColor=col,fillColor=colors.white,strokeWidth=1.2))


def single_encoder_diagram(config):
    """Named-function diagram. No physical G469 or cable-colour mapping is claimed."""
    d = Drawing(475, 272)
    d.add(Rect(3,5,469,260,rx=9,ry=9,strokeColor=colors.HexColor('#ded4c4'),fillColor=colors.white))
    d.add(String(19,245,'ENKODER 1',fontName='ArialBold',fontSize=10,fillColor=INK))
    d.add(String(308,245,'G469 / RASPBERRY PI',fontName='ArialBold',fontSize=10,fillColor=INK))
    d.add(Rect(18,37,131,190,rx=5,ry=5,strokeColor=colors.HexColor('#35677d'),fillColor=colors.HexColor('#eaf3f5')))
    d.add(Rect(311,37,145,190,rx=5,ry=5,strokeColor=GREEN,fillColor=colors.HexColor('#edf5f1')))
    lines=[('SIA',f'GPIO {config["pin_a"]} / pinne 11'),('SIB',f'GPIO {config["pin_b"]} / pinne 13'),('SW',f'GPIO {config["button_pin"]} / pinne 15'),('GND','GND / pinne 9'),('VCC','3V3 via fordeler A')]
    for i,(left,right) in enumerate(lines):
        y=201-i*32; c=COLORS[i]
        d.add(String(28,y-3,left,fontName='ArialBold',fontSize=9,fillColor=INK))
        d.add(Line(126,y,332,y,strokeColor=c,strokeWidth=2.2))
        dot(d,126,y,c); dot(d,332,y,c)
        d.add(String(340,y-3,right,fontName='Arial',fontSize=8.5,fillColor=INK))
    d.add(String(20,15,'Fargene skiller signalene i skissen - ikke bruk dem som kabelfasit.',fontName='Arial',fontSize=8,fillColor=INK))
    return d


def all_encoder_diagram(configs):
    """Logical signal connections, independent of physical terminal layout."""
    d = Drawing(475, 348)
    d.add(Rect(3, 5, 469, 338, rx=9, ry=9, strokeColor=colors.HexColor('#ded4c4'), fillColor=colors.white))
    d.add(String(14, 325, 'WAVESHARE', fontName='ArialBold', fontSize=9, fillColor=INK))
    d.add(String(319, 325, 'G469 / PI 5', fontName='ArialBold', fontSize=9, fillColor=INK))
    pins = [(11,13,15,9),(16,18,22,14),(29,31,33,20),(36,37,7,25),(26,24,21,30)]
    names = ['VOLUM', 'BASS / EQ', 'MID / EQ', 'DISKANT', 'SKJERM']
    for i, cfg in enumerate(configs):
        top = 304-i*54
        d.add(Rect(12, top-35, 78, 41, rx=4, ry=4, strokeColor=colors.HexColor('#35677d'), fillColor=colors.HexColor('#eaf3f5')))
        d.add(String(19, top-12, 'ENKODER ' + str(i+1), fontName='ArialBold', fontSize=8, fillColor=INK))
        d.add(String(19, top-25, names[i], fontName='Arial', fontSize=7, fillColor=INK))
        mapping = [('SIA', 'GPIO %s / pinne %s' % (cfg['pin_a'],pins[i][0])), ('SIB', 'GPIO %s / pinne %s' % (cfg['pin_b'],pins[i][1])), ('SW', 'GPIO %s / pinne %s' % (cfg['button_pin'],pins[i][2])), ('GND', 'GND / pinne %s' % pins[i][3]), ('VCC', '3V3 via fordeler ' + ('A' if i<2 else 'B'))]
        for j,(signal,target) in enumerate(mapping):
            y = top-j*8
            d.add(String(103,y-2.4,signal,fontName='ArialBold',fontSize=7,fillColor=INK))
            d.add(Line(135,y,307,y,strokeColor=COLORS[j],strokeWidth=1.25))
            d.add(Circle(307,y,1.7,strokeColor=COLORS[j],fillColor=colors.white))
            d.add(String(317,y-2.4,target,fontName='Arial',fontSize=7.3,fillColor=INK))
    d.add(String(14,16,'Fysiske pinnenummer i teksten. Farger er kun brukt for å skille signalene.',fontName='Arial',fontSize=7.6,fillColor=INK))
    return d


def system_diagram():
    d=Drawing(475,245)
    d.add(Rect(3,5,469,235,rx=9,ry=9,strokeColor=colors.HexColor('#ded4c4'),fillColor=colors.white))
    boxes=[(15,150,104,55,'LYDKILDER','Filer / nettradio'),(147,150,112,55,'RASPBERRY PI 5','Radionette / lyd'),(287,150,77,55,'JAB6','Forsterker'),(389,150,70,55,'HØYTTALERE','Utganger'),(151,39,104,55,'G469','5 enkodere'),(288,39,112,55,'SKJERM','Modell velges')]
    for x,y,w,h,a,b in boxes:
        d.add(Rect(x,y,w,h,rx=5,ry=5,strokeColor=GOLD,fillColor=PAPER))
        d.add(String(x+7,y+32,a,fontName='ArialBold',fontSize=8,fillColor=INK))
        d.add(String(x+7,y+17,b,fontName='Arial',fontSize=7.5,fillColor=INK))
    for x1,y1,x2,y2 in [(119,177,147,177),(259,177,287,177),(364,177,389,177),(203,94,203,150),(259,139,288,94)]:
        d.add(Line(x1,y1,x2,y2,strokeColor=GOLD,strokeWidth=1.7))
    d.add(String(266,184,'I²S',fontName='Arial',fontSize=7,fillColor=INK))
    d.add(String(208,116,'GPIO',fontName='Arial',fontSize=7,fillColor=INK))
    d.add(String(15,18,'Prinsippoversikt: strømforsyninger og alle kabler er ikke vist.',fontName='Arial',fontSize=8,fillColor=INK))
    return d


def complete_one_line_diagram():
    """System-level proposal; lines represent connections, not individual pins."""
    d = Drawing(475, 478)
    d.add(Rect(3, 4, 469, 470, rx=8, ry=8, strokeColor=colors.HexColor('#ded4c4'), fillColor=colors.white))
    power = colors.HexColor('#a16a24')
    signal = colors.HexColor('#23685f')
    network = colors.HexColor('#396a85')
    speaker = colors.HexColor('#75483c')
    def box(x, y, w, h, heading, lines, color=GOLD):
        d.add(Rect(x,y,w,h,rx=4,ry=4,strokeColor=color,fillColor=PAPER,strokeWidth=1))
        d.add(String(x+7,y+h-14,heading,fontName='ArialBold',fontSize=8,fillColor=INK))
        for i, line in enumerate(lines):
            d.add(String(x+7,y+h-27-i*11,line,fontName='Arial',fontSize=7.2,fillColor=INK))
    def wire(points, color, dashed=False):
        for a,b in zip(points, points[1:]):
            d.add(Line(a[0],a[1],b[0],b[1],strokeColor=color,strokeWidth=1.6,
                       strokeDashArray=[4,3] if dashed else None))
    box(181,440,113,28,'230 V~ NETT',[],power)
    wire([(238,440),(238,426),(85,426),(85,417)],power)
    wire([(238,426),(388,426),(388,417)],power)
    wire([(238,426),(238,417)],power,True)
    box(14,382,145,35,'PI-FORSYNING',['5,1 V USB-C / 27 W'],power)
    box(174,382,129,35,'SKJERMSTRØM',['Egen, hvis skjermen krever'],power)
    box(316,382,143,35,'JAB6-FORSYNING',['32-48 V DC, dimensjoneres'],power)
    wire([(86,382),(86,338)],power)
    wire([(238,382),(238,338)],power,True)
    wire([(388,382),(388,338)],power)
    d.add(String(35,355,'USB-C',fontName='Arial',fontSize=7,fillColor=power))
    d.add(String(320,355,'DC til J21',fontName='Arial',fontSize=7,fillColor=power))
    box(14,286,145,52,'RASPBERRY PI 5',['Radionette + Home Assistant','Aktiv kjøler til Pi-viftekontakt'],signal)
    box(174,286,129,52,'BERØRINGSSKJERM',['HDMI + USB for berøring','Tilkobling avhenger av modell'],signal)
    box(316,286,143,52,'WONDOM JAB6',['I²S inn J6 / DSP','Forsterker, kanaler velges'],speaker)
    wire([(159,312),(174,312)],signal)
    d.add(String(160,322,'S1',fontName='ArialBold',fontSize=7,fillColor=signal))
    wire([(145,286),(145,265),(305,265),(305,312),(316,312)],signal)
    d.add(String(166,268,'S2  I²S: BCLK / LRCLK / DATA / GND',fontName='Arial',fontSize=7,fillColor=signal))
    box(14,185,145,48,'G469 KOBLINGSBRETT',['GPIO, 3,3 V og GND','Pinnefordeling: se eget skjema'],signal)
    wire([(60,286),(60,233)],signal)
    d.add(String(65,247,'S3  GPIO + 3,3 V / GND',fontName='Arial',fontSize=7,fillColor=signal))
    box(14,91,145,46,'5 × WAVESHARE 9533',['Hver: SIA, SIB, SW, VCC, GND'],signal)
    wire([(86,185),(86,137)],signal)
    d.add(String(91,157,'5 separate tilkoblinger',fontName='Arial',fontSize=6.8,fillColor=signal))
    box(316,185,143,48,'HØYTTALERE',['L / R / eventuell bass','Eget lederpar per utgang'],speaker)
    wire([(388,286),(388,233)],speaker)
    d.add(String(365,247,'S4  Høyttalerutganger',fontName='Arial',fontSize=7,fillColor=speaker))
    box(174,185,129,48,'FORSTERKER-HVILE',['Mulig styring senere','Ikke fysisk tilkoblet'],colors.HexColor('#9a8d7d'))
    box(174,91,129,46,'HJEMMETS NETTVERK',['Ruter / Wi-Fi eller Ethernet'],network)
    box(316,91,143,46,'SMARTHJEM',['SMLight / Hue / kamera m.m.','Egne forsyninger etter utstyr'],network)
    wire([(159,296),(166,296),(166,114),(174,114)],network,True)
    wire([(303,114),(316,114)],network,True)
    d.add(String(177,148,'LAN / Wi-Fi',fontName='Arial',fontSize=7,fillColor=network))
    d.add(String(15,56,'Gull: strøm   Grønn: styring / digital lyd   Brun: høyttaler   Blå stiplet: nettverk',fontName='Arial',fontSize=7.4,fillColor=INK))
    d.add(String(15,40,'Stiplet gull: valgfri skjermforsyning. Linjekryss uten koblingspunkt er ikke forbundet.',fontName='Arial',fontSize=7.2,fillColor=INK))
    d.add(String(15,24,'Prinsippskjema: hver linje kan representere flere ledere. Ingen batteri eller lading.',fontName='ArialBold',fontSize=7.3,fillColor=INK))
    return d


def audio_diagram():
    d=Drawing(475,247)
    d.add(Rect(3,5,469,235,rx=9,ry=9,strokeColor=colors.HexColor('#ded4c4'),fillColor=colors.white))
    d.add(Rect(17,44,135,165,rx=5,ry=5,strokeColor=GREEN,fillColor=colors.HexColor('#edf5f1')))
    d.add(Rect(315,44,143,165,rx=5,ry=5,strokeColor=GOLD,fillColor=PAPER))
    d.add(String(25,216,'PI 5 / G469',fontName='ArialBold',fontSize=9,fillColor=INK))
    d.add(String(323,216,'JAB6 - I²S INNGANG',fontName='ArialBold',fontSize=9,fillColor=INK))
    for i,(left,right) in enumerate((('GPIO18 / 12','BCLK'),('GPIO19 / 35','LRCLK'),('GPIO21 / 40','DATA INN'),('GND / 6','GND'))):
        y=182-i*34; c=COLORS[i]; d.add(String(25,y-3,left,fontName='Arial',fontSize=8.5,fillColor=INK)); d.add(Line(139,y,328,y,strokeColor=c,strokeWidth=2.2)); dot(d,139,y,c);dot(d,328,y,c);d.add(String(338,y-3,right,fontName='ArialBold',fontSize=8.5,fillColor=INK))
    d.add(String(19,15,'GPIO / fysisk pinne. Figuren viser signaler, ikke kontaktens pinneplassering.',fontName='Arial',fontSize=7.8,fillColor=INK))
    return d


def wiring_pages(title, sub, P, page):
    configs=json.loads((ROOT / 'config' / 'encoders.pi5.example.json').read_text(encoding='utf-8'))['encoders']
    return [
        title('Kobling 01 - én Waveshare til G469'),
        P('Begynn med volumenkoderen. Følg signalnavnene på kortene og tabellen på neste side; skissen er ikke en fysisk tegning av kontaktene.'),
        single_encoder_diagram(configs[0]),
        sub('Slik leser du tegningen'),
        P('Venstre side viser navnene på Waveshare-modulen. Høyre side viser GPIO-nummer og fysisk Raspberry Pi-pinne som føres ut til G469. VCC kobles til 3,3 V via fordeler A, ikke til 5 V.'),
        P('Strøm frakoblet: verifiser pinne 1, korrekt G469-retning og alle merkene før du kobler. Ledningsfargene på den faktiske kabelen er ikke fastsatt i tegningen.', 'WarnR'),
        P('Når én modul er prøvd, kobles de andre etter oversikten «G469 - alle fem Waveshare-enkoderne». Test av dreiing og trykk beskrives i GPIO-testen.'),
        page(),
        title('Kobling 01b - alle fem enkoderne'),
        P('Hver linje er én elektrisk forbindelse. GPIO-numrene er BCM-nummer; pinnenummeret er den fysiske plasseringen på Raspberry Pi-kontakten.'),
        all_encoder_diagram(configs),
        P('Fordeler A kobles til 3V3 på fysisk pinne 1 og forsyner enkoder 1 og 2. Fordeler B kobles til 3V3 på fysisk pinne 17 og forsyner enkoder 3, 4 og 5. Bruk egnede separate koblingspunkter.'),
        P('Skissen viser ikke fysisk klemmenes rekkefølge, kabelens farger eller et ferdig montert kort. Verifiser signalmerkene og pinnene med strømmen frakoblet.', 'WarnR'),
        page(),
        title('Kobling 02 - lyd og strøm'),
        P('Lydforbindelsen er planlagt med I²S fra Pi til JAB6. Forsterkeren og Raspberry Pi har hver sin passende strømforsyning.'),
        audio_diagram(),
        sub('Kontroller på JAB6 før du kobler'),
        P('Identifiser J6 og de faktiske BCLK-, LRCLK-, DATA- og GND-signalene i dokumentasjonen for kortets revisjon. Pi leverer klokkene i den foreslåtte konfigurasjonen. J6 +5 V og MCLK brukes ikke i dette forslaget.'),
        P('Denne figuren viser bare signalprinsipp. Kontaktens pinneplassering, I²S-format, kortrevisjon og signalnivåer må verifiseres før tilkobling. Pi til JAB6 er ikke testet fysisk.', 'WarnR'),
        P('Strøm til Pi går via USB-C. JAB6 har separat DC-forsyning til J21; skjermens forsyning avhenger av valgt modell. Ingen batteri eller ladeelektronikk er planlagt. Se kapitlene om strøm og testing for oppstart.'),
        page(),
    ]
from reportlab.platypus import Flowable
from reportlab.lib.utils import ImageReader


class ManualCover(Flowable):
    """Print-friendly cover featuring the user's reference image."""
    def __init__(self):
        Flowable.__init__(self)
        self.width, self.height = 168*mm, 240*mm

    def draw(self):
        c = self.canv
        w, h = self.width, self.height
        c.setFillColor(colors.HexColor('#171512'))
        c.roundRect(0, h-62*mm, w, 62*mm, 4*mm, fill=1, stroke=0)
        c.setFillColor(colors.HexColor('#e5b65f'))
        c.setFont('ArialBold', 9)
        c.drawString(9*mm, h-15*mm, 'R A D I O N E T T E   S Y M F O N I   S U P E R   D X')
        c.setStrokeColor(colors.HexColor('#ac7c39'))
        c.line(9*mm, h-20*mm, w-9*mm, h-20*mm)
        c.setFillColor(colors.white)
        c.setFont('ArialBold', 23)
        c.drawString(9*mm, h-36*mm, 'Installasjon og tilkobling')
        c.setFont('Arial', 11)
        c.drawString(9*mm, h-47*mm, 'En praktisk veiledning for bygging og testing')
        c.setFillColor(colors.HexColor('#efe8dc'))
        c.roundRect(0, 65*mm, w, 105*mm, 3*mm, fill=1, stroke=0)
        c.drawImage(ImageReader(str(HW / 'radionette_referanse.png')), 3*mm, 68*mm,
                    width=w-6*mm, height=99*mm, preserveAspectRatio=True,
                    anchor='c', mask='auto')
        c.setFillColor(colors.HexColor('#51463c'))
        c.setFont('Arial', 8)
        c.drawString(2*mm, 59*mm, 'Referansebilde av radiokabinett delt i prosjektet. Ferdig innmat er ikke vist.')
        c.setFillColor(colors.HexColor('#a16a24'))
        c.setFont('ArialBold', 10)
        c.drawString(2*mm, 45*mm, 'RASPBERRY PI 5  /  WAVESHARE  /  G469  /  JAB6')
        c.setFillColor(colors.HexColor('#51463c'))
        c.setFont('Arial', 9)
        c.drawString(2*mm, 35*mm, 'Rebuilt by Robert Andreassen  |  Arbeidsmanual 0.24')
        c.drawString(2*mm, 28*mm, 'Modellbilder og prinsippskjemaer er merket ved hver figur.')
