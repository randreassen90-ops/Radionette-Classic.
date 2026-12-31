import QtQuick
import QtQuick.Controls
import QtQuick.Window

Window {
    id: root
    width: 650; height: 450; minimumWidth: 440; minimumHeight: 420
    visible: true; color:"#0b0805"; title:"Radionette – engangsoppsett for skjerm"
    flags: Qt.Window | Qt.WindowStaysOnTopHint
    onClosing: Qt.quit()
    component SetupButton: Button {
        implicitWidth:150; implicitHeight:38
        contentItem:Text { text:parent.text; color:"#f1c77f"; horizontalAlignment:Text.AlignHCenter; verticalAlignment:Text.AlignVCenter }
        background:Rectangle { color:parent.down?"#3a2916":"#171008"; border.color:"#a7783b" }
    }
    Column {
        anchors.fill:parent; anchors.margins:20; spacing:9
        Text { text:"S K J E R M T I L P A S N I N G"; color:"#ffd580"; font.pixelSize:19 }
        Text { width:parent.width; wrapMode:Text.Wrap; color:"#d1ac77"; font.pixelSize:13; text:"Endringene vises i forhåndsvisningen. Trykk F11 i den for fullskjerm. Lukk Radionette før du lagrer." }
        DisplayCalibration { width:parent.width; height:270; radio:radioBridge }
        Row {
            spacing:10
            SetupButton { objectName:"setup-save"; text:"Lagre og avslutt"; onClicked:if(setupController.save()) Qt.quit() }
            SetupButton { objectName:"setup-cancel"; text:"Avbryt"; onClicked:Qt.quit() }
            Text { anchors.verticalCenter:parent.verticalCenter; text:setupController.status; color:"#e6b46c" }
        }
    }
}
