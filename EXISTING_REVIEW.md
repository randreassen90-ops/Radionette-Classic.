# Gjennomgang av utgangspunktet

Før videreutviklingen ble alle seks eksisterende automatiske tester kjørt og bestått. Prosjektet var ikke et Git-repositorium. Gjenopprettingspunktet ligger lokalt i `backups/radionette-before-expansion.zip` og inneholder kildene og referansebildene, men ikke Python-miljøet eller brukerens SQLite-database.

Utgangspunktet var en PySide6/Qt Quick-prototype med oppstartsbildet og signaturen fra de leverte bildene, syv skjermmoduser, tastaturbetjening, F12-utviklerpanel og SQLite-innstillinger. Lydspekteret var FFT av syntetiske toner; øvrig lyd, batteri og tilkoblinger var simulert. Ingen GPIO, Bluetooth, Spotify, ekte lydavspilling eller maskinvarestyring var implementert.

Kildene er videreført. To moduser og simulerte encoder- og smarthjemtjenester er lagt til; de opprinnelige indeksene 0–6 og databaseverdiene er beholdt. Lokale skjermbilder fra før endringen finnes i `screenshots/1920x1080` og `screenshots/1920x720`; nyere bilder finnes i `screenshots/expansion` og `screenshots/expansion-wide`. Sikkerhetskopien og skjermbildene er utelatt fra GitHub. Dato/klokkeslett og simulert lyd varierer naturlig.

For å gjenopprette kildefilene, pakk ut ZIP-filen til en separat mappe og sammenlign før eventuell tilbakekopiering. Kopien inneholder ikke innstillinger fra `%APPDATA%\\Radionette`.
