import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

ColumnLayout {
    id: sample
    required property var sources
    required property string caption
    required property color surface
    required property color ink
    spacing: 3

    Rectangle {
        color: sample.surface
        Layout.fillWidth: true
        implicitHeight: 105
        radius: Math.min(12, theme.radius)

        RowLayout {
            anchors.fill: parent
            anchors.margins: 12
            Repeater {
                model: [qsTr("Pointer"), qsTr("Link"), qsTr("Text"), qsTr("Working")]
                delegate: ColumnLayout {
                    required property int index
                    required property string modelData
                    Layout.fillWidth: true
                    spacing: 1
                    Image {
                        Layout.alignment: Qt.AlignHCenter
                        Layout.preferredWidth: 53
                        Layout.preferredHeight: 53
                        sourceSize.width: 92
                        sourceSize.height: 92
                        fillMode: Image.PreserveAspectFit
                        source: sample.sources[index] || ""
                        Accessible.name: modelData
                    }
                    Label {
                        Layout.alignment: Qt.AlignHCenter
                        text: modelData
                        color: sample.ink
                        font.pixelSize: 12
                    }
                }
            }
        }
    }
    Label {
        text: sample.caption
        font.pixelSize: 12
        opacity: 0.78
    }
}
