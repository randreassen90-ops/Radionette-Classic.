import QtQuick
import QtQuick.Controls

Item {
    id: panel
    property var radio
    property real unit: 1
    property bool automaticSave: false
    implicitHeight: 270*unit

    Column {
        anchors.fill: parent; spacing: 5*panel.unit
        Text {
            width: parent.width; wrapMode: Text.Wrap
            text: "Tilpass bildet til åpningen. Ulik bredde og høyde kan strekke bildet."
            color: "#d1ac77"; font.pixelSize: 13*panel.unit
        }
        Repeater {
            model: [
                {"key":"display_width", "label":"Bredde", "min":40, "max":100},
                {"key":"display_height", "label":"Høyde", "min":40, "max":100},
                {"key":"display_x", "label":"Venstre / høyre", "min":-30, "max":30},
                {"key":"display_y", "label":"Opp / ned", "min":-30, "max":30}
            ]
            delegate: Row {
                required property var modelData
                width: parent.width; height: 34*panel.unit; spacing: 6*panel.unit
                Text {
                    width: parent.width*.28; anchors.verticalCenter: parent.verticalCenter
                    text: parent.modelData.label; color:"#efc98c"; font.pixelSize:12*panel.unit
                    elide: Text.ElideRight
                }
                Slider {
                    id: control
                    objectName: "calibration-" + parent.modelData.key
                    width: parent.width*.49; height:parent.height
                    from:parent.modelData.min; to:parent.modelData.max; stepSize:1
                    value:panel.radio.stateMap[parent.modelData.key]
                    onMoved:panel.radio.setValue(parent.modelData.key, Math.round(value))
                    background: Rectangle {
                        x:control.leftPadding; y:control.topPadding+control.availableHeight/2-height/2
                        width:control.availableWidth; height:3*panel.unit; radius:height/2; color:"#6e4b24"
                        Rectangle { width:control.visualPosition*parent.width; height:parent.height; color:"#d7a252"; radius:height/2 }
                    }
                    handle: Rectangle {
                        x:control.leftPadding+control.visualPosition*(control.availableWidth-width)
                        y:control.topPadding+control.availableHeight/2-height/2
                        width:15*panel.unit; height:24*panel.unit; radius:2*panel.unit
                        color:control.pressed?"#ffe0a0":"#e3b86d"; border.color:"#956825"
                    }
                }
                Text {
                    anchors.verticalCenter: parent.verticalCenter
                    text: panel.radio.stateMap[parent.modelData.key] + " %"
                    color:"#efc98c"; font.pixelSize:12*panel.unit
                }
            }
        }
        Button {
            objectName:"calibration-reset"
            text:"Tilbakestill bilde"
            implicitHeight:38*panel.unit
            implicitWidth:150*panel.unit
            contentItem:Text { text:parent.text; color:"#f1c77f"; horizontalAlignment:Text.AlignHCenter; verticalAlignment:Text.AlignVCenter }
            background:Rectangle { color:parent.down?"#3a2916":"#171008"; border.color:"#a7783b" }
            onClicked:panel.radio.resetDisplayCalibration()
        }
        Text {
            width:parent.width; wrapMode:Text.Wrap
            text:panel.automaticSave ? "Endringene lagres automatisk." : "Forhåndsvisning. Endringene lagres først når du trykker Lagre."
            color:"#ad8754"; font.pixelSize:12*panel.unit
        }
    }
}
