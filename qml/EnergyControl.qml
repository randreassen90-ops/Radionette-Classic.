import QtQuick

Item {
    id: panel
    property var lighting
    property var mappings
    property bool configured: false
    property real unit: 1
    function reading(role) {
        var id = mappings[role] || ""
        if (!id) return {value:"Ikke valgt", detail:"Velg sensor i F12"}
        if (!lighting.online) return {value:"Utilgjengelig", detail:"Ingen oppdatert forbindelse"}
        var items=lighting.sensors
        for (var i=0; i<items.length; i++) if (items[i].id===id) {
            var s=items[i], when=new Date(s.updated)
            var detail=s.name
            if (s.updated && !isNaN(when.getTime())) detail += " · HA " + Qt.formatDateTime(when,"dd.MM HH:mm")
            var status={"connected_charging":"Lader", "connected_requesting":"Venter", "connected_finished":"Ferdig", "disconnected":"Frakoblet", "charging":"Lader"}
            var display=(role==="charger_status" && status[s.state]) ? status[s.state] : s.state
            return {value:s.available ? display + (s.unit ? " " + s.unit : "") : "Utilgjengelig", detail:detail}
        }
        return {value:"Utilgjengelig", detail:"Valgt sensor finnes ikke i Home Assistant"}
    }
    Column {
        anchors.fill:parent; anchors.margins:16*panel.unit; spacing:8*panel.unit
        Text { text:"E N E R G I  O G  L A D I N G"; color:"#ffd580"; font.pixelSize:20*panel.unit }
        Text { width:parent.width; text:panel.configured ? "Home Assistant · kun avlesning · velg sensorer i F12" : "Koble til Home Assistant i F12 for å velge sensorer."; color:"#ad8754"; font.pixelSize:13*panel.unit; wrapMode:Text.WordWrap }
        Grid {
            width:parent.width; columns:2; columnSpacing:10*panel.unit; rowSpacing:10*panel.unit
            Repeater {
                model:[{"role":"home_power","label":"BOLIGENS EFFEKT"}, {"role":"charger_power","label":"LADERENS EFFEKT"}, {"role":"charger_status","label":"LADERENS STATUS"}, {"role":"charger_energy","label":"LADET ENERGI"}]
                delegate:Rectangle {
                    required property var modelData
                    property var readingInfo: panel.reading(modelData.role)
                    objectName:"energy-card-"+modelData.role
                    width:(parent.width-10*panel.unit)/2; height:100*panel.unit
                    color:"#100c08"; border.color:"#805522"
                    Column {
                        anchors.fill:parent; anchors.margins:10*panel.unit; spacing:5*panel.unit
                        Text { text:parent.parent.modelData.label; color:"#b58c58"; font.pixelSize:12*panel.unit }
                        Text { objectName:"energy-value-"+parent.parent.modelData.role; width:parent.width; text:parent.parent.readingInfo.value; elide:Text.ElideRight; color:"#ffd580"; font.pixelSize:22*panel.unit }
                        Text { width:parent.width; text:parent.parent.readingInfo.detail; elide:Text.ElideRight; color:"#a98251"; font.pixelSize:11*panel.unit }
                    }
                }
            }
        }
    }
}
