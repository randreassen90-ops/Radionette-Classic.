import QtQuick
import QtQuick.Controls
Item {
    id: panel
    property var radio
    property real unit: 1
    Column {
        anchors.centerIn:parent; width:parent.width*.78; spacing:22*panel.unit
        Text { width:parent.width; horizontalAlignment:Text.AlignHCenter; text:"S P O T I F Y"; color:"#ffd580"; font.pixelSize:24*panel.unit }
        Text { width:parent.width; horizontalAlignment:Text.AlignHCenter; text:panel.radio.soloist.track || "SPOTIFY SOLOIST"; color:"#ffd580"; font.pixelSize:40*panel.unit; elide:Text.ElideRight }
        Text { width:parent.width; horizontalAlignment:Text.AlignHCenter; text:panel.radio.soloist.artist || panel.radio.soloist.status; color:"#d8ac69"; font.pixelSize:19*panel.unit; elide:Text.ElideRight }
        Text { width:parent.width; horizontalAlignment:Text.AlignHCenter; text:panel.radio.soloist.connected ? (panel.radio.soloist.playing ? "SPILLER" : "PAUSET / KLAR") : "KOBLE TIL UNDER SMARTHJEM → SPOTIFY"; color:"#b58c58"; font.pixelSize:13*panel.unit }
        Row {
            anchors.horizontalCenter:parent.horizontalCenter; spacing:10*panel.unit
            Repeater {
                model:[{"label":"FORRIGE","cmd":"skip_prev"},{"label":"SPILL / PAUSE","cmd":"toggle"},{"label":"NESTE","cmd":"skip_next"}]
                delegate:Rectangle {
                    required property var modelData
                    width:135*panel.unit;height:42*panel.unit;color:"#171008";border.color:"#946a34";opacity:panel.radio.soloist.connected?1:.4
                    Text { anchors.centerIn:parent;text:parent.modelData.label;color:"#f1c77f";font.pixelSize:12*panel.unit }
                    MouseArea { anchors.fill:parent;enabled:panel.radio.soloist.connected;onClicked:parent.modelData.cmd==="toggle"?panel.radio.soloist.toggle():panel.radio.soloist.command(parent.modelData.cmd) }
                }
            }
        }
        Text { width:parent.width; horizontalAlignment:Text.AlignHCenter; wrapMode:Text.WordWrap; text:panel.radio.stateMap.signalLive ? "SPOTIFY-LYD GÅR GJENNOM EQUALIZER" : "AKTIVER SPOTIFY-EQ UNDER SMARTHJEM"; color:"#a4773d"; font.pixelSize:12*panel.unit }
    }
}
