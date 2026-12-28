import QtQuick
import QtQuick.Controls

Slider {
    id: control
    background: Rectangle {
        x:control.leftPadding
        y:control.topPadding + control.availableHeight/2 - height/2
        width:control.availableWidth
        height:2
        color:"#5e411f"
        Rectangle { width:parent.width * control.visualPosition; height:parent.height; color:"#d69b42" }
    }
    handle: Rectangle {
        x:control.leftPadding + control.visualPosition * (control.availableWidth-width)
        y:control.topPadding + control.availableHeight/2-height/2
        width:10; height:20
        color:control.enabled ? "#ffd580" : "#80613d"
    }
}
