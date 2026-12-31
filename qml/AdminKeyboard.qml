import QtQuick
Item {
    id: keys
    property var target
    property real unit: 1
    property bool upper: false
    property bool symbols: false
    property string primary: "abcdefghijklmnopqrstuvwxyzæøå0123456789"
    property string secondary: "!@#$%&*+-_=.,:;?()[]{}<>/\\'\"|~^"
    signal dismiss()
    height: 245*unit
    Column {
        anchors.fill:parent; spacing:4*keys.unit
        Grid {
            width:parent.width; columns:10; spacing:4*keys.unit
            Repeater {
                model: (keys.symbols ? keys.secondary : keys.primary).split("")
                delegate: Rectangle {
                    required property string modelData
                    objectName:"admin-key-"+modelData
                    width:(parent.width-36*keys.unit)/10; height:38*keys.unit
                    color:"#171008"; border.color:"#946a34"
                    Text { anchors.centerIn:parent; text:keys.upper?parent.modelData.toUpperCase():parent.modelData; color:"#f1c77f"; font.pixelSize:15*keys.unit }
                    MouseArea { anchors.fill:parent; onClicked:if(keys.target) keys.target.insert(keys.target.cursorPosition, keys.upper?parent.modelData.toUpperCase():parent.modelData) }
                }
            }
        }
        Row {
            spacing:4*keys.unit
            Repeater {
                model:[{"label":"ABC / abc","action":"upper"},{"label":"Tall / tegn","action":"symbols"},{"label":"Mellomrom","action":"space"},{"label":"Slett","action":"back"}]
                delegate: Rectangle {
                    required property var modelData
                    width:110*keys.unit; height:38*keys.unit; color:"#171008"; border.color:"#946a34"
                    Text { anchors.centerIn:parent; text:parent.modelData.label; color:"#f1c77f"; font.pixelSize:12*keys.unit }
                    MouseArea { anchors.fill:parent; onClicked:{
                        if(parent.modelData.action==="upper") keys.upper=!keys.upper
                        else if(parent.modelData.action==="symbols") keys.symbols=!keys.symbols
                        else if(keys.target && parent.modelData.action==="space") keys.target.insert(keys.target.cursorPosition," ")
                        else if(keys.target && parent.modelData.action==="back" && keys.target.cursorPosition>0) keys.target.remove(keys.target.cursorPosition-1,keys.target.cursorPosition)
                    } }
                }
            }
        }
    }
}
