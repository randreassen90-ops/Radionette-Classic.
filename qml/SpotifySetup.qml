import QtQuick
import QtQuick.Controls
Item {
    id:panel
    property var radio
    property real unit:1
    Row {
        anchors.fill:parent;spacing:22*panel.unit
        Image { source:"../assets/spotify_soloist_qr.png"; width:190*panel.unit;height:190*panel.unit;fillMode:Image.PreserveAspectFit;smooth:true }
        Column {
            width:parent.width-220*panel.unit;spacing:10*panel.unit
            Text { text:"SPOTIFY SOLOIST"; color:"#ffd580";font.pixelSize:19*panel.unit }
            Text { width:parent.width;wrapMode:Text.WordWrap;color:"#e6bd78";font.pixelSize:14*panel.unit;text:"1. Skann QR-koden for Spotifys offisielle veiledning. Koden åpner en nettside; den logger deg ikke inn.\n2. Opprett din egen Soloist-nøkkel, installer og start Soloist på radioen.\n3. Velg radioen i Spotify-appen. Trykk deretter Koble til under." }
            Rectangle {
                objectName:"soloist-connect";width:160*panel.unit;height:40*panel.unit;color:"#171008";border.color:"#a7783b"
                Text { anchors.centerIn:parent;text:panel.radio.soloist.connected?"Tilkoblet":"Koble til Soloist";color:"#f1c77f";font.pixelSize:13*panel.unit }
                MouseArea { anchors.fill:parent;onClicked:panel.radio.soloist.connectLocal() }
            }
            Text { width:parent.width;wrapMode:Text.WordWrap;text:panel.radio.soloist.status;color:"#ad8754";font.pixelSize:12*panel.unit }
            Text { width:parent.width;wrapMode:Text.WordWrap;text:"Spotify-passord eller nøkkel lagres ikke i Radionette. Soloist og lyd på Pi må testes.";color:"#ad8754";font.pixelSize:12*panel.unit }
        }
    }
}
