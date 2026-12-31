import QtQuick
import QtQuick.Controls

Item {
    id: panel
    property var radio
    property real unit: 1
    property bool showKeys: false
    signal leaveSearch()
    function finishSearch() { showKeys=false; leaveSearch() }
    component GoldButton: Rectangle {
        id: control
        property string label: ""
        property bool usable: true
        signal clicked()
        width:90*panel.unit; height:40*panel.unit
        color:usable?"#171008":"#0b0906"; border.color:usable?"#a7783b":"#51402a"
        Text { anchors.centerIn:parent; text:control.label; color:control.usable?"#f1c77f":"#70593d"; font.pixelSize:14*panel.unit }
        MouseArea { anchors.fill:parent; enabled:control.usable; onClicked:control.clicked() }
    }
    Column {
        anchors.fill:parent; anchors.margins:35*panel.unit; spacing:10*panel.unit
        Text { width:parent.width; horizontalAlignment:Text.AlignHCenter; text:"N E T T R A D I O"; color:"#ffd580"; font.pixelSize:22*panel.unit }
        Row {
            width:parent.width; height:405*panel.unit; spacing:16*panel.unit
            Column {
                width:parent.width*.44; spacing:7*panel.unit
                Text { text:"DINE FAVORITTER"; color:"#ffd580"; font.pixelSize:16*panel.unit }
                ListView {
                    objectName:"radio-favorites"; width:parent.width; height:230*panel.unit; clip:true; spacing:3*panel.unit
                    model:panel.radio.stateMap.radioStations
                    delegate:Rectangle {
                        required property var modelData; required property int index
                        width:ListView.view.width; height:42*panel.unit
                        color:!panel.radio.stateMap.radioTemporary && index===panel.radio.stateMap.radio_station?"#3a2916":"#100c08"; border.color:"#725128"
                        Text { anchors.left:parent.left; anchors.leftMargin:8*panel.unit; anchors.verticalCenter:parent.verticalCenter; width:parent.width-85*panel.unit; text:parent.modelData.name; elide:Text.ElideRight; color:"#f1c77f"; font.pixelSize:14*panel.unit }
                        MouseArea { objectName:"radio-favorite-play-"+index; anchors.left:parent.left; anchors.top:parent.top; anchors.bottom:parent.bottom; width:parent.width-75*panel.unit; onClicked:{panel.radio.playFavoriteStation(index);panel.finishSearch()} }
                        GoldButton { objectName:"radio-remove-"+index; anchors.right:parent.right; anchors.verticalCenter:parent.verticalCenter; width:72*panel.unit; height:36*panel.unit; label:"Fjern"; usable:panel.radio.stateMap.radioStations.length>1; onClicked:panel.radio.removeRadioFavorite(index) }
                    }
                    ScrollBar.vertical:ScrollBar { policy:ScrollBar.AsNeeded }
                }
                Text { width:parent.width; text:(panel.radio.stateMap.radioStatus==="Spiller" || panel.radio.stateMap.radioStatus==="Pauset / stoppet") ? "" : panel.radio.stateMap.radioStatus; color:"#c99c5d"; font.pixelSize:12*panel.unit; elide:Text.ElideRight }
            }
            Column {
                width:parent.width*.54; spacing:7*panel.unit
                Text { text:"SØK I RADIO BROWSER"; color:"#ffd580"; font.pixelSize:16*panel.unit }
                Row {
                    width:parent.width; spacing:7*panel.unit
                    TextField { id:search; objectName:"radio-search-text"; width:parent.width-100*panel.unit; height:40*panel.unit; placeholderText:"For eksempel NRK eller jazz"; placeholderTextColor:"#8f704a"; color:"#f1c77f"; font.pixelSize:14*panel.unit; background:Rectangle { color:"#100c08"; border.color:"#946a34" } onActiveFocusChanged:if(activeFocus) panel.showKeys=true
                        onAccepted:{panel.radio.radioCatalog.search(text);panel.finishSearch()}
                        Keys.onPressed:function(event){
                            if(event.key===Qt.Key_Up || event.key===Qt.Key_Down){panel.finishSearch();panel.radio.command(event.key===Qt.Key_Up?"up":"down");event.accepted=true}
                            else if(event.key===Qt.Key_Escape){panel.finishSearch();event.accepted=true}
                        }
                    }
                    GoldButton { objectName:"radio-search"; label:"Søk"; usable:!panel.radio.radioCatalog.busy; onClicked:{panel.radio.radioCatalog.search(search.text);panel.finishSearch()} }
                }
                ListView {
                    objectName:"radio-search-results"; visible:!panel.showKeys; width:parent.width; height:visible?225*panel.unit:0; clip:true; spacing:3*panel.unit; model:panel.radio.radioCatalog.results
                    delegate:Rectangle {
                        required property var modelData
                        width:ListView.view.width; height:42*panel.unit; color:panel.radio.stateMap.radioTemporaryId===modelData.id?"#3a2916":"#100c08"; border.color:"#594326"
                        Text { anchors.left:parent.left; anchors.leftMargin:8*panel.unit; anchors.verticalCenter:parent.verticalCenter; width:parent.width-100*panel.unit; text:(panel.radio.stateMap.radioTemporaryId===parent.modelData.id?"▶  ":"")+parent.modelData.name; color:"#f1c77f"; font.pixelSize:14*panel.unit; elide:Text.ElideRight }
                        MouseArea { objectName:"radio-result-play-"+parent.modelData.id; anchors.left:parent.left; anchors.top:parent.top; anchors.bottom:parent.bottom; width:parent.width-95*panel.unit; onClicked:{panel.radio.playSearchStation(parent.modelData.id);panel.finishSearch()} }
                        GoldButton { objectName:"radio-add-"+modelData.id; anchors.right:parent.right; anchors.verticalCenter:parent.verticalCenter; width:90*panel.unit; height:36*panel.unit; label:"+ Lagre"; onClicked:{panel.radio.addRadioFavorite(modelData.id);panel.finishSearch()} }
                    }
                    ScrollBar.vertical:ScrollBar { policy:ScrollBar.AsNeeded }
                }
                Grid {
                    objectName:"radio-onscreen-keys"
                    visible:panel.showKeys; width:parent.width; columns:10; spacing:3*panel.unit
                    Repeater {
                        model:"ABCDEFGHIJKLMNOPQRSTUVWXYZÆØÅ0123456789".split("")
                        delegate:Rectangle {
                            required property string modelData
                            width:(parent.width-27*panel.unit)/10;height:35*panel.unit;color:"#171008";border.color:"#946a34"
                            Text { anchors.centerIn:parent;text:parent.modelData;color:"#ffd580";font.pixelSize:13*panel.unit }
                            MouseArea { anchors.fill:parent;onClicked:search.insert(search.cursorPosition,parent.modelData.toLowerCase()) }
                        }
                    }
                }
                Row {
                    visible:panel.showKeys; spacing:5*panel.unit
                    GoldButton { label:"Mellomrom";width:125*panel.unit;onClicked:search.insert(search.cursorPosition," ") }
                    GoldButton { label:"Slett";onClicked:if(search.cursorPosition>0) search.remove(search.cursorPosition-1,search.cursorPosition) }
                    GoldButton { label:"Ferdig";onClicked:panel.finishSearch() }
                }
                Text { width:parent.width; wrapMode:Text.WordWrap; text:panel.radio.radioCatalog.status; color:"#ad8754"; font.pixelSize:12*panel.unit }
            }
        }
    }
}
