import QtQuick
import QtQuick.Controls

Item {
    id: panel
    property var lighting
    property bool sceneMode: false
    property real unit: 1
    property var chosen: lighting.selected
    property bool canAct: lighting.online && !lighting.busy && chosen.id !== undefined && chosen.available

    Row {
        anchors.fill: parent
        anchors.margins: 16*panel.unit
        spacing: 30*panel.unit
        Column {
            width: parent.width*.42
            height: parent.height
            spacing: 7*panel.unit
            Text {
                text: panel.sceneMode ? "S C E N E R" : "L Y S  O G  R O M"
                color:"#ffd580"; font.pixelSize:20*panel.unit
            }
            Text {
                width:parent.width
                text: panel.sceneMode ? "Trykk på en scene for å aktivere den." : "Velg en lampe eller en romgruppe."
                color:"#ad8754"; font.pixelSize:12*panel.unit; wrapMode:Text.WordWrap
            }
            ListView {
                id: list
                objectName:"ha-light-list"
                width:parent.width; height:Math.max(0,parent.height-65*panel.unit)
                clip:true; spacing:5*panel.unit
                model:panel.sceneMode ? panel.lighting.scenes : panel.lighting.lights
                ScrollBar.vertical:ScrollBar { policy:ScrollBar.AsNeeded }
                delegate: Rectangle {
                    required property var modelData
                    width:ListView.view.width-8*panel.unit; height:48*panel.unit
                    objectName:"ha-entity-"+modelData.id
                    color:(!panel.sceneMode && panel.chosen.id===modelData.id)?"#332313":"#100c08"
                    border.color:"#805522"
                    opacity:modelData.available?1:.5
                    Text {
                        anchors.left:parent.left; anchors.leftMargin:12*panel.unit
                        anchors.verticalCenter:parent.verticalCenter; width:parent.width*.72
                        text:parent.modelData.name; color:"#f1c77f"; elide:Text.ElideRight
                        font.pixelSize:15*panel.unit
                    }
                    Text {
                        anchors.right:parent.right; anchors.rightMargin:12*panel.unit
                        anchors.verticalCenter:parent.verticalCenter
                        text:!parent.modelData.available?"UTILGJ.":panel.sceneMode?"VELG":parent.modelData.on?"PÅ":"AV"
                        color:"#bd915a"; font.pixelSize:11*panel.unit
                    }
                    MouseArea {
                        anchors.fill:parent
                        enabled:panel.lighting.online && !panel.lighting.busy && parent.modelData.available
                        onClicked: {
                            if (panel.sceneMode) panel.lighting.activateScene(parent.modelData.id)
                            else panel.lighting.selectLight(parent.modelData.id)
                        }
                    }
                }
                Text {
                    anchors.centerIn:parent; width:parent.width; horizontalAlignment:Text.AlignHCenter
                    wrapMode:Text.WordWrap; color:"#a4773d"; font.pixelSize:14*panel.unit
                    visible:list.count===0
                    text:panel.sceneMode?"Ingen scener funnet.":"Ingen lys eller romgrupper funnet."
                }
            }
        }
        Column {
            width:parent.width*.53
            height:parent.height
            spacing:7*panel.unit
            Text {
                width:parent.width
                text:panel.lighting.status
                color:"#c99d61"; font.pixelSize:12*panel.unit
                wrapMode:Text.WordWrap
            }
            Text {
                width:parent.width
                text:panel.sceneMode?"Scenene kommer fra Home Assistant.":
                     panel.chosen.id===undefined?"Velg et lys eller en romgruppe.":panel.chosen.name
                color:"#ffd580"; font.pixelSize:20*panel.unit; elide:Text.ElideRight
            }
            Text {
                width:parent.width; visible:panel.sceneMode
                text:"Scener i Home Assistant kan styre flere enheter. Trykk for å aktivere."
                color:"#ac8759"; font.pixelSize:14*panel.unit; wrapMode:Text.WordWrap
            }
            Rectangle {
                objectName: "ha-light-power"
                visible:!panel.sceneMode && panel.chosen.id!==undefined
                width:150*panel.unit; height:38*panel.unit
                color:panel.canAct?"#2c1d0f":"#18120c"; border.color:"#a97a39"; opacity:panel.canAct?1:.5
                Text { anchors.centerIn:parent; text:panel.chosen.on?"SLÅ AV":"SLÅ PÅ"; color:"#ffe0a2"; font.pixelSize:14*panel.unit }
                MouseArea { anchors.fill:parent; enabled:panel.canAct; onClicked:panel.lighting.power(panel.chosen.id,!panel.chosen.on) }
            }
            Column {
                width:parent.width; spacing:3*panel.unit
                visible:!panel.sceneMode && panel.chosen.can_dim===true
                Text { text:"LYSSTYRKE  "+Math.round(level.value)+" %"; color:"#d8ac69"; font.pixelSize:12*panel.unit }
                GoldSlider {
                    objectName:"ha-brightness"; id:level; width:parent.width; height:25*panel.unit; from:1; to:100; stepSize:1
                    value:panel.chosen.brightness || 1; enabled:panel.canAct
                    property bool edited:false
                    onMoved:edited=true
                    onPressedChanged:if(!pressed && edited){panel.lighting.brightness(panel.chosen.id,Math.round(value));edited=false}
                }
            }
            Column {
                width:parent.width; spacing:3*panel.unit
                visible:!panel.sceneMode && panel.chosen.can_temp===true
                Text { text:"FARGETEMPERATUR  "+Math.round(temperature.value)+" K"; color:"#d8ac69"; font.pixelSize:12*panel.unit }
                GoldSlider {
                    objectName:"ha-temperature"; id:temperature; width:parent.width; height:25*panel.unit
                    from:panel.chosen.min_kelvin || 2000; to:panel.chosen.max_kelvin || 6500; stepSize:50
                    value:panel.chosen.kelvin || from; enabled:panel.canAct
                    property bool edited:false
                    onMoved:edited=true
                    onPressedChanged:if(!pressed && edited){panel.lighting.temperature(panel.chosen.id,Math.round(value));edited=false}
                }
            }
            Column {
                width:parent.width; spacing:3*panel.unit
                visible:!panel.sceneMode && panel.chosen.can_color===true
                Text { text:"FARGE  "+Math.round(hue.value)+"°  ·  METNING "+Math.round(saturation.value)+" %"; color:"#d8ac69"; font.pixelSize:12*panel.unit }
                Row {
                    width:parent.width; spacing:8*panel.unit
                    GoldSlider {
                        objectName:"ha-color"; id:hue; width:parent.width*.57; height:25*panel.unit; from:0;to:360;stepSize:1
                        value:panel.chosen.hue || 0; enabled:panel.canAct
                        property bool edited:false
                        onMoved:edited=true
                        onPressedChanged:if(!pressed && edited){panel.lighting.color(panel.chosen.id,Math.round(value),Math.round(saturation.value));edited=false}
                    }
                    GoldSlider {
                        objectName:"ha-saturation"; id:saturation; width:parent.width*.4; height:25*panel.unit; from:0;to:100;stepSize:1
                        value:panel.chosen.saturation === undefined ? 100 : panel.chosen.saturation; enabled:panel.canAct
                        property bool edited:false
                        onMoved:edited=true
                        onPressedChanged:if(!pressed && edited){panel.lighting.color(panel.chosen.id,Math.round(hue.value),Math.round(value));edited=false}
                    }
                }
            }
        }
    }
}
