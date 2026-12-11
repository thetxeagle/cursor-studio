import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: field
    required property string fieldId
    required property string label
    property alias text: input.text
    signal chooseRequested()
    spacing: 1

    Label { text: field.label }

    RowLayout {
        Layout.fillWidth: true
        spacing: 6

        TextField {
            id: input
            objectName: field.fieldId + "Color"
            Layout.fillWidth: true
            Layout.minimumWidth: 64
            maximumLength: 7
            Accessible.name: field.label
        }

        Button {
            id: swatch
            objectName: field.fieldId + "Picker"
            Layout.preferredWidth: 44
            Layout.preferredHeight: 44
            Accessible.name: qsTr("Choose %1 color").arg(field.label)
            ToolTip.visible: hovered
            ToolTip.text: Accessible.name
            contentItem: Label {
                horizontalAlignment: Text.AlignHCenter
                verticalAlignment: Text.AlignVCenter
                text: /^#[0-9A-Fa-f]{6}$/.test(field.text) ? "" : "?"
            }
            Rectangle {
                anchors.centerIn: parent
                width: 22
                height: 22
                color: /^#[0-9A-Fa-f]{6}$/.test(field.text) ? field.text : "transparent"
                border.color: Qt.alpha(theme.foreground, 0.5)
                radius: Math.min(4, theme.radius)
                visible: swatch.contentItem.text === ""
            }
            onClicked: field.chooseRequested()
        }
    }
}
