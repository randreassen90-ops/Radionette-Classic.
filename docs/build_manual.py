"""Generate the Radionette installation manual (requires reportlab and Pillow)."""
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether
from reportlab.platypus.tableofcontents import TableOfContents

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "output" / "pdf" / "Radionette_installasjon_og_tilkobling_v19.pdf"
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
styles.add(ParagraphStyle(name="HeadingR", fontName="ArialBold", fontSize=16, leading=20, textColor=dark, spaceAfter=9))
styles.add(ParagraphStyle(name="SubR", fontName="ArialBold", fontSize=11, leading=15, textColor=gold, spaceBefore=9, spaceAfter=4, keepWithNext=True))
styles.add(ParagraphStyle(name="BodyR", fontName="Arial", fontSize=10.3, leading=14.5, textColor=dark, spaceAfter=7))
styles.add(ParagraphStyle(name="SmallR", fontName="Arial", fontSize=8.8, leading=12, textColor=dark, spaceAfter=4))
styles.add(ParagraphStyle(name="CodeR", fontName="Courier", fontSize=8, leading=11, textColor=dark, backColor=light, borderPadding=6, spaceAfter=7))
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
def page(): return PageBreak()
def table(rows, widths):
    data = [[P(str(c), "SmallR") for c in row] for row in rows]
    t = Table(data, colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#eadbc3")), ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, light]), ("VALIGN", (0,0), (-1,-1), "TOP"), ("LEFTPADDING", (0,0), (-1,-1), 6), ("RIGHTPADDING", (0,0), (-1,-1), 6), ("TOPPADDING", (0,0), (-1,-1), 4), ("BOTTOMPADDING", (0,0), (-1,-1), 4), ("LINEBELOW", (0,0), (-1,0), .7, gold)]))
    return t

story = []
story += [Spacer(1, 13*mm), P("RADIONETTE", "TitleR"), P("Classic Edition  |  Rebuilt by Robert Andreassen", "SubtitleR"), P("Installasjon, tilkobling og testing", "HeadingR"), P("Praktisk manual for Windows-prototypen og planlagt Raspberry Pi 5, WONDOM JAB6, Hue og Reolink.")]
img = Image(str(ROOT / "docs" / "images" / "radionette_verksted.png"), width=165*mm, height=110*mm, kind="proportional")
story += [Spacer(1, 4*mm), img, P("Konseptillustrasjon basert på det opplastede Radionette-kabinettet.", "SmallR"), Spacer(1, 3*mm), P("VERSJON 0.19  |  Arbeidsmanual  |  Desember 2026", "SmallR"), P("Viktig: Windows-programmet er testet med simulerte tjenester. Kobling til ekte Pi, JAB6, Hue og Reolink er ikke verifisert.", "WarnR"), page()]

toc = TableOfContents()
toc.levelStyles = [ParagraphStyle(name="ContentsEntry", fontName="Arial", fontSize=9.6, leading=12.0, leftIndent=3*mm, firstLineIndent=-3*mm, textColor=dark, spaceBefore=0)]
toc.tableStyle = [("LEFTPADDING", (0,0), (-1,-1), 0), ("RIGHTPADDING", (0,0), (-1,-1), 0), ("TOPPADDING", (0,0), (-1,-1), 1), ("BOTTOMPADDING", (0,0), (-1,-1), 1)]
toc.dotsMinLevel = 0
story += [P("Innhold", "TitleR"), P("Trykk på en overskrift for å åpne kapitlet. Sidetallene er oppdatert automatisk.", "SmallR"), Spacer(1, 4*mm), toc, page()]

from pc_pi_manual import pdf_flowables
story += pdf_flowables(title, P, page, code)

story += [
    title("Start her - veien fra idé til ferdig radio"),
    P("Denne manualen følger prosjektet fra Windows-prototypen til den planlagte radioen. Bruk oversiktene først, og gå deretter til kapitlet for delen du arbeider med."),
    table([
        ["Når", "Dette gjør du", "Hvor i manualen"],
        ["Nå", "Bli kjent med skjermene og prøv appen på Windows.", "Bruk radioen / kapittel 2"],
        ["Når kabinettet åpnes", "Mål skjermåpning, dybde og festepunkter. Velg skjerm og høyttalere etter faktiske mål.", "Kabinettoversikt / kapittel 3"],
        ["Når Raspberry Pi kommer", "Installer systemet og test skjerm og app før mer maskinvare kobles til.", "Kapittel 15-16"],
        ["Før endelig sammenkobling", "Kontroller strøm, GPIO, JAB6, høyttalere og kontaktretning mot faktisk utstyr.", "Kapittel 4-5 og 13-14"],
        ["Etter installasjon", "Koble til Home Assistant, Hue og Zigbee én enhet av gangen og dokumenter resultatet.", "Kapittel 7, 8 og 19"]
    ], [34*mm, 91*mm, 43*mm]),
    sub("Hva er sikkert, og hva er fortsatt et forslag?"),
    P("Windows-appen er testet med lokale testfiler og testtjenester. Raspberry Pi 5, fysiske vribrytere, JAB6, SMLight, Hue, kamera og faktisk berøringsskjerm er ennå ikke testet sammen i dette prosjektet."),
    P("Illustrasjonene er prinsipielle. De viser ikke bekreftet intern plassering, fysisk kontaktorientering eller et godkjent skjema for nettspenning.", "WarnR"),
    page(),
    title("Slik brukes Radionette"),
    P("Radioen betjenes med de fem planlagte vribryterne. Smarthjemsiden er i tillegg laget for berøring. På Windows kan du prøve funksjonene med tastatur og F12-panelet."),
    table([
        ["Betjening", "Standardfunksjon", "Prøv på Windows"],
        ["Knapp 1", "Volum", "Venstre / høyre"],
        ["Knapp 2", "Bass; på EQ-skjermen velges bånd", "Q / A"],
        ["Knapp 3", "Diskant; på EQ-skjermen justeres valgt verdi", "W / S"],
        ["Knapp 4", "Bytt skjermbilde", "Pil opp / ned"],
        ["Knapp 5", "Neste / forrige; trykk for spill / pause", "N / P og mellomrom"]
    ], [37*mm, 84*mm, 47*mm]),
    sub("Nettradio"),
    P("Trykk F12, velg NRK P1 Troms, P2 eller P3 under Nettradio og trykk Klargjør nettradio. Trykk Spill og øk volumet forsiktig. Når nettradio er klargjort, kan mediehjulet eller N/P velge kanal. Direktestrømmene krever internett og er ikke verifisert i prosjektet."),
    sub("Lyd og equalizer"),
    P("Velg lydutgang og lokale lydfiler i F12. Equalizeren behandler lokal lyd og nettradio gjennom lydmotoren. Den endrer ikke JAB6s interne DSP, delefilter eller høyttalerbeskyttelse. Start med lavt nivå."),
    sub("Smarthjem"),
    P("Koble Home Assistant til Radionette i F12. Lys, scener, kamera og sensorer kan deretter vises der integrasjonen støtter det. Energisiden krever at relevante sensorer velges. Uten Home Assistant er enkelte sider tydelig merket som simulering."),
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
    Image(str(ROOT / "docs" / "images" / "manual_oversikt.png"), width=168*mm, height=98*mm, kind="proportional"),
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

story += [title("1  Les dette først"), P("Denne manualen hjelper deg fra dagens Windows-simulator til en fremtidig installasjon. Raspberry Pi 5 Model B med 4 GB er valgt. Elektronikken og Pi-installasjonen er ennå ikke testet i prosjektet."), sub("Status for delene"), table([
 ["Del", "Status"], ["Windows / Radionette", "Starter og er testet. Lokal lyd og EQ er implementert og testet på Windows; uten aktiv lyd er enkelte visninger simulert."], ["Home Assistant / Hue / Reolink", "Klient er testet mot lokale testtjenester; ekte bridge, kamera og server gjenstår."], ["Raspberry Pi 5 / JAB6", "Maskinvare valgt. Valgfri GPIO-driver er implementert, men ikke fysisk testet. Lyd, DSP, automatisk oppstart og kontrollert avslutning er ikke ferdig integrert."], ["Fem Bourns-encodere", "Anbefalt: PEC11R-4215F-S0024. GPIO-driver er testet med simulerte pinner; fysisk montering er ikke testet."],
 ], [53*mm, 115*mm]), sub("Anbefalt rekkefølge"), P("1. Test programmet på Windows.  2. Klargjør Pi og skjerm.  3. Installer Home Assistant valgfritt.  4. Legg til Hue og kamera.  5. Fullfør separat gjennomgang av strøm, encodere og JAB6.  6. Bygg og test ett grensesnitt om gangen."), P("Arbeid på nettspenning, strømforsyning og effektforsterker må utføres av person med nødvendig kompetanse. Slå av og koble fra alle forsyninger før kabling. Bekreft spenninger og polarisering før oppstart.", "WarnR"), sub("Symboler og begreper"), P("GPIO er datamaskinens digitale tilkoblinger. Fysisk pinnenummer beskriver plasseringen på 40-pinners kontakten; BCM/GPIO er signalets nummer. De to numrene er ikke like. I²S er digital lyd, ikke strømforsyning."), page()]

story += [title("2  Start og test på Windows"), sub("På denne PC-en"), step(1, "Åpne prosjektmappen Radionette og dobbeltklikk <b>run-windows.bat</b>."), step(2, "Bruk pil opp/ned for å bytte skjerm, venstre/høyre for volum, F11 for fullskjerm og F12 for simulatorpanelet. F5 viser oppstarten på nytt."), step(3, "I F12-panelet kan du prøve fem simulerte encodere og ulike sensorverdier. Smarthjem uten Home Assistant er simulert."), P("Hvis .venv mangler, installer Python 3.12 (64-bit), åpne PowerShell i prosjektmappen og kjør:"), code("py -3.12 -m venv .venv\n.\\.venv\\Scripts\\python.exe -m pip install -r requirements.txt\n.\\run-windows.bat"), sub("Automatisk test"), code('.\\.venv\\Scripts\\python.exe -m unittest discover -s tests -p "test_*.py"'), P("Forvent avslutning med OK. Testene bruker lokalt opprettede testtjenester og verifiserer ikke at fysisk utstyr virker."), sub("Enkel funksjonskontroll"), bullet("Bla gjennom skjermene og kontroller at logo, klokke og gyllen grafikk vises uten avkutting."), bullet("Prøv simulatorens dreie- og trykkhendelser og kontroller at skjerm- og volumvalg reagerer."), bullet("Kontroller at simulerte sensorer ikke forveksles med faktiske målinger."), P("Uten aktivert lydkilde er avspilling, volum, spektrum og VU simulert. Bluetooth er simulert. Radioen er planlagt uten batteri. F12 kan lukkes med Escape.", "WarnR"), page()]

story += [title("3  Raspberry Pi 5 og oversikt"), P("Valgt datamaskin: Raspberry Pi 5 Model B, 4 GB (SC1111). Bruk Raspberry Pi OS 64-bit med grafisk skrivebord, lagringsmedium, kjøling og egnet USB-C-forsyning. Offisiell 27 W forsyning er et naturlig utgangspunkt; følg kravene for faktisk tilkoblet utstyr."), sub("Planlagt signalvei"), table([
 ["Fra", "Til", "Status"], ["Fem encodere", "Pi 40-pinners GPIO: A, B og trykk per encoder", "Valgfri driver; utestet på Pi"], ["Pi", "JAB6 I²S-inngang J6: klokker og lyddata", "Må kontrolleres og testes"], ["JAB6 høyttalerutganger", "Høyttalere etter valgt kanal- og DSP-oppsett", "Må prosjekteres"], ["Berøringsskjerm", "Pi skjermgrensesnitt + eventuell USB for berøring", "Avhenger av skjermmodell"], ["Hue Bridge / Reolink", "Hjemmenettverk → Home Assistant → Radionette", "Programvare forberedt"], ["Forsyning Pi / JAB6", "Separate riktige forsyninger for hver enhet", "Må prosjekteres"],
 ], [38*mm, 91*mm, 39*mm]), sub("Klargjør operativsystemet"), step(1, "Installer Raspberry Pi OS 64-bit med skrivebord via Raspberry Pi Imager. Sett opp bruker, nettverk og skjerm etter Pi-veiledningen."), step(2, "Overfør prosjektmappen uten personlige nøkler. Bekreft at skjerm, tastatur og nettverk fungerer før du kobler til øvrig elektronikk."), step(3, "Installer kompatibel Python, venv, Qt-avhengigheter og prosjektets requirements. Pakkekombinasjon og skjermdriver må prøves på Pi; Windows-miljøet kan ikke kopieres direkte."), code("python3 -m venv .venv\n. .venv/bin/activate\npython -m pip install -r requirements.txt\npython -m radionette.app"), P("Kommandoene er et startpunkt, ikke en verifisert Pi-installasjon. Fullskjerm, grafikk, codec, oppstartstjeneste og GPIO krever individuell testing. Ikke installer systemd-eksemplet ukritisk.", "WarnR"), page()]

story += [title("4  Fem vribrytere - koblingsforslag"), P("Dette er et <b>forslag for fem passive, mekaniske inkrementale encodere med separat trykknapp</b>. Anbefalt modell er <b>Bourns PEC11R-4215F-S0024</b>: 24 hakk, 24 pulser per omdreining, 15 mm flat 6 mm aksel og momentan trykknapp. Sjekk at aksellengde, knott og panel passer før bestilling. Velg ikke denne modellen som bekreftet eksisterende del uten å kontrollere merkingen."), P("For hver passiv encoder: A og B går til hver sin GPIO-inngang, felles C til GND. Den ene trykknappkontakten går til valgt inngang, den andre til GND. Den valgfrie driveren setter inngangene med pull-up til 3,3 V. Inngangene skal aldri kobles til 5 V."), table([
 ["Knapp / tenkt funksjon", "A: BCM / fysisk", "B: BCM / fysisk", "Trykk: BCM / fysisk"],
 ["1  Volum", "17 / 11", "27 / 13", "22 / 15"], ["2  Bass", "23 / 16", "24 / 18", "25 / 22"], ["3  Diskant", "5 / 29", "6 / 31", "13 / 33"], ["4  Skjermvalg", "16 / 36", "26 / 37", "4 / 7"], ["5  Mediekontroll", "7 / 26", "8 / 24", "9 / 21"],
 ], [50*mm, 38*mm, 38*mm, 42*mm]), Spacer(1,4*mm), P("GND kan eksempelvis hentes fra fysisk pinne 6. Bekreft plassering av pinne 1 på kortet med Raspberry Pis offisielle pinnekart; ikke tell fra kortets motsatte ende."), P("GPIO aktiveres bare med konfigurasjonsfil og flagg som beskrevet senere. Pinnevalget er ikke godkjent mot valgt skjerm, andre tillegg eller endelig I²S-konfigurasjon; særlig GPIO 7-9 brukes også til SPI. Ikke koble etter tabellen før konflikter og encoderens kontakter er kontrollert.", "WarnR"), sub("Kontroll før strøm"), bullet("Mål A-C og B-C med multimeter mens akselen roteres; målingene skal variere som i aktuelt datablad. Mål trykknappen separat."), bullet("Kontroller at ingen GPIO har forbindelse til 5 V og at ingen løse ledere kan kortslutte. Hold kabler korte og merk begge ender."), bullet("Bruk GPIO-diagnostikken til å teste én encoder av gangen, retning, kort/langt trykk og avprelling. Bytt logisk retning i programvaren om mulig."), page()]

story += [title("4a  Illustrert kobling - encoder"), P("Forslaget benytter fem like passive Bourns PEC11R-4215F-S0024. Figuren viser den første av dem; se tabellen på forrige side for de øvrige. Betegnelsene gjelder elektrisk funksjon, ikke fysisk orientering."), Image(str(ROOT / "docs" / "images" / "encoder_prinsipp.png"), width=168*mm, height=105*mm, kind="proportional"), sub("Bestilling og montering"), P("Kjøp fem identiske deler med momentan trykknapp og eventuelt en ekstra til testing. Det er en horisontal, bakovervendt PCB-versjon: sjekk mekaniske mål, paneltykkelse, aksellengde og valgt knapp mot Bourns' datablad. Bruk egnet kretskort eller feste og strekkavlastning."), P("Identifiser A, C, B og de to separate trykkterminalene fra databladets tegning for 4-varianten. Bekreft med multimeter før kabling. Figurens ledninger er symbolske; den viser ikke plassering eller farge på faktiske pinner."), P("GPIO-tilordningen er et designforslag og aktiveres bare når du ber om det. Bekreft at skjerm/HAT ikke bruker de valgte pinnene. GPIO 7-9 har alternative SPI-funksjoner. GPIO 22-27 er også mulige ekstra I²S-datalinjer på Pi 5; I²S-oppsettet må derfor begrenses til kanal 0 og kontrolleres for konflikter før tilkobling.", "WarnR"), page()]

story += [title("5  JAB6, lyd, skjerm og strøm"), sub("JAB6 og digital lyd"), P("WONDOMs JAB6 I²S-notat beskriver <b>J6 som I²S-inngang</b> og J5 som I²S-utgang. For den dokumenterte MAT-ADAU1701-konfigurasjonen velger SW2 master/slave. Dokumentasjonen omtaler slave-inngang med tre I²S-signaler uten MCLK. Sjekk at kort, modul og revisjon samsvarer med dokumentasjonen før du bruker disse betegnelsene."), P("Følg signalkartet på neste side: Pi fysisk 12/GPIO18 til BCLK, fysisk 35/GPIO19 til LRCLK, fysisk 40/GPIO21 til DATA, og GND til GND på J6. I dokumentert oppsett settes MAT-ADAU1701 SW2 til S; Pi må settes opp som klokkeprodusent. Verifiser J6 sin fysiske pinnerekkefølge, signalnivåer og kortrevisjon mot produsentens skjema. J6 +5 V og MCLK kobles ikke til i dette eksemplet."), P("Lokal filavspilling og programvarevolum er implementert, men Pi, I²S og JAB6 er ikke testet. Ingen direkte JAB6-DSP-styring er implementert. Verifiser JAB6 separat med dokumentert lydkilde før integrasjon. Start med lavt nivå og egnede testhøyttalere."), sub("Høyttalere og forsterkerforsyning"), P("Velg JAB6s kanalmodus og kontroller tilhørende pluss/minus-utganger, impedans, effekt, kjøling, sikring og forsyning i akkurat din JAB6-manual. Ikke anta at høyttalerens minus er jord; aldri koble utganger sammen med mindre produsenten eksplisitt angir det for valgt modus. Koble ikke høyttalerutganger til Pi."), sub("Skjerm og grønn LED"), P("Bruk skjermens egen manual for HDMI/DSI, eventuell USB-berøring og separat strøm; skjermmodell er ikke oppgitt. GPIO-styrt LED krever egnet seriemotstand eller driver og bekreftet polaritet; funksjonen er ikke implementert."), sub("Strøm og avslutning"), P("Pi og forsterker har separate forsyninger. Felles signalreferanse, eventuell galvanisk isolasjon, sikring, strømsekvens og beskyttelse må dimensjoneres for faktisk oppsett. Radioen er planlagt uten batteri. Raspberry Pi må få tid til kontrollert avslutning før strømmen brytes; dette er ikke utviklet ennå.", "WarnR"), page()]

story += [title("5a  Illustrert I²S-kobling"), P("Dette er forbindelsen som er beskrevet i Sure Electronics sitt JAB6-notat for Raspberry Pi. Kartet bruker signalnavn; det angir ikke orienteringen til J6-kontakten. Raspberry Pi 5 I²S0 er klokkeprodusent, og JAB6-inngangen er mottaker."), Image(str(ROOT / "docs" / "images" / "pi_jab6_i2s.png"), width=168*mm, height=105*mm, kind="proportional"), table([["Raspberry Pi 5", "JAB6 J6", "Funksjon"], ["GPIO18 / fysisk 12", "BCLK", "Bitklokke fra Pi"], ["GPIO19 / fysisk 35", "LRCLK", "Venstre/høyre-klokke fra Pi"], ["GPIO21 / fysisk 40", "DATA", "Digital lyd fra Pi"], ["GND / fysisk 6", "GND", "Felles signalreferanse"], ["Ingen forbindelse", "+5 V og MCLK", "Ikke tilkoblet i dette eksemplet"]], [55*mm, 44*mm, 69*mm]), P("Pi og JAB6 forsynes separat. GND-forbindelsen er signalreferanse, ikke strømtilførsel til forsterkeren. Velg aldri fysisk kontaktposisjon etter denne skjematiske tegningen: identifiser J6 og dens merkede signaler i dokumentasjonen for faktisk kortrevisjon.", "WarnR"), P("Et manuelt eksperimentelt Pi 5 I²S0/ALSA-oppsett og testsignal er forberedt. Lokal filavspilling er implementert, men fysisk test gjenstår. Ikke anta at ett bestemt overlay virker på alle OS-versjoner eller at volumknappene styrer JAB6.", "SmallR"), page()]

story += [title("5b  Installer og test GPIO-driver"), P("Driveren er valgfri. Kontroller først pinnekart, HAT, SPI og I²S, og koble til med all strøm frakoblet. GPIO 7-9 kan brukes av SPI, og GPIO 22-27 av ekstra I²S-kanaler. Se detaljert veiledning i docs/RASPBERRY_PI_GPIO_I2S.md."), sub("Klargjør Raspberry Pi OS"), P("Eksempel for ny venv som kan bruke operativsystemets gpiozero og lgpio. På eksisterende venv må tilgangen til systempakker kontrolleres. Raspberry Pi OS og grafikkoppsettet er ikke testet på prosjektets Pi."), code("sudo apt update\nsudo apt install python3-gpiozero python3-lgpio python3-venv\ncd /sti/til/Radionette\npython3 -m venv --system-site-packages .venv\n. .venv/bin/activate\npython -m pip install -r requirements.txt\npython -c 'import gpiozero, lgpio'"), sub("Diagnostikk og oppstart"), code("cp config/encoders.pi5.example.json config/encoders.local.json\npython -m radionette.gpio_diagnostics config/encoders.local.json"), P("Drei og trykk én encoder om gangen. Kontroller begge retninger og trykk/slipp; avslutt med Ctrl+C. For feil retning: endre reverse til true. steps_per_event fra 1 til 8 kan justeres. Kjør ikke diagnostikken samtidig med appen."), code("python -m radionette.app --gpio-config config/encoders.local.json"), P("Vanlig oppstart uten flagget åpner ingen GPIO. Ugyldig konfigurasjon, opptatt pinne eller feil RP1-tilgang stopper eksplisitt GPIO-oppstart med feilmelding. Bruk vanlig bruker med GPIO-tilgang, ikke root. GPIO-driveren er testet med simulerte pinner, ikke en fysisk Pi.", "WarnR"), page()]

story += [title("5c  Eksperimentell I²S-test"), P("Ingen lydinnstillinger installeres automatisk. Raspberry Pi OS-overleggen hifiberry-dac kan forsøkes som generisk I²S-klokkeprodusent til JAB6. Det er ikke en JAB6-driver. ALSA-navnet kan vise HiFiBerry uten at et slikt kort er montert. Ekte Pi og JAB6 er ikke testet."), step(1, "Kontroller J6, SW2 og ledningene på forrige side med strømmen frakoblet. Bekreft kortrevisjon og kontakter i JAB6-manualen."), step(2, "Kontroller at hifiberry-dac finnes i /boot/firmware/overlays/README. Ta sikkerhetskopi av /boot/firmware/config.txt, legg manuelt til følgende linje én gang og start på nytt:"), code("dtoverlay=hifiberry-dac"), step(3, "Kjør aplay -l og aplay -L og velg korrekt lydkort. Lag en ny testfil med den medfølgende kommandoen; den spiller ikke av automatisk og overskriver ikke eksisterende fil:"), code("python -m radionette.i2s_test_tone /tmp/radionette-test.wav\naplay -l\naplay -L"), step(4, "Før avspilling: kontroller forsterker, høyttalere og inngangsvalg, og sett forsterkerens fysiske nivå lavt. Sett inn faktisk ALSA-kortnavn fra aplay -l:"), code("aplay -v -D plughw:CARD=KORTNAVN,DEV=0 /tmp/radionette-test.wav"), P("Signalet er 3 sekunder ved 48 kHz stereo og ca. -40 dBFS. Dette garanterer ikke trygt lydnivå. Kontroller ALSA-format, lyd, nivå og temperatur. Pi-klokke, I²S-format og JAB6s 24-bit inngang må verifiseres på faktisk utstyr. Radionette styrer lydstrømmens nivå, ikke forsterkerens interne volum.", "WarnR"), P("Fjern overlaylinjen og start på nytt for å angre. Full veiledning og kildehenvisninger: docs/RASPBERRY_PI_GPIO_I2S.md.", "SmallR"), page()]

story += [title("5d  Illustrert testrekkefølge"), Image(str(ROOT / "docs" / "images" / "testflyt.png"), width=168*mm, height=105*mm, kind="proportional"), P("Kontroller kabling først. Test GPIO-innganger før Radionette startes med GPIO aktivert. Test deretter I²S separat med valgt ALSA-enhet og lavt fysisk lydnivå."), Image(str(ROOT / "docs" / "images" / "radionette_komponenter.png"), width=140*mm, height=93*mm, kind="proportional"), P("Konseptillustrasjon basert på det opplastede kabinettet. Komponentene er illustrerte og viser ikke fysisk pinneplassering eller eksakt JAB6-kort.", "SmallR"), page()]

story += [title("6  Home Assistant i bakgrunnen"), P("Dette er valgfritt. Home Assistant Container kan kjøre ved siden av Radionette på Pi med Raspberry Pi OS. Container har ikke Home Assistant OS sin innebygde Supervisor/appbutikk. Når Pi er avslått, stopper også Home Assistant."), step(1, "Installer Docker Engine og Docker Compose på 64-bit Pi etter Home Assistants offisielle Linux-veiledning. Test at Docker fungerer før du fortsetter."), step(2, "Åpne terminal i prosjektmappen. Eksemplet under bruker prosjektets eksisterende versjonsfestede image. Kontroller at image-versjonen i compose.yaml finnes og er egnet før nedlasting."), code("cd deploy/homeassistant\nsudo docker compose config\nsudo docker compose pull\nsudo docker compose up -d --pull never"), step(3, "Åpne http://127.0.0.1:8123 på Pi og fullfør førstegangsoppsettet. Opprett en langvarig tilgangsnøkkel i brukerprofilens sikkerhetsinnstillinger."), step(4, "Åpne Radionette, trykk F12, finn Home Assistant, skriv http://127.0.0.1:8123 og tilgangsnøkkelen, og velg Koble til. En server på en annen maskin krever HTTPS med gyldig sertifikat."), P("Velger du sikker lagring, brukes operativsystemets nøkkellager. Dersom det ikke er tilgjengelig eller opplåst, beholdes nøkkelen bare for økten. Linux Secret Service og automatisk innlogging er ikke testet på Pi. Del aldri tilgangsnøkkelen."), sub("Stopp og sikkerhetskopi"), code("cd deploy/homeassistant\nsudo docker compose stop"), P("Konfigurasjonen ligger i deploy/homeassistant/data og inneholder sensitive opplysninger. Behold mappen når tjenesten stoppes, og ta separat beskyttet sikkerhetskopi. Koble fra i F12; velg Glem lagret nøkkel hvis automatisk innlogging også skal fjernes."), P("Containeren bruker vertsnettverk. HTTP på nettverket er ukryptert: bruk et betrodd nettverk og ikke eksponer tjenesten direkte mot internett. Pi-oppsettet er ikke testet.", "WarnR"), page()]

story += [title("7  Philips Hue og Reolink"), sub("Hue - behold bridge og telefonapp"), step(1, "Kontroller at eksisterende Hue Bridge og lys fungerer i Hue-appen. Ingen tilbakestilling er nødvendig."), step(2, "I Home Assistant: Innstillinger → Enheter og tjenester → Legg til integrasjon → Philips Hue. Velg oppdaget bridge eller følg manuell veiledning og eventuell instruksjon om bridgeknappen."), step(3, "Aktiver ønskede grupperte rom-/sonelys i Hue-integrasjonen; de er normalt deaktivert. Scener opprettes i Hue-appen og importeres av støttet bridge."), step(4, "I Radionette: Smarthjem → Lys eller Scener. Test ett lys, et rom og en scene. Lys, grupper og scener fra andre Home Assistant-integrasjoner kan også vises; en scene kan styre flere enheter."), P("Endringer fra Hue-appen hentes omtrent hvert femte sekund når lys-/scenesiden er åpen. På eldre rund V1-bridge opprettes ikke sceneentiteter automatisk. Se Home Assistants dokumentasjon."), sub("Reolink - kamera og direktesending"), step(1, "Sett opp kamera i Reolink-appen. Sjekk aktuell modell i Home Assistants Reolink-dokumentasjon; enkelte batterikameraer krever kompatibel hub/NVR eller annen særskilt støtte."), step(2, "I Home Assistant: Innstillinger → Enheter og tjenester → Legg til integrasjon → Reolink. Bruk oppdaget enhet eller følg manuelt oppsett. Bekreft bilde og direktestrøm i Home Assistant først."), step(3, "I Radionette, velg Oppdater i F12 og åpne Smarthjem → Kamera. Velg kamera. Ved støttet strøm forsøkes lydløs HLS-video; hvis det feiler, brukes stillbilder og video forsøkes senere igjen."), P("Test nettverksbrudd og hva som skjer når du forlater kamerasiden. Home Assistant kan holde kameraet aktivt en stund etterpå; undersøk batteribruk og deaktiver eventuell forhåndslasting der det er aktuelt. Ekte kamera og videoforsinkelse er ikke verifisert.", "WarnR"), page()]

story += [title("8  Testskjema og feilsøking"), P("Kryss av etter hvert steg. Fyll inn modell og dato på neste side. Stans ved feil, koble fra strøm og undersøk før neste steg."), table([
 ["Kontroll", "Forventet resultat", "OK / dato"], ["Windows og tester", "Program starter; testene avsluttes med OK", "________"], ["Pi og skjerm", "Grafisk skrivebord, berøring og stabil strøm", "________"], ["Home Assistant", "Webgrensesnitt starter; Radionette logger inn", "________"], ["Hue enkeltlys og rom", "Av/på og støttede innstillinger virker", "________"], ["Hue telefon og scene", "Telefon fungerer; oppdatering vises; scene virker", "________"], ["Reolink", "Livebilde i HA; test video/reserve i Radionette", "________"], ["Encoder, én om gangen", "Riktig A/B, trykk, retning og ingen pinnekonflikt", "________"], ["JAB6 alene", "Riktig forsyning/modus, kjøling og lyd fra testkilde", "________"], ["Pi → JAB6", "Korrekt I²S uten støy, overoppheting eller feil", "________"], ["Omstart / strømbrudd", "Planlagt avslutning virker før permanent drift", "________"],
 ], [52*mm, 94*mm, 22*mm]), sub("Hvis noe ikke fungerer"), P("<b>Programmet starter ikke:</b> Kjør startkommandoen fra terminal og les feilen. Kontroller Python-miljø og avhengigheter. På Pi må manglende Qt-plattformpakker og grafisk økt undersøkes."), P("<b>Home Assistant kobler ikke til:</b> Kontroller adresse, at tjenesten kjører og at nøkkelen er gyldig. HTTP tillates bare på localhost. Feil lagret nøkkel kan glemmes i F12."), P("<b>Rom/scener mangler:</b> Se at de finnes i Home Assistant og at grupperte lys er aktivert. V1-bridge har egne scenebegrensninger."), P("<b>Kamera viser stillbilde:</b> Kontroller videostrøm i Home Assistant, modellstøtte, nettverk og kodek. Radionette bruker stillbilder som reserve."), P("<b>Ingen lyd fra Pi:</b> Kontroller Qt-utgang, lydserver, I²S-oppsett og JAB6-inngang. Fysisk lyd er ikke verifisert. Ikke mål eller flytt ledninger mens forsterkeren er på."), page()]

story += [title("9  Anleggsnotater og kilder"), P("Fyll ut før endelig koblingsskjema godkjennes:"), table([
 ["Komponent", "Modell / merking / resultat"], ["Raspberry Pi", "Raspberry Pi 5 Model B, 4 GB / SC1111"], ["Bourns encoder, eksakt variant", "________________________________________________"], ["JAB6 kortrevisjon og DSP-modul", "________________________________________________"], ["Berøringsskjerm / grensesnitt", "________________________________________________"], ["Høyttaler / impedans / kanalmodus", "________________________________________________"], ["Pi- og JAB6-forsyning", "________________________________________________"], ["Hue Bridge / kamera / hub", "________________________________________________"], ["GPIO- og I²S-skjema kontrollert av", "__________________________   Dato: ______________"],
 ], [73*mm, 95*mm]), sub("Kilder og videre lesning"), P('Raspberry Pi 5, 4 GB: <link href="https://raspberrypi.dk/no/produkt/raspberry-pi-5-4-gb-2/" color="#8f5a16">raspberrypi.dk/no/produkt/raspberry-pi-5-4-gb-2/</link>', "SmallR"), P('Raspberry Pi GPIO, strøm og sikkerhet: <link href="https://www.raspberrypi.com/documentation/computers/raspberry-pi.html" color="#8f5a16">raspberrypi.com/documentation/computers/raspberry-pi.html</link>', "SmallR"), P('Bourns PEC11R datablad (anbefalt modell): <link href="https://www.bourns.com/docs/product-datasheets/pec11r.pdf" color="#8f5a16">bourns.com/docs/product-datasheets/pec11r.pdf</link>', "SmallR"), P('WONDOM JAB6 I²S application note: <link href="https://manuals.plus/m/f1579f6891361eaaef505c2ccbcf038ca03e11580acfe3c8015af2577690ae83" color="#8f5a16">JAB6 I²S Input &amp; Output</link> (Sure Electronics, gjengitt hos Manuals+).', "SmallR"), P('Home Assistant: <link href="https://www.home-assistant.io/installation/linux/" color="#8f5a16">installasjon Linux</link> · <link href="https://www.home-assistant.io/integrations/hue/" color="#8f5a16">Philips Hue</link> · <link href="https://www.home-assistant.io/integrations/reolink/" color="#8f5a16">Reolink</link>', "SmallR"), P('Raspberry Pi 5 I²S: <link href="https://pip-assets.raspberrypi.com/categories/1259-audio-camera-and-display/documents/RP-009699-WP-1-Using%2520the%2520I2S%2520peripherals%2520on%2520Raspberry%2520Pi%2520SBCs.pdf" color="#8f5a16">offisiell veiledning for I²S-periferien</link>.', "SmallR"), P('GPIO Zero: <link href="https://gpiozero.readthedocs.io/en/stable/installing.html" color="#8f5a16">installasjonsveiledning</link>.', "SmallR"), P("Prosjektfiler: README.md, HARDWARE.md, docs/HOME_ASSISTANT.md og docs/PHILIPS_HUE.md. Ved motstrid: kontroller gjeldende produsentdokumentasjon og den faktiske kortrevisjonen.", "SmallR"), P("Manualen er et arbeidsgrunnlag. Elektrisk endelig koblingsskjema og fysisk godkjenning gjenstår.", "WarnR")]

story += [page(), title("10  Lokal lyd og volum"), P("Lokal lydavspilling og programvarevolum kan aktiveres med en valgt Qt-lydutgang og lokale filer. Denne versjonen må testes på Raspberry Pi og JAB6. Utgangen i Qt må være korrekt rutet til I²S-kortet; at ALSA viser et kort bekrefter ikke dette."), sub("1. Finn utgangen"), code("python -m radionette.app --list-audio-devices"), P("Kopier hex-ID for utgangen som faktisk er koblet til JAB6. Qt på Linux kan kreve PipeWire/PulseAudio-ruting. Kontroller strøm, inngangsvalg, høyttalere og kabling før forsterkeren slås på."), sub("2. Start med en lokal fil"), code("python -m radionette.app --gpio-config config/encoders.local.json \\\n  --audio-device UTGANGENS_HEX_ID --audio-file /sti/til/lydfil.wav"), P("Utelat GPIO-flagget ved test med tastatur. Gjenta --audio-file for flere lokale filer. Avspillingen starter pauset med volum 0. Trykk mellomrom eller mediaencoderens korte trykk for å spille; vri volumknappen eller bruk venstre/høyre forsiktig."), P("Appens 0-100 volum skaleres til høyst 20 prosent av Qt-lydstrømmen som standard. Valget --audio-max-percent 1-100 endrer grensen. Dette styrer ikke systemvolum, JAB6-forsterkning eller DSP og garanterer ikke trygt lydnivå. Start med lav fysisk forsterkning.", "WarnR"), sub("3. Kontroller"), P("Test pause, volum og filbytte, og kontroller at riktig høyttaler spiller. Ved feil eller mistet utgang skal strømmen stoppes og dempes; velg utgang igjen ved ny oppstart. Fysisk frakobling og formatstøtte må testes på Pi. EQ, bass og diskant behandler lokal lyd; spektrum og VU bruker behandlede lydprøver."), P("Fullstendig veiledning: docs/LYDAVSPILLING.md. JAB6-kobling og Pi-installasjon står på tidligere sider.", "SmallR")]

story += [page(), title("11  Equalizer og lydprofiler"), P("Ti bånd fra 31,5 Hz til 16 kHz justeres fra -6 til +6 dB. Q-verdien kan justeres per bånd. Skjermen betjenes med encodere, uten berøring."), Image(str(ROOT / "docs" / "images" / "equalizer.png"), width=168*mm, height=91*mm, kind="proportional"), P("Skjermbildet viser innstillinger uten aktiv lokal lydkilde.", "SmallR"), sub("Standard betjening"), table([["Encoder", "Drei / kort trykk / langt trykk"], ["1 · volum", "Volum er alltid tilgjengelig."], ["2 · bass", "Velg bånd / neste profil / lagre Egen-profil."], ["3 · diskant", "Juster verdi / bytt dB og Q / nullstill Flat."], ["4 · skjerm", "Bytt hovedskjerm."], ["5 · media", "Bytt fil / spill-pause / EQ på eller av."]], [42*mm, 126*mm]), P("Flat, Varm, Detaljert, Tale, Natt, Pop, Rock, Jazz, Klassisk, Elektronisk, Hip-hop og Akustisk er forhåndsvalg. Musikkprofilene er utgangspunkt som kan justeres etter smak; EQ må være PÅ. Egen 1-3 kan lagres; velg ønsket Egen-plass og hold bassencoderens knapp inne. Fra fabrikkprofil lagres til Egen 1. Flat nullstiller også bass og diskant."), P("På tastatur: Q/A bånd, W/S verdi, T dB/Q, N/P profil, Y lagre, E på/av, R Flat. Volume og EQ glattes; digital headroom og en siste sample-begrensning er lagt inn. Dette erstatter ikke JAB6s høyttalerbeskyttelse og er ikke en true-peak-garanti.", "WarnR"), P("EQ og reelle spektrum-/RMS-verdier gjelder lokale filer og nettradio gjennom Radionettes lydmotor. Direkte AUX/Bluetooth til JAB6 og lyd fra andre programmer går utenom. Pi-ytelse og hørbar kvalitet er ikke testet. Se docs/EQUALIZER.md.", "SmallR")]

story += [page(), title("12  Velg lyd direkte i appen"), P("Du kan prøve equalizeren med en lokal lydfil uten å skrive kommandoer. Dette er et alternativ til kommandolinjene i kapittel 10."), step(1, "Åpne prosjektmappen og dobbeltklikk run-windows.bat. Etter oppstartsbildet trykker du F12 for innstillinger."), step(2, "Under Lokal lyd og equalizer velger du lydutgang. Trykk Oppdater lydutganger hvis den ønskede utgangen mangler."), step(3, "Trykk Velg lydfil(er), velg en eller flere lokale lydfiler, og trykk Klargjør lyd."), step(4, "Trykk Spill og øk volumet forsiktig med glidebryteren. Nye lydvalg starter alltid pauset på volum 0. Utgangsgrensen er 20 prosent av Qt-lydstrømmens nivå, men begrenser ikke forsterker eller systemvolum."), step(5, "Lukk panelet med ×. Bruk pil opp/ned til Equalizer. Q/A velger bånd og W/S justerer; E slår EQ på/av og R nullstiller. F12 åpner panelet igjen."), sub("Hvis du ikke hører lyd"), P("Kontroller at riktig utgang er valgt, at avspilling er startet, at appens og systemets volum er tilstrekkelig, og at filformatet støttes. Panelet viser feil fra lydmotoren. Bytt fil eller utgang og trykk Klargjør lyd for å ta valget i bruk. Ved bortfall av utgang stoppes lyden; den starter ikke igjen automatisk."), P("Lokal lyd går gjennom programvarens EQ. Direkte AUX eller Bluetooth til JAB6 og lyd fra andre programmer går utenom. Raspberry Pi, I²S og JAB6 er ennå ikke testet fysisk.", "WarnR")]

story += [page(), title("13  Strømforsyning uten batteri"), P("Denne prinsippskissen viser separate forsyninger til Pi og forsterker. De er koblet til egnede strømuttak; den elektriske installasjonen er ikke ferdig prosjektert eller fysisk testet."), Image(str(ROOT / "docs" / "images" / "strom_oversikt.png"), width=168*mm, height=105*mm, kind="proportional"), sub("Tilførsel og kontroll"), P("Raspberry Pi 5 forsynes via USB-C, for eksempel med Raspberry Pi sin offisielle 27 W-forsyning. JAB6 AA-JA33288 får en separat 32-48 V DC-forsyning til J21. Se neste side for signalprinsippet. Skjermens strømbehov må kontrolleres mot valgt skjerm."), P("I²S og signaljord er separate fra strømforsyningen. Koble aldri JAB6-forsyningen til Pi eller GPIO. Bruk egnede innkapslede forsyninger. Nettspenningsarbeid og innbygging må gjennomgås av kvalifisert person; sikre kontrollert avslutning av Pi før strøm brytes.", "WarnR"), P('Kilde: <link href="https://www.raspberrypi.com/products/27w-power-supply/" color="#8f5a16">Raspberry Pi 27 W USB-C Power Supply</link>.', "SmallR"), page(), title("14  JAB6 J21 - strømtilkobling"), P("Skjematisk prinsipp etter Sure Electronics sin veiledning for JAB6 AA-JA33288: begge plusskontaktene og begge minuskontaktene brukes. Figuren angir funksjon, ikke fysisk pinneplassering."), Image(str(ROOT / "docs" / "images" / "jab6_strom_j21.png"), width=168*mm, height=105*mm, kind="proportional"), P("Velg spenning innenfor 32-48 V DC og dimensjoner effekt, strømkapasitet, kabler, kontakter, sikring og kjøling etter det faktiske anlegget. Bekreft kortrevisjon, kontaktorientering og polaritet mot produsentens dokumentasjon og fysisk kort før montering."), P("Alle strømforsyninger må være frakoblet ved arbeid. J21-forsyningen må aldri kobles til Pi. I²S-jord er signalreferanse, ikke returleder for forsterkerens strøm. Målinger og faktisk JAB6/Pi-drift er ikke verifisert.", "WarnR"), P('Kilde: <link href="https://www.audiophonics.fr/en/index.php?controller=attachment&amp;id_attachment=100136" color="#8f5a16">Sure Electronics JAB6 Connection Guide</link>, side 7.', "SmallR")]


story += [
    page(), title("15  Første oppstart - Raspberry Pi"),
    P("Følg rekkefølgen før du kobler til JAB6 og de fysiske encoderne. Dette er et testoppsett; Pi-maskinvaren er ikke prøvd med prosjektet."),
    step(1, "Bruk Pi 5 4 GB, aktiv kjøler, USB-C 27 W-forsyning, minnekort, skjerm, tastatur og mus. Klargjør Raspberry Pi OS 64-bit med skrivebord, Trixie eller nyere, med Raspberry Pi Imager. Valgt minnekort slettes hvis du skriver et nytt OS til det."),
    step(2, "Fullfør oppsettet og kontroller nettverk. I Terminal: kjør uname -m og ldd --version. Forvent aarch64 og glibc minst 2.39 for prosjektets PySide6 ARM64-pakke. Ved avvik eller pakkefeil: stopp og noter meldingen."),
    step(3, "Overfør den lokale ZIP-pakken fra PC-en med WinSCP og installer appen som beskrevet i de detaljerte kapitlene PC til Pi 1–5 først i manualen. Ikke pakk ut over en eksisterende prosjektmappe."),
    step(4, "Kontroller at Radionette vises og at pil opp/ned skifter skjerm. F12 åpner innstillinger. Avslutt programvinduet før neste steg."),
    P("Pakkene, grafikken og lydsystemet må testes på aktuell OS-versjon. Kopier ikke Windows-miljøet .venv til Pi. Se docs/PI_FORSTE_OPPSTART.md for mer hjelp.", "WarnR"),
    page(), title("16  Installer Home Assistant i bakgrunnen"),
    P("Bruk Raspberry Pi OS med skrivebord og Home Assistant Container. Container har ikke Home Assistant OS sin Supervisor eller appbutikk. Hue Bridge beholdes; Hue-appen fungerer uavhengig."),
    step(1, "På ny Trixie 64-bit uten eksisterende Docker: installer operativsystemets Docker-pakker. Ved eksisterende Docker eller manglende pakker: stopp og følg Dockers Debian ARM64-veiledning."),
    code("sudo apt update\nsudo apt install docker.io docker-compose\nsudo systemctl enable --now docker\nsudo docker compose version"),
    step(2, "Start prosjektets Home Assistant-tjeneste. Første nedlasting krever internett; kontroller senere at versjonen i compose.yaml er tilgjengelig og kompatibel."),
    code("cd ~/Radionette/deploy/homeassistant\nsudo docker compose config\nsudo docker compose pull\nsudo docker compose up -d --pull never\nsudo docker compose ps"),
    step(3, "Åpne http://127.0.0.1:8123 på Pi-en og fullfør oppsettet. Opprett en langvarig tilgangsnøkkel i brukerprofilens sikkerhetsinnstillinger. I Radionette: F12, skriv samme adresse og nøkkelen, og trykk Koble til."),
    step(4, "Installer Philips Hue-integrasjonen i Home Assistant og test et lys der. Test så Smarthus → Lys i Radionette og kontroller at Hue-appen på telefonen fortsatt virker."),
    P("Ta sikkerhetskopi av deploy/homeassistant/data på et beskyttet sted; mappen kan inneholde sensitive data. Del aldri nøkkelen. Home Assistant stopper når Pi-en er av. Pi-oppsettet er ikke fysisk testet.", "WarnR"),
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
            self.notify("TOCEntry", (0, name, self.page, key))

def footer(canvas, doc):
    canvas.saveState()
    w, h = doc.pagesize
    canvas.setStrokeColor(gold)
    canvas.line(20*mm, 16*mm, w-20*mm, 16*mm)
    canvas.setFont("Arial", 7.5)
    canvas.setFillColor(dark)
    canvas.drawString(20*mm, 11*mm, "RADIONETTE  /  INSTALLASJON OG TILKOBLING")
    canvas.drawRightString(w-20*mm, 11*mm, str(doc.page))
    canvas.restoreState()

doc = ManualDocTemplate(str(OUT), pagesize=(210*mm, 297*mm), leftMargin=21*mm, rightMargin=21*mm, topMargin=19*mm, bottomMargin=22*mm, title="Radionette - Installasjon og tilkobling", author="Radionette Classic Edition")
doc.multiBuild(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
