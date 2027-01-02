import QtQuick
import QtQuick.Controls
import QtQuick.Dialogs
import QtQuick.Window
import QtMultimedia

Window {
    id: root
    width: 1200; height: 650; minimumWidth: 640; minimumHeight: 360
    visible: true; color: "#050403"; title: "Radionette Symfoni Super DX"
    property bool startupVisible: !skipStartup
    property bool panelVisible: false
    property bool adminVisible: false
    property int adminTapCount: 0
    property real fadeIn: 0
    property real signatureCover: 1
    property real bottomCover: 1
    property string smartPage: "Lys"
    property var smartTabs: radio.stateMap.home_pages.filter(function(name) { return name!=="Scener" }).concat(["Skjermer", "Spotify"])
    property var radioBridge: radio
    function replayIntro() {
        intro.stop(); splash.opacity=1; root.fadeIn=0; root.signatureCover=1; root.bottomCover=1
        display.opacity=0; root.startupVisible=true; intro.start()
    }
    function modeIndex(id) {
        for (var i=0; i<radio.availableModes.length; i++)
            if (radio.availableModes[i].id===id) return i
        return 0
    }
    function sensorIndex(id) {
        var items=radio.ha.lighting.sensors
        for (var i=0; i<items.length; i++) if (items[i].id===id) return i+1
        return 0
    }
    FileDialog {
        id: audioFileDialog; objectName: "audioFileDialog"
        title: "Velg lokale lydfiler"; fileMode: FileDialog.OpenFiles
        nameFilters: ["Lydfiler (*.wav *.mp3 *.flac *.ogg *.m4a *.aac)", "Alle filer (*)"]
        onAccepted: radio.selectAudioFiles(selectedFiles)
    }
    function syncCameraPage() {
        radio.ha.setCameraPageActive(!root.startupVisible && radio.stateMap.mode===8 && root.smartPage==="Kamera")
        radio.ha.lighting.setActive(!root.startupVisible && (root.panelVisible || (root.adminVisible && radio.admin.unlocked) || (radio.stateMap.auto_brightness && radio.stateMap.ha_light_sensor!=="") || radio.stateMap.mode===7 || (radio.stateMap.mode===8 && (root.smartPage==="Lys" || root.smartPage==="Scener" || root.smartPage==="Energi" || root.smartPage==="Sensorer" || root.smartPage==="Klima"))))
    }
    onSmartPageChanged: syncCameraPage()
    onAdminVisibleChanged: syncCameraPage()
    Connections { target:radio.admin; function onChanged() { root.syncCameraPage() } }
    onPanelVisibleChanged: syncCameraPage()
    onStartupVisibleChanged: syncCameraPage()
    Connections { target:radio; function onChanged() { root.syncCameraPage() } }
    Connections {
        target:radio
        function onScreenSleepingChanged() {
            if(radio.screenSleeping) {root.panelVisible=false; root.adminVisible=false; radio.admin.lock(); keyTarget.forceActiveFocus()}
        }
        function onScreenWoken() {root.replayIntro()}
    }
    function assignEncoder(number, kind, action) {
        var bindings=JSON.parse(JSON.stringify(radio.stateMap.encoder_bindings))
        var key=String(number), previous=bindings[key][kind]
        if (kind==="rotate" && previous!==action) {
            if ((previous==="volume" || previous==="display") && action!=="volume" && action!=="display") return
            if (action==="volume" || action==="display") {
                for (var i=1;i<=5;i++) if (i!==number && bindings[String(i)].rotate===action) bindings[String(i)].rotate=previous
            }
        }
        bindings[key][kind]=action
        radio.setValue("encoder_bindings",bindings)
    }

    Component.onCompleted: {
        root.smartPage = root.smartTabs[0]
        if (startupVisible) { intro.start() }
        else { display.opacity = 1 }
        keyTarget.forceActiveFocus()
        syncCameraPage()
    }
    SequentialAnimation {
        id: intro
        NumberAnimation { target: root; property: "fadeIn"; from: 0; to: 1; duration: 1800; easing.type: Easing.InOutQuad }
        PauseAnimation { duration: 300 }
        NumberAnimation { target: root; property: "bottomCover"; to: 0; duration: 800 }
        NumberAnimation { target: root; property: "signatureCover"; to: 0; duration: 2000; easing.type: Easing.InOutQuad }
        PauseAnimation { duration: 1600 }
        NumberAnimation { target: splash; property: "opacity"; to: 0; duration: 600 }
        ScriptAction { script: { root.startupVisible = false; display.opacity = 1 } }
    }
    Timer { id:adminTapTimer; interval:2000; repeat:false; onTriggered:root.adminTapCount=0 }
    Item {
        id: keyTarget; anchors.fill: parent; focus: true
        Keys.onPressed: function(event) {
            var k = event.key
            if (radio.screenSleeping) {radio.wakeScreen();event.accepted=true;return}
            if (k === Qt.Key_F12) root.panelVisible = !root.panelVisible
            else if (k === Qt.Key_F5) root.replayIntro()
            else if (k === Qt.Key_F8) radio.sleepScreen()
            else if (k === Qt.Key_Escape) root.panelVisible = false
            else if (k === Qt.Key_F11) root.visibility = root.visibility === Window.FullScreen ? Window.Windowed : Window.FullScreen
            else {
                var map = {}
                map[Qt.Key_Left]="left"; map[Qt.Key_Right]="right"; map[Qt.Key_Up]="up"; map[Qt.Key_Down]="down"; map[Qt.Key_Space]="space"
                map[Qt.Key_Q]="q"; map[Qt.Key_A]="a"; map[Qt.Key_W]="w"; map[Qt.Key_S]="s"; map[Qt.Key_N]="n"; map[Qt.Key_P]="p"; map[Qt.Key_B]="b"
                map[Qt.Key_E]="eq_toggle"; map[Qt.Key_R]="eq_flat"; map[Qt.Key_T]="eq_edit"; map[Qt.Key_Y]="eq_save"
                if (map[k]) radio.command(map[k]); else return
            }
            event.accepted = true
        }
    }
    Item {
        id: viewport; objectName:"displayViewport"
        width:root.width; height:root.height
        x:root.width*((100-radio.stateMap.display_width)/200 + radio.stateMap.display_x/100)
        y:root.height*((100-radio.stateMap.display_height)/200 + radio.stateMap.display_y/100)
        transform: Scale { xScale:radio.stateMap.display_width/100; yScale:radio.stateMap.display_height/100 }
    Item {
        id: display; objectName: "display"; anchors.fill: parent; opacity: 0
        Behavior on opacity { NumberAnimation { duration: 450 } }
        transform: Translate { id: modeSlide }
        NumberAnimation { id: slideAnimation; target: modeSlide; property: "x"; to: 0; duration: 360; easing.type: Easing.OutCubic }
        Connections { target: radio; function onModeNavigated(direction) { slideAnimation.stop(); slideAnimation.from=direction*root.width; slideAnimation.start() } }
        Canvas {
            id: canvas; objectName: "canvas"; anchors.fill: parent; renderTarget: Canvas.Image
            property double lastSpectrumPaint: 0
            function requestFrame() {
                var now = Date.now()
                if (radio.stateMap.mode !== 1 || now - lastSpectrumPaint >= 50) {
                    lastSpectrumPaint = now
                    requestPaint()
                }
            }
            Connections {
                target: radio
                function onFrameChanged() { canvas.requestFrame() }
                function onChanged() { canvas.requestPaint() }
                function onOverlayChanged() { canvas.requestPaint() }
            }
            Connections { target:radio.ha.lighting; function onChanged() { canvas.requestPaint() } }
            onPaint: {
                var ctx = getContext("2d"); ctx.reset()
                var z = Math.min(width/1200, height/600), ox=(width-1200*z)/2, oy=(height-600*z)/2
                ctx.fillStyle="#050403"; ctx.fillRect(0,0,width,height); ctx.translate(ox,oy); ctx.scale(z,z)
                ctx.fillStyle="#000000";ctx.fillRect(0,0,1200,600)
                var gold="#efbc6b", bright="#ffd580", dim="#805522", s=radio.stateMap, t=radio.phase
                function txt(v,x,y,size,col,font,align){ctx.fillStyle=col||gold;ctx.font=(size||20)+"px "+(font||"serif");ctx.textAlign=align||"center";ctx.textBaseline="middle";ctx.fillText(String(v),x,y)}
                function line(x1,y1,x2,y2,col,w){ctx.strokeStyle=col||dim;ctx.lineWidth=w||1;ctx.beginPath();ctx.moveTo(x1,y1);ctx.lineTo(x2,y2);ctx.stroke()}
                function arc(cx,cy,r,a,b,col,w){ctx.beginPath();ctx.strokeStyle=col||dim;ctx.lineWidth=w||1;ctx.arc(cx,cy,r,a,b);ctx.stroke()}
                function scale(cx,cy,r,n){arc(cx,cy,r,Math.PI,2*Math.PI,"#b57c34",1);for(var i=0;i<=n;i++){var a=Math.PI+i*Math.PI/n,l=i%6===0?13:i%3===0?9:5;line(cx+Math.cos(a)*(r-2),cy+Math.sin(a)*(r-2),cx+Math.cos(a)*(r-l),cy+Math.sin(a)*(r-l),i%6===0?bright:"#b5803c",i%6===0?1.3:.7)}}
                function title(v){line(420,54,477,54);txt(v.toUpperCase(),600,54,15,bright,"sans-serif");line(723,54,780,54)}
                function foot(v){txt(v.toUpperCase(),600,552,11,"#8d6a3d","sans-serif")}
                if(s.mode===0){
                    title("R A D I O N E T T E");scale(600,487,420,120);scale(600,487,402,120)
                    txt(s.clock,600,305,112,bright,"sans-serif");txt(s.date,600,387,20,gold,"sans-serif");foot("Symfoni Super DX   ·   " + (String(s.location).trim() || "STED IKKE VALGT").toUpperCase())
                } else if(s.mode===1){
                    title("S P E C T R U M")
                    var vals=radio.spectrum, pk=radio.peaks, n=vals.length
                    // Batch the luminous gold segments to keep rendering light.
                    for(var g=0;g<3;g++){
                        ctx.fillStyle=g===2?bright:g===1?"#d99b42":"#8e5b24";ctx.beginPath()
                        for(var i=0;i<n;i++){var px=150+i*900/n,bw=900/n-3;for(var k=0;k<31;k++){
                            var group=k>24?2:k>12?1:0
                            if(group===g && k/31<vals[i])ctx.rect(px,440-k*9,bw,6)
                        }}ctx.fill()
                    }
                    ctx.fillStyle=bright;ctx.beginPath();for(var i=0;i<n;i++){var px=150+i*900/n,bw=900/n-3;ctx.rect(px,440-pk[i]*279,bw,2)}ctx.fill()
                    line(150,456,1050,456,gold,1);var freqs=[20,50,100,200,500,1000,2000,5000,10000,20000]
                    var labels=["20","50","100","200","500","1k","2k","5k","10k","20k"]
                    for(var j=0;j<labels.length;j++)txt(labels[j],150+900*Math.log(freqs[j]/20)/Math.log(1000),477,12,gold,"sans-serif")
                    if(!s.audioActive && !s.signalLive) foot(s.spotifyActive ? "SPOTIFY · SIGNAL IKKE TILKOBLET" : "S I M U L E R T   L Y D")
                } else if(s.mode===2){
                    title("N O W  P L A Y I N G");ctx.fillStyle="#16100b";ctx.fillRect(220,169,250,250);ctx.strokeStyle="#815624";ctx.strokeRect(220,169,250,250);scale(345,340,80,30);txt("R",345,275,71,gold);txt("R A D I O N E T T E",345,375,10,gold,"sans-serif")
                    txt(s.trackInfo[0],520,222,35,bright,"sans-serif","left");txt(s.trackInfo[1],520,269,15,gold,"sans-serif","left");txt(s.trackInfo[2],520,303,15,"#9c7847","serif","left");txt(s.playing?"▶":"Ⅱ",535,374,22,bright,"sans-serif");line(575,374,990,374,"#60401f",4);line(575,374,575+415*(s.displayRealMedia?s.audioProgress:(t%204)/204),374,bright,4);txt(s.radioActive?"DIREKTE":s.audioDuration,990,406,12,dim,"sans-serif","right");foot(s.displayRealMedia?s.audioStatus:"S I M U L E R T   A V S P I L L I N G")
                } else if(s.mode===4){
                    title("S T E R E O")
                    for(var i=0;i<2;i++){
                        var px=340+i*520, py=410
                        var face=ctx.createLinearGradient(0,180,0,440)
                        face.addColorStop(0,"#21180e");face.addColorStop(1,"#100c08")
                        ctx.fillStyle=face;ctx.fillRect(px-205,180,410,260)
                        ctx.strokeStyle="#b1803e";ctx.lineWidth=2;ctx.strokeRect(px-205,180,410,260)
                        ctx.strokeStyle="#594020";ctx.lineWidth=1;ctx.strokeRect(px-198,187,396,246)
                        scale(px,py,155,36)
                        var markings=[[-40,.2],[-20,.6],[-10,.8],[0,1.0]]
                        for(var m=0;m<markings.length;m++){
                            var mark=Math.PI+markings[m][1]*Math.PI
                            txt(markings[m][0],px+Math.cos(mark)*125,py+Math.sin(mark)*125,10,gold,"serif")
                        }
                        txt("VU",px,318,26,gold)
                        var level=(s.audioActive || s.signalLive)?(s.signalLive?s.vuLevels[i]:0):s.spotifyActive?0:(s.playing?.25+.5*Math.abs(Math.sin(t*(i?1.4:1.7))*.7+Math.sin(t*3.3)*.3):0)
                        var a=Math.PI+Math.max(0,Math.min(1,level))*Math.PI
                        // Needle and its solid, directional hub rotate as one assembly.
                        ctx.save();ctx.translate(px,py);ctx.rotate(a)
                        ctx.fillStyle="#ffd580";ctx.beginPath();ctx.moveTo(0,-3.5);ctx.lineTo(143,-1);ctx.lineTo(146,0);ctx.lineTo(143,1);ctx.lineTo(0,3.5);ctx.closePath();ctx.fill()
                        ctx.fillStyle="#9f6b2b";ctx.beginPath();ctx.arc(0,0,13,0,2*Math.PI);ctx.fill()
                        ctx.strokeStyle="#efbc6b";ctx.lineWidth=1.4;ctx.stroke()
                        ctx.fillStyle="#e9b968";ctx.beginPath();ctx.arc(0,0,9,0,2*Math.PI);ctx.fill()
                        ctx.fillStyle="#725021";ctx.beginPath();ctx.moveTo(-6,-2);ctx.lineTo(5,-2);ctx.lineTo(8,0);ctx.lineTo(5,2);ctx.lineTo(-6,2);ctx.closePath();ctx.fill()
                        ctx.fillStyle="#ffe0a0";ctx.beginPath();ctx.arc(-2,-4,2,0,2*Math.PI);ctx.fill()
                        ctx.restore()
                        txt(i?"RIGHT":"LEFT",px,460,12,gold,"sans-serif")
                    }
                    if(!s.audioActive && !s.signalLive) foot(s.spotifyActive ? "SPOTIFY · SIGNAL IKKE TILKOBLET" : "S I M U L E R T   L Y D")
                } else if(s.mode===9){
                    title("E Q U A L I Z E R")
                    txt(s.eq_profile+(s.eqDirty?" *":"")+"   ·   "+(s.eq_enabled?"PÅ":"AV"),600,112,20,bright,"sans-serif")
                    txt(s.signalLive && s.spotifyActive ? "SPOTIFY · DIGITAL SIGNALBEHANDLING" : s.audioActive?(s.radioActive?"NETTRADIO · DIGITAL SIGNALBEHANDLING":"LOKAL LYD · DIGITAL SIGNALBEHANDLING"):"INGEN LYDKILDE · F12: VELG LYD",600,157,12,dim,"sans-serif")
                    for(var j=0;j<=2;j++){var yy=225+j*90;line(122,yy,1078,yy,j===1?"#b98540":"#4b3219",j===1?1.5:1);txt(j===0?"+6":j===1?"0":"-6",94,yy,13,gold,"sans-serif")}
                    for(var i=0;i<10;i++){var x=165+i*97, y=315-s.eq_gains[i]*15, selected=i===s.eq_band;line(x,225,x,405,"#4b3219",2);ctx.fillStyle=selected?bright:"#a77435";ctx.fillRect(x-15,y-6,30,12);var f=s.eqFrequencies[i];txt(f>=1000?(f/1000)+"k":f,x,438,15,selected?bright:gold,"sans-serif");txt((s.eq_gains[i]>0?"+":"")+Number(s.eq_gains[i]).toFixed(1),x,468,13,selected?bright:dim,"sans-serif")}
                    txt(s.eqEditQ ? "JUSTERER BÅNDBREDDE" : "JUSTERER NIVÅ",600,515,14,gold,"sans-serif")
                } else if(s.mode===7){
                    title("V Æ R")
                    var w=s.weatherData || {}, usable=w.id && w.available
                    txt(String(usable?w.name:s.location).slice(0,50).toUpperCase(),600,125,18,gold,"sans-serif")
                    if(usable){
                        txt(w.temperature===null?"--":Number(w.temperature).toFixed(1)+" "+(w.temperature_unit||""),600,240,90,bright,"sans-serif")
                        var conditions={"clear-night":"KLART","cloudy":"SKYET","partlycloudy":"DELVIS SKYET","rainy":"REGN","snowy":"SNØ","sunny":"SOL","pouring":"KRAFTIG REGN","fog":"TÅKE","windy":"VIND","clearsky":"KLART","fair":"LETT SKYET","rain":"REGN","lightrain":"LETT REGN","heavyrain":"KRAFTIG REGN","snow":"SNØ","sleet":"SLUDD","rainshowers":"REGNBYGER"}
                        txt(conditions[w.condition] || "VÆRVARSEL",600,310,16,gold,"sans-serif")
                        txt("Vind  "+(w.wind_speed===null?"--":Number(w.wind_speed).toFixed(1)+" "+(w.wind_speed_unit||"")),600,377,17,gold,"sans-serif")
                        txt("Lufttrykk  "+(w.pressure===null?"--":Number(w.pressure).toFixed(0)+" "+(w.pressure_unit||"")),600,417,16,gold,"sans-serif")
                        foot(String(s.weatherSource)+" · GJELDER "+(w.updated||"UKJENT"))
                    }else{
                        txt("--",600,240,90,bright,"sans-serif");txt("INGEN VÆRDATA TILGJENGELIG",600,310,16,gold,"sans-serif");foot(String(s.weatherSource))
                    }
                } else if(s.mode===6){
                    title("I D E N T I F I C A T I O N");txt("R A D I O N E T T E",600,150,38,bright,"sans-serif");line(380,205,460,205,gold);line(740,205,820,205,gold);txt("Symfoni Super DX",600,205,27,gold,"serif");txt("Rebuilt by",600,272,20,gold,"serif");txt("SENJA  ·  NORWAY",600,427,14,gold,"sans-serif");txt("SERIAL NO. 001",600,462,12,gold,"sans-serif");foot("Version 0.9.1")
                }
                if(radio.overlay!==""){var parts=radio.overlay.split("|");ctx.fillStyle="rgba(5,4,3,.94)";ctx.fillRect(345,165,510,275);scale(600,367,150,32);txt(parts[0],600,246,14,gold,"sans-serif");txt(parts[1],600,306,48,bright,"sans-serif")}
            }
        }
        Item {
            anchors.fill:parent; visible:radio.stateMap.mode===2 && radio.stateMap.coverUrl!=="" && radio.overlay===""
            property real unit:Math.min(width/1200,height/600)
            Image { x:(parent.width-1200*parent.unit)/2+220*parent.unit; y:(parent.height-600*parent.unit)/2+169*parent.unit; width:250*parent.unit; height:250*parent.unit; source:radio.stateMap.coverUrl; fillMode:Image.PreserveAspectFit; smooth:true }
        }
        RadioBrowser {
            objectName:"radioBrowser"
            visible:radio.stateMap.mode===10
            width:Math.min(display.width,display.height*2); height:width/2; anchors.centerIn:parent
            unit:width/1200; radio:root.radioBridge
            onLeaveSearch:keyTarget.forceActiveFocus()
        }
        Item {
            id: smartView; objectName: "smartView"
            visible: radio.stateMap.mode===8
            width: Math.min(display.width,display.height*2); height: width/2; anchors.centerIn: parent
            property real unit: width / 1200
            MediaPlayer {
                id: cameraPlayer
                source: radio.ha.streamUrl
                videoOutput: cameraVideo
                onSourceChanged: { if (radio.ha.streamUrl !== "") play(); else stop() }
                onErrorOccurred: { if (radio.ha.streamUrl !== "") radio.ha.videoFailed() }
            }
            Column {
                anchors.fill: parent; anchors.margins: 35*smartView.unit; spacing: 13*smartView.unit
                Text { width:parent.width; text:"S M A R T H J E M"; color:"#ffd580"; font.pixelSize:22*smartView.unit; horizontalAlignment:Text.AlignHCenter }
                Text { objectName:"smartDataSource"; width:parent.width; text:root.smartPage==="Spotify" ? "RADIONETTE  ·  SPOTIFY SOLOIST" : root.smartPage==="Hjem" ? "RADIONETTE  ·  TILKOBLING OG EIERSKIFTE" : root.smartPage==="Skjermer" ? "RADIONETTE  ·  SKJERMVALG" : root.smartPage==="Wi-Fi" ? (radio.wifi.available ? "RASPBERRY PI  ·  NETTVERKSOPPSETT" : "NETTVERKSOPPSETT  ·  IKKE TILGJENGELIG") : root.smartPage==="Klima" ? (climateControl.demo ? "SIMULERING  ·  TO EKSEMPELVARMEPUMPER" : !radio.ha.configured ? "HOME ASSISTANT  ·  IKKE TILKOBLET" : radio.ha.lighting.online ? "HOME ASSISTANT  ·  EKTE ENHETER" : "HOME ASSISTANT  ·  INGEN OPPDATERTE DATA") : (root.smartPage==="Energi" || (root.smartPage==="Sensorer" && radio.ha.configured)) ? (radio.ha.lighting.online ? "HOME ASSISTANT  ·  KUN AVLESNING" : "HOME ASSISTANT  ·  INGEN OPPDATERTE DATA") : radio.ha.configured && (root.smartPage==="Kamera" || root.smartPage==="Lys" || root.smartPage==="Scener" || root.smartPage==="Klima") ? "HOME ASSISTANT  ·  EKTE ENHETER" : root.smartPage==="Klima" ? "HOME ASSISTANT  ·  IKKE TILKOBLET" : radio.stateMap.home.online ? "SIMULERING  ·  LOKALE DEMODATA" : "SIMULERING  ·  NETTVERK UTILGJENGELIG"; color:"#a4773d"; font.pixelSize:11*smartView.unit; horizontalAlignment:Text.AlignHCenter }
                Row {
                    width:parent.width; spacing:6*smartView.unit
                    Repeater {
                        model:root.smartTabs
                        delegate: Rectangle {
                            required property string modelData
                            objectName:"smart-tab-"+modelData
                            width:(smartView.width-70*smartView.unit-(root.smartTabs.length-1)*6*smartView.unit)/root.smartTabs.length; height:45*smartView.unit
                            color:root.smartPage===modelData?"#3a2916":"#100c08"; border.color:"#946a34"
                            Text { anchors.centerIn:parent; text:parent.modelData; color:"#f1c77f"; font.pixelSize:15*smartView.unit }
                            MouseArea { anchors.fill:parent; onClicked:{ if(root.smartPage==="Kamera" && parent.modelData!=="Kamera") radio.homeCommand("leave_camera",""); root.smartPage=parent.modelData } }
                        }
                    }
                }
                Item {
                    width:parent.width; height:(root.smartPage==="Klima" ? 395 : 330)*smartView.unit
                    SpotifySetup {
                        objectName:"spotifySetup"; anchors.fill:parent; unit:smartView.unit; radio:root.radioBridge
                        visible:root.smartPage==="Spotify"
                        onNavigationFocusRequested: if(!root.adminVisible && !root.panelVisible && !root.startupVisible && radio.stateMap.mode===8 && root.smartPage==="Spotify") keyTarget.forceActiveFocus()
                    }
                    ScreenSettings {
                        objectName:"screenSettings"
                        anchors.fill:parent; unit:smartView.unit; radio:root.radioBridge
                        visible:root.smartPage==="Skjermer"
                    }
                    LightControl {
                        anchors.fill: parent; unit: smartView.unit
                        visible: radio.ha.configured && root.smartPage==="Lys"
                        sceneMode: false
                        lighting: radio.ha.lighting
                    }
                    ClimateControl {
                        id:climateControl; objectName:"climateControl"; anchors.fill:parent; unit:smartView.unit
                        visible:root.smartPage==="Klima"
                        onNavigationFocusRequested: if(!root.adminVisible && !root.panelVisible && !root.startupVisible && radio.stateMap.mode===8 && root.smartPage==="Klima") keyTarget.forceActiveFocus()
                        navigationTarget:keyTarget
                        lighting:radio.ha.lighting; configured:radio.ha.configured
                    }
                    EnergyControl {
                        anchors.fill:parent; unit:smartView.unit
                        visible:root.smartPage==="Energi"
                        lighting:radio.ha.lighting
                        mappings:radio.stateMap.ha_energy_entities
                        configured:radio.ha.configured
                    }
                    SensorControl {
                        anchors.fill: parent; unit: smartView.unit
                        visible: radio.ha.configured && root.smartPage==="Sensorer"
                        lighting: radio.ha.lighting
                    }
                    Column {
                        anchors.fill:parent; anchors.margins:20*smartView.unit; spacing:16*smartView.unit
                        visible: root.smartPage!=="Klima" && root.smartPage!=="Wi-Fi" && root.smartPage!=="Skjermer" && root.smartPage!=="Hjem" && root.smartPage!=="Spotify" && root.smartPage!=="Energi" && !(radio.ha.configured && (root.smartPage==="Lys" || root.smartPage==="Scener" || root.smartPage==="Sensorer"))
                        Text { text:root.smartPage.toUpperCase(); color:"#ffd580"; font.pixelSize:25*smartView.unit }
                        Text {
                            width:parent.width; wrapMode:Text.WordWrap; color:"#e6bd78"; font.pixelSize:19*smartView.unit
                            text: root.smartPage==="Kamera" && radio.ha.configured ? radio.ha.status :
                                  !radio.stateMap.home.online ? "Enheter er utilgjengelige. Prøv å koble til igjen." :
                                  root.smartPage==="Lys" ? "Velg en lampe. Endringene gjelder kun simuleringen." :
                                  root.smartPage==="Kamera" ? (radio.stateMap.home.camera_active ? "SIMULERT KAMERA  ·  "+radio.stateMap.home.camera+"
Ingen ekte videostrøm er tilkoblet." : "Velg et simulert kamera.") :
                                  root.smartPage==="Klima" ? "INNE  "+radio.stateMap.home.indoor+" °C     UTE  "+radio.stateMap.weather_temp+" °C     FUKTIGHET  44 %" :
                                  root.smartPage==="Sensorer" ? "DØR  "+radio.stateMap.home.door+"     BEVEGELSE  Ingen bevegelse" :
                                  "VALGT SCENE  ·  "+radio.stateMap.home.scene
                        }
                        Flow {
                            width:parent.width; spacing:10*smartView.unit
                            visible:radio.stateMap.home.online || (root.smartPage==="Kamera" && radio.ha.configured)
                            Repeater {
                                model: root.smartPage==="Lys"?["Stue","Kjøkken","Soverom"]:root.smartPage==="Kamera"?(radio.ha.configured?radio.ha.cameras:["Inngang","Hage"]):root.smartPage==="Scener"?["Hjemme","Borte","Kveld","Natt"]:[]
                                delegate: Rectangle {
                                    required property var modelData
                                    objectName:"smart-action-"+(typeof modelData==="string"?modelData:modelData.id)
                                    width:145*smartView.unit; height:58*smartView.unit; color:"#171008"; border.color:"#b38242"
                                    Text { anchors.centerIn:parent; width:parent.width-12*smartView.unit; elide:Text.ElideRight; horizontalAlignment:Text.AlignHCenter; color:"#f2ce90"; font.pixelSize:15*smartView.unit; text:(typeof parent.modelData==="string"?parent.modelData:parent.modelData.name)+(root.smartPage==="Lys"?(radio.stateMap.home.lights[parent.modelData]?"  ·  PÅ":"  ·  AV"):"") }
                                    MouseArea { anchors.fill:parent; onClicked:{
                                        if(root.smartPage==="Kamera" && radio.ha.configured) radio.ha.selectCamera(parent.modelData.id)
                                        else radio.homeCommand(root.smartPage==="Lys"?"light":root.smartPage==="Kamera"?"camera":"scene",parent.modelData)
                                    } }
                                }
                            }
                        }
                        VideoOutput {
                            id: cameraVideo; objectName:"haVideo"
                            visible:root.smartPage==="Kamera" && radio.ha.streamUrl!==""
                            width:450*smartView.unit; height:210*smartView.unit
                            fillMode:VideoOutput.PreserveAspectFit
                            Component.onCompleted: radio.ha.bindVideoSink(videoSink)
                        }
                        Image {
                            objectName:"haPreview"; property bool imageReady: status===Image.Ready
                            visible:root.smartPage==="Kamera" && radio.ha.configured && radio.ha.preview!==""
                            width:450*smartView.unit; height:210*smartView.unit
                            source:radio.ha.preview; fillMode:Image.PreserveAspectFit; cache:false; asynchronous:true
                        }
                        Row {
                            visible:root.smartPage==="Lys" && radio.stateMap.home.online; spacing:10*smartView.unit; height:36*smartView.unit
                            Text { text:"LYSSTYRKE  "+radio.stateMap.home.brightness+" %"; color:"#d8ac69"; font.pixelSize:15*smartView.unit; anchors.verticalCenter:parent.verticalCenter }
                            Slider {
                                id: lightSlider; width:240*smartView.unit; height:parent.height; from:0;to:100;value:radio.stateMap.home.brightness
                                onMoved:radio.homeCommand("brightness",value)
                                background: Rectangle { x:lightSlider.leftPadding; y:lightSlider.topPadding+lightSlider.availableHeight/2-1; width:lightSlider.availableWidth; height:2; color:"#6e4b24" }
                                handle: Rectangle { x:lightSlider.leftPadding+lightSlider.visualPosition*(lightSlider.availableWidth-width); y:lightSlider.topPadding+lightSlider.availableHeight/2-height/2; width:10*smartView.unit; height:20*smartView.unit; color:"#ffd580" }
                            }
                        }
                    }
                }
            }
        }
        Rectangle {
            z: 5; visible:radio.stateMap.mode===8 && radio.overlay!==""
            width:Math.min(display.width*.43,520); height:Math.min(display.height*.44,265)
            anchors.centerIn:parent; color:"#050403"; border.color:"#805522"
            Column { anchors.centerIn:parent; spacing:20
                Text { anchors.horizontalCenter:parent.horizontalCenter; text:radio.overlay.split("|")[0]; color:"#d69b42"; font.pixelSize:16 }
                Text { anchors.horizontalCenter:parent.horizontalCenter; text:radio.overlay.split("|")[1]||""; color:"#ffd580"; font.pixelSize:42 }
            }
        }
    }
    Item {
        width: Math.min(root.width,root.height*2); height: width/2; anchors.centerIn: parent; visible: !root.startupVisible && radio.stateMap.mode===6 && radio.overlay===""
        Image { source:"../assets/signature.png"; x:parent.width*.25; y:parent.height*.48; width:parent.width*.5; height:parent.height*.2; fillMode:Image.PreserveAspectFit; smooth:true; mipmap:true }
    }
    MouseArea {
        objectName:"admin-trigger"; anchors.fill:parent
        visible:!root.startupVisible && radio.stateMap.mode===6 && !root.adminVisible
        onClicked:{
            root.adminTapCount++; adminTapTimer.restart()
            if(root.adminTapCount>=3) { root.adminTapCount=0; adminTapTimer.stop(); root.adminVisible=true }
        }
    }
    Rectangle {
        z: 10; anchors.fill: parent; color: "black"; visible: !root.startupVisible
        opacity: Math.max(0, 1 - Math.min(radio.stateMap.effectiveBrightness, radio.stateMap.night_mode ? 35 : 100) / 100)
        Behavior on opacity { NumberAnimation { duration: 600 } }
    }
    Item {
        id: splash; anchors.fill: parent; visible: root.startupVisible
        // This is the supplied artwork, preserving its actual signature and lettering.
        Image { id: reference; anchors.fill: parent; source: "../assets/startup.png"; fillMode: Image.PreserveAspectFit; opacity: root.fadeIn; smooth: true; mipmap: true }
        // Black masks reveal the lower inscription and signature in the reference image.
        Item {
            width: Math.min(root.width,root.height*1881/836); height: width*836/1881
            anchors.centerIn: parent; clip: true
            // Cover the old edition label in the supplied artwork; keep its signature and ornament.
            Rectangle { x:parent.width*.375; y:parent.height*.402; width:parent.width*.25; height:parent.height*.075; color:"black" }
            Text { x:parent.width*.375; y:parent.height*.402; width:parent.width*.25; height:parent.height*.075; horizontalAlignment:Text.AlignHCenter; verticalAlignment:Text.AlignVCenter; text:"Symfoni Super DX"; color:"#ffd580"; opacity:root.fadeIn; font.family:"Georgia"; font.italic:true; font.pixelSize:parent.height*.046 }
            Rectangle { x:0; y:parent.height*.49; width:parent.width; height:parent.height*.19; color:"black"; opacity:root.bottomCover }
            Rectangle { x:parent.width*(1-root.signatureCover); y:parent.height*.64; width:parent.width*root.signatureCover; height:parent.height*.30; color:"black" }
        }
    }
    AdminPanel {
        id:adminPanel; objectName:"admin-panel"; z:15
        width:Math.min(viewport.width,viewport.height*2); height:width/2; anchors.centerIn:parent
        visible:root.adminVisible; unit:width/1200; radio:root.radioBridge
        onCloseRequested:{root.adminVisible=false; keyTarget.forceActiveFocus()}
    }
    }
    Rectangle {
        id: panel; visible: root.panelVisible; z: 20
        anchors.right: parent.right; anchors.top: parent.top; anchors.bottom: parent.bottom; anchors.margins: 18
        width: Math.min(320,root.width*.46); color: "#19110c"; border.color: "#805522"; border.width: 1
        ScrollView { anchors.fill: parent; anchors.margins: 20; clip: true; ScrollBar.horizontal.policy: ScrollBar.AlwaysOff
            Column {
                width: panel.width-65; spacing: 12
                Row { spacing: 25; Label { text:"I N N S T I L L I N G E R"; color:"#ffd580"; font.pixelSize:14 } Button { text:"×"; onClicked:{root.panelVisible=false;keyTarget.forceActiveFocus()} } }
                Button { objectName:"sleep-screen"; text:"Sett radio i hvile"; onClicked:radio.sleepScreen() }
                Label { width:parent.width; wrapMode:Text.Wrap; text:radio.amplifier.status; color:"#b58c58" }
                Label { text:"Nettradio"; color:"#ffd580"; font.pixelSize:16 }
                ComboBox {
                    objectName:"radioStationChoice"; width:parent.width
                    model:radio.stateMap.radioStations; textRole:"name"
                    currentIndex:radio.stateMap.radio_station
                    onActivated:radio.setRadioStation(index)
                }
                Button { objectName:"prepareRadio"; text:"Klargjør nettradio"; onClicked:radio.prepareRadio() }
                Label { width:parent.width; wrapMode:Text.Wrap; text:"Velg kanal og klargjør. Trykk Spill under og juster volumet."; color:"#b58c58" }
                Label { text:"Lokal lyd og equalizer"; color:"#ffd580"; font.pixelSize:16 }
                Label { width:parent.width; wrapMode:Text.Wrap; text:"Velg lydutgang og én eller flere lydfiler. Lyden går gjennom equalizeren."; color:"#eac48a" }
                ComboBox {
                    id: audioOutputChoice; objectName:"audioOutputChoice"; width:parent.width
                    model: [{"id":"", "name":"Velg lydutgang"}].concat(radio.audioOutputs)
                    textRole:"name"; valueRole:"id"
                    currentIndex: {
                        for (var i=0; i<model.length; i++) if (model[i].id===radio.selectedAudioOutput) return i
                        return 0
                    }
                    onActivated: radio.selectAudioOutput(currentValue)
                }
                Button { text:"Oppdater lydutganger"; onClicked:radio.refreshAudioOutputs() }
                Button { objectName:"chooseAudioFiles"; text:"Velg lydfil(er) …"; onClicked:audioFileDialog.open() }
                Button { objectName:"chooseTestTone"; text:"Velg testtone"; onClicked:radio.selectTestTone() }
                Label { width:parent.width; wrapMode:Text.Wrap; text:radio.selectedAudioFiles.length ? radio.selectedAudioFiles.join("\n") : "Ingen filer valgt"; color:"#b58c58" }
                Button { objectName:"prepareAudio"; text:"Klargjør lyd"; enabled:radio.selectedAudioOutput!=="" && radio.selectedAudioFiles.length>0; onClicked:radio.prepareAudio() }
                Label { width:parent.width; wrapMode:Text.Wrap; text:radio.audioSetupStatus; color:"#eac48a" }
                Label { objectName:"audioSourceStatus"; visible:radio.stateMap.audioActive; width:parent.width; wrapMode:Text.Wrap; text:(radio.stateMap.radioActive ? "Nettradio: " : "Lokal lyd: ") + radio.stateMap.audioStatus + " · maks strømnivå " + radio.stateMap.audioLimit + "%"; color:"#eac48a" }
                Row {
                    spacing: 8
                    Button { objectName:"playAudio"; text:radio.stateMap.audioActive && radio.stateMap.playing?"Pause":"Spill"; enabled:radio.stateMap.audioAvailable; onClicked:radio.toggleAudio() }
                    Button { text:"Avslutt lyd"; enabled:radio.stateMap.audioActive; onClicked:radio.closeAudio() }
                }
                Label { text:radio.stateMap.audioActive ? "Volum: " + radio.stateMap.volume + "%" : "Volum: klar etter lydvalg"; color:"#eac48a" }
                Slider { objectName:"audioVolume"; width:parent.width; from:0; to:100; stepSize:1; value:radio.stateMap.audioActive ? radio.stateMap.volume : 0; enabled:radio.stateMap.audioAvailable; onMoved:radio.setValue("volume",value) }
                Label { width:parent.width; wrapMode:Text.Wrap; text:"Lukk panelet med ×. Bytt skjerm med pil opp/ned og juster EQ med Q/A og W/S."; color:"#b58c58" }
                Label { width:parent.width; wrapMode:Text.Wrap; text:"Home Assistant-tilkobling finnes i Administrator → Hjem."; color:"#b58c58" }
                CheckBox { text:"Prøv direktevideo"; checked:radio.ha.liveEnabled; onClicked:radio.ha.setLiveEnabled(checked); palette.windowText:"#eac48a" }
                Label { text:"Værkilde fra Home Assistant"; color:"#ffd580" }
                ComboBox {
                    objectName:"weather-choice"; width:parent.width; model:[{"id":"", "name":"Automatisk hvis én værkilde"}].concat(radio.ha.lighting.weather)
                    textRole:"name"; valueRole:"id"
                    currentIndex:{ var id=radio.stateMap.ha_weather_entity; for(var i=1;i<model.length;i++) if(model[i].id===id) return i; return 0 }
                    onActivated:radio.setWeatherEntity(currentValue)
                }
                Label { text:"Zaptec og energi · kun avlesning"; color:"#ffd580" }
                Label { width:parent.width; wrapMode:Text.Wrap; text:"Koble til Home Assistant og velg riktige sensorer. Sense-måling krever en kompatibel datakilde i Home Assistant."; color:"#b58c58" }
                Repeater {
                    model:[{"role":"home_power","label":"Boligens effekt"}, {"role":"charger_power","label":"Laderens effekt"}, {"role":"charger_status","label":"Laderens status"}, {"role":"charger_energy","label":"Ladet energi"}]
                    delegate: Column {
                        required property var modelData; width:parent.width; spacing:3
                        Label { text:parent.modelData.label; color:"#eac48a" }
                        ComboBox {
                            objectName:"energy-choice-"+parent.modelData.role; width:parent.width
                            model:[{"id":"", "name":"Ikke valgt"}].concat(radio.ha.lighting.sensors)
                            textRole:"name"; valueRole:"id"
                            currentIndex:root.sensorIndex(radio.stateMap.ha_energy_entities[parent.modelData.role] || "")
                            onActivated:radio.setEnergyEntity(parent.modelData.role,currentValue)
                        }
                    }
                }
                Label { width:parent.width; wrapMode:Text.Wrap; text:radio.ha.lighting.online ? "Sensorlisten er oppdatert fra Home Assistant." : "Ingen bekreftede sensordata. Koble til Home Assistant."; color:"#b58c58" }
                Label { text:"Development controls"; color:"#b58c58" }
                Repeater {
                    model: [
                        {name:"Simulert lysverdi (ikke lyssensor)", key:"light", min:0, max:100, step:1, unit:" %"},
                        {name:"Temperature", key:"temperature", min:10, max:90, step:1, unit:" °C"}
                    ]
                    delegate: Column {
                        required property var modelData; width: parent.width; spacing: 2
                        Label { text: parent.modelData.name + "    " + Number(radio.stateMap[parent.modelData.key]).toFixed(parent.modelData.step<1?1:0)+parent.modelData.unit; color:"#eac48a" }
                        Slider { width:parent.width; from:parent.modelData.min; to:parent.modelData.max; stepSize:parent.modelData.step; value:radio.stateMap[parent.modelData.key]; onMoved:radio.setValue(parent.modelData.key,value) }
                    }
                }
                CheckBox { text:"Bluetooth tilkoblet (simulert)"; checked:radio.stateMap.connected; onToggled:radio.setValue("connected",checked); palette.windowText:"#eac48a" }
                Label { text:"Display mode"; color:"#eac48a" }
                ComboBox { objectName:"displayModeChoice"; width:parent.width; model:radio.availableModes; textRole:"name"; valueRole:"id"; currentIndex:root.modeIndex(radio.stateMap.mode); onActivated:radio.setValue("mode",currentValue) }
                Label { text:"Spectrum bands"; color:"#eac48a" }
                ComboBox { width:parent.width; model:["32","48","64"]; currentIndex:radio.stateMap.bands===32?0:radio.stateMap.bands===48?1:2; onActivated:radio.setValue("bands",Number(currentText)) }
                Label { text:"Aktive smarthjemfunksjoner"; color:"#ffd580" }
                Repeater {
                    model:["Lys","Kamera","Klima","Energi","Sensorer"]
                    delegate: CheckBox {
                        required property string modelData; text:modelData
                        checked:radio.stateMap.home_pages.indexOf(modelData)>=0; palette.windowText:"#eac48a"
                        onClicked: {
                            var pages=radio.stateMap.home_pages.slice(); var at=pages.indexOf(modelData)
                            if (checked && at<0) pages.push(modelData)
                            else if (!checked && at>=0) pages.splice(at,1)
                            if (pages.length) {
                                radio.setValue("home_pages",pages)
                                if (root.smartTabs.indexOf(root.smartPage)<0) root.smartPage=root.smartTabs[0]
                            } else checked=true
                        }
                    }
                }
                Label { text:"Fem simulerte encodere"; color:"#ffd580" }
                Repeater {
                    model:5
                    delegate: Column {
                        required property int index; width:parent.width
                        Label { text:"ENCODER "+(parent.index+1); color:"#d8ac69" }
                        Row {
                            spacing:4
                            Button { width:(parent.parent.width-12)/4; text:"−"; onClicked:radio.encoderEvent(parent.parent.index+1,"rotate",-1) }
                            Button { width:(parent.parent.width-12)/4; text:"+"; onClicked:radio.encoderEvent(parent.parent.index+1,"rotate",1) }
                            Button { width:(parent.parent.width-12)/4; text:"Kort"; onClicked:radio.encoderEvent(parent.parent.index+1,"short",0) }
                            Button { width:(parent.parent.width-12)/4; text:"Langt"; onClicked:radio.encoderEvent(parent.parent.index+1,"long",0) }
                        }
                        Label { text:"Rotasjon"; color:"#b58c58" }
                        ComboBox {
                            width:parent.width
                            model:["none","volume","bass","mid","treble","display","media"]
                            currentIndex:Math.max(0,model.indexOf(radio.stateMap.encoder_bindings[String(parent.index+1)].rotate))
                            onActivated:root.assignEncoder(parent.index+1,"rotate",currentText)
                        }
                        Label { text:"Kort / langt trykk"; color:"#b58c58" }
                        Row {
                            width:parent.width; spacing:4
                            ComboBox {
                                width:(parent.width-4)/2
                                model:["none","play_pause","reset_bass","reset_mid","reset_treble","amplifier","screen_sleep"]
                                currentIndex:Math.max(0,model.indexOf(radio.stateMap.encoder_bindings[String(parent.parent.index+1)].short))
                                onActivated:root.assignEncoder(parent.parent.index+1,"short",currentText)
                            }
                            ComboBox {
                                width:(parent.width-4)/2
                                model:["none","play_pause","reset_bass","reset_mid","reset_treble","amplifier","screen_sleep"]
                                currentIndex:Math.max(0,model.indexOf(radio.stateMap.encoder_bindings[String(parent.parent.index+1)].long))
                                onActivated:root.assignEncoder(parent.parent.index+1,"long",currentText)
                            }
                        }
                    }
                }
                CheckBox { text:"Simulert nettverk tilgjengelig"; checked:radio.stateMap.home.online; onToggled:radio.homeCommand("network",checked); palette.windowText:"#eac48a" }
                Label { text:"Aktive skjermbilder"; color:"#ffd580" }
                Repeater {
                    model:radio.availableModes
                    delegate: CheckBox {
                        required property var modelData
                        text:modelData.name; checked:radio.stateMap.enabled_modes.indexOf(modelData.id)>=0; palette.windowText:"#eac48a"
                        onClicked: {
                            var modes=radio.stateMap.enabled_modes.slice(); var at=modes.indexOf(modelData.id)
                            if (checked && at<0) modes.push(modelData.id)
                            else if (!checked && at>=0) modes.splice(at,1)
                            if (modes.length) radio.setValue("enabled_modes",modes)
                            else checked=true
                        }
                    }
                }
                Label { text:"Lysstyrke (simulert skjerm)"; color:"#eac48a" }
                Slider { width:parent.width; from:5; to:100; value:radio.stateMap.brightness; onMoved:radio.setValue("brightness",value) }
                CheckBox { text:"Automatisk med valgt lyssensor"; checked:radio.stateMap.auto_brightness; onToggled:radio.setValue("auto_brightness",checked); palette.windowText:"#eac48a" }
                CheckBox { text:"Nattmodus"; checked:radio.stateMap.night_mode; onToggled:radio.setValue("night_mode",checked); palette.windowText:"#eac48a" }
                Label { text:"Retur til standardskjerm (sekunder)"; color:"#eac48a" }
                SpinBox { from:0; to:3600; stepSize:30; value:radio.stateMap.standby_seconds; onValueModified:radio.setValue("standby_seconds",value) }
                Label { text:"Standardskjerm"; color:"#eac48a" }
                ComboBox { objectName:"defaultModeChoice"; width:parent.width; model:radio.availableModes; textRole:"name"; valueRole:"id"; currentIndex:root.modeIndex(radio.stateMap.default_mode); onActivated:radio.setValue("default_mode",currentValue) }
                Label { text:"Simulerte vær- og sensordata"; color:"#ffd580" }
                Label { text:"Sted for klokke og vær"; color:"#eac48a" }
                TextField { width:parent.width; text:radio.stateMap.location; onEditingFinished:radio.setValue("location",text) }
                Label { text:"Vind  "+Number(radio.stateMap.weather_wind).toFixed(1)+" m/s"; color:"#eac48a" }
                Slider { width:parent.width; from:0; to:40; stepSize:.1; value:radio.stateMap.weather_wind; onMoved:radio.setValue("weather_wind",value) }
                Label { text:"Utetemperatur  "+Number(radio.stateMap.weather_temp).toFixed(1)+" °C"; color:"#eac48a" }
                Slider { width:parent.width; from:-30; to:40; stepSize:.1; value:radio.stateMap.weather_temp; onMoved:radio.setValue("weather_temp",value) }
                Label { text:"Innetemperatur  "+Number(radio.stateMap.home.indoor).toFixed(1)+" °C"; color:"#eac48a" }
                Slider { width:parent.width; from:-10; to:40; stepSize:.1; value:radio.stateMap.home.indoor; onMoved:radio.homeCommand("simulate_indoor",value) }
                CheckBox { text:"Simulert dør åpen"; checked:radio.stateMap.home.door==="Åpen"; onToggled:radio.homeCommand("simulate_door",checked); palette.windowText:"#eac48a" }
                Label { width:parent.width; wrapMode:Text.Wrap; text:radio.stateMap.audioActive?"Lokal lyd bruker digital EQ, bass, mellomtone og diskant. Spektrum og VU viser behandlet signal.":"Målinger og avspilling er simulert."; color:"#ab8553" }
            }
        }
    }
    Rectangle {
        objectName:"radio-standby"; z:100; anchors.fill:parent
        visible:radio.screenSleeping; color:"black"
        MouseArea { anchors.fill:parent; onClicked:radio.wakeScreen() }
    }
}
