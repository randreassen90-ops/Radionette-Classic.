# Spotify gjennom Radionettes equalizer på Windows

Dette oppsettet sender lyd fra en lokalt installert Spotify Soloist til Radionette via VB-CABLE. Radionette behandler strømmen gjennom equalizer, bass, mellomtone og diskant. Spektrum og VU bruker de behandlede signalene. Lydveien er prøvd på Windows med en Jabra SPEAK 510; Raspberry Pi krever en annen lydruting og er ikke testet.

## Installasjon

1. Installer Soloist fra [Spotify](https://developer.spotify.com/personal/documentation/soloist/tutorials/getting-started), opprett din egen nøkkel og legg den inn privat. Ikke del nøkkelen eller pakk Spotify-programmet inn i prosjektarkivet.
2. Last ned VB-CABLE fra [produsenten](https://vb-audio.com/Cable/), pakk ut og kjør 64-bit-installasjonen som administrator. Produsenten anbefaler omstart etter installasjonen.
3. Kontroller Windows' standardhøyttaler etter installasjonen: driveren kan endre den. Velg din vanlige høyttaler i Windows lydinnstillinger. Ikke velg CABLE Input som Radionettes høyttalerutgang.

## Start og test

1. Åpne `Start-Spotify-EQ.bat` i prosjektmappen. Den finner Soloist i `%LOCALAPPDATA%\Radionette\Soloist` eller prosjektets midlertidige mappe, eller ber om hele banen til den separat installerte `soloist.exe`. Den sender lyden til CABLE Input. La vinduet stå åpent. Den lokale kopien i `tmp` kan forsvinne ved opprydding.
2. Åpne Radionette og gå til **Smarthjem → Spotify**. Velg din fysiske høyttaler, for eksempel Jabra SPEAK 510, i listen.
3. Velg **Aktiver Spotify-EQ** og **Koble til Soloist**. Velg deretter «Radionette PC» i Spotify og start avspilling. Volumet styres fra Spotify eller venstre/høyre piltast i Radionette. Begynn lavt og øk gradvis; Radionette begrenser utgangen til 20 % i dette testoppsettet.
4. Velg skjermbildet **Spectrum** eller **Stereo**. De viser ekte signal når Spotify-lyd er mottatt. Gå til **Equalizer** for å prøve bånd og profiler. Ved stoppet eller manglende signal vises ikke oppdiktede Spotify-målinger.

Etter omstart av appen må du foreløpig velge høyttaler og aktivere Spotify-EQ på nytt. Hvis det ikke kommer lyd, sjekk at Soloist startet via EQ-startfilen, at riktig fysisk høyttaler er valgt og at Radionette viser «Spotify-lyd via equalizer». Hvis det hakker, kontroller belastning og USB-tilkobling; jevn drift på andre maskiner er ikke garantert. Soloist-avspilling uten denne ruten går utenom equalizeren. Nettradio og lokale filer bruker Radionettes eksisterende lydmotor. Bluetooth og Raspberry Pi er ikke koblet til denne Windows-driveren.

Lydinn- og utgang samt lydbehandling kjører utenfor skjermtråden og en buffer på omtrent 0,4 sekunder før utgangen. Det gir litt forsinkelse ved avspilling og stopp, men bidrar til jevn lyd når skjermen arbeider. Spekteret bruker et lengre analysevindu for bass. Der et smalt frekvensbånd ikke har et eget FFT-punkt, beregnes nivået mellom nabomålingene; søylene er derfor estimater basert på lydsignalet, ikke flere uavhengige målinger.

VU-målerne reagerer raskere når nivået stiger og faller roligere tilbake. De viser behandlet signal; lydkøen gir fortsatt noe tidsforskjell mot det som høres.
