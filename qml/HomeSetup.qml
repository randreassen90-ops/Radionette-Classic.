import QtQuick
import QtQuick.Controls

Item {
    id: panel
    property var radio
    property real unit: 1
    signal finished()
    property string setupMessage: ""
    component HomeButton: Button {
        id: control
        implicitHeight: 40*panel.unit
        font.pixelSize: 13*panel.unit
        contentItem: Text { text:control.text; font:control.font; color:"#f1c77f"; horizontalAlignment:Text.AlignHCenter; verticalAlignment:Text.AlignVCenter }
        background:Rectangle { color:control.down?"#3a2916":"#171008"; border.color:"#a7783b" }
    }
    Column {
        anchors.fill:parent; anchors.margins:8*panel.unit; spacing:8*panel.unit
        Text { text:"HOME ASSISTANT  ·  TILKOBLING"; color:"#ffd580"; font.pixelSize:18*panel.unit }
        Text { width:parent.width; wrapMode:Text.WordWrap; text:"Koble til dette hjemmets Home Assistant. Bruk tastatur ved innskriving; lagring krever et tilgjengelig nøkkellager."; color:"#ad8754"; font.pixelSize:13*panel.unit }
        Row {
            spacing:8*panel.unit; width:parent.width
            TextField { id:base; objectName:"home-setup-url"; width:parent.width*.55; height:40*panel.unit; text:panel.radio.stateMap.ha_url; placeholderText:"Adresse"; placeholderTextColor:"#8f704a"; color:"#f1c77f"; font.pixelSize:14*panel.unit; background:Rectangle { color:"#100c08"; border.color:"#946a34" } }
            TextField { id:token; objectName:"home-setup-token"; width:parent.width*.4; height:40*panel.unit; echoMode:TextInput.Password; placeholderText:"Langvarig tilgangsnøkkel"; placeholderTextColor:"#8f704a"; color:"#f1c77f"; font.pixelSize:14*panel.unit; inputMethodHints:Qt.ImhSensitiveData|Qt.ImhNoPredictiveText; background:Rectangle { color:"#100c08"; border.color:"#946a34" } }
        }
        Row {
            spacing:8*panel.unit
            HomeButton { objectName:"home-setup-connect"; text:"Koble til"; onClicked:{ panel.radio.setValue("ha_url",base.text); panel.radio.ha.connectRemember(base.text,token.text,remember.checked); token.clear() } }
            HomeButton { text:"Koble fra"; onClicked:panel.radio.ha.disconnectFrom() }
            HomeButton { objectName:"home-refresh"; text:"Oppdater"; onClicked:panel.radio.ha.refresh() }
            HomeButton { objectName:"home-forget"; text:"Glem lagret nøkkel"; onClicked:panel.radio.ha.forgetCredentials() }
            CheckBox { id:remember; text:"Lagre nøkkel sikkert"; checked:panel.radio.stateMap.ha_remember; palette.windowText:"#eac48a"; font.pixelSize:13*panel.unit }
        }
        Text { width:parent.width; wrapMode:Text.WordWrap; text:panel.radio.ha.status; color:"#eac48a"; font.pixelSize:13*panel.unit }
        Text { width:parent.width; wrapMode:Text.WordWrap; text:panel.radio.ha.vaultStatus; color:"#ad8754"; font.pixelSize:12*panel.unit }
        Row {
            spacing:8*panel.unit; width:parent.width
            Text { anchors.verticalCenter:parent.verticalCenter; text:"Sted på klokken:"; color:"#eac48a"; font.pixelSize:13*panel.unit }
            TextField { id:location; objectName:"home-location"; width:250*panel.unit; height:36*panel.unit; text:panel.radio.stateMap.location; color:"#f1c77f"; font.pixelSize:13*panel.unit; background:Rectangle { color:"#100c08"; border.color:"#946a34" } }
            HomeButton { objectName:"save-location"; text:"Lagre sted"; onClicked:{ panel.radio.setValue("location",location.text); location.focus=false } }
        }
        Row {
            spacing:10*panel.unit
            HomeButton { objectName:"home-onboarding"; text:"Oppsett for nytt hjem"; onClicked:guide.open() }
            HomeButton { objectName:"home-reset"; text:"Fjern smarthjemoppsett …"; onClicked:confirm.open() }
            Text { anchors.verticalCenter:parent.verticalCenter; text:"For nytt hjem eller eierskifte"; color:"#ad8754"; font.pixelSize:12*panel.unit }
        }
    }
    Dialog {
        id:guide; objectName:"home-onboarding-guide"; title:"Kom i gang i nytt hjem"; modal:true
        anchors.centerIn:Overlay.overlay; standardButtons:Dialog.Close
        contentItem:Column {
            spacing:12*panel.unit; width:490*panel.unit
            Text { width:parent.width; wrapMode:Text.WordWrap; color:"#eac48a"; font.pixelSize:14*panel.unit
                text:"1. Koble radioen til nettverket under Administrator → Wi-Fi. Home Assistant må være installert og startet på denne radioen.\n\n2. Åpne Home Assistant og opprett din egen eierkonto, eller logg inn om den allerede er satt opp. Legg til enhetene dine der.\n\n3. Opprett en langvarig tilgangsnøkkel under brukerprofil → Sikkerhet i Home Assistant.\n\n4. Gå tilbake hit, lim inn nøkkelen og trykk Koble til. Bruk tastatur ved innskriving. Del aldri nøkkelen." }
            HomeButton { objectName:"home-open-local"; text:"Åpne Home Assistant på radioen"; onClicked:{ panel.setupMessage=panel.radio.openLocalHomeAssistant() ? "Nettleseren er åpnet. Hvis siden ikke svarer, må Home Assistant startes først." : "Kunne ikke åpne nettleseren. Åpne http://127.0.0.1:8123 på radioen." } }
            Text { width:parent.width; wrapMode:Text.WordWrap; text:panel.setupMessage; color:"#ad8754"; font.pixelSize:12*panel.unit }
        }
        background:Rectangle { color:"#19110c"; border.color:"#946a34" }
        onClosed:panel.finished()
    }
    Dialog {
        id:confirm; objectName:"home-reset-confirm"; title:"Fjerne smarthjemoppsett?"; modal:true
        anchors.centerIn:Overlay.overlay; standardButtons:Dialog.Yes|Dialog.Cancel
        contentItem:Text { text:"Kobler fra og fjerner lagret Home Assistant-nøkkel, adresse og valgte sensorer. Kontroller etterpå at nøkkelen ble fjernet. Wi-Fi, VPN, kontoer og Home Assistant slettes ikke."; color:"#eac48a"; wrapMode:Text.WordWrap; width:340*panel.unit }
        background:Rectangle { color:"#19110c"; border.color:"#946a34" }
        onAccepted:{ token.clear(); panel.radio.resetHomeSetup(); base.text="http://127.0.0.1:8123" }
        onClosed:panel.finished()
    }
    onVisibleChanged:if(!visible) token.clear()
}
