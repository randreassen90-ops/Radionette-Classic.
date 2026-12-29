"""Detailed Windows-to-Pi guide shared by the PDF and the readable guide."""
from pathlib import Path
from html import escape
import re

PAGES = [
("PC til Pi 1 - Dette trenger du", [
("p", "Målet er at Radionette og Home Assistant skal kjøre på Raspberry Pi 5. Windows-PC-en brukes til klargjøring og filoverføring. Selve Radionette-vinduet åpnes på skjermen koblet til Pi-en."),
("p", "Finn frem: Raspberry Pi 5 med aktiv kjøler, 64 GB microSD, egnet strømforsyning, nettverk, skjerm og passende kabel, tastatur og mus. Pi 5 bruker mikro-HDMI til vanlig HDMI-skjerm. Endelig skjerm og lydutstyr er ikke valgt."),
("p", "Ekstra nybegynnerressurs: <a href='https://www.youtube.com/watch?v=tIEI3sv_gxM'>Raspberry Pi-kurset du foreslo</a>. Bruk trinnene nedenfor for Radionette; vi har ikke kunnet kontrollere hele videoen."),
("p", "Last ned på Windows: <a href='https://www.raspberrypi.com/software/'>Raspberry Pi Imager</a> og <a href='https://winscp.net/eng/download.php'>WinSCP</a>. Imager klargjør minnekortet. WinSCP overfører filen via nettverket. Installer fra leverandørenes egne sider."),
("p", "Overføringsfilen på denne PC-en er D:/Robert/Apps/Radionette/output/Radionette-Pi-overforing.zip. Den inneholder et øyeblikksbilde av appen, ikke passord, database eller Home Assistant-data. Etter senere kodeendringer må pakken bygges på nytt."),
("warn", "Hvis minnekortet allerede har Raspberry Pi OS med 64-bit skrivebord, prøv det først og hopp til del 3. Neste del sletter alt på minnekortet du velger. Ikke velg PC-ens systemdisk."),
]),
("PC til Pi 2 - Klargjør minnekortet på Windows", [
("step", "1. Sett microSD-kortet i PC-ens kortleser. Åpne Raspberry Pi Imager fra Start-menyen."),
("step", "2. Under Device velger du Raspberry Pi 5. Velg Next. Under OS velger du Raspberry Pi OS (64-bit) med grafisk skrivebord, basert på Debian 13/Trixie eller nyere. Velg ikke Lite eller Home Assistant OS. Navn og plassering i menyene kan variere med Imager-versjonen."),
("step", "3. Under Storage velger du microSD-kortet og kontrollerer både størrelse og navn. Trykk Next. Stopp hvis du er usikker på hvilken disk som er kortet."),
("step", "4. I Customisation: velg hostname radionette, brukernavn robert og et eget passord; sett Norge/tidssone Europe/Oslo og riktig tastatur. Legg inn hjemmets Wi-Fi og passord hvis nettverkskabel ikke brukes. Under Remote access aktiverer du SSH med passordautentisering. Disse eksemplene brukes videre; hvis du velger andre navn, må du erstatte dem i trinnene."),
("step", "5. Fullfør Customisation, kontroller oppsummeringen og start skrivingen. Bekreft sletting bare når riktig minnekort er valgt. Vent til skriving og kontroll er fullført; løs deretter kortet trygt ut."),
("p", "Offisiell detaljert fremgangsmåte: <a href='https://www.raspberrypi.com/documentation/computers/imager.html'>Raspberry Pi Imager-dokumentasjonen</a>. Ikke del passord med noen eller legg det i prosjektfilene."),
]),
("PC til Pi 3 - Første oppstart og nettverk", [
("step", "1. Sett kortet i Pi-en. Koble skjerm, tastatur, mus og eventuelt nettverkskabel til Pi-en. Koble til strøm til slutt. For vanlig HDMI-skjerm brukes mikro-HDMI-utgangen nærmest USB-C-strøminngangen."),
("step", "2. Vent på skrivebordet og fullfør eventuelle spørsmål på skjermen. Kontroller at Pi-en og Windows-PC-en er på samme hjemmenettverk. Pi-en må være på under resten av oppsettet."),
("step", "3. På Pi-en: åpne Terminal fra menyen eller terminalikonet. Skriv kommandoene nedenfor én og én, og trykk Enter etter hver."),
("code", "uname -m\nldd --version\nhostname -I\nssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub"),
("p", "Første svar skal være aarch64. Noter IPv4-adressen, for eksempel 192.168.1.25; din adresse vil være annerledes. Noter også SSH-fingeravtrykket som begynner med SHA256. Det brukes til å kontrollere identiteten ved tilkobling. Prosjektets PySide6-pakke for ARM64 krever glibc 2.39 eller nyere."),
("warn", "Hvis SSH ikke ble aktivert i Imager: åpne Raspberry Pi Configuration på Pi-en, velg Interfaces og aktiver SSH. Navnene kan variere. Bruk eget passord. Skjerm og tastatur på Pi-en trengs her og for å starte selve appvinduet."),
]),
("PC til Pi 4 - Overfør appen med WinSCP", [
("step", "1. På Windows: åpne WinSCP. Velg New Site. Sett File protocol til SFTP, Host name til radionette.local eller Pi-ens IP-adresse, Port number til 22, User name til robert og Password til passordet du valgte. Trykk Login."),
("step", "2. Ved første tilkobling: sammenlign serverens ED25519/SHA256-fingeravtrykk med det du nettopp leste på Pi-en. Godkjenn bare dersom de stemmer. Ved advarsel om endret nøkkel: stopp og undersøk før du fortsetter."),
("step", "3. I venstre side, som er Windows-PC-en, åpner du D:/Robert/Apps/Radionette/output/ og finner Radionette-Pi-overforing.zip. I høyre side, som er Pi-en, åpner du /home/robert/. Har du valgt et annet brukernavn, heter hjemmemappen /home/DITT_BRUKERNAVN/."),
("step", "4. Dra ZIP-filen fra venstre til høyre og bekreft overføring. Vent til den er ferdig. Ikke dra Windows-mappen .venv eller din eksisterende private database over til Pi-en."),
("step", "5. På Pi-en: åpne filbehandleren, gå til /home/robert og kontroller at ZIP-filen finnes. Hvis en mappe som allerede heter Radionette finnes der, stopp: ikke pakk ut over den. Ta vare på eksisterende arbeid og avklar oppdateringen først."),
("p", "Finner WinSCP ikke radionette.local, bruk IP-adressen fra del 3. Sjekk at SSH er aktivert og at begge enheter er på samme nettverk. SFTP krever ikke at Windows og Pi deler brukernavn."),
]),
("PC til Pi 5 - Installer og start Radionette", [
("p", "På Pi-skrivebordet: åpne Terminal. Forutsetter at ZIP-filen ligger i /home/robert og at /home/robert/Radionette ikke finnes. En kommando per linje, Enter etter hver. Svar y ved spørsmål om installasjon. Sudo ber om Pi-passordet; tegnene vises ikke mens du skriver."),
("code", "sudo apt update\nsudo apt install unzip python3-venv python3-pip\ncd ~\nunzip Radionette-Pi-overforing.zip\ncd ~/Radionette\npython3 -m venv .venv\n. .venv/bin/activate\npython -m pip install --upgrade pip\npython -m pip install -r requirements.txt\npython -m radionette.app"),
("p", "Forvent at Radionette åpnes på Pi-skjermen. Hvis en kommando feiler: stopp og noter feilen. Installasjon krever internett og er foreløpig ikke prøvd på fysisk Pi. Ikke kjør appstarten i et vanlig SSH-vindu på Windows og forvent at vinduet automatisk vises på Pi-skjermen."),
("p", "Neste gang: åpne Terminal på Pi-skrivebordet og kjør disse tre linjene:"),
("code", "cd ~/Radionette\n. .venv/bin/activate\npython -m radionette.app"),
("p", "Piltaster opp/ned bytter skjerm, venstre/høyre styrer volum, F11 bytter fullskjerm og F12 åpner innstillinger. Dette er en manuell start; automatisk appstart er ikke ferdig testet."),
]),
("PC til Pi 6 - Installer Home Assistant", [
("p", "Raspberry Pi OS beholdes. Home Assistant Container kjører ved siden av appen. Denne varianten har ikke Home Assistant OS sin appbutikk/Supervisor; oppdatering og eventuelle tillegg må håndteres separat. Følgende gjelder en ny Pi uten eksisterende Docker."),
("step", "1. På Pi-en: åpne Terminal. Kjør én linje av gangen. Internett trengs for å laste ned pakkene og containeren."),
("code", "sudo apt update\nsudo apt install docker.io docker-compose\nsudo systemctl enable --now docker\nsudo docker compose version\ncd ~/Radionette/deploy/homeassistant\nsudo docker compose config\nsudo docker compose pull\nsudo docker compose up -d --pull never\nsudo docker compose ps"),
("p", "2. Kontroller at homeassistant står som kjørende. Hvis Docker-pakker mangler, versjonen er inkompatibel eller nedlastingen feiler, stopp. Følg <a href='https://docs.docker.com/engine/install/debian/'>Dockers Debian-veiledning</a> for ditt system. Prosjektets compose-fil er låst til versjon 2026.12.3, som må kontrolleres når Pi-en installeres."),
("step", "3. På Pi-en: åpne nettleseren og skriv http://127.0.0.1:8123. Første oppstart kan ta flere minutter. Opprett din Home Assistant-bruker og følg veiviseren. Fra Windows kan du eventuelt bruke http://PI-ENS-IP:8123 på samme hjemmenettverk."),
("p", "Konfigurasjon lagres i /home/robert/Radionette/deploy/homeassistant/data. Denne mappen kan inneholde hemmeligheter og skal ikke deles eller lastes opp. Se <a href='https://www.home-assistant.io/installation/linux/'>Home Assistants Linux-veiledning</a>."),
]),
("PC til Pi 7 - Koble til og test", [
("step", "1. I Home Assistant: åpne brukerprofilen, deretter sikkerhetsinnstillingene, og opprett en langvarig tilgangsnøkkel. Kopier den til deg selv; del den aldri. Menynavn kan endre seg mellom versjoner."),
("step", "2. Åpne Radionette på Pi-en, trykk F12, finn Home Assistant, skriv http://127.0.0.1:8123 og lim inn nøkkelen. Trykk Koble til. Bruk sikker lagring bare dersom systemets nøkkellager fungerer. Kontroller status før du legger til utstyr."),
("step", "3. Legg til Philips Hue-integrasjonen i Home Assistant via Innstillinger → Enheter og tjenester → Legg til integrasjon. Følg instruksjonene og bekreft på Hue Bridge når du blir bedt om det. Test lys der først, deretter i Radionette. Hue Bridge og telefonappen beholdes."),
("step", "4. Test først lyd gjennom en kompatibel USB-lydutgang eller HDMI-lyd. Pi 5 har ingen innebygd 3,5 mm lydutgang. Still lavt volum på høyttaler/forsterker og i OS. I F12 velger du lydutgang, velger en lokal fil, trykker Klargjør lyd og deretter Spill. Øk volum forsiktig."),
("step", "5. Lukk F12 og bla til Equalizer. Bruk Q/A for bånd, W/S for nivå, N/P for profil, E for på/av og R for flat. Sammenlign lyd mens den spiller. Lokale filer og klargjort nettradio gjennom Radionettes lydmotor påvirkes; andre programmer og direkte AUX/Bluetooth til forsterkeren gjør det ikke."),
("warn", "GPIO, I²S og WONDOM JAB6 er ikke fysisk verifisert. Ikke koble eller aktiver dem før koblingskapitlene er kontrollert mot faktisk utstyr. Home Assistant, sensorer og lyd på Pi må prøves når utstyret kommer. Lukk Pi normalt via skrivebordets avslutningsmeny."),
]),
("PC til Pi 8 - Bytt Wi-Fi i Radionette", [
("p", "Når Raspberry Pi OS og Radionette er installert, kan du velge et nytt nettverk uten å ta ut eller klargjøre minnekortet på nytt. Wi-Fi-fanen bruker NetworkManager på Pi-en, og krever at Wi-Fi-land, trådløs adapter og nødvendige tillatelser er satt opp i Raspberry Pi OS."),
("step", "1. Start Radionette på Pi-en. Bla til Smarthjem, og trykk Wi-Fi øverst. Wi-Fi-fanen ligger der selv om enkelte andre smarthjemfaner er skjult."),
("step", "2. Trykk Søk etter nettverk. Bla i listen og trykk på ønsket nettverksnavn. Kontroller navn og signal; et nettverk med samme navn kan ha flere aksesspunkter."),
("step", "3. Trykk i passordfeltet og skriv passordet med berøringstastaturet på skjermen eller et tilkoblet tastatur. Trykk Koble til. For et åpent eller allerede kjent nettverk kan du prøve tomt passord. Vent på statusmeldingen."),
("step", "4. Dersom forbindelsen mislykkes, prøv igjen og kontroller passord og signal. Kontroller at NetworkManager kjører, at Wi-Fi er aktivert, og at brukeren har tillatelse. Hvis en systemdialog ber om godkjenning, fullfør den på Pi-skrivebordet. Bruk eventuelt Raspberry Pi OS sin nettverksmeny."),
("p", "Denne første varianten er ment for synlige åpne nettverk og WPA/WPA2-personlige nettverk med 8–63 ASCII-tegn eller 64 heksadesimale sifre som nøkkel. Skjult nettverk, bedriftsnettverk med 802.1X og nettverk som kun bruker WPA3 settes foreløpig opp i Raspberry Pi OS. På Windows vises funksjonen som utilgjengelig. Tilkoblet betyr ikke at internett er bekreftet."),
("warn", "Ved bytte av nettverk kan nettradio, kamera, Home Assistant-enheter og forbindelse fra Windows brytes midlertidig. Pi-ens IP-adresse kan bli endret. Radionette lagrer ikke passordet i sin database; NetworkManager kan lagre nettverksprofilen og passordet på Pi-ens lagringsmedium for senere tilkobling. Ikke del passord."),
("p", "Funksjonen er testet med simulert NetworkManager og Windows-visning, men ikke på fysisk Raspberry Pi eller faktisk Wi-Fi ennå. Se <a href='https://www.raspberrypi.com/documentation/computers/configuration.html'>Raspberry Pis nettverksveiledning</a>."),
]),
]

def pdf_flowables(title, P, page, code):
    from reportlab.platypus import Image
    from reportlab.lib.units import mm
    out = []
    for heading, entries in PAGES:
        out.append(title(heading))
        if heading.startswith("PC til Pi 1"):
            out.append(Image(str(Path(__file__).parent / "images" / "manual_pc_pi.png"), width=165*mm, height=37*mm))
        for kind, value in entries:
            if kind == 'code':
                out.append(code(escape(value)))
            elif kind == 'warn':
                out.append(P(value, 'WarnR'))
            else:
                out.append(P(value))
        out.append(page())
    return out

def write_markdown(path):
    lines = ['# Fra Windows-PC til Raspberry Pi', '', 'Dette er samme trinnvise veiledning som finnes først i PDF-manualen.', '']
    for heading, entries in PAGES:
        lines += ['## ' + heading, '']
        for kind, value in entries:
            value = re.sub(r"<a href='([^']+)'>(.*?)</a>", r'[\2](\1)', value)
            if kind == 'code':
                lines += ['```sh', value, '```', '']
            else:
                lines += [('**Viktig:** ' if kind == 'warn' else '') + value, '']
    Path(path).write_text('\n'.join(lines), encoding='utf-8')

if __name__ == '__main__':
    write_markdown(Path(__file__).with_name('PC_TIL_RASPBERRY_PI.md'))
