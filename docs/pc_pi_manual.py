"""Step-by-step Windows-to-Pi installation shared by PDF and Markdown."""
from pathlib import Path
from html import escape
import re

PAGES = [
('Installasjon 01 - Start her', [
('p','Denne delen tar deg fra Windows-PC til Radionette og Home Assistant på Raspberry Pi 5. Følg rekkefølgen første gang, og stopp når noe ikke stemmer med forventet resultat.'),
('p','Du gjør arbeid på to ulike maskiner: WINDOWS betyr PC-en du bruker nå. PI betyr Raspberry Pi-skrivebordet på skjermen som er koblet til radioen. Telefonen brukes senere.'),
('p','Eksempler i veiledningen: Pi-bruker <b>robert</b>, Pi-navn <b>radionette</b> og prosjektmappe <b>/home/robert/Radionette</b>. Velger du andre navn, må du bruke dine egne i stedet.'),
('p','Pakken på denne Windows-PC-en er <b>D:/Robert/Apps/Radionette/output/Radionette-Pi-overforing.zip</b>. Dette er programfiler og veiledning; Raspberry Pi OS, Docker, Home Assistant og Python-pakker lastes ned separat.'),
('warn','Dette er en førstegangsplan, ikke en ferdig testet installasjon. Raspberry Pi, GPIO, I²S, JAB6, Home Assistant og telefonappen er ennå ikke testet sammen på prosjektets fysiske utstyr.')]),
('Installasjon 02 - Før du begynner', [
('p','Finn frem Raspberry Pi 5 med aktiv kjøler, microSD-kort, kortleser til Windows, offisiell eller egnet 5 V / 5 A USB-C-forsyning, skjerm med strøm, mikro-HDMI-til-HDMI-kabel, USB-tastatur og mus. Nettverkskabel er valgfritt hvis Wi-Fi fungerer.'),
('step','1. Sørg for at Windows-PC og Pi kan bruke samme hjemmenett. Finn nettverksnavn og Wi-Fi-passord. Ikke skriv passordene i manualen eller prosjektfilene.'),
('step','2. På Windows: åpne Filutforsker, gå til D:/Robert/Apps/Radionette/output og se at Radionette-Pi-overforing.zip finnes. Hvis filen mangler, må pakken bygges i prosjektet før overføring.'),
('step','3. Ha en midlertidig skjerm og en lydkilde tilgjengelig for oppstart. Ikke koble JAB6, encodere eller høyttalere til GPIO mens du installerer operativsystemet.'),
('warn','Skriving av operativsystem sletter hele det valgte minnekortet. Ta vare på eventuelt innhold først og kontroller at det er riktig kort.')]),
('Installasjon 03 - Installer programmer på Windows', [
('step','1. WINDOWS: åpne nettleseren og gå til <a href="https://www.raspberrypi.com/software/">raspberrypi.com/software/</a>. Last ned Raspberry Pi Imager for Windows og installer programmet fra den nedlastede filen.'),
('step','2. Åpne <a href="https://winscp.net/eng/download.php">winscp.net/eng/download.php</a>. Last ned og installer WinSCP. Det brukes til å kopiere ZIP-filen fra PC-en til Pi via hjemmenettet.'),
('step','3. Åpne Start-menyen og bekreft at Raspberry Pi Imager og WinSCP finnes. Du trenger ikke åpne WinSCP før Pi er startet.'),
('p','Skjermtekster kan variere med programversjon og språk. Denne guiden følger hovedrekkefølgen i Raspberry Pi Imager; se også <a href="https://www.raspberrypi.com/documentation/computers/imager.html">produsentens Imager-guide</a>.'),
('warn','Installer fra produsentenes egne sider. Ikke last ned tilfeldige ferdigbygde installasjonsskript.')]),
('Installasjon 04 - Velg Pi, operativsystem og kort', [
('step','1. WINDOWS: sett microSD-kortet i kortleseren. Åpne Raspberry Pi Imager fra Start-menyen.'),
('step','2. Under Device velger du <b>Raspberry Pi 5</b>. Trykk Next. Under Operating System velger du <b>Raspberry Pi OS (64-bit)</b> med grafisk skrivebord. Velg ikke Lite og ikke Home Assistant OS.'),
('step','3. Under Storage velger du microSD-kortet. Kontroller kortets navn og størrelse nøye, og trykk Next. Hvis du ikke kan identifisere kortet sikkert, stopp her.'),
('step','4. Imager viser deretter tilpasninger for datamaskinnavn, sted, bruker, Wi-Fi og fjernaksess. Fortsett til neste side i manualen før du starter skrivingen.'),
('p','Forventet resultat: Raspberry Pi 5, 64-bit Raspberry Pi OS med skrivebord og riktig minnekort er valgt. Ingen filer er skrevet ennå.')]),
('Installasjon 05 - Navn, bruker og nettverk', [
('step','1. WINDOWS / Imager / Hostname: skriv <b>radionette</b>. Da kan Pi senere forsøkes funnet som radionette.local på nettverket.'),
('step','2. Under Localisation: velg Norge/Oslo, tidssonen Europe/Oslo og norsk tastaturoppsett. Kontroller innstillingene før du går videre.'),
('step','3. Under User: velg for eksempel brukernavn <b>robert</b> og lag et eget passord. Brukernavnet brukes i mappebaner og i WinSCP. Ta vare på passordet et trygt sted.'),
('step','4. Under Wi-Fi: skriv nettverksnavn og passord til hjemmenettet hvis du ikke bruker nettverkskabel. Kontroller store og små bokstaver. Velg riktig Wi-Fi-land der programmet ber om det.'),
('step','5. Under Remote access: slå på SSH hvis du vil bruke WinSCP. Velg passordinnlogging for dette førstegangsoppsettet. Ikke konfigurer portvideresending i ruteren.'),
('warn','Raspberry Pi Imager kan huske innstillingene til senere bruk. På en delt PC bør du kontrollere og eventuelt fjerne lagrede opplysninger i programmets innstillinger.')]),
('Installasjon 06 - Skriv minnekortet', [
('step','1. WINDOWS / Imager: fullfør eventuelle øvrige valg. Ved oppsummeringen kontrollerer du en gang til at <b>lagringsenheten er microSD-kortet</b>.'),
('step','2. Trykk på knappen for å skrive/installere, og bekreft sletting først når riktig kort er valgt. Vent mens programmet laster ned, skriver og kontrollerer kortet.'),
('step','3. Når Imager sier at prosessen er ferdig, bruk Windows sin trygge fjerning og ta ut kortet. Avbryt ikke når skriving eller verifisering pågår.'),
('p','Forventet resultat: microSD-kortet inneholder Raspberry Pi OS med de innstillingene du valgte. Hvis skriving eller kontroll feiler, noter meldingen og prøv et annet kort eller en annen kortleser.')]),
('Installasjon 07 - Koble til og start Pi', [
('step','1. PI: med strømmen frakoblet, sett microSD-kortet i Raspberry Pi. Koble skjermen til strøm. Bruk mikro-HDMI-utgangen nærmest Pi-ens USB-C-strømkontakt til skjermens HDMI-inngang.'),
('step','2. Koble tastatur og mus til Pi-ens USB-porter. Koble eventuelt til nettverkskabel. Pi 5 har ingen innebygd 3,5 mm lydutgang.'),
('step','3. Koble USB-C-strømforsyningen til Pi sist. Velg riktig HDMI-inngang på skjermen, og vent på Raspberry Pi-skrivebordet. Første oppstart kan ta tid.'),
('step','4. Fullfør eventuelle spørsmål på Pi-skjermen og logg inn med Pi-brukeren du laget. Sjekk nettverksikonet og prøv å åpne en nettside i Pi-ens nettleser.'),
('warn','Ikke koble til eller endre ledninger på GPIO mens Pi har strøm. JAB6 og strømforsyningen til den testes separat senere.')]),
('Installasjon 08 - Finn Pi-adresse og kontroller SSH', [
('step','1. PI: åpne Terminal fra skrivebordet. Skriv én linje om gangen, og trykk Enter etter hver:'),
('code','uname -m\nldd --version\nhostname -I\nssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub'),
('step','2. Kontroller at første svar normalt er <b>aarch64</b>. Legg merke til glibc-versjonen fra ldd: den planlagte PySide6-pakken krever glibc 2.39 eller nyere. Ved avvik, stopp og noter svaret.'),
('step','3. Noter IPv4-adressen, for eksempel 192.168.1.25. Noter også Pi-ens ED25519-fingeravtrykk med SHA256. Dine verdier er andre enn eksemplene.'),
('step','4. Hvis SSH-kommandoen feiler fordi SSH ikke er på: åpne Raspberry Pi Configuration på Pi, finn Interfaces / SSH og aktiver SSH. Følg <a href="https://www.raspberrypi.com/documentation/computers/remote-access.html">Raspberry Pis fjernaksessguide</a> hvis menynavnene er endret.'),
('p','Forventet resultat: du har Pi-adresse, Pi-brukernavn og fingeravtrykk tilgjengelig før du åpner WinSCP.')]),
('Installasjon 09 - Kopier ZIP fra Windows', [
('step','1. WINDOWS: åpne WinSCP. Velg New Site, File protocol <b>SFTP</b>, Port <b>22</b>, Host name Pi-ens IP-adresse eller radionette.local, og User name robert eller ditt eget Pi-brukernavn. Oppgi Pi-passordet og trykk Login.'),
('step','2. Ved første tilkobling sammenligner du ED25519/SHA256-fingeravtrykket i WinSCP med det du leste direkte fra Pi. Godkjenn bare dersom de stemmer. Ved endret eller ukjent nøkkel, stopp og undersøk.'),
('step','3. I WinSCP: venstre side er Windows-PC-en, høyre side er Pi. Åpne D:/Robert/Apps/Radionette/output til venstre og /home/robert til høyre. Bruk ditt faktiske brukernavn dersom det er annerledes.'),
('step','4. Dra Radionette-Pi-overforing.zip fra venstre til høyre. Vent til overføringen er ferdig. Se at filen vises i Pi-mappen.'),
('warn','Hvis en mappe som heter /home/robert/Radionette allerede finnes, stopp før du pakker ut. Ikke overskriv et eksisterende oppsett eller kopier Windows-mappen .venv til Pi.')]),
('Installasjon 10 - Installer Radionette på Pi', [
('p','PI: åpne Terminal på Pi-skrivebordet. Dette forutsetter at ZIP-filen ligger i hjemmemappen og at Radionette-mappen ikke finnes fra før. Skriv hver linje, trykk Enter og vent på resultatet:'),
('code','sudo apt update\nsudo apt install unzip python3-venv python3-pip\ncd ~\nunzip Radionette-Pi-overforing.zip\ncd ~/Radionette\npython3 -m venv .venv\n. .venv/bin/activate\npython -m pip install --upgrade pip\npython -m pip install -r requirements.txt'),
('p','Sudo kan be om Pi-passord. Ingen tegn vises mens du skriver. Dersom du får et ja/nei-spørsmål om installasjon, les det før du svarer. Nedlasting av Python-pakkene krever internett.'),
('warn','Hvis én kommando viser feil, stopp og noter hele meldingen. Fortsett ikke automatisk med neste. Pi-installasjonen er ikke testet på fysisk maskin.')]),
('Installasjon 11 - Start og kontroller appen', [
('step','1. PI: med Terminal fortsatt i prosjektmappen og .venv aktivert, skriv:'),
('code','python -m radionette.app'),
('step','2. Vent på oppstarten. Radionette-vinduet skal vises på skjermen som er koblet til Pi. Pil opp/ned bytter skjerm; venstre/høyre endrer volum; F11 bytter fullskjerm; F12 åpner innstillinger.'),
('step','3. Avslutt appen normalt. For å starte den igjen en annen gang, åpne Terminal på Pi-skrivebordet og kjør:'),
('code','cd ~/Radionette\n. .venv/bin/activate\npython -m radionette.app'),
('p','Forventet resultat: programmet åpner og du kan bla i skjermene. Ikke forvent at et vanlig SSH-vindu på Windows automatisk viser appen på Pi-skjermen.'),
('warn','Automatisk start av Radionette er ikke ferdig testet. Dersom oppstarten feiler, noter meldingen; ikke endre GPIO eller lydoppsett for å omgå feilen.')]),
('Installasjon 12 - Før Docker installeres', [
('p','Home Assistant skal kjøre som en egen container ved siden av Radionette. Docker Engine og Compose er nødvendig. Dette avsnittet gjelder en <b>ny Pi uten eksisterende Docker</b>.'),
('step','1. PI: åpne Terminal og kontroller systemet:'),
('code','uname -m\ncat /etc/os-release\nsudo docker --version\nls /etc/apt/sources.list.d/'),
('step','2. aarch64 og VERSION_CODENAME=trixie er forutsetningene for eksemplet på de neste sidene. Får du et Docker-versjonsnummer, har du Docker fra før: stopp og kontroller installasjonen før du gjør endringer.'),
('step','3. Hvis docker.sources allerede finnes, eller du har en annen Debian-kodeversjon, stopp og følg <a href="https://docs.docker.com/engine/install/debian/">Dockers gjeldende Debian-veiledning</a> for den faktiske installasjonen.'),
('p','Docker oppgir at Raspberry Pi OS 64-bit bruker Debian arm64-pakkene. Ikke fjern gamle pakker eller data uten å undersøke og sikre dem først.')]),
('Installasjon 13 - Legg til Dockers pakkekilde', [
('step','1. PI: for en ny Trixie/arm64-installasjon uten eksisterende Docker-kilde, skriv disse linjene én om gangen:'),
('code','sudo apt update\nsudo apt install ca-certificates curl\nsudo install -m 0755 -d /etc/apt/keyrings\nradionette_docker_gpg=https://download.docker.com/linux/debian/gpg\nsudo curl -fsSL "$radionette_docker_gpg" -o /etc/apt/keyrings/docker.asc\nsudo chmod a+r /etc/apt/keyrings/docker.asc'),
('step','2. Åpne kildefilen i teksteditoren nano:'),
('code','sudo nano /etc/apt/sources.list.d/docker.sources'),
('step','3. Skriv linjene nedenfor nøyaktig. De gjelder bare etter at Trixie og arm64 er kontrollert:'),
('code','Types: deb\nURIs: https://download.docker.com/linux/debian\nSuites: trixie\nComponents: stable\nArchitectures: arm64\nSigned-By: /etc/apt/keyrings/docker.asc'),
('step','4. Trykk Ctrl+O, Enter og Ctrl+X. Hvis en fil allerede inneholder noe annet, ikke overskriv: avbryt og undersøk først.'),
('p','Kilde: <a href="https://docs.docker.com/engine/install/debian/">Docker Engine på Debian</a>.')]),
('Installasjon 14 - Installer og test Docker', [
('step','1. PI: oppdater pakkelisten og installer Dockers pakker med Compose-plugin:'),
('code','sudo apt update\nsudo apt install docker-ce docker-ce-cli containerd.io\nsudo apt install docker-buildx-plugin docker-compose-plugin'),
('step','2. Les eventuelle spørsmål og bekreft bare når du forstår dem. Når installasjonen er ferdig, kontroller tjenesten og versjonene:'),
('code','sudo systemctl enable --now docker\nsudo systemctl status docker --no-pager\nsudo docker --version\nsudo docker compose version'),
('step','3. Forvent at Docker-tjenesten er aktiv og at begge versjonskommandoene viser et svar. Hvis pakkene ikke finnes, nedlasting feiler eller tjenesten ikke starter, stopp og les feilen.'),
('warn','Bruk ikke tidligere manualers kombinasjon docker.io / docker-compose sammen med denne Docker CE-oppskriften. Dersom Docker finnes fra før, følg Dockers migreringsveiledning før endringer.')]),
('Installasjon 15 - Velg fast mappe for Home Assistant', [
('step','1. PI: gå til den eksisterende Compose-mappen i prosjektet:'),
('code','cd ~/Radionette/deploy/homeassistant\npwd\nls -la'),
('step','2. Forvent at du ser compose.yaml, start.sh og status.sh. Hvis du allerede har .env eller Home Assistant-data, stopp: ikke opprett et nytt hjem over et eksisterende oppsett.'),
('step','3. Bare ved ny installasjon: opprett en varig mappe for Home Assistant utenfor Git-klonen, og åpne en ny .env-fil:'),
('code','mkdir -p "$HOME/.local/share/radionette/homeassistant"\nnano .env'),
('step','4. Skriv én linje som under dersom brukernavnet ditt er robert. Har du et annet brukernavn, erstatt robert med ditt faktiske brukernavn:'),
('code','HA_CONFIG_DIR=/home/robert/.local/share/radionette/homeassistant'),
('step','5. Lagre med Ctrl+O, Enter, deretter Ctrl+X. Filen skal inneholde en mappebane, ikke noe passord. Denne mappen inneholder senere private Home Assistant-data; sikkerhetskopier den separat.')]),
('Installasjon 16 - Last ned og start Home Assistant', [
('step','1. PI: kontroller at du fremdeles er i ~/Radionette/deploy/homeassistant. Kjør én linje om gangen:'),
('code','sudo docker compose config\nsudo docker compose pull\nsudo docker compose up -d --pull never\nsudo docker compose ps\nsudo sh status.sh'),
('step','2. Kontroller at Compose-konfigurasjonen peker til den valgte HA_CONFIG_DIR-mappen, og at homeassistant etter hvert står som kjørende. Nedlasting og første oppstart kan ta flere minutter.'),
('step','3. Hvis status ikke er klar, vent og kjør sudo sh status.sh på nytt. Ved feil kan du se de siste logglinjene med kommandoen under. Logger kan inneholde private opplysninger.'),
('code','sudo docker compose logs --tail=100 homeassistant'),
('warn','Compose-filen er versjonsfestet. Kontroller ved installasjon at image-versjonen fortsatt finnes og er egnet. Containeren har ikke Home Assistant OS sin Supervisor/appbutikk. Ingen fysisk Pi-test er utført.')]),
('Installasjon 17 - Opprett ditt eget hjem', [
('step','1. PI: åpne nettleseren på Pi og skriv <b>http://127.0.0.1:8123/</b> i adressefeltet. Vent hvis Home Assistant fortsatt starter. Når appen er installert kan Administrator → Hjem → Oppsett for nytt hjem også åpne denne adressen.'),
('step','2. På velkomstsiden velger du å opprette et nytt smarthjem. Skriv navn, eget brukernavn og passord når du blir bedt om det, og fullfør oppsettet for sted og øvrige valg. Du lager din egen eierkonto.'),
('step','3. Åpne Innstillinger → Enheter og tjenester → Legg til integrasjon. Velg Philips Hue og følg instruksjonene, inkludert eventuell bekreftelse på Hue Bridge. Test ett lys i Home Assistant først.'),
('p','Hue Bridge beholdes, og eksisterende Hue-app kan fortsatt brukes. Oppdagelse og navn i skjermbildene avhenger av enheter og Home Assistant-versjon. <a href="https://www.home-assistant.io/getting-started/onboarding/">Offisiell veiledning for første oppstart</a>.'),
('warn','Hvis siden ber om en gammel eiers passord eller viser andres enheter, er ikke systemet klargjort for nytt hjem. Ikke slett data på måfå; avklar først.')]),
('Installasjon 18 - Koble Radionette til hjemmet', [
('step','1. I HOME ASSISTANT: åpne brukerprofil → Sikkerhet. Opprett en langvarig tilgangsnøkkel for Radionette og kopier den når den vises. Den er som et passord og må ikke deles.'),
('step','2. PI / RADIONETTE: bla til Administrator → Hjem. Bruk http://127.0.0.1:8123 når Home Assistant kjører på samme Pi. Lim inn nøkkelen og trykk Koble til.'),
('step','3. Hvis du velger Lagre nøkkel sikkert, les statusen. Automatisk tilkobling krever et fungerende og opplåst nøkkellager på Pi; dette er ikke testet på maskinvaren. Uten lagring må nøkkelen oppgis igjen etter omstart.'),
('step','4. Åpne Smarthjem → Lys eller Sensorer og sammenlign én verdi med Home Assistant. Simulerte data er merket. En sensor som er utilgjengelig, er ikke en bekreftet levende måling.'),
('p','Har du Home Assistant på en annen maskin, krever Radionettes klient HTTPS med gyldig sertifikat. Klargjør og verifiser den løsningen separat.')]),
('Installasjon 19 - Home Assistant på telefonen', [
('step','1. TELEFON: last ned den offisielle appen via <a href="https://www.home-assistant.io/get-mobile-app/">Home Assistants mobilappside</a>. Den finnes for Android og iPhone. Vi trenger ikke utvikle en egen app for smarthjemmet.'),
('step','2. Start Home Assistant på Pi. Koble telefonen til samme hjemmenettverk, åpne appen og velg tilkobling til Home Assistant. Hvis serveren blir oppdaget, velg den.'),
('step','3. Hvis den ikke oppdages: på Pi, skriv hostname -I i Terminal. I telefonappen oppgir du http://PI-ADRESSE:8123, for eksempel http://192.168.1.25:8123 hvis det faktisk er adressen Pi viser.'),
('step','4. Logg inn med Home Assistant-brukernavnet og passordet du opprettet. Telefonappen bruker vanlig innlogging; den langvarige nøkkelen på forrige side er for Radionette.'),
('warn','127.0.0.1 på telefonen betyr telefonen selv, ikke Pi. Lokal HTTP er ukryptert; bruk et betrodd hjemmenett. Tilgang utenfra krever separat fjernaksess. Når Pi er av, er Home Assistant på den utilgjengelig.')]),
('Installasjon 20 - Test lyd, omstart og neste steg', [
('step','1. Test med en paret Bluetooth-høyttaler, HDMI-lyd eller en kompatibel USB-lydutgang. Se Bluetooth-kapittelet for paring. Sett nivået lavt. I Radionette: F12 → velg utgang → Velg testtone eller lydfil → Klargjør lyd → Spill. Testtonen er lav og varer tre sekunder.'),
('step','2. Lukk panelet og bla til Equalizer. Prøv Q/A for bånd, W/S for nivå og E for på/av. Sammenlign mens den samme lyden spiller. Lokale filer og klargjort nettradio gjennom appens lydmotor påvirkes.'),
('step','3. Avslutt Pi normalt fra skrivebordets meny, start igjen og vent på at Docker og Home Assistant er klare. Start Radionette manuelt hvis nødvendig. Kontroller en kjent sensor og lyd på nytt.'),
('step','4. Sikkerhetskopier den valgte Home Assistant-datamappen på et beskyttet sted. Noter hvilke tester som faktisk fungerte, og ta vare på feilmeldinger uten passord eller tilgangsnøkler.'),
('warn','GPIO, Waveshare-encodere, I²S og JAB6 må verifiseres mot de faktiske delene før tilkobling. Home Assistant, automatisk oppstart og fysisk lyd på Pi er ikke testet i prosjektet.')]),
('Installasjon 21 - Hvis noe ikke virker', [
('p','<b>Ingen skjerm:</b> kontroller skjermens strøm, riktig HDMI-inngang, mikro-HDMI-kabel og Pi-ens strømforsyning. Se etter at kortet er skrevet og verifisert.'),
('p','<b>WinSCP finner ikke Pi:</b> kontroller at begge enheter er på samme nett, at Pi er på, at SSH er aktivert, og bruk IP fra hostname -I. Kontroller fingeravtrykket før du godkjenner.'),
('p','<b>Appen starter ikke:</b> noter hele Terminal-feilen. Kontroller cd ~/Radionette, aktivering av .venv, aarch64/glibc og at pip-installasjonen lyktes. Ikke legg passord i feilmeldinger du deler.'),
('p','<b>Home Assistant åpner ikke:</b> i deploy/homeassistant, kjør sudo docker compose ps og sudo sh status.sh. Kontroller nettverk og Docker-status. Første oppstart kan ta tid.'),
('p','<b>Telefonen finner ikke serveren:</b> prøv Pi-ens faktiske IP med :8123 på samme nettverk. 127.0.0.1 på telefonen er feil adresse. Bruk egen konto, ikke Radionettes token.'),
('p','<b>Ingen lyd:</b> kontroller riktig utgang, at filen er klargjort og spiller, og lavt men hørbart volum på hver enhet. Ikke begynn med JAB6 før separat kontroll.')]),
]

def setup_diagram(kind):
    from reportlab.graphics.shapes import Drawing, Rect, String, Line, Polygon
    from reportlab.lib import colors
    d=Drawing(465,80)
    labels = [('01', 'RASPBERRY PI 5'), ('02', 'OS MED SKRIVEBORD'), ('03', 'MICROSD-KORT')] if kind == 'imager' else [('WINDOWS', 'ZIP I OUTPUT-MAPPEN'), ('NETTVERK', 'SFTP / SSH'), ('RASPBERRY PI', '/HOME/ROBERT/')]
    for i,(title,desc) in enumerate(labels):
        x=5+i*157
        d.add(Rect(x,14,139,55,rx=5,ry=5,fillColor=colors.HexColor('#f8f3ea'),strokeColor=colors.HexColor('#af7b32')))
        d.add(String(x+8,48,title,fontName='ArialBold',fontSize=8,fillColor=colors.HexColor('#44301c')))
        d.add(String(x+8,30,desc,fontName='Arial',fontSize=7.4,fillColor=colors.HexColor('#44301c')))
        if i<2:
            d.add(Line(x+140,41,x+156,41,strokeColor=colors.HexColor('#af7b32'),strokeWidth=1.5))
    return d

def pdf_flowables(title, P, page, code):
    from reportlab.platypus import Image
    from reportlab.lib.units import mm
    out=[]
    for index,(heading,entries) in enumerate(PAGES):
        # Every installation step gets a PDF bookmark; the printed contents
        # deliberately lists only the start of this detailed section.
        out.append(title(heading))
        if index == 0:
            out.append(Image(str(Path(__file__).parent/'images'/'manual_pc_pi.png'),width=165*mm,height=37*mm))
            out.append(P('Finn frem: 01-06 klargjør Windows og kortet · 07-11 starter Pi og Radionette · 12-16 installerer Docker og Home Assistant · 17-21 setter opp hjemmet og tester.', 'SmallR'))
        elif index in (3, 8):
            out.append(setup_diagram('imager' if index == 3 else 'winscp'))
            out.append(P('Forenklet skisse, ikke et skjermbilde av programmet.', 'SmallR'))
        for kind,value in entries:
            if kind == 'code': out.append(code(escape(value)))
            elif kind == 'warn': out.append(P(value,'WarnR'))
            else: out.append(P(value))
        out.append(page())
    return out

def write_markdown(path):
    lines=['# Fra Windows-PC til Raspberry Pi - detaljert installasjon','','Samme installasjonstrinn som i PDF-manualen.','']
    for heading,entries in PAGES:
        lines += ['## '+heading,'']
        for kind,value in entries:
            value=re.sub(r'<a href="([^"]+)">(.*?)</a>',r'[\2](\1)',value)
            value=value.replace('<b>','**').replace('</b>','**')
            lines += ['```sh',value,'```',''] if kind=='code' else [('**Viktig:** ' if kind=='warn' else '')+value,'']
    Path(path).write_text('\n'.join(lines),encoding='utf-8')

if __name__=='__main__':
    write_markdown(Path(__file__).with_name('PC_TIL_RASPBERRY_PI.md'))
