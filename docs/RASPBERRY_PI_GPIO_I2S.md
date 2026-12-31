# Raspberry Pi 5: Waveshare-encodere og JAB6 I²S

Status: GPIO-driver og testverktøy er implementert og kontrollert på Windows med GPIO Zeros MockFactory og simulerte enheter. Verken fysisk Raspberry Pi, encodere, JAB6 eller I²S-oppsett er testet. Dette er et oppsett for første praktiske test, ikke en bekreftelse på at lydavspilling eller DSP-kontroll er ferdig integrert. Ingen endringer gjøres automatisk i operativsystemet.

## 1. Forberedelser og tilkoblinger

Prosjektets valgte utgangspunkt er Raspberry Pi 5 Model B, G469 koblingsbrett og fem Waveshare 9533-encodermoduler med trykk. SIA, SIB og SW går til tre separate GPIO-innganger per modul; VCC til 3,3 V og GND til jord. Følg merkingen på faktisk modul og [Waveshares dokumentasjon](https://www.waveshare.com/wiki/Rotary_Encoder_Module). GPIO bruker 3,3 V; aldri tilfør 5 V til GPIO. Slå av og koble fra strøm før kabling. Mål og verifiser kontaktorientering og kabling først; PDF-manualen har koblingstabell for G469.

Følgende tall er BCM-numre; tall i parentes er fysiske pinner. Oppsettet ligger i `config/encoders.pi5.example.json`:

| Encoder | A | B | Trykk |
|---|---|---|---|
| 1 volum | 17 (11) | 27 (13) | 22 (15) |
| 2 bass | 23 (16) | 24 (18) | 25 (22) |
| 3 mellomtone | 5 (29) | 6 (31) | 13 (33) |
| 4 diskant | 16 (36) | 26 (37) | 4 (7) |
| 5 skjermvalg / hvile | 7 (26) | 8 (24) | 9 (21) |

Kontroller alle andre enheter og Pi-ens pinnefunksjoner først: GPIO 7–9 kan være SPI, og GPIO 22–27 kan brukes til ekstra I²S-kanaler. Forslaget forutsetter I²S kanal 0 og ingen slik konflikt. Bruk `pinctrl get` på Pi for å undersøke valgt oppsett. Driveren avviser dubletter, ID/I²C-pinnene 0–3 og lydpinnene 18–21, men kan ikke garantere at andre programmer, HAT-er eller overlegg ikke bruker de øvrige pinnene. Eksempelfilen endrer ingen GPIO før den eksplisitt oppgis ved oppstart.

JAB6 J6: Pi GPIO18/fysisk 12 → BCLK, GPIO19/fysisk 35 → LRCLK, GPIO21/fysisk 40 → DATA, og GND/fysisk 6 → J6 GND. I Sure Electronics' dokumenterte MAT-ADAU1701-oppsett settes SW2 til S/slave; Pi skal levere klokke. J6 MCLK og +5 V brukes ikke i dette oppsettet. Pi og JAB6 har separate egnede strømforsyninger. Kontroller fysisk rekkefølge og kortrevisjon mot [JAB6 I²S-manualen](https://manuals.plus/m/f1579f6891361eaaef505c2ccbcf038ca03e11580acfe3c8015af2577690ae83.pdf), særlig side 6. Skjemaet i Radionette-manualen angir signaler, ikke kontaktorientering. Bekreft effekt, høyttalere, sikring, jording og kjøling før forsterkeren spenningssettes. La fagperson gjennomgå strøm- og effektkoblinger.

### Strøm uten batteri

Se [strømoversikten](images/strom_oversikt.png) og [J21-prinsippskjemaet](images/jab6_strom_j21.png). Pi 5 får strøm via USB-C fra en egnet forsyning, for eksempel den [offisielle 27 W-forsyningen](https://www.raspberrypi.com/products/27w-power-supply/). JAB6 AA-JA33288 har egen DC-forsyning til J21. [Sure Electronics' tilkoblingsveiledning](https://www.audiophonics.fr/en/index.php?controller=attachment&id_attachment=100136), side 7, angir 32–48 V DC og at begge plusslederne og begge minuslederne skal kobles parallelt til hver sin pol. Identifiser faktisk J21-pinnekart, kabel og polaritet etter produsentens dokumentasjon for kortet som brukes; figurene viser funksjon, ikke fysisk rekkefølge.

Valg av JAB6-forsyningens effekt, strømkapasitet, sikring, kabler, kontakter og kjøling må dimensjoneres etter det ferdige anlegget. Skjermens forsyning avhenger av skjermmodellen. Bruk innkapslede, egnede strømforsyninger. Strømforsyningens høyspenningsside og innbygging må håndteres av kvalifisert person. Ikke koble JAB6s DC-forsyning til Pi eller GPIO. I²S-jord er signalreferanse, ikke en erstatning for JAB6s strømretur. Ingen batteri- eller ladekrets inngår. Dette er en plan og er ikke fysisk testet; kontrollert avslutning av Pi før strømbrudd er ikke ferdig implementert.

## 2. Installer GPIO-avhengighetene på Pi

På Raspberry Pi OS 64-bit med nettforbindelse og grafisk skrivebord, installer GPIO Zero og lgpio som beskrevet i [GPIO Zeros installasjonsveiledning](https://gpiozero.readthedocs.io/en/stable/installing.html). En mulig løsning er operativsystemets pakker og et virtuelt miljø som ser disse pakkene:

```sh
sudo apt update
sudo apt install python3-gpiozero python3-lgpio python3-venv
cd /sti/til/Radionette
python3 -m venv --system-site-packages .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python -c 'import gpiozero, lgpio; print("GPIO-biblioteker er tilgjengelige")'
```

Bruk en ny `.venv` eller kontroller at et eksisterende miljø faktisk er opprettet med `--system-site-packages`; en eksisterende venv får ikke automatisk tilgang bare fordi kommandoen gjentas. PySide6, systempakker og grafikk må verifiseres på den valgte Pi OS-versjonen. GPIO Zero må støtte Pi 5 og lgpio. Bruk vanlig innlogget bruker med nødvendig tilgang til riktig `/dev/gpiochip*`, ikke kjør hele applikasjonen som root. GPIO-adapteren finner RP1 via device-tree-identitet; ved manglende eller tvetydig funn stopper den uten å velge en tilfeldig kontroller.

## 3. Test og aktiver encoderne

Kontroller først at alle innganger og kabler er riktig koblet og at ingen andre programmer bruker dem. Kopier eksempelkonfigurasjonen til en lokal fil og juster ved behov:

```sh
cp config/encoders.pi5.example.json config/encoders.local.json
python -m radionette.gpio_diagnostics config/encoders.local.json
```

Drei og trykk én encoder om gangen. Test begge retninger og trykk/slipp. Ctrl+C frigir GPIO-ressursene. Programmet skriver hendelsene i terminalen uten å endre radioen. Ikke kjør diagnostikk og Radionette samtidig. Snu retning med `"reverse": true` per encoder hvis nødvendig; `"steps_per_event"` kan settes fra 1 til 8 for å justere antall dekodede trinn per brukerhendelse. Faktisk klikkrespons og avprelling må måles på de aktuelle encoderne.

Start deretter fra samme grafiske brukerøkt:

```sh
python -m radionette.app --gpio-config config/encoders.local.json
```

GPIO er deaktivert uten `--gpio-config`. Ved manglende bibliotek, utilgjengelige pinner eller ugyldig konfigurasjon avsluttes oppstarten med feilmelding; standard oppstart uten flagget virker fremdeles. Fysiske knapper følger samme konfigurerbare handlinger som Windows-simulatoren. Knappetrykk klassifiseres ved slipp; kort/langt trykk og følsomhet må testes. Uten den valgfrie lydadapteren er lyd og volum simulert. For lokal lyd og programvarevolum, se [lydveiledningen](LYDAVSPILLING.md) og [equalizerveiledningen](EQUALIZER.md). EQ, bass og diskant påvirker lokal lyd, ikke JAB6s DSP. Det er ingen fysisk strøm-/avslutningsdriver.

## 4. Forbered og prøv I²S

Dette er et **eksperimentelt**, manuelt lydkortoppsett. Den eksisterende Raspberry Pi OS-overleggen `hifiberry-dac` bruker en PCM5102A-lydkortbeskrivelse og Pi som I²S-klokkeprodusent. Den kan være et utgangspunkt for en ren I²S-mottaker som JAB6, men er ikke en JAB6-driver, og kompatibilitet er ikke testet. ALSA-navnet kan derfor vise HiFiBerry selv om det ikke finnes et slikt kort. Ingen konfigurasjon endres av Radionette.

1. Les [Raspberry Pis offisielle I²S-veiledning](https://pip-assets.raspberrypi.com/categories/1259-audio-camera-and-display/documents/RP-009699-WP-1-Using%2520the%2520I2S%2520peripherals%2520on%2520Raspberry%2520Pi%2520SBCs.pdf) og sjekk at gjeldende OS har `hifiberry-dac` i `/boot/firmware/overlays/README`. Se `deploy/pi5/i2s-config.txt.example`. Kontroller at ingen annen overlay eller HAT bruker pinnene.
2. Ta sikkerhetskopi av `/boot/firmware/config.txt`. Legg manuelt til `dtoverlay=hifiberry-dac` én gang, start Pi på nytt og kjør `aplay -l` og `aplay -L`. Hvis riktig lydkort ikke vises, stopp og undersøk. For å angre, fjern linjen og start på nytt. Ikke endre systemets standardlydenhet automatisk.
3. Installer `alsa-utils` ved behov. Lag en ny testfil uten automatisk avspilling:

```sh
python -m radionette.i2s_test_tone /tmp/radionette-test.wav
aplay -l
aplay -L
```

Testfilen er tre sekunder, 48 kHz stereo 16-bit og omtrent −40 dBFS. Den overskriver ikke eksisterende filer. Dette garanterer ikke trygt lydnivå: slå av forsterkeren mens kabling kontrolleres, bruk egnede testhøyttalere og sett **forsterkerens fysiske nivå lavt**. Når alt er kontrollert, velg riktig inngang på JAB6 og spill kun ved bevisst handling, med faktisk kortnavn fra `aplay -l` satt inn i stedet for `KORTNAVN`:

```sh
aplay -v -D plughw:CARD=KORTNAVN,DEV=0 /tmp/radionette-test.wav
```

Avslutt med Ctrl+C ved feil. ALSA `plug` kan om nødvendig konvertere formatet, men driver-, klokke- og 24-bit-kompatibilitet må verifiseres på faktisk oppsett, blant annet ved å kontrollere `aplay -v` og eventuelt måle signalene. Øk ikke nivå før dette er kontrollert. At et ALSA-kort vises, er ikke bevis for lyd eller riktige ledninger. Test én kanal, polaritet, støy, temperatur og nettverks- og omstartsforhold. Ingen av disse punktene er ennå testet med faktisk Pi eller JAB6.

## Feilsøking

- **Ingen RP1 funnet / tilgang nektet:** Undersøk `/sys/bus/gpio/devices/`, `/dev/gpiochip*`, brukerens grupper og Pi OS-versjonen. Ikke velg en vilkårlig annen GPIO-kontroller.
- **Pinne opptatt:** Avslutt annen diagnostikk eller finn overlappende HAT, SPI, I²S eller prosess. Endre pinneoppsettet først etter kontroll av fysisk kabling.
- **Feil retning eller for mange/få trinn:** Juster `reverse` og `steps_per_event`, test kontaktsprett og kontroller datablad og ledninger.
- **Ingen lyd:** Sjekk først ALSA-enhet og overlay, JAB6 inngangsvalg, SW2, strøm og produsentens J6-signalmerking. Den valgfrie lydadapteren regulerer programstrømmen, ikke JAB6s interne forsterkning.
