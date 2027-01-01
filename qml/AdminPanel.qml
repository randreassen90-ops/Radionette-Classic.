import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Basic as Basic

Item {
    id: panel
    property var radio
    property real unit: 1
    property string page: "Bilde"
    signal closeRequested()
    function closePanel() {
        loginPassword.clear(); oldPassword.clear(); newPassword.clear(); confirmPassword.clear()
        keyboard.target=loginPassword
        radio.admin.lock(); page="Bilde"; closeRequested()
    }
    component AdminButton: Rectangle {
        id: button
        property string label: ""
        signal clicked()
        width:140*panel.unit; height:39*panel.unit; color:"#171008"; border.color:"#a7783b"
        Text { anchors.centerIn:parent; text:button.label; color:"#f1c77f"; font.pixelSize:14*panel.unit }
        MouseArea { anchors.fill:parent; onClicked:button.clicked() }
    }
    component AdminField: TextField {
        echoMode:TextInput.Password; color:"#ffd580"; placeholderTextColor:"#8f704a"
        font.pixelSize:14*panel.unit
        background:Rectangle { color:"#100c08"; border.color:"#946a34" }
    }
    Rectangle { anchors.fill:parent; color:"#050403"; border.color:"#805522"; border.width:1 }
    Column {
        anchors.fill:parent; anchors.margins:22*panel.unit; spacing:8*panel.unit
        Row {
            width:parent.width; height:40*panel.unit; spacing:12*panel.unit
            Text { text:"A D M I N I S T R A T O R"; color:"#ffd580"; font.pixelSize:19*panel.unit; anchors.verticalCenter:parent.verticalCenter }
            AdminButton { objectName:"admin-close"; label:"Lukk"; width:90*panel.unit; onClicked:panel.closePanel() }
        }
        Text {
            visible:radio.admin.unlocked && radio.admin.temporary
            text:"Midlertidig passord er aktivt. Velg Passord for å endre det."; color:"#efc98c"; font.pixelSize:13*panel.unit
        }
        Row {
            visible:radio.admin.unlocked; spacing:6*panel.unit; height:visible ? 39*panel.unit : 0
            Repeater {
                model:["Bilde","Skjermer","Lysstyrke","Hjem","Wi-Fi","Scener","Passord"]
                delegate:AdminButton {
                    required property string modelData
                    objectName:"admin-tab-"+modelData; label:modelData
                    color:panel.page===modelData?"#3a2916":"#171008"
                    onClicked:{ panel.page=modelData; if(modelData==="Passord") keyboard.target=oldPassword }
                }
            }
        }
        Column {
            visible:!radio.admin.unlocked; width:parent.width; spacing:8*panel.unit
            Text { text:"Skriv administratorpassordet"; color:"#e6bd78"; font.pixelSize:15*panel.unit }
            Row {
                spacing:8*panel.unit
                AdminField { id:loginPassword; objectName:"admin-password"; width:280*panel.unit; height:40*panel.unit; placeholderText:"Passord"; onActiveFocusChanged:if(activeFocus) keyboard.target=loginPassword; onAccepted:loginButton.clicked() }
                AdminButton { id:loginButton; objectName:"admin-unlock"; label:"Lås opp"; onClicked:{radio.admin.unlock(loginPassword.text); loginPassword.clear()} }
            }
        }
        DisplayCalibration { visible:radio.admin.unlocked && panel.page==="Bilde"; width:parent.width; height:visible?270*panel.unit:0; unit:panel.unit; radio:panel.radio; automaticSave:true }
        ScreenSettings { visible:radio.admin.unlocked && panel.page==="Skjermer"; width:parent.width; height:visible?300*panel.unit:0; unit:panel.unit; radio:panel.radio }
        WifiControl { objectName:"wifiControl"; visible:radio.admin.unlocked && panel.page==="Wi-Fi"; width:parent.width; height:visible?330*panel.unit:0; unit:panel.unit; wifi:radio.wifi }
        LightControl { objectName:"adminScenes"; visible:radio.admin.unlocked && panel.page==="Scener" && radio.ha.configured; width:parent.width; height:visible?330*panel.unit:0; unit:panel.unit; lighting:radio.ha.lighting; sceneMode:true }
        Column {
            visible:radio.admin.unlocked && panel.page==="Scener" && !radio.ha.configured; width:parent.width; height:visible?170*panel.unit:0; spacing:12*panel.unit
            Text { text:"S C E N E R  ·  S I M U L E R I N G"; color:"#ffd580"; font.pixelSize:18*panel.unit }
            Text { text:"Koble til Home Assistant for faktiske scener."; color:"#ad8754"; font.pixelSize:13*panel.unit }
            Row { spacing:8*panel.unit
                Repeater { model:["Hjemme","Borte","Kveld","Natt"]
                    delegate:AdminButton { required property string modelData; objectName:"admin-demo-scene-"+modelData; label:modelData; enabled:radio.stateMap.home.online; opacity:enabled?1:.5
                        color:radio.stateMap.home.scene===modelData?"#3a2916":"#171008"; onClicked:radio.homeCommand("scene",modelData) }
                }
            }
        }
        HomeSetup { objectName:"homeSetup"; visible:radio.admin.unlocked && panel.page==="Hjem"; width:parent.width; height:visible?330*panel.unit:0; unit:panel.unit; radio:panel.radio }
        Column {
            visible:radio.admin.unlocked && panel.page==="Lysstyrke"; width:parent.width; height:visible?290*panel.unit:0; spacing:10*panel.unit
            Text { text:"LYSSTYRKE PÅ BILDET"; color:"#ffd580"; font.pixelSize:18*panel.unit }
            Basic.CheckBox { id:autoCheck; objectName:"admin-auto-brightness"; text:"Juster automatisk med lyssensor"; checked:radio.stateMap.auto_brightness; height:30*panel.unit
                indicator:Rectangle { x:0; y:(autoCheck.height-height)/2; width:20*panel.unit; height:20*panel.unit; color:"#171008"; border.color:"#a7783b"; Text { anchors.centerIn:parent; text:autoCheck.checked?"✓":""; color:"#ffd580"; font.pixelSize:16*panel.unit } }
                contentItem:Text { leftPadding:29*panel.unit; text:autoCheck.text; color:"#eac48a"; font.pixelSize:14*panel.unit; verticalAlignment:Text.AlignVCenter }
                onClicked:radio.setValue("auto_brightness",checked) }
            Text { width:parent.width; text:radio.stateMap.brightnessStatus; wrapMode:Text.WordWrap; color:"#eac48a"; font.pixelSize:13*panel.unit }
            Basic.ComboBox { id:sensorChoice
                objectName:"admin-light-sensor"; width:430*panel.unit; height:38*panel.unit
                property var availableSensors:radio.ha.lighting.sensors.filter(function(s) { return s.device_class==="illuminance" || s.unit.toLowerCase()==="lx" || s.unit.toLowerCase()==="lux" })
                model:[{id:"",name:"Velg lyssensor i Home Assistant"}].concat(availableSensors); textRole:"name"; valueRole:"id"
                currentIndex:{ for(var i=0;i<model.length;i++) if(model[i].id===radio.stateMap.ha_light_sensor) return i; return 0 }
                background:Rectangle { color:"#171008"; border.color:"#805522" }
                contentItem:Text { leftPadding:10*panel.unit; text:sensorChoice.displayText; color:"#f1c77f"; font.pixelSize:14*panel.unit; verticalAlignment:Text.AlignVCenter; elide:Text.ElideRight }
                indicator:Text { x:sensorChoice.width-width-12*panel.unit; y:(sensorChoice.height-height)/2; text:"▾"; color:"#d4a55e" }
                delegate:Basic.ItemDelegate { required property var modelData; required property int index; width:ListView.view.width; highlighted:index===sensorChoice.highlightedIndex
                    contentItem:Text { text:parent.modelData.name; color:"#f1c77f"; font.pixelSize:14*panel.unit; verticalAlignment:Text.AlignVCenter }
                    background:Rectangle { color:parent.highlighted?"#3a2916":"#171008" } }
                popup:Basic.Popup { y:sensorChoice.height; width:sensorChoice.width; implicitHeight:Math.min(contentItem.implicitHeight,160*panel.unit); padding:1
                    background:Rectangle { color:"#171008"; border.color:"#805522" }
                    contentItem:ListView { clip:true; implicitHeight:contentHeight; model:sensorChoice.popup.visible?sensorChoice.delegateModel:null; currentIndex:sensorChoice.highlightedIndex } }
                onActivated:radio.setBrightnessSensor(currentValue)
            }
            Text { text:(radio.stateMap.auto_brightness ? "Maks / reserve: " : "Fast lysstyrke: ")+radio.stateMap.brightness+" %"; color:"#efc98c"; font.pixelSize:15*panel.unit }
            Slider {
                objectName:"admin-brightness-slider"; id:brightnessSlider; width:350*panel.unit; height:34*panel.unit; from:5; to:100; stepSize:1
                value:radio.stateMap.brightness; onMoved:radio.setValue("brightness",Math.round(value))
                background:Rectangle { x:brightnessSlider.leftPadding; y:brightnessSlider.topPadding+brightnessSlider.availableHeight/2-height/2; width:brightnessSlider.availableWidth; height:3*panel.unit; color:"#6e4b24" }
                handle:Rectangle { x:brightnessSlider.leftPadding+brightnessSlider.visualPosition*(brightnessSlider.availableWidth-width); y:brightnessSlider.topPadding+brightnessSlider.availableHeight/2-height/2; width:15*panel.unit; height:24*panel.unit; color:"#e3b86d"; border.color:"#956825" }
            }
            Text { width:parent.width; wrapMode:Text.WordWrap; text:"Uten sensor brukes fast lysstyrke. Appen demper bildet; skjermens baklys styres ikke ennå."; color:"#ad8754"; font.pixelSize:12*panel.unit }
            AdminButton { label:"Tilbakestill lys"; onClicked:radio.setValue("brightness",100) }
        }
        Column {
            visible:radio.admin.unlocked && panel.page==="Passord"; width:parent.width; spacing:8*panel.unit
            Text { text:"Endre passord · minst 8 tegn"; color:"#efc98c"; font.pixelSize:15*panel.unit }
            Row {
                spacing:6*panel.unit
                AdminField { id:oldPassword; width:200*panel.unit; height:40*panel.unit; placeholderText:"Gjeldende passord"; onActiveFocusChanged:if(activeFocus) keyboard.target=oldPassword }
                AdminField { id:newPassword; width:200*panel.unit; height:40*panel.unit; placeholderText:"Nytt passord"; onActiveFocusChanged:if(activeFocus) keyboard.target=newPassword }
                AdminField { id:confirmPassword; width:200*panel.unit; height:40*panel.unit; placeholderText:"Gjenta nytt passord"; onActiveFocusChanged:if(activeFocus) keyboard.target=confirmPassword }
                AdminButton { label:"Endre"; onClicked:{ radio.admin.changePassword(oldPassword.text,newPassword.text,confirmPassword.text); oldPassword.clear(); newPassword.clear(); confirmPassword.clear() } }
            }
        }
        Text { text:radio.admin.status; visible:text!==""; color:"#e7b066"; font.pixelSize:13*panel.unit }
        AdminKeyboard {
            id:keyboard; width:Math.min(parent.width,750*panel.unit); unit:panel.unit
            visible:!radio.admin.unlocked || panel.page==="Passord"
            height:visible?245*panel.unit:0
            target:loginPassword
        }
    }
}
