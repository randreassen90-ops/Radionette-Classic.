import QtQuick
import QtQuick.Controls

Item {
    id: panel
    property var radio
    property real unit: 1
    function nameFor(id) {
        var names = {"0":"Klokke", "1":"Spektrum", "2":"Spiller nå", "4":"VU-meter", "6":"Om radioen", "7":"Vær", "8":"Smarthjem", "9":"Equalizer", "10":"Nettradio", "11":"Spotify"}
        return names[String(id)] || "Skjerm"
    }
    component ActionButton: Rectangle {
        id: button
        property string label: ""
        property bool usable: true
        signal clicked()
        width: 76*panel.unit; height: 37*panel.unit
        color: usable ? "#171008" : "#0b0906"
        border.color: usable ? "#a7783b" : "#403221"
        Text { anchors.centerIn:parent; text:button.label; color:button.usable?"#f1c77f":"#66533a"; font.pixelSize:14*panel.unit }
        MouseArea { anchors.fill:parent; enabled:button.usable; onClicked:button.clicked() }
    }
    Column {
        anchors.fill:parent; spacing:7*panel.unit
        Row {
            width:parent.width; height:36*panel.unit; spacing:12*panel.unit
            Text { anchors.verticalCenter:parent.verticalCenter; text:"SKJERMBILDER"; color:"#ffd580"; font.pixelSize:19*panel.unit }
            Text { anchors.verticalCenter:parent.verticalCenter; text:"Velg hvilke som vises og flytt dem opp eller ned."; color:"#ad8754"; font.pixelSize:13*panel.unit }
            ActionButton { objectName:"screen-reset-order"; width:125*panel.unit; label:"Standardrekkefølge"; onClicked:panel.radio.resetModeOrder() }
        }
        ListView {
            objectName:"screen-settings-list"; width:parent.width; height:243*panel.unit; clip:true; spacing:3*panel.unit
            model:panel.radio.stateMap.mode_order
            delegate: Rectangle {
                required property int modelData
                required property int index
                width:ListView.view.width; height:43*panel.unit
                color:"#100c08"; border.color:"#594326"
                Text { anchors.left:parent.left; anchors.leftMargin:12*panel.unit; anchors.verticalCenter:parent.verticalCenter; text:(parent.index+1)+"   "+panel.nameFor(parent.modelData); color:"#f1c77f"; font.pixelSize:15*panel.unit }
                Row {
                    anchors.right:parent.right; anchors.rightMargin:4*panel.unit; anchors.verticalCenter:parent.verticalCenter; spacing:4*panel.unit
                    ActionButton { objectName:"screen-up-"+modelData; width:58*panel.unit; label:"▲"; usable:index>0; onClicked:panel.radio.moveMode(modelData,-1) }
                    ActionButton { objectName:"screen-down-"+modelData; width:58*panel.unit; label:"▼"; usable:index<panel.radio.stateMap.mode_order.length-1; onClicked:panel.radio.moveMode(modelData,1) }
                    ActionButton {
                        objectName:"screen-toggle-"+modelData
                        width:96*panel.unit
                        label:modelData===8 ? "Alltid på" : (panel.radio.stateMap.enabled_modes.indexOf(modelData)>=0 ? "PÅ" : "AV")
                        usable:modelData!==8
                        onClicked:panel.radio.toggleMode(modelData)
                    }
                }
            }
            ScrollBar.vertical: ScrollBar { policy:ScrollBar.AsNeeded; contentItem:Rectangle { implicitWidth:6*panel.unit; radius:3*panel.unit; color:"#946a34" } background:Rectangle { color:"#171008" } }
        }
        Text { width:parent.width; text:"Bla i listen for flere. Smarthjem er alltid tilgjengelig herfra. Endringene lagres automatisk."; color:"#ad8754"; font.pixelSize:12*panel.unit; wrapMode:Text.WordWrap }
    }
}
