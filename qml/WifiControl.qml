import QtQuick
import QtQuick.Controls

Item {
    id: panel
    property var wifi
    property real unit: 1
    property string selected: ""
    property string selectedName: ""
    property bool showKeys: false
    property bool upper: false
    property bool symbols: false
    onVisibleChanged: { if (!visible) { password.clear(); showKeys=false } }
    component WifiButton: Button {
        id: control
        implicitWidth: Math.max(78*panel.unit, label.implicitWidth+22*panel.unit)
        implicitHeight: 38*panel.unit
        font.pixelSize: 13*panel.unit
        contentItem: Text { id:label; text:control.text; font:control.font; color:control.enabled?"#f1c77f":"#745c3d"; horizontalAlignment:Text.AlignHCenter; verticalAlignment:Text.AlignVCenter }
        background: Rectangle { color:control.down?"#3a2916":"#171008"; border.color:control.enabled?"#a7783b":"#58442b" }
    }
    function keyCharacters() {
        if (symbols) return "0123456789!@#$%^&*()-_=+[]{};:'\"\\|,.<>/?`~".split("")
        return (upper ? "ABCDEFGHIJKLMNOPQRSTUVWXYZ" : "abcdefghijklmnopqrstuvwxyz").split("").concat("0123456789".split(""))
    }
    Row {
        anchors.fill: parent; spacing: 20*panel.unit
        Column {
            width: parent.width*.42; height:parent.height; spacing:8*panel.unit
            Row {
                width:parent.width; height:38*panel.unit; spacing:12*panel.unit
                WifiButton { objectName:"wifiScan"; text:"Søk etter nettverk"; enabled:panel.wifi.available && !panel.wifi.busy; onClicked:{panel.selected="";panel.selectedName="";password.clear();panel.showKeys=false;panel.wifi.scan()} }
                Text { text:"Wi-Fi"; color:"#ffd580"; font.pixelSize:18*panel.unit; anchors.verticalCenter:parent.verticalCenter }
            }
            ListView {
                objectName:"wifiNetworks"; width:parent.width; height:205*panel.unit; clip:true; spacing:3*panel.unit
                model:panel.wifi.networks
                delegate:Rectangle {
                    required property var modelData
                    objectName:"wifi-network-"+modelData.id
                    width:ListView.view.width; height:48*panel.unit
                    color:panel.selected===modelData.id?"#3a2916":"#100c08"; border.color:"#946a34"
                    Text { anchors.left:parent.left; anchors.leftMargin:10*panel.unit; anchors.verticalCenter:parent.verticalCenter; width:parent.width-20*panel.unit; elide:Text.ElideRight; text:parent.modelData.name+"  ·  "+parent.modelData.signal+" %"+(parent.modelData.active?"  ·  TILKOBLET":"")+"\n"+parent.modelData.security; color:"#f1c77f"; font.pixelSize:13*panel.unit }
                    MouseArea { anchors.fill:parent; onClicked:{panel.selected=parent.modelData.id; panel.selectedName=parent.modelData.name; password.clear(); panel.showKeys=false} }
                }
            }
            Text { width:parent.width; text:"Bla i listen for flere nettverk."; color:"#ad8754"; font.pixelSize:12*panel.unit; wrapMode:Text.WordWrap }
        }
        Column {
            width:parent.width*.56; spacing:8*panel.unit
            Text { width:parent.width; text:panel.selectedName ? "VALGT: "+panel.selectedName : "VELG ET NETTVERK"; color:"#ffd580"; font.pixelSize:16*panel.unit; elide:Text.ElideRight }
            Row {
                width:parent.width; spacing:6*panel.unit
                TextField { id:password; objectName:"wifiPassword"; width:parent.width*.58; height:38*panel.unit; echoMode:TextInput.Password; color:"#f1c77f"; placeholderTextColor:"#ad8754"; font.pixelSize:13*panel.unit; background:Rectangle { color:"#100c08"; border.color:"#946a34" }
                    placeholderText:"Passord (tomt for kjent/åpent)"; inputMethodHints:Qt.ImhSensitiveData|Qt.ImhNoPredictiveText; enabled:panel.selected!=="" && !panel.wifi.busy; onActiveFocusChanged:if(activeFocus) panel.showKeys=true }
                WifiButton { objectName:"wifiConnect"; text:"Koble til"; enabled:panel.selected!=="" && !panel.wifi.busy; onClicked:{var secret=password.text; password.clear(); panel.showKeys=false; panel.wifi.connectNetwork(panel.selected,secret); secret=""} }
                WifiButton { text:panel.showKeys?"Skjul":"Tastatur"; enabled:panel.selected!==""; onClicked:panel.showKeys=!panel.showKeys }
            }
            Text { objectName:"wifiStatus"; width:parent.width; text:panel.wifi.status; color:"#e6bd78"; wrapMode:Text.WordWrap; font.pixelSize:13*panel.unit }
            Column {
                visible:panel.showKeys && panel.selected!==""; width:parent.width; spacing:3*panel.unit
                Grid {
                    width:parent.width; columns:12; spacing:2*panel.unit
                    Repeater {
                        model:panel.keyCharacters()
                        delegate:Rectangle {
                            required property string modelData
                            objectName:"wifi-key-"+modelData
                            width:(parent.width-22*panel.unit)/12; height:30*panel.unit; color:"#171008"; border.color:"#946a34"
                            Text { anchors.centerIn:parent; text:parent.modelData; color:"#ffd580"; font.pixelSize:15*panel.unit }
                            MouseArea { anchors.fill:parent; onClicked:password.insert(password.cursorPosition,parent.modelData) }
                        }
                    }
                }
                Row {
                    spacing:4*panel.unit
                    WifiButton { text:panel.upper?"små":"STORE"; onClicked:panel.upper=!panel.upper }
                    WifiButton { text:panel.symbols?"ABC":"123 !?"; onClicked:panel.symbols=!panel.symbols }
                    WifiButton { text:"Mellomrom"; onClicked:password.insert(password.cursorPosition," ") }
                    WifiButton { text:"Slett"; onClicked:if(password.cursorPosition>0) password.remove(password.cursorPosition-1,password.cursorPosition) }
                }
            }
            Text { visible:!panel.showKeys; width:parent.width; text:"Bytte av nettverk kan avbryte nettradio og fjernforbindelse. Passord håndteres av Raspberry Pi OS."; color:"#ad8754"; font.pixelSize:12*panel.unit; wrapMode:Text.WordWrap }
        }
    }
}
