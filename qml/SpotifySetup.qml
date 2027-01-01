import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Basic as Basic
Item {
    id:panel
    property var radio
    property real unit:1
    signal navigationFocusRequested()
    component GoldButton: Basic.Button {
        id:control; implicitWidth:145*panel.unit; implicitHeight:34*panel.unit
        contentItem:Text { text:control.text; color:"#f1c77f"; font.pixelSize:13*panel.unit; horizontalAlignment:Text.AlignHCenter; verticalAlignment:Text.AlignVCenter }
        background:Rectangle { color:control.down?"#3a2916":"#171008"; border.color:"#a7783b" }
    }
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
            Basic.ComboBox {
                id:spotifyOutput; objectName:"spotifyOutput"; width:Math.min(parent.width,400*panel.unit); height:36*panel.unit
                model:[{"id":"", "name":"Velg høyttalerutgang"}].concat(panel.radio.audioOutputs)
                textRole:"name"; valueRole:"id"
                currentIndex:{ for(var i=0;i<model.length;i++) if(model[i].id===panel.radio.selectedAudioOutput) return i; return 0 }
                background:Rectangle { color:"#171008"; border.color:"#805522" }
                contentItem:Text { leftPadding:10*panel.unit; rightPadding:25*panel.unit; text:spotifyOutput.displayText; color:"#f1c77f"; font.pixelSize:13*panel.unit; verticalAlignment:Text.AlignVCenter; elide:Text.ElideRight }
                indicator:Text { x:spotifyOutput.width-width-10*panel.unit; y:(spotifyOutput.height-height)/2; text:"▾"; color:"#d4a55e" }
                delegate:Basic.ItemDelegate { required property var modelData; required property int index; width:ListView.view.width; highlighted:index===spotifyOutput.highlightedIndex
                    contentItem:Text { text:parent.modelData.name; color:"#f1c77f"; font.pixelSize:13*panel.unit; verticalAlignment:Text.AlignVCenter }
                    background:Rectangle { color:parent.highlighted?"#3a2916":"#171008" } }
                popup:Basic.Popup { y:spotifyOutput.height; width:spotifyOutput.width; implicitHeight:Math.min(contentItem.implicitHeight,200*panel.unit); padding:1
                    onClosed:Qt.callLater(function(){panel.navigationFocusRequested()})
                    background:Rectangle { color:"#171008"; border.color:"#805522" }
                    contentItem:ListView { clip:true; implicitHeight:contentHeight; model:spotifyOutput.popup.visible?spotifyOutput.delegateModel:null; currentIndex:spotifyOutput.highlightedIndex } }
                onActivated:{ panel.radio.selectAudioOutput(currentValue); Qt.callLater(function(){panel.navigationFocusRequested()}) }
            }
            Row {
                spacing:8*panel.unit
                GoldButton { text:"Aktiver Spotify-EQ"; onClicked:{panel.radio.startSpotifyAudio(); panel.navigationFocusRequested()} }
                GoldButton { text:"Stopp Spotify-EQ"; onClicked:{panel.radio.stopSpotifyAudio(); panel.navigationFocusRequested()} }
            }
            Text { width:parent.width;wrapMode:Text.WordWrap;text:panel.radio.spotifyAudioStatus;color:"#e6bd78";font.pixelSize:12*panel.unit }
            Text { width:parent.width;wrapMode:Text.WordWrap;text:"Spotify-passord eller nøkkel lagres ikke i Radionette. Soloist og lyd på Pi må testes.";color:"#ad8754";font.pixelSize:12*panel.unit }
        }
    }
}
