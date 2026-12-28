# Hardware

The application currently uses simulated readings and does not control hardware. Raspberry Pi, DAC, amplifier, controls, battery sensors and power controller remain unverified. The Pi has no analogue input; ADC selection and electrical interfaces are pending. Independent battery protection and a power controller that maintains Pi power during shutdown are required. Software estimates are not safety protection. The charging indicator needs independent hardware if it must operate while the Pi is off.

Raspberry Pi support remains planned: the QML is platform-neutral, but package installation, graphics performance, OS integration, hardware adapters and startup have not been tested on the Pi.


## Oppdatert maskinvaremål

Planlagt: Raspberry Pi 5 Model B 4 GB, WONDOM JAB6, I²S, berøringsskjerm, fem Bourns-encodere med trykknapp, grønn LED og separate strømforsyninger. Ingen av grensesnittene er verifisert i dette prosjektet. Oppgitte tilkoblinger er målarkitektur, ikke bekreftet elektrisk koblingsskjema. Bekreft spenninger, jord, nivåer, strømforsyningssekvens, I²S-roller, skjerm og produsentens JAB6-grensesnitt før tilkobling. Direkte DSP-styring er ikke implementert.

GPIO-fordelingen er ikke valgt. `config/hardware.example.json` inneholder bare ubrukte nullverdier. `deploy/radionette.service.example` er en utestet skisse; den installeres ikke automatisk og mangler ferdig grafikk- og avslutningsoppsett. Kontrollert avslutning og en uavhengig strømstyring må utvikles og verifiseres før radioen drives på faktisk maskinvare.
