import QtQuick
import QtQuick.Controls

Item {
    id: panel
    objectName: "haSensorPanel"
    property var lighting
    property real unit: 1

    Column {
        anchors.fill: parent
        anchors.margins: 16 * panel.unit
        spacing: 7 * panel.unit

        Text {
            text: "S E N S O R E R"
            color: "#ffd580"; font.pixelSize: 20 * panel.unit
        }
        Text {
            objectName: "haSensorStatus"
            width: parent.width
            text: !panel.lighting.online ? "Ingen oppdatert forbindelse til Home Assistant."
                  : list.count ? "Home Assistant · kun avlesning · sveip for å bla"
                  : "Ingen sensorer funnet i Home Assistant."
            color: "#ad8754"; font.pixelSize: 12 * panel.unit
            wrapMode: Text.WordWrap
        }
        ListView {
            id: list
            objectName: "haSensorList"
            width: parent.width
            height: Math.max(0, parent.height - 60 * panel.unit)
            clip: true
            spacing: 6 * panel.unit
            model: panel.lighting.online ? panel.lighting.sensors : []
            ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }
            delegate: Rectangle {
                required property var modelData
                width: ListView.view.width - 8 * panel.unit
                height: 58 * panel.unit
                objectName: "ha-sensor-" + modelData.id
                color: "#100c08"
                border.color: "#805522"
                Text {
                    anchors.left: parent.left
                    anchors.leftMargin: 12 * panel.unit
                    anchors.verticalCenter: parent.verticalCenter
                    width: parent.width * .49
                    text: parent.modelData.name
                    color: "#f1c77f"
                    font.pixelSize: 16 * panel.unit
                    elide: Text.ElideRight
                }
                Column {
                    anchors.right: parent.right
                    anchors.rightMargin: 12 * panel.unit
                    anchors.verticalCenter: parent.verticalCenter
                    width: parent.width * .43
                    spacing: 3 * panel.unit
                    Text {
                        objectName: "ha-sensor-value-" + parent.parent.modelData.id
                        width: parent.width
                        horizontalAlignment: Text.AlignRight
                        text: parent.parent.modelData.available
                              ? parent.parent.modelData.state + (parent.parent.modelData.unit ? " " + parent.parent.modelData.unit : "")
                              : "Utilgjengelig"
                        color: "#ffd580"; font.pixelSize: 17 * panel.unit
                        elide: Text.ElideRight
                    }
                    Text {
                        property var when: new Date(parent.parent.modelData.updated)
                        width: parent.width
                        horizontalAlignment: Text.AlignRight
                        text: parent.parent.modelData.updated && !isNaN(when.getTime())
                              ? "HA · " + Qt.formatDateTime(when, "dd.MM HH:mm:ss") : "Tidspunkt ikke oppgitt"
                        color: "#a98251"; font.pixelSize: 10 * panel.unit
                        elide: Text.ElideRight
                    }
                }
            }
        }
    }
}
