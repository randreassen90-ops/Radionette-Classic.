# Philips Hue via Home Assistant

Radionette er forberedt for å styre lys og scener via Home Assistant. Den eksisterende Hue Bridge blir værende, og du kan fortsette å bruke Hue-appen på telefonen. Radionette kommuniserer med Home Assistant, ikke direkte med bridgen.

Dette er testet på Windows med en lokal testserver og simulerte enheter. Det er ennå ikke testet med en ekte Hue Bridge, Home Assistant eller Raspberry Pi, så praktisk kompatibilitet og ytelse må kontrolleres før løsningen regnes som ferdig.

## Førstegangsoppsett

1. Sett opp og kontroller Hue Bridge og lysene i Hue-appen som vanlig. Det er ikke nødvendig å tilbakestille bridgen.
2. Installer og start Home Assistant når Raspberry Pi er klar, som beskrevet i [Home Assistant-veiledningen](HOME_ASSISTANT.md). Du kan også bruke en annen eksisterende Home Assistant-instans, med HTTPS som beskrevet der.
3. Åpne Home Assistant og velg **Innstillinger → Enheter og tjenester → Legg til integrasjon → Philips Hue**. Bridgen kan oppdages automatisk; hvis ikke følger du anvisningene på skjermen for manuell tilkobling. Følg eventuelle instruksjoner om knappen på bridgen.
4. Home Assistant oppretter grupperte lys for Hue-rom og -soner, men de er deaktivert som standard. Aktiver de ønskede grupperte lysentitetene i Hue-integrasjonen i Home Assistant. For eldre, runde V1-bridger finnes egne begrensninger og innstillinger; se [Home Assistants Hue-dokumentasjon](https://www.home-assistant.io/integrations/hue/).
5. Opprett en langvarig tilgangsnøkkel i Home Assistant og koble til i Radionettes **Administrator → Hjem**, som beskrevet i [Home Assistant-veiledningen](HOME_ASSISTANT.md). Ikke del nøkkelen med andre eller lagre den i prosjektet.
6. Åpne **Smarthjem → Lys** for å velge en lampe eller et aktivert gruppert romlys. Trykk for av/på, og juster lysstyrke, fargetemperatur eller farge der enheten rapporterer støtte. Å endre en innstilling kan også slå på et avslått lys. Under **Administrator → Scener** trykker du på en scene for å aktivere den.

Hue-scener opprettes og redigeres fortsatt i Hue-appen. Home Assistant importerer støttede scener. For eldre, runde V1-bridger opprettes ikke sceneentiteter automatisk; slike Hue-scener vises derfor ikke automatisk i Radionette. Radionette viser tilgjengelige `light`- og `scene`-entiteter fra hele Home Assistant, også fra andre integrasjoner. En scene kan derfor påvirke flere enheter. Rom vises som grupperte lys, ikke som en separat områdeoversikt.

Radionette oppdaterer tilstanden omtrent hvert femte sekund mens lys- eller scenesiden er åpen, slik at endringer fra telefonen kan vises. Ingen styrekommando sendes før du selv betjener en kontroll. Hvis Home Assistant er utilgjengelig, vises tilkoblingsstatus og styring er utilgjengelig. Uten oppsatt Home Assistant er smarthjemvisningene simulert og merket som dette.

## Ved testing og eventuell fjerning

Prøv først med ett lys, deretter et gruppert rom og en scene. Kontroller av/på, lysstyrke, støttede farger, oppdatering fra telefonen, nettverksbrudd og at Hue-appen fortsatt fungerer. Stopp Home Assistant eller velg **Koble fra** under Administrator → Hjem for å slutte å bruke integrasjonen; velg **Glem lagret nøkkel** dersom den lagrede påloggingen også skal fjernes. Hue Bridge og Hue-appens oppsett skal beholdes. Se også [Home Assistant-veiledningen](HOME_ASSISTANT.md).
