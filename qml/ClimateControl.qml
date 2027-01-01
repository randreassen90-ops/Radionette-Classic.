import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Basic as Basic

Item {
    id: panel
    property var lighting
    property bool configured: false
    property real unit: 1
    signal navigationFocusRequested()
    property Item navigationTarget
    // Demo state is local to this screen and is never passed to Home Assistant.
    property bool demo: false
    property int demoIndex: 0
    property var demoDevices: []
    property var chosen: demo ? (demoDevices[demoIndex] || {}) : lighting.selectedClimate
    property bool canAct: demo ? chosen.id !== undefined : configured && lighting.online && !lighting.busy && chosen.id !== undefined && chosen.available
    property bool adjustingTemperature: false
    property real temperaturePreview: 0
    property real temperatureOriginal: 0
    property int temperatureDirection: 0
    property string temperatureEntity: ""
    property bool temperatureDemo: false
    Timer {
        id:temperatureRepeat; interval:450; repeat:false
        onTriggered: { panel.advanceTemperature(); if(panel.adjustingTemperature) { interval=140; repeat=true; start() } }
    }
    function advanceTemperature() {
        if (!adjustingTemperature || chosen.id!==temperatureEntity || demo!==temperatureDemo || !canAct) { cancelTemperature(); return }
        temperaturePreview = Math.max(chosen.min, Math.min(chosen.max, Math.round((temperaturePreview + temperatureDirection * chosen.step)*100)/100))
    }
    function startTemperature(direction) {
        if (!canAct || !chosen.can_temperature || chosen.target === null || chosen.target === undefined) return
        temperatureEntity=chosen.id; temperatureDemo=demo; temperatureOriginal=chosen.target
        temperaturePreview=chosen.target; temperatureDirection=direction; adjustingTemperature=true
        advanceTemperature(); temperatureRepeat.stop(); temperatureRepeat.interval=450; temperatureRepeat.repeat=false; temperatureRepeat.start()
    }
    function finishTemperature() {
        temperatureRepeat.stop()
        var valid=adjustingTemperature && chosen.id===temperatureEntity && demo===temperatureDemo && canAct && chosen.target===temperatureOriginal && temperaturePreview!==temperatureOriginal
        var value=temperaturePreview; adjustingTemperature=false
        if(valid) setTemperature(value)
    }
    function cancelTemperature() { temperatureRepeat.stop(); adjustingTemperature=false }
    onConfiguredChanged: if (configured && demo) demo = false
    function startDemo() {
        demoDevices = [
            {id:"demo.stue", name:"Varmepumpe stue", state:"heat", available:true, current:21.2, target:22, unit:"°C", can_temperature:true, min:16, max:30, step:0.5, modes:["off","heat","cool","dry","fan_only","auto"], fan_modes:["1","2","3","4","5"], fan:"3", swing_modes:["auto","swing","1","2"], swing:"auto", swing_horizontal_modes:["auto","swing","left_1","left_2","middle","right_1","right_2","wide"], swing_horizontal:"auto"},
            {id:"demo.etasje", name:"Varmepumpe 2. etasje", state:"heat", available:true, current:19.1, target:20, unit:"°C", can_temperature:true, min:16, max:30, step:0.5, modes:["off","heat","cool","auto"], fan_modes:["1","2","3","4","5"], fan:"2", swing_modes:["auto","swing","1","2"], swing:"auto", swing_horizontal_modes:["auto","swing","left_1","left_2","middle","right_1","right_2","wide"], swing_horizontal:"auto"}
        ]; demoIndex = 0; demo = true
    }
    function demoSet(key, value) {
        if (!demo || !demoDevices[demoIndex]) return
        var next = demoDevices.slice(); var item = Object.assign({}, next[demoIndex]); item[key] = value; next[demoIndex] = item; demoDevices = next
    }
    function selectDevice(id) {
        if (demo) { for (var i=0;i<demoDevices.length;i++) if (demoDevices[i].id===id) { demoIndex=i; return } }
        else lighting.selectClimate(id)
    }
    function setTemperature(value) {
        if (demo) demoSet("target", value)
        else lighting.climateTemperature(chosen.id, value)
    }
    function setOption(kind, value) {
        if (demo) { var keys={mode:"state",fan:"fan",swing:"swing",horizontal:"swing_horizontal"}; if(keys[kind]) demoSet(keys[kind],value) }
        else lighting.climateOption(chosen.id,kind,value)
    }
    function labelMode(value) {
        var names = {"off":"Av", "heat":"Varme", "cool":"Kjøling", "auto":"Auto", "heat_cool":"Varme/kjøling", "dry":"Avfukting", "fan_only":"Kun vifte", "swing":"Pendling", "left":"Venstre", "right":"Høyre", "up":"Opp", "down":"Ned", "left_1":"Venstre 1", "left_2":"Venstre 2", "right_1":"Høyre 1", "right_2":"Høyre 2", "middle":"Midt", "wide":"Full bredde"}
        return names[value] || value || "–"
    }
    Row {
        anchors.fill: parent; anchors.margins: 12*panel.unit; spacing: 24*panel.unit
        Column {
            width:parent.width*.38; height:parent.height; spacing:8*panel.unit
            Text { text:"V A R M E P U M P E"; color:"#ffd580"; font.pixelSize:19*panel.unit }
            Text { width:parent.width; wrapMode:Text.WordWrap; color:"#ad8754"; font.pixelSize:12*panel.unit
                text:panel.demo ? "Eksempel med to varmepumper. Velg en for å prøve." : !panel.configured ? "Koble til Home Assistant og legg til MELCloud der." : !panel.lighting.online ? "Ingen oppdatert forbindelse til Home Assistant." : "Velg en enhet for å se og endre innstillinger." }
            Basic.Button {
                objectName:"climate-demo-toggle"; visible:!panel.configured; width:parent.width; height:34*panel.unit
                text:panel.demo ? "AVSLUTT DEMO" : "VIS DEMO MED TO VARMEPUMPER"
                background:Rectangle { color:parent.down?"#543819":"#171008"; border.color:"#a97a39" }
                contentItem:Text { text:parent.text; color:"#ffd580"; font.pixelSize:12*panel.unit; horizontalAlignment:Text.AlignHCenter; verticalAlignment:Text.AlignVCenter }
                onClicked: { if(panel.demo) panel.demo=false; else panel.startDemo(); panel.navigationFocusRequested() }
            }
            ListView {
                objectName:"ha-climate-list"; width:parent.width; height:parent.height-(panel.configured ? 65 : 105)*panel.unit; clip:true; spacing:5*panel.unit
                model:panel.demo ? panel.demoDevices : panel.lighting.climates
                ScrollBar.vertical:ScrollBar { policy:ScrollBar.AsNeeded }
                delegate: Rectangle {
                    required property var modelData
                    objectName:"ha-climate-"+modelData.id
                    width:ListView.view.width-8*panel.unit; height:48*panel.unit
                    color:panel.chosen.id===modelData.id ? "#332313" : "#100c08"; border.color:"#805522"
                    opacity:modelData.available ? 1 : .55
                    Text { anchors.left:parent.left; anchors.leftMargin:10*panel.unit; anchors.verticalCenter:parent.verticalCenter
                        width:parent.width*.68; elide:Text.ElideRight; text:parent.modelData.name; color:"#f1c77f"; font.pixelSize:15*panel.unit }
                    Text { anchors.right:parent.right; anchors.rightMargin:10*panel.unit; anchors.verticalCenter:parent.verticalCenter
                        text:parent.modelData.available ? panel.labelMode(parent.modelData.state) : "UTILGJ."; color:"#bd915a"; font.pixelSize:11*panel.unit }
                    MouseArea { anchors.fill:parent; enabled:panel.demo || panel.lighting.online; onClicked:{panel.selectDevice(parent.modelData.id); panel.navigationFocusRequested()} }
                }
                Text { anchors.centerIn:parent; width:parent.width; visible:parent.count===0; wrapMode:Text.WordWrap; horizontalAlignment:Text.AlignHCenter
                    color:"#a4773d"; font.pixelSize:13*panel.unit; text:panel.configured ? "Ingen klimaenheter funnet." : "Ingen enheter tilkoblet." }
            }
        }
        ScrollView {
            Keys.priority: Keys.BeforeItem
            Keys.forwardTo: panel.navigationTarget ? [panel.navigationTarget] : []
            width:parent.width*.58; height:parent.height; clip:true
            contentWidth:availableWidth; ScrollBar.horizontal.policy:ScrollBar.AlwaysOff
            ScrollBar.vertical: Basic.ScrollBar { policy:ScrollBar.AsNeeded; width:9*panel.unit
                contentItem:Rectangle { implicitWidth:6*panel.unit; radius:3*panel.unit; color:"#805522"; opacity:parent.active?1:.55 } }
            Column {
                width:parent.width; spacing:6*panel.unit
                Text { width:parent.width; text:panel.chosen.id===undefined ? "Velg en varmepumpe" : panel.chosen.name
                    color:"#ffd580"; font.pixelSize:20*panel.unit; elide:Text.ElideRight }
                Text { width:parent.width; wrapMode:Text.WordWrap; color:"#ad8754"; font.pixelSize:12*panel.unit
                    text:panel.demo ? "SIMULERING · Ingen kommandoer sendes" : !panel.lighting.online ? "Koble til Home Assistant for å styre." : !panel.chosen.available && panel.chosen.id!==undefined ? "Enheten er utilgjengelig." : panel.lighting.status }
                Row {
                    spacing:20*panel.unit; visible:panel.chosen.id!==undefined
                    Text { color:"#f6cd85"; font.pixelSize:18*panel.unit
                        text:"INNE  "+(panel.chosen.current===null || panel.chosen.current===undefined ? "–" : panel.chosen.current+" "+panel.chosen.unit) }
                    Text { color:"#f6cd85"; font.pixelSize:18*panel.unit
                        text:"ØNSKET  "+(panel.chosen.target===null || panel.chosen.target===undefined ? "–" : (panel.adjustingTemperature ? panel.temperaturePreview : panel.chosen.target)+" "+panel.chosen.unit) }
                }
                Row {
                    visible:panel.chosen.can_temperature===true; spacing:8*panel.unit
                    Basic.Button { objectName:"climate-temp-down"; text:"−"; width:64*panel.unit; height:36*panel.unit; enabled:panel.canAct && panel.chosen.target-panel.chosen.step>=panel.chosen.min
                        background:Rectangle { color:parent.down?"#543819":"#171008"; border.color:"#a97a39"; opacity:parent.enabled?1:.4 }
                        contentItem:Text { text:parent.text; color:"#ffd580"; font.pixelSize:22*panel.unit; horizontalAlignment:Text.AlignHCenter; verticalAlignment:Text.AlignVCenter }
                        onPressed:panel.startTemperature(-1); onReleased:{panel.finishTemperature(); panel.navigationFocusRequested()} onCanceled:panel.cancelTemperature() }
                    Basic.Button { objectName:"climate-temp-up"; text:"+"; width:64*panel.unit; height:36*panel.unit; enabled:panel.canAct && panel.chosen.target+panel.chosen.step<=panel.chosen.max
                        background:Rectangle { color:parent.down?"#543819":"#171008"; border.color:"#a97a39"; opacity:parent.enabled?1:.4 }
                        contentItem:Text { text:parent.text; color:"#ffd580"; font.pixelSize:22*panel.unit; horizontalAlignment:Text.AlignHCenter; verticalAlignment:Text.AlignVCenter }
                        onPressed:panel.startTemperature(1); onReleased:{panel.finishTemperature(); panel.navigationFocusRequested()} onCanceled:panel.cancelTemperature() }
                    Text { anchors.verticalCenter:parent.verticalCenter; color:"#ad8754"; font.pixelSize:12*panel.unit; text:"Juster ønsket temperatur" }
                }
                Repeater {
                    model:[{kind:"mode", title:"DRIFTSMODUS", choices:panel.chosen.modes||[], current:panel.chosen.state||""},
                           {kind:"fan", title:"VIFTE", choices:panel.chosen.fan_modes||[], current:panel.chosen.fan||""},
                           {kind:"swing", title:"LUFTRETNING VERTIKALT", choices:panel.chosen.swing_modes||[], current:panel.chosen.swing||""},
                           {kind:"horizontal", title:"LUFTRETNING HORISONTALT", choices:panel.chosen.swing_horizontal_modes||[], current:panel.chosen.swing_horizontal||""}]
                    delegate: Column {
                        required property var modelData
                        visible:modelData.choices.length>0; width:parent.width; spacing:3*panel.unit
                        Text { text:parent.modelData.title; color:"#d8ac69"; font.pixelSize:12*panel.unit }
                        Basic.ComboBox { id:option; objectName:"climate-option-"+parent.modelData.kind; width:parent.width; height:32*panel.unit
                            model:parent.modelData.choices; enabled:panel.canAct
                            currentIndex:Math.max(-1,model.indexOf(parent.modelData.current))
                            displayText:currentIndex<0 ? "Velg …" : panel.labelMode(currentText)
                            background:Rectangle { color:"#171008"; border.color:"#805522"; opacity:option.enabled?1:.5 }
                            contentItem:Text { leftPadding:10*panel.unit; rightPadding:28*panel.unit; text:option.displayText; color:"#f1c77f"; font.pixelSize:14*panel.unit; verticalAlignment:Text.AlignVCenter; elide:Text.ElideRight }
                            indicator:Text { x:option.width-width-12*panel.unit; y:(option.height-height)/2; text:"▾"; color:"#d4a55e"; font.pixelSize:15*panel.unit }
                            delegate:Basic.ItemDelegate { required property string modelData; required property int index; objectName:"climate-choice-"+option.parent.modelData.kind+"-"+modelData; width:ListView.view.width
                                highlighted:index===option.highlightedIndex
                                contentItem:Text { text:panel.labelMode(parent.modelData); color:"#f1c77f"; font.pixelSize:14*panel.unit; verticalAlignment:Text.AlignVCenter }
                                background:Rectangle { color:parent.highlighted?"#3a2916":"#171008" } }
                            popup:Basic.Popup { y:option.height; width:option.width; implicitHeight:Math.min(contentItem.implicitHeight,180*panel.unit); padding:1
                                onClosed:Qt.callLater(function(){panel.navigationFocusRequested()})
                                background:Rectangle { color:"#171008"; border.color:"#805522" }
                                contentItem:ListView { objectName:"climate-popup-list-"+option.parent.modelData.kind; clip:true; implicitHeight:contentHeight; model:option.popup.visible?option.delegateModel:null; currentIndex:option.highlightedIndex
                                    ScrollBar.vertical:Basic.ScrollBar { policy:ScrollBar.AsNeeded; width:7*panel.unit
                                        contentItem:Rectangle { implicitWidth:5*panel.unit; radius:2*panel.unit; color:"#a7783b" } } } }
                            onActivated:{ var selectedKind=parent.modelData.kind; var selectedValue=currentText; Qt.callLater(function(){panel.navigationFocusRequested()}); panel.setOption(selectedKind,selectedValue) }
                        }
                    }
                }
                Text { width:parent.width; wrapMode:Text.WordWrap; color:"#a4773d"; font.pixelSize:11*panel.unit
                    visible:panel.chosen.id!==undefined; text:panel.demo ? "Eksempelverdier · endringer gjelder bare demonstrasjonen." : "Status oppdateres fra Home Assistant. MELCloud kan bruke tid på å svare." }
            }
        }
    }
}
