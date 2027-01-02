"""Generate the Radionette installation manual (requires reportlab and Pillow)."""
from pathlib import Path
import re
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "pdf" / "Radionette_installasjon_og_tilkobling_v33.pdf"
OUT.parent.mkdir(parents=True, exist_ok=True)
pdfmetrics.registerFont(TTFont("Arial", "C:/Windows/Fonts/arial.ttf"))
pdfmetrics.registerFont(TTFont("ArialBold", "C:/Windows/Fonts/arialbd.ttf"))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="ArialBold")
gold = colors.HexColor("#a96e20")
dark = colors.HexColor("#2c211b")
light = colors.HexColor("#f7f1e7")
styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="TitleR", fontName="ArialBold", fontSize=23, leading=28, textColor=dark, spaceAfter=8))
styles.add(ParagraphStyle(name="SubtitleR", fontName="Arial", fontSize=12, leading=17, textColor=gold, spaceAfter=12))
styles.add(ParagraphStyle(name="HeadingR", fontName="ArialBold", fontSize=16.5, leading=21, textColor=dark, backColor=colors.HexColor("#f8f3ea"), borderPadding=5, spaceAfter=10))
styles.add(ParagraphStyle(name="SubR", fontName="ArialBold", fontSize=11, leading=15, textColor=gold, spaceBefore=10, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="BodyR", fontName="Arial", fontSize=10.3, leading=15, textColor=dark, spaceAfter=8))
styles.add(ParagraphStyle(name="SmallR", fontName="Arial", fontSize=8.8, leading=12, textColor=dark, spaceAfter=4))
styles.add(ParagraphStyle(name="PhotoTitleR", fontName="ArialBold", fontSize=10.3, leading=13, textColor=dark, spaceAfter=3))
styles.add(ParagraphStyle(name="TableHeadR", fontName="ArialBold", fontSize=8.8, leading=12, textColor=colors.white, spaceAfter=0))
styles.add(ParagraphStyle(name="CodeR", fontName="Courier", fontSize=8, leading=11, textColor=dark, backColor=light, borderPadding=6, spaceAfter=7))
styles.add(ParagraphStyle(name="CodeInstallR", fontName="Courier", fontSize=9, leading=12, textColor=dark, backColor=light, borderPadding=6, spaceAfter=7))
styles.add(ParagraphStyle(name="WarnR", fontName="ArialBold", fontSize=9, leading=13, textColor=colors.HexColor("#713b20"), backColor=light, borderPadding=8, spaceBefore=10, spaceAfter=10))

def P(s, style="BodyR"):
    return Paragraph(s, styles[style])
def title(s):
    heading = P(s, "HeadingR")
    heading._toc_entry = True
    return heading
def sub(s): return P(s, "SubR")
def bullet(s): return P("- " + s)
def step(n, s): return P(f"<b>{n}.</b> {s}")
def code(s): return P(s.replace("\n", "<br/>"), "CodeR")
def install_code(s): return P(s.replace("\n", "<br/>"), "CodeInstallR")
def page(): return PageBreak()
def table(rows, widths):
    data = [[P(str(c), "TableHeadR" if i == 0 else "SmallR") for c in row] for i, row in enumerate(rows)]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#332a22")), ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, light]), ("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6), ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4), ("LINEBELOW", (0,0), (-1,0), .7, gold)]))
    return t

from visual_manual import ManualCover, hardware_pages, wiring_pages, system_diagram, complete_one_line_diagram

story = [ManualCover(), page()]

toc = TableOfContents()
toc.levelStyles = [ParagraphStyle(name="ContentsEntry", fontName="Arial", fontSize=9.4, leading=12.5, leftIndent=3*mm, firstLineIndent=-3*mm, textColor=dark, spaceBefore=0)]
toc.tableStyle = [("LEFTPADDING", (0,0), (-1,-1), 0), ("RIGHTPADDING", (0,0), (-1,-1), 0), ("TOPPADDING", (0,0), (-1,-1), .3), ("BOTTOMPADDING", (0,0), (-1,-1), .3)]
toc.dotsMinLevel = 0
story += [P("Innhold", "TitleR"), P("Utvalgte kapitler: trykk på en linje for å åpne siden. Alle kapitler finnes også i PDF-leserens bokmerker.", "SmallR"), Spacer(1, 4*mm), toc, page()]
intro_insertion = len(story)

story += [
    title("Enlinjeskjema - hele radioen"),
    P("Samlet forslag fra nettstrøm til høyttalere, vriknapper, skjerm og smarthjem. En linje kan stå for flere ledere. Kabling, kortrevisjon og dimensjonering må kontrolleres mot faktisk utstyr."),
    complete_one_line_diagram(),
    P("S1: Skjermkabel og berørings-USB avhenger av valgt modell. S2: I²S til J6 med signaljord; Pi og JAB6 får separate strømforsyninger. S3: G469 fordeler 3,3 V, GND og GPIO til fem encodere. S4: Hver høyttaler kobles til riktig utgang med eget lederpar etter valgt JAB6-modus.", "SmallR"),
    P("Skjemaet er et prinsippforslag, ikke et ferdig verifisert koblingsskjema. Ikke koble høyttalerminus til jord eller sammen uten at JAB6-dokumentasjonen for valgt modus uttrykkelig tillater det. Kontaktretning, sikring, dimensjonering og nettspenningsdelen må gjennomgås før montering.", "WarnR"),
    P('Detaljer: «Kobling 01b» for enkodere, «Kobling 02» og kapittel 5a for I²S, kapittel 13-14 for strøm. Se <link href="https://www.raspberrypi.com/products/27w-power-supply/" color="#8f5a16">Pi-forsyning</link> og <link href="https://www.audiophonics.fr/en/amplifier-boards/wondom-aa-ja33288-jab6-p-22461.html" color="#8f5a16">JAB6 spesifikasjoner</link>.', "SmallR"),
    page(),
]

story += hardware_pages(title, P, page)
story += wiring_pages(title, sub, P, page)

from shopping_manual import shopping_flowables
story += shopping_flowables(title, sub, P, table, page)

from waveshare_manual import waveshare_flowables
story += waveshare_flowables(title, sub, P, table, page, code)

from pc_pi_manual import pdf_flowables
story += pdf_flowables(title, P, page, install_code)

story += [
    title("Start her - veien fra idé til ferdig radio"),
    P("Denne manualen følger prosjektet fra Windows-prototypen til den planlagte radioen. Bruk oversiktene først, og gå deretter til kapitlet for delen du arbeider med."),
    table([
        ["Når", "Dette gjør du", "Hvor i manualen"],
        ["Nå", "Bli kjent med skjermene og prøv appen på Windows.", "Bruk radioen / kapittel 2"],
        ["Når kabinettet åpnes", "Mål skjermåpning, dybde og festepunkter. Velg skjerm og høyttalere etter faktiske mål.", "Kabinettoversikt / kapittel 3"],
        ["Når Raspberry Pi kommer", "Installer systemet og test skjerm og lyd før mer maskinvare kobles til.", "Installasjon 01-11 / 24d"],
        ["Før endelig sammenkobling", "Kontroller strøm, GPIO, JAB6, høyttalere og kontaktretning mot faktisk utstyr.", "Kobling 01b / 5a / 13-14"],
        ["Etter installasjon", "Koble til Home Assistant, Hue og Zigbee én enhet av gangen og dokumenter resultatet.", "Kapittel 7, 8 og 19"]
    ], [34*mm, 91*mm, 43*mm]),
    sub("Hva er sikkert, og hva er fortsatt et forslag?"),
    P("Windows-appen er testet med lokale testfiler og testtjenester. Raspberry Pi 5, fysiske vribrytere, JAB6, SMLight, Hue, kamera og faktisk berøringsskjerm er ennå ikke testet sammen i dette prosjektet."),
    P("Illustrasjonene er prinsipielle. De viser ikke bekreftet intern plassering, fysisk kontaktorientering eller et godkjent skjema for nettspenning.", "WarnR"),
    page(),
    title("Slik brukes Radionette"),
    P("Radioen betjenes med de fem planlagte vribryterne. Smarthjemsiden er i tillegg laget for berøring. På Windows kan du prøve funksjonene med tastatur og F12-panelet. Modellbetegnelsen Symfoni Super DX må bekreftes på radioens merking."),
    table([
        ["Betjening", "Standardfunksjon", "Prøv på Windows"],
        ["Knapp 1", "Volum; trykk for spill / pause", "Venstre / høyre, mellomrom"],
        ["Knapp 2", "Bass; på EQ-skjermen velges bånd", "Q / A"],
        ["Knapp 3", "Mellomtone; på EQ-skjermen justeres verdi", "W / S på EQ"],
        ["Knapp 4", "Diskant; hold på EQ-skjermen for EQ på / av", "E på EQ"],
        ["Knapp 5", "Bytt skjerm; hold for radiohvile", "Pil opp / ned; F8"]
    ], [37*mm, 84*mm, 47*mm]),
    sub("Nettradio"),
    P("Bla til Nettradio. Trykk et kanalnavn for å spille direkte, eller trykk + Lagre for å beholde en søkekanal som favoritt. Venstre knapp eller mellomrom styrer spill/pause. Øk volumet forsiktig. Direktestrømmene krever internett og er ikke verifisert i prosjektet."),
    sub("Lyd og equalizer"),
    P("Velg lydutgang og lokale lydfiler i F12. Equalizeren behandler lokal lyd og nettradio gjennom lydmotoren. Den endrer ikke JAB6s interne DSP, delefilter eller høyttalerbeskyttelse. Start med lavt nivå."),
    sub("Radiohvile"),
    P("Hold knapp 5 inne for radiohvile. Lokal lyd stoppes og skjermbildet blir svart. Berør skjermen, trykk en tast eller bruk en knapp for å vekke; oppstartsbildet og deretter klokken vises uten at musikken starter automatisk."),
    sub("Smarthjem"),
    P("Velg Skjermer i smarthjem for å endre rekkefølgen og slå skjermbilder på eller av. Skjermvalgene lagres automatisk, og blaing stopper ved første og siste bilde. Smarthjem kan ikke slås av herfra. Koble Home Assistant til Radionette under Administrator → Hjem. Lys, scener, kamera og sensorer kan deretter vises der integrasjonen støtter det. Energisiden krever at relevante sensorer velges. Uten Home Assistant er enkelte sider tydelig merket som simulering."),
    page(),
    title("Skjermbilder fra programmet"),
    P("Disse skjermbildene er hentet fra Radionette på Windows. Målingene i sensoreksemplet er fiktive testdata."),
    sub("Avspilling"),
    Image(str(ROOT / "docs" / "images" / "manual_skjerm_avspilling.png"), width=168*mm, height=92*mm, kind="proportional"),
    P("Figur 1. Avspillingsskjermen viser valgt lydkilde. Dette eksemplet er simulert.", "SmallR"),
    sub("Se sensorer fra Home Assistant"),
    Image(str(ROOT / "docs" / "images" / "manual_skjerm_sensorer.png"), width=168*mm, height=92*mm, kind="proportional"),
    P("Figur 2. Eksempel med testdata. Faktiske verdier krever tilkoblet Home Assistant og sensorer.", "SmallR"),
    page(),
    title("Oversikt - lyd, styring og strøm"),
    P("Her ser du hoveddelene før vi går inn på detaljer. Slik unngår vi å blande signal, strøm og høyttalertilkoblinger."),
    system_diagram(),
    P("Figur 3. Planlagt funksjon, ikke fysisk kabel- eller kontakttegning.", "SmallR"),
    P("Pi, skjerm og JAB6 trenger strøm som passer hver enkelt enhet. Radioen er planlagt uten batteri. Eksakt skjerm, høyttalere, montering og forsyningsopplegg må avklares etter at kabinettet er målt."),
    P("Pi-lyd til JAB6 er planlagt via I²S. Signalkart og dokumentasjon står i kapittel 5a; kontaktorientering, kortrevisjon og signalnivåer må bekreftes før strøm settes på.", "WarnR"),
    page(),
    title("Oversikt - smarthjem og sensorer"),
    Image(str(ROOT / "docs" / "images" / "manual_smarthjem.png"), width=168*mm, height=98*mm, kind="proportional"),
    P("Figur 4. To separate Zigbee-nettverk kan samles i Home Assistant. Tegningen viser prinsipp, ikke endelig plassering.", "SmallR"),
    P("Hue Bridge og Hue-appen beholdes. SMLight SLZB-06M brukes for kompatible Zigbee-enheter som pares til Home Assistant. Home Assistant kjører i bakgrunnen på samme Raspberry Pi som Radionette."),
    P("Energisiden viser bare valgte kilder i Home Assistant. SLZB-06M leser ikke HAN-porten alene, og Zaptec Sense skal fortsatt ivareta lastbalanseringen. En separat HAN-løsning må avklares etter at måler og modul er kontrollert."),
    P("Ved brudd til en Zigbee-sensor kan Home Assistant beholde siste verdi en stund. Kontroller tilgjengelighet og oppdateringstid; en oppført verdi er ikke i seg selv en garanti for fersk måling.", "WarnR"),
    page(),
    title("Kabinettet - mål før du bestiller"),
    P("Eksempelbildet av en radio sett bakfra viser høyttalerområdet til høyre. Din radio kan være annerledes. Skalaområdet er til venstre sett bakfra, tilsvarende høyre side forfra."),
    Image(str(ROOT / "docs" / "images" / "manual_kabinett.png"), width=168*mm, height=98*mm, kind="proportional"),
    P("Figur 5. Forenklet plassoversikt. Basselementets plassering og eventuell kasse er ikke bestemt.", "SmallR"),
    table([
        ["Mål / kontroll", "Noter resultat"],
        ["Synlig skjermåpning, bredde × høyde", "____________________________ mm"],
        ["Ledig plass bak åpningen, bredde × høyde × dybde", "____________________________ mm"],
        ["Plass til kontakter, fester og kjøling", "____________________________"],
        ["Høyttalernes mål, impedans og tilstand", "____________________________"]
    ], [100*mm, 68*mm]),
    P("Den gamle radioelektronikken kan inneholde ladede kondensatorer etter at støpselet er trukket ut. La kvalifisert person kontrollere og demontere den.", "WarnR"),
    page()
]

# Bring the roadmap immediately after the contents, before diagrams and wiring.
intro_start = next(i for i, item in enumerate(story) if isinstance(item, Paragraph) and item.getPlainText() == "Start her - veien fra idé til ferdig radio")
intro_end = next(i for i in range(intro_start, len(story)) if isinstance(story[i], PageBreak)) + 1
roadmap = story[intro_start:intro_end]
del story[intro_start:intro_end]
story[intro_insertion:intro_insertion] = roadmap

story += [title("1  Prosjektstatus og sikkerhet"), P("Denne manualen hjelper deg fra dagens Windows-simulator til en fremtidig installasjon. Raspberry Pi 5 Model B med 4 GB er valgt. Elektronikken og Pi-installasjonen er ennå ikke testet i prosjektet."), sub("Status for delene"), table([
 ["Del", "Status"], ["Windows / Radionette", "Starter og er testet. Lokal lyd og EQ er implementert og testet på Windows; uten aktiv lyd er enkelte visninger simulert."], ["Home Assistant / Hue / Reolink", "Klient er testet mot lokale testtjenester; ekte bridge, kamera og server gjenstår."], ["Raspberry Pi 5 / JAB6", "Maskinvare valgt. Valgfri GPIO-driver er implementert, men ikke fysisk testet. Lyd, DSP, automatisk oppstart og kontrollert avslutning er ikke ferdig integrert."], ["Fem Waveshare-enkodere", "Planlagt: Waveshare 9533. GPIO-driver er testet med simulerte pinner; fysisk montering er ikke testet."],
 ], [53*mm, 115*mm]), sub("Anbefalt rekkefølge"), P("1. Test programmet på Windows.  2. Klargjør Pi og skjerm.  3. Installer Home Assistant valgfritt.  4. Legg til Hue og kamera.  5. Fullfør separat gjennomgang av strøm, encodere og JAB6.  6. Bygg og test ett grensesnitt om gangen."), P("Arbeid på nettspenning, strømforsyning og effektforsterker må utføres av person med nødvendig kompetanse. Slå av og koble fra alle forsyninger før kabling. Bekreft spenninger og polarisering før oppstart.", "WarnR"), sub("Symboler og begreper"), P("GPIO er datamaskinens digitale tilkoblinger. Fysisk pinnenummer beskriver plasseringen på 40-pinners kontakten; BCM/GPIO er signalets nummer. De to numrene er ikke like. I²S er digital lyd, ikke strømforsyning."), page()]

story += [title("2  Start og test på Windows"), sub("På denne PC-en"), step(1, "Åpne prosjektmappen Radionette og dobbeltklikk <b>run-windows.bat</b>."), step(2, "Bruk pil opp/ned for å bytte skjerm, venstre/høyre for volum, F11 for fullskjerm og F12 for simulatorpanelet. F5 viser oppstarten på nytt."), step(3, "I F12-panelet kan du prøve fem simulerte encodere og ulike sensorverdier. Smarthjem uten Home Assistant er simulert."), P("Hvis .venv mangler, installer Python 3.12 (64-bit), åpne PowerShell i prosjektmappen og kjør:"), code("py -3.12 -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\n.\\run-windows.bat"), sub("Automatisk test"), code('.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -p "test_*.py"'), P("Forvent avslutning med OK. Testene bruker lokalt opprettede testtjenester og verifiserer ikke at fysisk utstyr virker."), sub("Enkel funksjonskontroll"), bullet("Bla gjennom skjermene og kontroller at logo, klokke og gyllen grafikk vises uten avkutting."), bullet("Prøv simulatorens dreie- og trykkhendelser og kontroller at skjerm- og volumvalg reagerer."), bullet("Kontroller at simulerte sensorer ikke forveksles med faktiske målinger."), P("Uten en aktiv lydkilde er enkelte visninger simulert. Bluetooth-mottak fra telefon er simulert; Bluetooth-høyttaler som lydutgang er forberedt, men ikke testet på Pi. Radioen er planlagt uten batteri. F12 kan lukkes med Escape.", "WarnR"), page()]

story += [title("3  Raspberry Pi 5 og oversikt"), P("Valgt datamaskin: Raspberry Pi 5 Model B, 4 GB (SC1111). Bruk Raspberry Pi OS 64-bit med grafisk skrivebord, lagringsmedium, kjøling og egnet USB-C-forsyning. Offisiell 27 W forsyning er et naturlig utgangspunkt; følg kravene for faktisk tilkoblet utstyr."), sub("Planlagt signalvei"), table([
 ["Fra", "Til", "Status"], ["Fem encodere", "Pi 40-pinners GPIO: A, B og trykk per encoder", "Valgfri driver; utestet på Pi"], ["Pi", "JAB6 I²S-inngang J6: klokker og lyddata", "Må kontrolleres og testes"], ["JAB6 høyttalerutganger", "Høyttalere etter valgt kanal- og DSP-oppsett", "Må prosjekteres"], ["Berøringsskjerm", "Pi skjermgrensesnitt + eventuell USB for berøring", "Avhenger av skjermmodell"], ["Hue Bridge / Reolink", "Hjemmenettverk → Home Assistant → Radionette", "Programvare forberedt"], ["Forsyning Pi / JAB6", "Separate riktige forsyninger for hver enhet", "Må prosjekteres"],
 ], [38*mm, 91*mm, 39*mm]), sub("Klargjør operativsystemet"), step(1, "Installer Raspberry Pi OS 64-bit med skrivebord via Raspberry Pi Imager. Sett opp bruker, nettverk og skjerm etter Pi-veiledningen."), step(2, "Overfør prosjektmappen uten personlige nøkler. Bekreft at skjerm, tastatur og nettverk fungerer før du kobler til øvrig elektronikk."), step(3, "Installer kompatibel Python, venv, Qt-avhengigheter og prosjektets requirements. Pakkekombinasjon og skjermdriver må prøves på Pi; Windows-miljøet kan ikke kopieres direkte."), code("python3 -m venv .venv\n. .venv/bin/activate\npython -m pip install -r requirements.txt\npython -m radionette.app"), P("Kommandoene er et startpunkt, ikke en verifisert Pi-installasjon. Fullskjerm, grafikk, codec, oppstartstjeneste og GPIO krever individuell testing. Ikke installer systemd-eksemplet ukritisk.", "WarnR"), page()]

story += [title("4  Alternativ: passive Bourns-enkodere"), P("Prosjektets valgte løsning er Waveshare, beskrevet på sidene om G469. Dette avsnittet viser et <b>alternativ med fem passive, mekaniske inkrementale encodere med separat trykknapp</b>. Et alternativ er <b>Bourns PEC11R-4215F-S0024</b>: 24 hakk, 24 pulser per omdreining, 15 mm flat 6 mm aksel og momentan trykknapp. Sjekk at aksellengde, knott og panel passer før bestilling. Velg ikke denne modellen som bekreftet eksisterende del uten å kontrollere merkingen."), P("For hver passiv encoder: A og B går til hver sin GPIO-inngang, felles C til GND. Den ene trykknappkontakten går til valgt inngang, den andre til GND. Den valgfrie driveren setter inngangene med pull-up til 3,3 V. Inngangene skal aldri kobles til 5 V."), table([
 ["Knapp / tenkt funksjon", "A: BCM / fysisk", "B: BCM / fysisk", "Trykk: BCM / fysisk"],
 ["1  Volum", "17 / 11", "27 / 13", "22 / 15"], ["2  Bass", "23 / 16", "24 / 18", "25 / 22"], ["3  Mellomtone", "5 / 29", "6 / 31", "13 / 33"], ["4  Diskant", "16 / 36", "26 / 37", "4 / 7"], ["5  Skjermvalg", "7 / 26", "8 / 24", "9 / 21"],
 ], [50*mm, 38*mm, 38*mm, 42*mm]), Spacer(1,4*mm), P("GND kan eksempelvis hentes fra fysisk pinne 6. Bekreft plassering av pinne 1 på kortet med Raspberry Pis offisielle pinnekart; ikke tell fra kortets motsatte ende."), P("GPIO aktiveres bare med konfigurasjonsfil og flagg som beskrevet senere. Pinnevalget er ikke godkjent mot valgt skjerm, andre tillegg eller endelig I²S-konfigurasjon; særlig GPIO 7-9 brukes også til SPI. Ikke koble etter tabellen før konflikter og encoderens kontakter er kontrollert.", "WarnR"), sub("Kontroll før strøm"), bullet("Mål A-C og B-C med multimeter mens akselen roteres; målingene skal variere som i aktuelt datablad. Mål trykknappen separat."), bullet("Kontroller at ingen GPIO har forbindelse til 5 V og at ingen løse ledere kan kortslutte. Hold kabler korte og merk begge ender."), bullet("Bruk GPIO-diagnostikken til å teste én encoder av gangen, retning, kort/langt trykk og avprelling. Bytt logisk retning i programvaren om mulig."), page()]

story += [title("4a  Alternativ: Bourns-kobling"), P("Forslaget benytter fem like passive Bourns PEC11R-4215F-S0024. Figuren viser den første av dem; se tabellen på forrige side for de øvrige. Betegnelsene gjelder elektrisk funksjon, ikke fysisk orientering."), Image(str(ROOT / "docs" / "images" / "encoder_prinsipp.png"), width=168*mm, height=105*mm, kind="proportional"), sub("Bestilling og montering"), P("Kjøp fem identiske deler med momentan trykknapp og eventuelt en ekstra til testing. Det er en horisontal, bakovervendt PCB-versjon: sjekk mekaniske mål, paneltykkelse, aksellengde og valgt knapp mot Bourns' datablad. Bruk egnet kretskort eller feste og strekkavlastning."), P("Identifiser A, C, B og de to separate trykkterminalene fra databladets tegning for 4-varianten. Bekreft med multimeter før kabling. Figurens ledninger er symbolske; den viser ikke plassering eller farge på faktiske pinner."), P("GPIO-tilordningen er et designforslag og aktiveres bare når du ber om det. Bekreft at skjerm/HAT ikke bruker de valgte pinnene. GPIO 7-9 har alternative SPI-funksjoner. GPIO 22-27 er også mulige ekstra I²S-datalinjer på Pi 5; I²S-oppsettet må derfor begrenses til kanal 0 og kontrolleres for konflikter før tilkobling.", "WarnR"), page()]

story += [title("5  JAB6, lyd, skjerm og strøm"), sub("JAB6 og digital lyd"), P("WONDOMs JAB6 I²S-notat beskriver <b>J6 som I²S-inngang</b> og J5 som I²S-utgang. For den dokumenterte MAT-ADAU1701-konfigurasjonen velger SW2 master/slave. Dokumentasjonen omtaler slave-inngang med tre I²S-signaler uten MCLK. Sjekk at kort, modul og revisjon samsvarer med dokumentasjonen før du bruker disse betegnelsene."), P("Følg signalkartet på neste side: Pi fysisk 12/GPIO18 til BCLK, fysisk 35/GPIO19 til LRCLK, fysisk 40/GPIO21 til DATA, og GND til GND på J6. I dokumentert oppsett settes MAT-ADAU1701 SW2 til S; Pi må settes opp som klokkeprodusent. Verifiser J6 sin fysiske pinnerekkefølge, signalnivåer og kortrevisjon mot produsentens skjema. J6 +5 V og MCLK kobles ikke til i dette eksemplet."), P("Lokal filavspilling og programvarevolum er implementert, men Pi, I²S og JAB6 er ikke testet. Ingen direkte JAB6-DSP-styring er implementert. Verifiser JAB6 separat med dokumentert lydkilde før integrasjon. Start med lavt nivå og egnede testhøyttalere."), sub("Høyttalere og forsterkerforsyning"), P("Velg JAB6s kanalmodus og kontroller tilhørende pluss/minus-utganger, impedans, effekt, kjøling, sikring og forsyning i akkurat din JAB6-manual. Ikke anta at høyttalerens minus er jord; aldri koble utganger sammen med mindre produsenten eksplisitt angir det for valgt modus. Koble ikke høyttalerutganger til Pi."), sub("Skjerm og grønn LED"), P("Bruk skjermens egen manual for HDMI/DSI, eventuell USB-berøring og separat strøm; skjermmodell er ikke oppgitt. GPIO-styrt LED krever egnet seriemotstand eller driver og bekreftet polaritet; funksjonen er ikke implementert."), sub("Strøm og avslutning"), P("Pi og forsterker har separate forsyninger. Felles signalreferanse, eventuell galvanisk isolasjon, sikring, strømsekvens og beskyttelse må dimensjoneres for faktisk oppsett. Radioen er planlagt uten batteri. Raspberry Pi må få tid til kontrollert avslutning før strømmen brytes; dette er ikke utviklet ennå.", "WarnR"), page()]

story += [title("5a  Illustrert I²S-kobling"), P("Dette er forbindelsen som er beskrevet i Sure Electronics sitt JAB6-notat for Raspberry Pi. Kartet bruker signalnavn; det angir ikke orienteringen til J6-kontakten. Raspberry Pi 5 I²S0 er klokkeprodusent, og JAB6-inngangen er mottaker."), Image(str(ROOT / "docs" / "images" / "pi_jab6_i2s.png"), width=168*mm, height=105*mm, kind="proportional"), table([["Raspberry Pi 5", "JAB6 J6", "Funksjon"], ["GPIO18 / fysisk 12", "BCLK", "Bitklokke fra Pi"], ["GPIO19 / fysisk 35", "LRCLK", "Venstre/høyre-klokke fra Pi"], ["GPIO21 / fysisk 40", "DATA", "Digital lyd fra Pi"], ["GND / fysisk 6", "GND", "Felles signalreferanse"], ["Ingen forbindelse", "+5 V og MCLK", "Ikke tilkoblet i dette eksemplet"]], [55*mm, 44*mm, 69*mm]), P("Pi og JAB6 forsynes separat. GND-forbindelsen er signalreferanse, ikke strømtilførsel til forsterkeren. Velg aldri fysisk kontaktposisjon etter denne skjematiske tegningen: identifiser J6 og dens merkede signaler i dokumentasjonen for faktisk kortrevisjon.", "WarnR"), P("Et manuelt eksperimentelt Pi 5 I²S0/ALSA-oppsett og testsignal er forberedt. Lokal filavspilling er implementert, men fysisk test gjenstår. Ikke anta at ett bestemt overlay virker på alle OS-versjoner eller at volumknappene styrer JAB6.", "SmallR"), page()]

story += [title("5b  Installer og test GPIO-driver"), P("Driveren er valgfri. Kontroller først pinnekart, HAT, SPI og I²S, og koble til med all strøm frakoblet. GPIO 7-9 kan brukes av SPI, og GPIO 22-27 av ekstra I²S-kanaler. Se detaljert veiledning i docs/RASPBERRY_PI_GPIO_I2S.md."), sub("Klargjør Raspberry Pi OS"), P("Eksempel for ny venv som kan bruke operativsystemets gpiozero og lgpio. På eksisterende venv må tilgangen til systempakker kontrolleres. Raspberry Pi OS og grafikkoppsettet er ikke testet på prosjektets Pi."), code("sudo apt update\nsudo apt install python3-gpiozero python3-lgpio python3-venv\ncd /sti/til/Radionette\npython3 -m venv --system-site-packages .venv\n. .venv/bin/activate\npython -m pip install -r requirements.txt\npython -c 'import gpiozero, lgpio'"), sub("Diagnostikk og oppstart"), code("cp config/encoders.pi5.example.json config/encoders.local.json\npython -m radionette.gpio_diagnostics config/encoders.local.json"), P("Drei og trykk én encoder om gangen. Kontroller begge retninger og trykk/slipp; avslutt med Ctrl+C. For feil retning: endre reverse til true. steps_per_event fra 1 til 8 kan justeres. Kjør ikke diagnostikken samtidig med appen."), code("python -m radionette.app --gpio-config config/encoders.local.json"), P("Vanlig oppstart uten flagget åpner ingen GPIO. Ugyldig konfigurasjon, opptatt pinne eller feil RP1-tilgang stopper eksplisitt GPIO-oppstart med feilmelding. Bruk vanlig bruker med GPIO-tilgang, ikke root. GPIO-driveren er testet med simulerte pinner, ikke en fysisk Pi.", "WarnR"), page()]

story += [title("5c  Eksperimentell I²S-test"), P("Ingen lydinnstillinger installeres automatisk. Raspberry Pi OS-overleggen hifiberry-dac kan forsøkes som generisk I²S-klokkeprodusent til JAB6. Det er ikke en JAB6-driver. ALSA-navnet kan vise HiFiBerry uten at et slikt kort er montert. Ekte Pi og JAB6 er ikke testet."), step(1, "Kontroller J6, SW2 og ledningene på forrige side med strømmen frakoblet. Bekreft kortrevisjon og kontakter i JAB6-manualen."), step(2, "Kontroller at hifiberry-dac finnes i /boot/firmware/overlays/README. Ta sikkerhetskopi av /boot/firmware/config.txt, legg manuelt til følgende linje én gang og start på nytt:"), code("dtoverlay=hifiberry-dac"), step(3, "Kjør aplay -l og aplay -L og velg korrekt lydkort. Lag en ny testfil med den medfølgende kommandoen; den spiller ikke av automatisk og overskriver ikke eksisterende fil:"), code("python -m radionette.i2s_test_tone /tmp/radionette-test.wav\naplay -l\naplay -L"), step(4, "Før avspilling: kontroller forsterker, høyttalere og inngangsvalg, og sett forsterkerens fysiske nivå lavt. Sett inn faktisk ALSA-kortnavn fra aplay -l:"), code("aplay -v -D plughw:CARD=KORTNAVN,DEV=0 /tmp/radionette-test.wav"), P("Signalet er 3 sekunder ved 48 kHz stereo og ca. -40 dBFS. Dette garanterer ikke trygt lydnivå. Kontroller ALSA-format, lyd, nivå og temperatur. Pi-klokke, I²S-format og JAB6s 24-bit inngang må verifiseres på faktisk utstyr. Radionette styrer lydstrømmens nivå, ikke forsterkerens interne volum.", "WarnR"), P("Fjern overlaylinjen og start på nytt for å angre. Full veiledning og kildehenvisninger: docs/RASPBERRY_PI_GPIO_I2S.md.", "SmallR"), page()]

story += [title("5d  Illustrert testrekkefølge"), Image(str(ROOT / "docs" / "images" / "testflyt.png"), width=168*mm, height=105*mm, kind="proportional"), P("Kontroller kabling først. Test GPIO-innganger før Radionette startes med GPIO aktivert. Test deretter I²S separat med valgt ALSA-enhet og lavt fysisk lydnivå."), Image(str(ROOT / "docs" / "images" / "radionette_komponenter.png"), width=140*mm, height=93*mm, kind="proportional"), P("Konseptillustrasjon basert på det opplastede kabinettet. Komponentene er illustrerte og viser ikke fysisk pinneplassering eller eksakt JAB6-kort.", "SmallR"), page()]

story += [title("6  Home Assistant i bakgrunnen"), P("Dette er valgfritt. Home Assistant Container kan kjøre ved siden av Radionette på Pi med Raspberry Pi OS. Container har ikke Home Assistant OS sin innebygde Supervisor/appbutikk. Når Pi er avslått, stopper også Home Assistant."), step(1, "Installer Docker Engine og Docker Compose på 64-bit Pi etter Home Assistants offisielle Linux-veiledning. Test at Docker fungerer før du fortsetter."), step(2, "Åpne terminal i prosjektmappen. Eksemplet under bruker prosjektets eksisterende versjonsfestede image. Kontroller at image-versjonen i compose.yaml finnes og er egnet før nedlasting."), code("cd deploy/homeassistant\nsudo docker compose config\nsudo docker compose pull\nsudo docker compose up -d --pull never"), step(3, "Åpne http://127.0.0.1:8123 på Pi og fullfør førstegangsoppsettet. Opprett en langvarig tilgangsnøkkel i brukerprofilens sikkerhetsinnstillinger."), step(4, "Åpne Om radioen, trykk tre ganger, lås opp administrator og velg Hjem, skriv http://127.0.0.1:8123 og tilgangsnøkkelen, og velg Koble til. En server på en annen maskin krever HTTPS med gyldig sertifikat."), P("Velger du sikker lagring, brukes operativsystemets nøkkellager. Dersom det ikke er tilgjengelig eller opplåst, beholdes nøkkelen bare for økten. Linux Secret Service og automatisk innlogging er ikke testet på Pi. Del aldri tilgangsnøkkelen."), sub("Stopp og sikkerhetskopi"), code("cd deploy/homeassistant\nsudo docker compose stop"), P("Konfigurasjonen ligger i deploy/homeassistant/data eller i den faste mappen valgt med HA_CONFIG_DIR. Behold mappen når tjenesten stoppes, og ta separat beskyttet sikkerhetskopi. For nytt oppsett anbefales en fast mappe utenfor Git-klonen; se docs/HOME_ASSISTANT.md. Koble fra under Administrator → Hjem; velg Glem lagret nøkkel hvis automatisk innlogging også skal fjernes."), P("Containeren bruker vertsnettverk. HTTP på nettverket er ukryptert: bruk et betrodd nettverk og ikke eksponer tjenesten direkte mot internett. Pi-oppsettet er ikke testet.", "WarnR"), page()]

story += [title("7  Philips Hue og Reolink"), sub("Hue - behold bridge og telefonapp"), step(1, "Kontroller at eksisterende Hue Bridge og lys fungerer i Hue-appen. Ingen tilbakestilling er nødvendig."), step(2, "I Home Assistant: Innstillinger → Enheter og tjenester → Legg til integrasjon → Philips Hue. Velg oppdaget bridge eller følg manuell veiledning og eventuell instruksjon om bridgeknappen."), step(3, "Aktiver ønskede grupperte rom-/sonelys i Hue-integrasjonen; de er normalt deaktivert. Scener opprettes i Hue-appen og importeres av støttet bridge."), step(4, "I Radionette: velg lys under Smarthjem → Lys og scener under Administrator → Scener. Test ett lys, et rom og en scene. Lys, grupper og scener fra andre Home Assistant-integrasjoner kan også vises; en scene kan styre flere enheter."), P("Endringer fra Hue-appen hentes omtrent hvert femte sekund når lys-/scenesiden er åpen. På eldre rund V1-bridge opprettes ikke sceneentiteter automatisk. Se Home Assistants dokumentasjon."), sub("Reolink - kamera og direktesending"), step(1, "Sett opp kamera i Reolink-appen. Sjekk aktuell modell i Home Assistants Reolink-dokumentasjon; enkelte batterikameraer krever kompatibel hub/NVR eller annen særskilt støtte."), step(2, "I Home Assistant: Innstillinger → Enheter og tjenester → Legg til integrasjon → Reolink. Bruk oppdaget enhet eller følg manuelt oppsett. Bekreft bilde og direktestrøm i Home Assistant først."), step(3, "I Radionette, velg Oppdater under Administrator → Hjem og åpne Smarthjem → Kamera. Velg kamera. Ved støttet strøm forsøkes lydløs HLS-video; hvis det feiler, brukes stillbilder og video forsøkes senere igjen."), P("Test nettverksbrudd og hva som skjer når du forlater kamerasiden. Home Assistant kan holde kameraet aktivt en stund etterpå; undersøk batteribruk og deaktiver eventuell forhåndslasting der det er aktuelt. Ekte kamera og videoforsinkelse er ikke verifisert.", "WarnR"), page()]

story += [title("8  Testskjema og feilsøking"), P("Kryss av etter hvert steg. Fyll inn modell og dato på neste side. Stans ved feil, koble fra strøm og undersøk før neste steg."), table([
 ["Kontroll", "Forventet resultat", "OK / dato"], ["Windows og tester", "Program starter; testene avsluttes med OK", "________"], ["Pi og skjerm", "Grafisk skrivebord, berøring og stabil strøm", "________"], ["Home Assistant", "Webgrensesnitt starter; Radionette logger inn", "________"], ["Hue enkeltlys og rom", "Av/på og støttede innstillinger virker", "________"], ["Hue telefon og scene", "Telefon fungerer; oppdatering vises; scene virker", "________"], ["Reolink", "Livebilde i HA; test video/reserve i Radionette", "________"], ["Encoder, én om gangen", "Riktig A/B, trykk, retning og ingen pinnekonflikt", "________"], ["JAB6 alene", "Riktig forsyning/modus, kjøling og lyd fra testkilde", "________"], ["Pi → JAB6", "Korrekt I²S uten støy, overoppheting eller feil", "________"], ["Omstart / strømbrudd", "Planlagt avslutning virker før permanent drift", "________"],
 ], [52*mm, 94*mm, 22*mm]), sub("Hvis noe ikke fungerer"), P("<b>Programmet starter ikke:</b> Kjør startkommandoen fra terminal og les feilen. Kontroller Python-miljø og avhengigheter. På Pi må manglende Qt-plattformpakker og grafisk økt undersøkes."), P("<b>Home Assistant kobler ikke til:</b> Kontroller adresse, at tjenesten kjører og at nøkkelen er gyldig. HTTP tillates bare på localhost. Feil lagret nøkkel kan glemmes under Administrator → Hjem."), P("<b>Rom/scener mangler:</b> Se at de finnes i Home Assistant og at grupperte lys er aktivert. V1-bridge har egne scenebegrensninger."), P("<b>Kamera viser stillbilde:</b> Kontroller videostrøm i Home Assistant, modellstøtte, nettverk og kodek. Radionette bruker stillbilder som reserve."), P("<b>Ingen lyd fra Pi:</b> Kontroller Qt-utgang, lydserver, I²S-oppsett og JAB6-inngang. Fysisk lyd er ikke verifisert. Ikke mål eller flytt ledninger mens forsterkeren er på."), page()]

story += [title("9  Anleggsnotater og kilder"), P("Fyll ut før endelig koblingsskjema godkjennes:"), table([
 ["Komponent", "Modell / merking / resultat"], ["Raspberry Pi", "Raspberry Pi 5 Model B, 4 GB / SC1111"], ["Enkoder, eksakt variant", "________________________________________________"], ["JAB6 kortrevisjon og DSP-modul", "________________________________________________"], ["Berøringsskjerm / grensesnitt", "________________________________________________"], ["Høyttaler / impedans / kanalmodus", "________________________________________________"], ["Pi- og JAB6-forsyning", "________________________________________________"], ["Hue Bridge / kamera / hub", "________________________________________________"], ["GPIO- og I²S-skjema kontrollert av", "__________________________   Dato: ______________"],
 ], [73*mm, 95*mm]), sub("Kilder og videre lesning"), P('Raspberry Pi 5, 4 GB: <link href="https://raspberrypi.dk/no/produkt/raspberry-pi-5-4-gb-2/" color="#8f5a16">raspberrypi.dk/no/produkt/raspberry-pi-5-4-gb-2/</link>', "SmallR"), P('Raspberry Pi GPIO, strøm og sikkerhet: <link href="https://www.raspberrypi.com/documentation/computers/raspberry-pi.html" color="#8f5a16">raspberrypi.com/documentation/computers/raspberry-pi.html</link>', "SmallR"), P('Bourns PEC11R datablad (alternativ): <link href="https://www.bourns.com/docs/product-datasheets/pec11r.pdf" color="#8f5a16">bourns.com/docs/product-datasheets/pec11r.pdf</link>', "SmallR"), P('WONDOM JAB6 I²S application note: <link href="https://manuals.plus/m/f1579f6891361eaaef505c2ccbcf038ca03e11580acfe3c8015af2577690ae83" color="#8f5a16">JAB6 I²S Input &amp; Output</link> (Sure Electronics, gjengitt hos Manuals+).', "SmallR"), P('Home Assistant: <link href="https://www.home-assistant.io/installation/linux/" color="#8f5a16">installasjon Linux</link> · <link href="https://www.home-assistant.io/integrations/hue/" color="#8f5a16">Philips Hue</link> · <link href="https://www.home-assistant.io/integrations/reolink/" color="#8f5a16">Reolink</link>', "SmallR"), P('Raspberry Pi 5 I²S: <link href="https://pip-assets.raspberrypi.com/categories/1259-audio-camera-and-display/documents/RP-009699-WP-1-Using%2520the%2520I2S%2520peripherals%2520on%2520Raspberry%2520Pi%2520SBCs.pdf" color="#8f5a16">offisiell veiledning for I²S-periferien</link>.', "SmallR"), P('GPIO Zero: <link href="https://gpiozero.readthedocs.io/en/stable/installing.html" color="#8f5a16">installasjonsveiledning</link>.', "SmallR"), P("Prosjektfiler: README.md, HARDWARE.md, docs/HOME_ASSISTANT.md og docs/PHILIPS_HUE.md. Ved motstrid: kontroller gjeldende produsentdokumentasjon og den faktiske kortrevisjonen.", "SmallR"), P("Manualen er et arbeidsgrunnlag. Elektrisk endelig koblingsskjema og fysisk godkjenning gjenstår.", "WarnR")]

story += [page(), title("10  Lokal lyd og volum"), P("Lokal lydavspilling og programvarevolum kan aktiveres med en valgt Qt-lydutgang og lokale filer. Denne versjonen må testes på Raspberry Pi og JAB6. Utgangen i Qt må være korrekt rutet til I²S-kortet; at ALSA viser et kort bekrefter ikke dette."), sub("1. Finn utgangen"), code("python -m radionette.app --list-audio-devices"), P("Kopier hex-ID for utgangen som faktisk er koblet til JAB6. Qt på Linux kan kreve PipeWire/PulseAudio-ruting. Kontroller strøm, inngangsvalg, høyttalere og kabling før forsterkeren slås på."), sub("2. Start med en lokal fil"), code("python -m radionette.app --gpio-config config/encoders.local.json \\\n  --audio-device UTGANGENS_HEX_ID --audio-file /sti/til/lydfil.wav"), P("Utelat GPIO-flagget ved test med tastatur. Gjenta --audio-file for flere lokale filer. Avspillingen starter pauset med volum 0. Trykk mellomrom eller volumencoderens korte trykk for å spille; vri volumknappen eller bruk venstre/høyre forsiktig."), P("Appens 0-100 volum skaleres til høyst 20 prosent av Qt-lydstrømmen som standard. Valget --audio-max-percent 1-100 endrer grensen. Dette styrer ikke systemvolum, JAB6-forsterkning eller DSP og garanterer ikke trygt lydnivå. Start med lav fysisk forsterkning.", "WarnR"), sub("3. Kontroller"), P("Test pause, volum og filbytte, og kontroller at riktig høyttaler spiller. Ved feil eller mistet utgang skal strømmen stoppes og dempes; velg utgang igjen ved ny oppstart. Fysisk frakobling og formatstøtte må testes på Pi. EQ, bass, mellomtone og diskant behandler lokal lyd; spektrum og VU bruker behandlede lydprøver."), P("Fullstendig veiledning: docs/LYDAVSPILLING.md. JAB6-kobling og Pi-installasjon står på tidligere sider.", "SmallR")]

story += [page(), title("11  Equalizer og lydprofiler"), P("Ti bånd fra 31,5 Hz til 16 kHz justeres fra -6 til +6 dB. Q-verdien kan justeres per bånd. Skjermen betjenes med encodere, uten berøring."), Image(str(ROOT / "docs" / "images" / "equalizer.png"), width=168*mm, height=91*mm, kind="proportional"), P("Skjermbildet viser innstillinger uten aktiv lokal lydkilde.", "SmallR"), sub("Standard betjening"), table([["Encoder", "Drei / kort trykk / langt trykk"], ["1 · volum", "Volum / spill-pause."], ["2 · bass", "Velg bånd / neste profil / lagre Egen-profil."], ["3 · mellomtone", "Juster verdi / bytt dB og Q / nullstill Flat."], ["4 · diskant", "Diskant / nullstill / EQ på eller av."], ["5 · skjerm", "Bytt skjerm / forsterker ikke tilkoblet / radiohvile."]], [42*mm, 126*mm]), P("Flat, Varm, Detaljert, Tale, Natt, Pop, Rock, Jazz, Klassisk, Elektronisk, Hip-hop og Akustisk er forhåndsvalg. Musikkprofilene er utgangspunkt som kan justeres etter smak; EQ må være PÅ. Egen 1-3 kan lagres; velg ønsket Egen-plass og hold bassencoderens knapp inne. Fra fabrikkprofil lagres til Egen 1. Flat nullstiller også bass, mellomtone og diskant. Utenfor EQ-skjermen nullstiller korte trykk på knapp 2-4 tilhørende tonekontroll. Knapp 5 viser bare «Ikke tilkoblet»: fysisk JAB6-styring er ikke implementert."), P("På tastatur: Q/A bånd, W/S verdi, T dB/Q, N/P profil, Y lagre, E på/av, R Flat. Volume og EQ glattes; digital headroom og en siste sample-begrensning er lagt inn. Dette erstatter ikke JAB6s høyttalerbeskyttelse og er ikke en true-peak-garanti.", "WarnR"), P("EQ og reelle spektrum-/RMS-verdier gjelder lokale filer og nettradio gjennom Radionettes lydmotor. Direkte AUX/Bluetooth til JAB6 og lyd fra andre programmer går utenom. Pi-ytelse og hørbar kvalitet er ikke testet. Se docs/EQUALIZER.md.", "SmallR")]

story += [page(), title("12  Velg lyd direkte i appen"), P("Du kan prøve equalizeren med en lokal lydfil uten å skrive kommandoer. Dette er et alternativ til kommandolinjene i kapittel 10."), step(1, "Åpne prosjektmappen og dobbeltklikk run-windows.bat. Etter oppstartsbildet trykker du F12 for innstillinger."), step(2, "Under Lokal lyd og equalizer velger du lydutgang. Trykk Oppdater lydutganger hvis den ønskede utgangen mangler."), step(3, "Trykk Velg lydfil(er), velg en eller flere lokale lydfiler, og trykk Klargjør lyd."), step(4, "Trykk Spill og øk volumet forsiktig med glidebryteren. Nye lydvalg starter alltid pauset på volum 0. Utgangsgrensen er 20 prosent av Qt-lydstrømmens nivå, men begrenser ikke forsterker eller systemvolum."), step(5, "Lukk panelet med ×. Bruk pil opp/ned til Equalizer. Q/A velger bånd og W/S justerer; E slår EQ på/av og R nullstiller. F12 åpner panelet igjen."), sub("Hvis du ikke hører lyd"), P("Kontroller at riktig utgang er valgt, at avspilling er startet, at appens og systemets volum er tilstrekkelig, og at filformatet støttes. Panelet viser feil fra lydmotoren. Bytt fil eller utgang og trykk Klargjør lyd for å ta valget i bruk. Ved bortfall av utgang stoppes lyden; den starter ikke igjen automatisk."), P("Lokal lyd går gjennom programvarens EQ. Direkte AUX eller Bluetooth til JAB6 og lyd fra andre programmer går utenom. Raspberry Pi, I²S og JAB6 er ennå ikke testet fysisk.", "WarnR")]

story += [page(), title("13  Strømforsyning uten batteri"), P("Denne prinsippskissen viser separate forsyninger til Pi og forsterker. De er koblet til egnede strømuttak; den elektriske installasjonen er ikke ferdig prosjektert eller fysisk testet."), Image(str(ROOT / "docs" / "images" / "strom_oversikt.png"), width=168*mm, height=105*mm, kind="proportional"), sub("Tilførsel og kontroll"), P("Raspberry Pi 5 forsynes via USB-C, for eksempel med Raspberry Pi sin offisielle 27 W-forsyning. JAB6 AA-JA33288 får en separat 32-48 V DC-forsyning til J21. Se neste side for signalprinsippet. Skjermens strømbehov må kontrolleres mot valgt skjerm."), P("I²S og signaljord er separate fra strømforsyningen. Koble aldri JAB6-forsyningen til Pi eller GPIO. Bruk egnede innkapslede forsyninger. Nettspenningsarbeid og innbygging må gjennomgås av kvalifisert person; sikre kontrollert avslutning av Pi før strøm brytes.", "WarnR"), P('Kilde: <link href="https://www.raspberrypi.com/products/27w-power-supply/" color="#8f5a16">Raspberry Pi 27 W USB-C Power Supply</link>.', "SmallR"), page(), title("14  JAB6 J21 - strømtilkobling"), P("Skjematisk prinsipp etter Sure Electronics sin veiledning for JAB6 AA-JA33288: begge plusskontaktene og begge minuskontaktene brukes. Figuren angir funksjon, ikke fysisk pinneplassering."), Image(str(ROOT / "docs" / "images" / "jab6_strom_j21.png"), width=168*mm, height=105*mm, kind="proportional"), P("Velg spenning innenfor 32-48 V DC og dimensjoner effekt, strømkapasitet, kabler, kontakter, sikring og kjøling etter det faktiske anlegget. Bekreft kortrevisjon, kontaktorientering og polaritet mot produsentens dokumentasjon og fysisk kort før montering."), P("Alle strømforsyninger må være frakoblet ved arbeid. J21-forsyningen må aldri kobles til Pi. I²S-jord er signalreferanse, ikke returleder for forsterkerens strøm. Målinger og faktisk JAB6/Pi-drift er ikke verifisert.", "WarnR"), P('Kilde: <link href="https://www.audiophonics.fr/en/index.php?controller=attachment&amp;id_attachment=100136" color="#8f5a16">Sure Electronics JAB6 Connection Guide</link>, side 7.', "SmallR")]


story += [
    page(), title("15  Første oppstart - Raspberry Pi"),
    P("Følg rekkefølgen før du kobler til JAB6 og de fysiske encoderne. Dette er et testoppsett; Pi-maskinvaren er ikke prøvd med prosjektet."),
    step(1, "Bruk Pi 5 4 GB, aktiv kjøler, USB-C 27 W-forsyning, minnekort, skjerm, tastatur og mus. Klargjør Raspberry Pi OS 64-bit med skrivebord, Trixie eller nyere, med Raspberry Pi Imager. Valgt minnekort slettes hvis du skriver et nytt OS til det."),
    step(2, "Fullfør oppsettet og kontroller nettverk. I Terminal: kjør uname -m og ldd --version. Forvent aarch64 og glibc minst 2.39 for prosjektets PySide6 ARM64-pakke. Ved avvik eller pakkefeil: stopp og noter meldingen."),
    step(3, "Overfør den lokale ZIP-pakken fra PC-en med WinSCP og installer appen som beskrevet i installasjonsdel 01-11 først i manualen. Ikke pakk ut over en eksisterende prosjektmappe."),
    step(4, "Kontroller at Radionette vises og at pil opp/ned skifter skjerm. F12 åpner innstillinger. Avslutt programvinduet før neste steg."),
    P("Pakkene, grafikken og lydsystemet må testes på aktuell OS-versjon. Kopier ikke Windows-miljøet .venv til Pi. Se docs/PI_FORSTE_OPPSTART.md for mer hjelp.", "WarnR"),
    page(), title("16  Installer Home Assistant i bakgrunnen"),
    P("Bruk Raspberry Pi OS med skrivebord og Home Assistant Container. Container har ikke Home Assistant OS sin Supervisor eller appbutikk. Hue Bridge beholdes; Hue-appen fungerer uavhengig."),
    step(1, "Følg installasjonsdel 12-14 først i manualen for Docker Engine og Compose-plugin på ny Trixie 64-bit. Ved eksisterende Docker: stopp og kontroller oppsettet før endringer."),
    code("sudo systemctl status docker --no-pager\nsudo docker compose version"),
    step(2, "Start prosjektets Home Assistant-tjeneste. Første nedlasting krever internett; kontroller senere at versjonen i compose.yaml er tilgjengelig og kompatibel."),
    code("cd ~/Radionette/deploy/homeassistant\nsudo docker compose config\nsudo docker compose pull\nsudo docker compose up -d --pull never\nsudo docker compose ps"),
    step(3, "Åpne http://127.0.0.1:8123 på Pi-en og fullfør oppsettet. Opprett en langvarig tilgangsnøkkel i brukerprofilens sikkerhetsinnstillinger. I Radionette: åpne Om radioen, trykk tre ganger, lås opp administrator og velg Hjem. Skriv samme adresse og nøkkelen, og trykk Koble til."),
    step(4, "Installer Philips Hue-integrasjonen i Home Assistant og test et lys der. Test så Smarthus → Lys i Radionette og kontroller at Hue-appen på telefonen fortsatt virker."),
    P("Ta sikkerhetskopi av den valgte HA_CONFIG_DIR-mappen (eller standardmappen deploy/homeassistant/data) på et beskyttet sted; mappen kan inneholde sensitive data. Del aldri nøkkelen. Home Assistant stopper når Pi-en er av. Pi-oppsettet er ikke fysisk testet.", "WarnR"),
    P('Veiledninger: <link href="https://www.home-assistant.io/installation/linux/" color="#8f5a16">Home Assistant Container</link> og <link href="https://docs.docker.com/engine/install/debian/" color="#8f5a16">Docker for Debian/ARM64</link>.', "SmallR"),
    page(), title("17  Test lyd og equalizer på Pi"),
    step(1, "Test først en kompatibel USB-lydutgang eller HDMI-skjerm med lyd i Raspberry Pi OS. Pi 5 har ingen innebygd analog hodetelefonutgang. JAB6 kobles til etter separat kontroll."),
    step(2, "Start Radionette, trykk F12, velg korrekt lydutgang og en lokal lydfil. Trykk Klargjør lyd, Spill og øk volumet forsiktig. Appen starter pauset på volum 0; Qt-utgangen er normalt begrenset til 20 prosent, men dette garanterer ikke trygt lydnivå."),
    step(3, "Lukk panelet med × og bla til Equalizer. Kontroller at den viser PÅ. N/P velger profil, Q/A bånd, W/S nivå, E på/av og R Flat. Sammenlign med og uten EQ. Automatisk headroom kan endre samlet nivå ved profilbytte."),
    step(4, "Spill minst 15 minutter og bytt skjerm, volum og profil. Lytt etter avbrudd og klikk. Gjenta med Home Assistant aktiv og kontroller CPU, minne og temperatur."),
    step(5, "Test JAB6 separat med lavt nivå. Kontroller kabel, spenning, kortrevisjon og GPIO/I²S-oppsett i kapittel 4, 5 og 13-14 før sammenkobling. Test så valgt Pi-lydutgang via I²S og volumknappene."),
    P("EQ påvirker lokale filer og nettradio gjennom Radionettes lydmotor, ikke direkte Bluetooth/AUX til JAB6 eller andre programmer. Raspberry Pi-lyd, I²S, GPIO og JAB6 er ikke fysisk verifisert. Ikke anta at et lydkort er riktig rutet bare fordi det vises.", "WarnR"),
    P("Mer detaljert veiledning og feilsøking finnes i docs/PI_FORSTE_OPPSTART.md og docs/LYDAVSPILLING.md.", "SmallR"),
    page(), title("18  Zaptec-lader og Sense HAN"),
    step(1, "Sett opp Zaptec-lader og Zaptec Sense HAN etter Zaptecs anvisninger. HAN-porten må eventuelt åpnes av nettselskapet. Kontroller i Zaptec-appen at Sense og lastbalanseringen virker."),
    step(2, "Fellesskapets Zaptec-integrasjon kan gi laderdata gjennom Zaptecs sky. Den installeres separat. Container har ikke Supervisor-appbutikk; HACS er et separat tredjepartsvalg. Følg HACS-veiledningen, søk Zaptec, last ned, start Home Assistant på nytt og legg til integrasjonen under Innstillinger → Enheter og tjenester."),
    step(3, "Kontroller tilgjengelige sensorer i Home Assistant. I Radionette: F12 → Zaptec og energi, velg laderens status, effekt og ladet energi, og åpne Smarthus → Energi. Velg bare sensorer du har identifisert."),
    step(4, "Zaptec Sense HAN er ikke bekreftet støttet av den samme laderintegrasjonen. Hvis en egnet boligsensor ikke finnes i Home Assistant, la Boligens effekt stå som Ikke valgt. Verdiene vil først kunne vises når en kompatibel datakilde er tilgjengelig."),
    P("Radionette leser bare sensorer. Ikke deaktiver Sense eller endre sikringsinnstillinger/lastbalansering for å få avlesning. Skydata kan være forsinket; sammenlign med Zaptec-appen og test ved frakobling. Ikke kjøp flere enheter før kompatibilitet og HAN-tilkobling er undersøkt.", "WarnR"),
    P('Kilder: <link href="https://github.com/custom-components/zaptec" color="#8f5a16">Zaptec-integrasjonen</link> · <link href="https://github.com/custom-components/zaptec/issues/349" color="#8f5a16">Sense-begrensning</link> · <link href="https://hacs.xyz/docs/use/download/download/" color="#8f5a16">HACS</link>.', "SmallR")
]

story += [
    page(), title("19  Zigbee med SMLight SLZB-06M"),
    P("SLZB-06M er planlagt som Zigbee-koordinator på lokalnettet. Home Assistant kjører på Raspberry Pi og Radionette viser sensorer derfra. Utstyret er ikke testet fysisk."),
    sub("Plassering og tilkobling"),
    step(1, "Monter den medfølgende Zigbee-antennen. Plasser både antennen og koordinatoren inne i trekabinettet, gjerne nær en trevegg og unna forsterker, metalldeler, skjerm og strømforsyninger. Test faktisk dekning før permanent feste."),
    step(2, "Koble Ethernet til samme hjemmenettverk som Pi. Gi koordinatoren strøm via kompatibel aktiv 802.3af PoE eller egnet 5 V USB-C-forsyning. En vanlig ruterport leverer ikke PoE. Bruk en nettverkssvitsj hvis både Pi og koordinator trenger kablet nett."),
    P("Antenne og koordinator er planlagt skjult inne i kabinettet, men rekkevidde, forstyrrelser, mekanisk plassering og strømforsyning må testes på faktisk utstyr.", "WarnR"),
    sub("Koble til Home Assistant"),
    step(3, "Start Home Assistant Container. Finn koordinatorens IP i ruteren og reserver gjerne adressen der. Bekreft Zigbee coordinator og Zigbee-to-Ethernet i SMLights lokale webgrensesnitt."),
    step(4, "I Home Assistant velger du Innstillinger → Enheter og tjenester → Legg til integrasjon → Zigbee Home Automation (ZHA). Velg oppdaget enhet eller manuelt oppsett. SLZB-06M med vanlig Silicon Labs-fastvare bruker EZSP; kontroller enhetens ZHA-konfigurasjon. En adresse kan se slik ut: socket://192.168.1.50:6638. Dette er bare et eksempel."),
    step(5, "Legg til en kompatibel Zigbee-sensor og kontroller verdien i Home Assistant. Velg deretter Smarthjem → Sensorer i Radionette. Visningen er kun for avlesning og inkluderer også sensorer fra andre integrasjoner."),
    P("Behold Hue Bridge og Hue-appen. Ikke nullstill Hue-lys. SLZB-06M leser ikke HAN-porten på egen hånd og erstatter ikke Zaptec Sense eller lastbalansering. Ikke eksponer administrasjon eller Zigbee-port mot internett.", "WarnR"),
    P('Mer detaljert oppsett og test: docs/SMLIGHT_SLZB_06M.md. Produsent: <link href="https://smlight.tech/manual/slzb-06/guide/installation" color="#8f5a16">SMLight installasjon</link> · <link href="https://www.home-assistant.io/integrations/zha/" color="#8f5a16">Home Assistant ZHA</link>.', "SmallR")
]

story += [
    page(), title("20  Android-fjernkontroll - utviklingsversjon"),
    P("En separat Android-app er under utvikling for lokal styring av volum, spill/pause og de eksisterende radiokanalene. Den overfører ikke lyd til telefonen."),
    P("Fjernstyring er avslått som standard. Første versjon krever manuell adresse, tilgangsnøkkel og sertifikatets fingeravtrykk. Telefonen må ha tilgang til radioens lokalnett; fjernstyringen skal ikke åpnes direkte mot internett."),
    P("Automatisk oppdagelse, smarthjemstyring, EQ-kontroll og lagrede enheter er ikke implementert. Android-bygget, fysisk telefon og Pi-oppsettet er ennå ikke verifisert.", "WarnR"),
    P("Detaljert installasjon og test: docs/ANDROID_FJERNKONTROLL.md. Ta vare på tilgangsnøkler og sertifikater separat; legg dem aldri i prosjektets Git-filer.")
]


story += [
    page(), title("21  Fjernhjelp og trygge oppdateringer"),
    P("Fjernhjelp er valgfritt og ikke aktivert fra fabrikken. Bruk Tailscale på PC og Pi for et privat nettverk, og aktiver Tailscale SSH på Pi når du trenger fjernhjelp."),
    step(1, "Installer Tailscale etter leverandørens veiledning på PC og Pi. Logg inn og godkjenn enhetene i ditt private nettverk."),
    step(2, "På Pi: aktiver Tailscale SSH med sudo tailscale set --ssh. Finn Pi-adressen med tailscale ip -4. Fra PC kobler du til med SSH som en godkjent Pi-bruker."),
    step(3, "For oppdatering: bruk en separat Git-klone og kjør python3 scripts/remote_update.py check. Gå gjennom kilden, grenen, endringene og den fullstendige revisjons-ID-en."),
    step(4, "Ta sikkerhetskopi og kjør python3 scripts/remote_update.py apply --commit ID med den kontrollerte ID-en. Start Radionette på nytt manuelt og test funksjonene."),
    P("Oppdateringen krever ren Git-mappe og riktig origin. Den stopper hvis revisjonen endret seg eller requirements.txt er endret. ZIP-installasjonen støttes ikke direkte. Programvaren, Pi og ekstern tilgang er ikke testet sammen på fysisk Pi.", "WarnR"),
    P('Ikke åpne porter i ruteren. Fjern tilgang når hjelpen er ferdig. Full veiledning og begrensninger: docs/FJERNHJELP_OG_EIERSKIFTE.md. Se også <link href="https://tailscale.com/docs/features/tailscale-ssh" color="#8f5a16">Tailscale SSH</link>.', "SmallR"),
    page(), title("22  Nytt hjem og eierskifte"),
    step(1, "Åpne Administrator → Hjem på radioen. Velg Fjern smarthjemoppsett og bekreft. Avvent meldingen om at lagret nøkkel er fjernet; ved feil, prøv igjen og kontroller nøkkellageret."),
    step(2, "Tilbakekall den gamle tilgangsnøkkelen i Home Assistant. En ny eier kan legge inn egen Home Assistant-adresse og nøkkel under Administrator → Hjem. Bruk tastatur for innskriving."),
    step(3, "Koble til og kontroller nye lys, kameraer og sensorer. Velg energisensorer på nytt for det nye hjemmet."),
    P("Denne funksjonen er ikke en fabrikktilbakestilling. Den sletter ikke Wi-Fi, VPN, OS-kontoer, personlige filer eller Home Assistant-installasjonen. Fjern enheten fra kontoer og installer lagringsmediet på nytt før salg eller overlevering.", "WarnR"),
    P("Detaljert sjekkliste: docs/FJERNHJELP_OG_EIERSKIFTE.md. Den gamle Hue-broen eller andre enheter flyttes ikke automatisk til nytt hjem."),
]


story += [
    page(), title("23  Home Assistant - slik henger det sammen"),
    P("Både Radionette og Home Assistant er planlagt på Raspberry Pi. Telefonen er en ekstra måte å sette opp og bruke smarthjemmet på."),
    Image(str(ROOT / "docs" / "images" / "home_assistant_forste_gang.png"), width=168*mm, height=99*mm, kind="proportional"),
    P("Illustrasjon: prinsipp for oppsett, ikke fysisk koblingsskjema eller ferdig testet løsning. Lys og sensorer kan kobles til Home Assistant på flere måter; telefonen behøver ikke være på for at Home Assistant skal kjøre.", "SmallR"),
    P("Raspberry Pi må være på for at Home Assistant på radioen skal fungere. Se de neste sidene for første oppstart og docs/HOME_ASSISTANT_FORSTE_GANG.md for en mer detaljert guide."),
    page(), title("23a  Home Assistant - første gang"),
    P("Dette er for deg som ikke har brukt Home Assistant før. Vi installerer Home Assistant Container ved siden av Radionette på Raspberry Pi OS 64-bit. Ingen av stegene er gjort på Pi-en ennå."),
    step(1, "Sett opp Raspberry Pi OS med skrivebord og nettverk etter PC-til-Pi-guiden. Installer og prøv Radionette. Koble til tastatur og mus for første oppsett."),
    step(2, "Installer Docker Engine og Compose etter Dockers veiledning for Debian arm64, som Docker anbefaler for 64-bit Raspberry Pi OS. Bekreft at Docker-tjenesten kjører."),
    P('<link href="https://docs.docker.com/engine/install/debian/" color="#8f5a16">Docker: installasjon på Debian</link> · <link href="https://www.home-assistant.io/installation/linux/" color="#8f5a16">Home Assistant Container</link>', "SmallR"),
    step(3, "Opprett en fast datamappe utenfor appmappen. Lag en .env-fil i deploy/homeassistant med HA_CONFIG_DIR satt til mappens absolutte bane. For nøyaktig fremgangsmåte og eksempel for brukeren robert, se docs/HOME_ASSISTANT_FORSTE_GANG.md."),
    step(4, "I Terminal på Pi, gå til deploy/homeassistant i Radionette-mappen og kjør:"),
    code("sudo docker compose config\nsudo docker compose pull\nsudo docker compose up -d --pull never\nsudo docker compose ps\nsudo sh status.sh"),
    P("Første nedlasting krever nettverk. Vent litt hvis tjenesten fortsatt starter. Ikke overskriv eksisterende Home Assistant-data eller pek et eksisterende oppsett på en ny tom mappe.", "WarnR"),
    page(), title("23b  Opprett hjem og koble til radioen"),
    step(1, "På Pi: åpne nettleseren og gå til http://127.0.0.1:8123/. Eller velg Administrator → Hjem → Oppsett for nytt hjem og trykk Åpne Home Assistant på radioen. Knappen starter ikke tjenesten."),
    step(2, "Opprett ditt eget hjem og din egen eierkonto på velkomstsiden. Følg oppsettet for navn og sted. Legg til enheter under Innstillinger → Enheter og tjenester. Hue Bridge og Hue-appen beholdes."),
    step(3, "I Home Assistant: åpne brukerprofil → Sikkerhet og opprett en langvarig tilgangsnøkkel for Radionette. Behandle nøkkelen som et passord."),
    step(4, "Gå til Radionette → Administrator → Hjem. Bruk adressen http://127.0.0.1:8123 når begge kjører på Pi. Lim inn nøkkelen, velg eventuell sikker lagring og trykk Koble til. Kontroller ett lys eller én sensor."),
    step(5, "Last ned den offisielle Home Assistant-appen på Android eller iPhone. Koble telefonen til samme hjemmenett, velg den oppdagede serveren eller skriv inn Pi-adressen med port 8123, og logg inn med Home Assistant-kontoen din."),
    step(6, "Start Pi på nytt og test at Home Assistant kommer tilbake. Start Radionette om nødvendig og kontroller tilkoblingen. Automatisk innlogging krever fungerende og opplåst nøkkellager."),
    P("Appen, Home Assistant, berøring, automatisk oppstart og faktisk maskinvare er ikke testet sammen på Pi. Containeren har ikke Home Assistant OS sin Supervisor/appbutikk.", "WarnR"),
    P('Hele nybegynnerguiden, inkludert lagringsbane og feilsøking: docs/HOME_ASSISTANT_FORSTE_GANG.md. Se også <link href="https://www.home-assistant.io/getting-started/onboarding/" color="#8f5a16">Home Assistants førstegangsoppsett</link>.', "SmallR"),
]


story += [
    page(), title("24  Nettradio, Spotify og vær"),
    P("Lokale lydfiler og nettradio som spilles i Radionette går gjennom appens equalizer. Spotify Soloist og Bluetooth har egne forutsetninger, beskrevet på de neste sidene."),
    sub("Søk og lagre nettradio"),
    Image(str(ROOT / "docs" / "images" / "manual_nettradio.png"), width=168*mm, height=91*mm, kind="proportional"),
    step(1, "Bla til Nettradio. Trykk et favorittnavn for å spille. Venstre vriknapp eller mellomrom styrer spill/pause; lydutgang kan velges i F12."),
    step(2, "Skriv minst to tegn og trykk Søk. Trykk kanalnavnet i resultatet for å spille uten å lagre; + Lagre legger til en favoritt. Ferdig, Escape eller pil opp/ned lukker søkefokus."),
    P("Søket sendes til Radio Browser og krever internett. Favorittene lagres lokalt. Strømmer kan være utilgjengelige eller endre adresse. Katalogen er testet mot en lokal testtjeneste, ikke verifisert direkte på Pi.", "WarnR"),
    page(), title("24a  Spotify - oppsett på Windows"),
    P("Denne fremgangsmåten gjelder PC-testen. Spotify gjennom Radionettes EQ på Raspberry Pi er ennå ikke implementert eller testet. Du trenger en Spotify-konto og må selv installere Soloist og VB-CABLE."),
    sub("Første gang: installer programvare"),
    step(1, 'Åpne <link href="https://developer.spotify.com/personal/documentation/soloist/tutorials/getting-started" color="#8f5a16">Spotifys offisielle Soloist-veiledning</link>. Spotify krever Premium for å opprette en personlig Soloist-nøkkel. Lagre nøkkelen privat med Spotifys oppsett; ikke skriv den i chat eller prosjektfiler.'),
    step(2, 'Last ned Windows-utgaven av Soloist direkte fra Spotify. Bruk din egen kopi; programmet og nøkkelen følger ikke med Radionette eller Pi-pakken.'),
    step(3, 'Last ned <link href="https://vb-audio.com/Cable/" color="#8f5a16">VB-CABLE fra produsenten</link>. Pakk ut ZIP-filen og kjør VBCABLE_Setup_x64.exe som administrator. Trykk Install Driver. Produsenten anbefaler å starte PC-en på nytt etter installasjonen.'),
    step(4, "Kontroller Windows → Innstillinger → System → Lyd etter installasjonen. Velg den vanlige fysiske høyttaleren som standardutgang; VB-CABLE kan ellers overta standardvalget."),
    sub("Start Spotify gjennom Radionette"),
    step(1, "Åpne prosjektmappen på PC-en og dobbeltklikk Start-Spotify-EQ.bat. Den velger CABLE Input for Soloist. Første gang kan du bli bedt om banen til soloist.exe. La vinduet være åpent."),
    step(2, "Start Radionette. Gå til Smarthjem → Spotify. Velg en fysisk høyttaler, for eksempel Jabra SPEAK 510, og trykk Aktiver Spotify-EQ. Trykk deretter Koble til Soloist."),
    step(3, "Åpne Spotify på PC eller telefon. Velg Radionette PC i enhetslisten og start en sang. I Spiller nå vises tittel, artist og tilgjengelig omslag. Begynn med lavt Spotify-volum og øk gradvis."),
    P("Etter at Radionette lukkes må du foreløpig velge høyttaler og aktivere Spotify-EQ på nytt. Ikke velg CABLE Input som fysisk høyttalerutgang.", "WarnR"),
    page(), title("24b  Spotify - lydrute og testing"),
    sub("Slik går lyden på Windows"),
    table([
        ["Trinn", "Funksjon"],
        ["Spotify / Soloist", "Spiller Spotify Connect og sender lyd til CABLE Input."],
        ["VB-CABLE", "Overfører lyden internt til CABLE Output på samme PC."],
        ["Radionettes lydmotor", "Equalizer, bass, mellomtone og diskant behandler lydstrømmen. Spektrum og VU viser behandlet signal."],
        ["Valgt høyttaler", "Radionette sender behandlet lyd til valgt fysisk Windows-utgang, for eksempel Jabra."]
    ], [48*mm, 120*mm]),
    sub("Kontroller at det virker"),
    step(1, "På Spotify-siden skal det stå Spotify-lyd via equalizer når signal mottas. Bytt til Spectrum og Stereo; søyler og visere skal følge musikken."),
    step(2, "Åpne Equalizer og prøv en profil eller endre ett bånd. Sammenlign lyden ved samme volum og sett tilbake til Flat etter testen hvis ønskelig."),
    step(3, "Hvis det er stille: kontroller at Soloist ble startet med Start-Spotify-EQ.bat, at Radionette PC er valgt i Spotify, at Spotify-EQ er aktiv og at riktig fysisk høyttaler er valgt."),
    P("Testoppsettet begrenser Radionettes utgang til 20 %. Volumet i Spotify påvirker signalet før denne grensen. Bufferen gir omtrent 0,4 sekunders forsinkelse. Ved hakk: kontroller belastning, USB-tilkobling og at siste versjon av appen kjører."),
    P("De smaleste bassøylene kan bygge på estimater mellom målte frekvenser. Manglende energi i en sang kan også gi lave utslag. VU-viserne reagerer raskere når nivået stiger og faller roligere tilbake; lydbufferen kan gi tidsforskjell mot lyden. Målerne er ikke kalibrerte instrumenter.", "SmallR"),
    P("Windows-oppsettet er prøvd med Spotify og Jabra SPEAK 510. Raspberry Pi, JAB6 og Spotify-lydruten på Pi er ikke testet. En separat Pi-løsning må settes opp og testes før bruk.", "WarnR"),
    page(), title("24c  Vær, Spiller nå og Bluetooth"),
    sub("Vær fra Home Assistant"),
    step(1, "Velg hjemmets plassering i Home Assistant og legg til Meteorologisk institutt (Met.no) under Innstillinger → Enheter og tjenester. Koble deretter Radionette til Home Assistant."),
    step(2, "Hvis det finnes én værkilde, brukes den automatisk. Har du flere, åpne F12 og velg under Værkilde fra Home Assistant. Værskjermen viser kilde, enheter og sist oppdatert."),
    P("Met.no gir værvarsel, ikke nødvendigvis målte forhold. Sensorer fra en egen værstasjon kan vises i Home Assistants sensorliste; automatisk kobling av enkeltsensorer til værskjermen finnes ikke ennå. For Silsand hentes et varsel direkte fra MET når Home Assistant ikke har værdata. Andre steder krever foreløpig en værkilde i Home Assistant. Manglende data vises som --."),
    sub("Hva spiller nå?"),
    P("Spiller nå er en generell visning. Fil- og radiometadata samt innebygde omslag vises når Qt mottar dem. Hvis kilden mangler informasjon, brukes filnavn, kanalnavn eller reservebilde. Spotify-tittel, artist og eventuelt omslag vises fra Soloist når disse er tilgjengelige."),
    sub("Bluetooth"),
    P("Bluetooth-mottak fra telefon er fortsatt simulert. Det er noe annet enn å bruke en paret Bluetooth-høyttaler som lydutgang fra Pi; se neste side. Direkte Bluetooth til forsterkeren bruker ikke Radionettes EQ.", "WarnR"),
    P("Mer detaljert veiledning: docs/LYDKILDER_OG_VAER.md."),
]

story += [
    page(), title("24d  Første lydtest med Bluetooth-høyttaler"),
    P("Bruk en Bluetooth-høyttaler til å teste Pi før JAB6 og høyttalere er montert. Dette er forberedt, men ennå ikke testet på fysisk Raspberry Pi. Du trenger Pi OS med skrivebord, skjerm, mus og tastatur."),
    step(1, "Sett Bluetooth-høyttaleren i paringsmodus etter høyttalerens egen veiledning. Koble den fra telefonen hvis den allerede er opptatt."),
    step(2, "På Pi-skrivebordet: klikk Bluetooth-symbolet på oppgavelinjen, velg legg til enhet, velg høyttaleren og bekreft paring. Menytekster kan variere mellom OS-versjoner."),
    step(3, "Klikk lydsymbolet på oppgavelinjen og velg høyttaleren som lydutgang. Begynn med lavt volum og kontroller gjerne først lyd fra en annen app."),
    step(4, "Start Radionette og trykk F12. Under Lokal lyd og equalizer: trykk Oppdater lydutganger og velg høyttaleren, eventuelt systemets standardutgang hvis den peker til høyttaleren."),
    step(5, "Trykk Velg testtone, Klargjør lyd og Spill. Øk appvolumet forsiktig. Den lave tonen varer tre sekunder, blir laget midlertidig og spilles ikke automatisk. Prøv en egen musikkfil eller nettradio hvis den er vanskelig å høre."),
    step(6, "Lukk panelet med ×. Bla til equalizer, spektrum og VU. Test musikk og bytt skjerm mens du lytter. Bluetooth kan gi forsinkelse mellom visning og lyd."),
    sub("Hvis du ikke hører lyd"),
    P("Kontroller at høyttaleren er tilkoblet Pi, riktig utgang er valgt både i OS og Radionette, og at system-, høyttaler- og appvolum ikke er null. Oppdater utganger og klargjør på nytt. Test med en lokal fil. Ikke alle Qt-lydformater og høyttalere er verifisert på Pi."),
    P("Lokale filer og nettradio via Radionettes lydmotor bruker EQ også til Bluetooth-utgang. Spotify gjennom EQ på Pi og Bluetooth-mottak fra telefon er ikke implementert eller testet. I²S og JAB6 trengs ikke til denne testen.", "WarnR"),
    P('Detaljert veiledning: docs/BLUETOOTH_HOYTTALER_PI.md. <link href="https://pip-assets.raspberrypi.com/categories/1259-audio-camera-and-display/documents/RP-008124-WP-1-Choosing%20an%20Audio%20option.pdf" color="#8f5a16">Raspberry Pis informasjon om lyd og Bluetooth</link>.', "SmallR"),
]

story += [
    page(), title("25  Administratormeny og skjermtilpasning"),
    P("Skjermåpningen og skjermen må måles før innstillingene velges. Bildets bredde, høyde og plassering kan justeres; ulike bredde- og høydeverdier kan strekke bildet."),
    Image(str(ROOT / "docs" / "images" / "manual_admin.png"), width=168*mm, height=91*mm, kind="proportional"),
    sub("Åpne administratormenyen"),
    step(1, "Bla til Om radioen / Identification, og trykk tre ganger på skjermen innen to sekunder."),
    step(2, "Skriv det midlertidige passordet <b>admin</b> og trykk Lås opp. Skjermtastatur eller tilkoblet tastatur kan brukes."),
    step(3, "Under Bilde justeres bredde, høyde og plassering. Endringene lagres automatisk. Skjermer styrer rekkefølge og utvalg; Lysstyrke justerer lyset."),
    step(4, "Velg Passord, oppgi gjeldende passord og et nytt passord på 8–128 tegn to ganger. Trykk Endre, og bytt midlertidig passord før vanlig bruk. Lukk låser menyen igjen."),
    P("Passordet beskytter bare den lokale adminmenyen; det erstatter ikke operativsystemets, Home Assistants eller Spotifys sikkerhet. Etter fem feil forsøk venter du 30 sekunder. Personer med tilgang til operativsystemet kan tilbakestille passordet.", "WarnR"),
    page(), title("25a  Engangsoppsett og glemt passord"),
    sub("Engangsoppsett når skjermen er montert"),
    step(1, "Lukk Radionette. På Windows dobbeltklikker du setup-screen-windows.bat i prosjektmappen. På Pi åpner du Terminal i prosjektmappen og kjører:"),
    code("sh scripts/setup_display.sh --fullscreen"),
    step(2, "Juster bredde, høyde, venstre/høyre og opp/ned mens du ser forhåndsvisningen. Trykk Lagre og avslutt for å bruke innstillingene. Avbryt lagrer ikke. Tilbakestill bilde setter standardverdier i forhåndsvisningen."),
    step(3, "Start Radionette og kontroller at hele bildet vises og at berøringspunktene stemmer. Den fysiske skjermen og Pi er ennå ikke testet; egen kalibrering av touchdriver kan være nødvendig."),
    sub("Hvis adminpassordet glemmes"),
    P("Lukk Radionette. Fra lokal terminal i prosjektmappen kan du tilbakestille bare administratorpassordet til den midlertidige standarden. Dette krever tilgang til radioens operativsystem."),
    code("Windows: .\\setup-screen-windows.bat --reset-admin --confirm-reset-admin\nPi: sh scripts/setup_display.sh --reset-admin --confirm-reset-admin"),
    P("Endre passordet igjen etter tilbakestillingen. Det egendefinerte passordet lagres som saltet hash i lokal database; databasen og private nøkler inngår ikke i overføringspakken. Hele veiledningen står i docs/ADMIN_OG_SKJERM.md.", "SmallR"),
]

story += [
    page(), title("26  Radiohvile og kontinuerlig drift"),
    P("Radiohvile gir en avslått radiovisning mens Raspberry Pi og Home Assistant fortsetter å kjøre."),
    sub("Sett radioen i hvile"),
    step(1, "Hold høyre vriknapp, nummer 5, inne. På PC kan du også trykke F8 eller velge Sett radio i hvile i F12-panelet."),
    step(2, "Lokal lyd og nettradio stoppes, og programmet viser svart skjerm. Kilden beholdes for et senere, nytt avspillingsvalg."),
    step(3, "Berør skjermen, trykk en tast, bruk en encoder eller send en fjernkontrollkommando for å vekke radioen. Første handling vekker bare. Oppstartsbildet vises og deretter klokken, uten at musikken starter automatisk."),
    P("Spotify Soloist tilbyr ikke en egen stop-kommando: appen sender pause og deaktivering av aktiv enhet. Dette er prøvd med Spotify på Windows, men ikke med Raspberry Pi.", "SmallR"),
    sub("Hva er fysisk slått av?"),
    P("Svart bilde er implementert i programvaren. Det er ikke bekreftet at skjermens baklys eller strøm slås av. JAB6-forsterkeren styres ikke fysisk ennå. Raspberry Pi, Radionette og Home Assistant fortsetter i bakgrunnen.", "WarnR"),
    sub("Pi på hele døgnet"),
    P("Bruk en egnet strømforsyning, aktiv kjøler og god lufting i kabinettet. Home Assistant lagrer historikk til disk; ta sikkerhetskopier og følg med på minnekortets kapasitet og tilstand. Kontroller temperatur og stabilitet når hele radioen er bygget."),
    P('Les mer: <link href="https://www.raspberrypi.com/products/raspberry-pi-5/" color="#8f5a16">Raspberry Pi 5</link> og <link href="https://www.home-assistant.io/integrations/recorder/" color="#8f5a16">Home Assistant Recorder</link>. Utførlig veiledning: docs/RADIO_HVILE.md.', "SmallR"),
]

story += [
    page(), title("27  Forsterker – automatisk styring"),
    P("Forberedt funksjon: Avspilling ber om forsterker på. Etter 10 minutter uten avspilling bes det om hvile; ny avspilling starter tiden på nytt. Langt trykk på høyre vriknapp ber om hvile straks."),
    P("VIKTIG: Dette er foreløpig simulert programvarelogikk. Ingen fysisk GPIO-driver er koblet til, og programmet kan ikke bekrefte at JAB6 er slått av eller på.", "WarnR"),
    sub("Mulig signal fra Raspberry Pi"),
    P("WONDOMs JAB6 Application Note viser SHDN på J23 pinne 7 og GND på pinne 2. Shutdown er aktiv-lav i dokumentert standardoppsett. Ekstern styring avhenger av moduloppsett og SW1. Et passende grensesnitt mellom Pi og JAB6 må velges etter at faktisk kort og signal er kontrollert. Ikke koble GPIO direkte til en ukjent inngang eller forsterkerens strømforsyning."),
    P("Kontroller kortrevisjon, pinnenummerering, signalnivå, polaritet og om signalet skal holdes eller pulseres. Bekreft om funksjonen betyr standby eller fysisk strømutkobling. Test oppstart uten høyttalersmell før bruk."),
    sub("Hvilke lydkilder registreres?"),
    P("Radionettes lokale lyd og nettradio følges av lydmotoren. Spotify følges når Soloist rapporterer aktiv avspilling. AUX eller Bluetooth direkte til JAB6 omgår registreringen og kan ikke automatisk styre denne logikken."),
    P('Kilde: <link href="https://www.manualslib.com/manual/4665404/Wondom-Jab6.html?page=4" color="#8f5a16">WONDOM JAB6 Application Note, side 4</link>. Detaljer: docs/JAB6_STYRING.md.', "SmallR"),
]

story += [
    page(), title("28  Varmepumpe med MELCloud"),
    P("Radionette styrer kompatible klimaenheter gjennom Home Assistant. MELCloud-oppsettet gjøres i Home Assistant; den vanlige MELCloud-appen kan fortsatt brukes."),
    sub("Koble til første gang"),
    step(1, "Kontroller først at varmepumpen fungerer i Mitsubishis app. Åpne Home Assistant på telefon eller PC."),
    step(2, "Velg Innstillinger → Enheter og tjenester → Legg til integrasjon. Søk etter MELCloud eller MELCloud Home, avhengig av tjenesten og adapteren din, og følg innloggingen der."),
    step(3, "Kontroller at varmepumpens klimaenhet vises i Home Assistant. I Radionette åpner du Administrator → Hjem og kobler til samme Home Assistant med tilgangsnøkkel."),
    step(4, "Åpne Smarthjem → Klima, velg varmepumpen og sammenlign temperatur og modus med Home Assistant. Endre én innstilling og kontroller at den faktisk når fram."),
    sub("Slik brukes klimaskjermen"),
    P("Pluss og minus endrer ønsket temperatur. Hold inne for å endre flere trinn; kommandoen sendes når du slipper. Velg driftsmodus, vifte eller luftretning i listene som enheten støtter. Sveip i kontrollområdet for å se flere valg. Velg Av under driftsmodus dersom enheten tilbyr dette."),
    P("MELCloud krever normalt internett. Status kan være forsinket, og funksjoner varierer med modell og Home Assistant-versjon. Kun simulert Home Assistant-server er testet; faktisk MELCloud, varmepumpe og Raspberry Pi må testes etter installasjon.", "WarnR"),
    P('Veiledninger: <link href="https://www.home-assistant.io/integrations/melcloud/" color="#8f5a16">MELCloud i Home Assistant</link> · <link href="https://www.home-assistant.io/integrations/melcloud_home/" color="#8f5a16">MELCloud Home</link>. Detaljer: docs/MELCLOUD.md.', "SmallR"),
]

story += [
    page(), title("29  To varmepumper og lysstyrke"),
    sub("Prøv klimastyringen uten tilkobling"),
    P("Åpne Smarthjem → Klima og trykk Vis demo med to varmepumper. Velg stue eller 2. etasje og prøv temperatur og modus. Verdiene er eksempler og ingen kommandoer sendes. Når Home Assistant kobles til, avsluttes demoen."),
    Image(str(ROOT / "docs" / "images" / "climate_demo.png"), width=168*mm, height=95*mm, kind="proportional"),
    P("SIMULERING: Skjermbildet viser eksempelverdier, ikke faktisk tilstand i huset.", "SmallR"),
    sub("Automatisk lys på bildet"),
    step(1, "Trykk tre ganger på Om radioen, lås opp administrator og velg Lysstyrke. For nye oppsett er automatisk bildedemping valgt som standard."),
    step(2, "Velg en Home Assistant-lyssensor som måler lux. Maks / reserve styrer høyeste bildelys og brukes som fast nivå hvis sensor ikke er valgt eller blir utilgjengelig."),
    P("Dette demper appbildet. Skjermens fysiske baklys styres ikke ennå. Raspberry Pi har ingen innebygd lyssensor. Eksisterende oppsett beholder sitt lagrede valg.", "WarnR"),
    P("Wi-Fi og scener finnes under Administrator → Wi-Fi og Administrator → Scener. Home Assistant-tilkobling, sted og eierskifte finnes under Administrator → Hjem. Detaljer: docs/ADMIN_OG_SKJERM.md og docs/MELCLOUD.md.", "SmallR"),
]

story += [
    page(), title("30  Vekking av JAB6 – undersøkte løsninger"),
    sub("Førstevalg: JAB6s styreinngang"),
    P("WONDOMs dokument for standardmodulene viser J23 pinne 7 (SHDN) og pinne 2 (GND), med en holdende bryter. Shutdown er angitt aktiv-lav. SW1 på MAT-ADAU1701 må stå i S.S.-posisjon. En Pi-styrt, potensialfri kontakt kan undersøkes når det faktiske kortet er tilgjengelig."),
    P("Et normalt lukket relé kan i prinsippet holde shutdown aktiv når reléet er strømløst og åpne kontakten ved avspilling. Relédriverens oppførsel under Pi-oppstart og feil må også kontrolleres; en normalt lukket kontakt er alene ingen garanti for sikker oppstart."),
    P("IKKE koble reléspole eller ukjent styrespenning direkte til GPIO. Raspberry Pi bruker 3,3 V logikk. Bekreft kortrevisjon, kontaktretning, signalnivå og faktisk funksjon før tilkobling. JAB6 og strømforsyningen kan fortsatt bruke strøm i standby.", "WarnR"),
    sub("Alternativ: styring av strømforsyningen"),
    P("En egnet strømforsyning kan ha separat remote på/av. MEAN WELL RSP-750-48 er et teknisk eksempel med potensialfri styrekontakt, ikke et valgt produkt. Den er stor, har vifte og må dimensjoneres. Dens 12 V-styresignal skal ikke kobles direkte til Pi. Pi trenger egen kontinuerlig egnet 5 V-forsyning. Nettspenning krever kvalifisert installasjon."),
    sub("Dette gjenstår før fysisk bruk"),
    P("Den simulerte programlogikken følger avspillerstatus, ikke dokumentert fysisk lyd. Fysisk løsning må vekke forsterkeren før musikken starter, vente målt tid og fase lyden inn. Mål oppvåkning, støtlyd og hvileforbruk; test Pi-oppstart, krasj og strømbortfall. Direkte AUX/Bluetooth til JAB6 omgår dagens registrering."),
    P('Kilder: <link href="https://www.audiophonics.fr/en/index.php?controller=attachment&amp;id_attachment=100134" color="#8f5a16">WONDOM JAB6 External Control, s. 2 og 4</link> · <link href="https://www.meanwell.com/Upload/PDF/RSP-750/RSP-750-SPEC.PDF" color="#8f5a16">MEAN WELL RSP-750</link>. Utdypende vurdering: docs/JAB6_STYRING.md.', "SmallR"),
]

class ManualDocTemplate(SimpleDocTemplate):
    def beforeDocument(self):
        self._chapter_counter = 0

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and getattr(flowable, "_toc_entry", False):
            self._chapter_counter += 1
            name = flowable.getPlainText()
            key = "chapter-%03d" % self._chapter_counter
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(name, key, level=0, closed=False)
            # Keep the printed contents readable; the PDF outline retains all headings.
            highlights = ("Start her -", "Enlinjeskjema -", "Bli kjent med", "Kobling 01b", "Innkjøpsliste - deler", "Installasjon 01 -", "Slik brukes", "Kabinettet -", "24a ", "24c ", "24d ", "5a ", "5b ")
            if name.startswith(highlights) or re.match(r"^\d+\s", name):
                self.notify("TOCEntry", (0, name, self.page, key))

def footer(canvas, doc):
    canvas.saveState()
    w, h = doc.pagesize
    canvas.setStrokeColor(colors.HexColor("#d1c2aa"))
    canvas.line(20*mm, h-14*mm, w-20*mm, h-14*mm)
    canvas.setFont("ArialBold", 7)
    canvas.setFillColor(gold)
    canvas.drawString(20*mm, h-11*mm, "RADIONETTE  /  SYMFONI SUPER DX")
    canvas.setFont("Arial", 7)
    canvas.setFillColor(dark)
    canvas.drawRightString(w-20*mm, h-11*mm, "INSTALLASJON  |  0.33")
    canvas.setStrokeColor(gold)
    canvas.line(20*mm, 16*mm, w-20*mm, 16*mm)
    canvas.setFont("Arial", 7.5)
    canvas.setFillColor(dark)
    canvas.drawString(20*mm, 11*mm, "RADIONETTE  /  INSTALLASJON OG TILKOBLING")
    canvas.drawRightString(w-20*mm, 11*mm, str(doc.page))
    canvas.restoreState()

doc = ManualDocTemplate(str(OUT), pagesize=(210*mm, 297*mm), leftMargin=21*mm, rightMargin=21*mm, topMargin=19*mm, bottomMargin=22*mm, title="Radionette - Installasjon og tilkobling", author="Radionette")
doc.multiBuild(story, onLaterPages=footer)
print(OUT)
