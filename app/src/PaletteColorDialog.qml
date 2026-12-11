import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Material
import QtQuick.Layouts

Dialog {
    id: picker
    objectName: "paletteColorDialog"
    property PaletteColorField field
    property color chosen: theme.accent
    property int mode: 0
    readonly property var suggested: {
        const colors = theme.sourceColors
        const preferred = ["accent", "foreground", "background", "selection"]
        const keys = Object.keys(colors).sort()
        return [...preferred.filter(key => keys.includes(key)), ...keys.filter(key => !preferred.includes(key))]
            .map(key => ({name: key[0].toUpperCase() + key.slice(1).replace(/_/g, " "), value: colors[key]}))
    }

    function useColor(value) {
        chosen = value
        hue.value = Math.max(0, chosen.hsvHue) * 360
        saturation.value = chosen.hsvSaturation * 100
        brightness.value = chosen.hsvValue * 100
    }

    function updateFromSliders() {
        chosen = Qt.hsva(hue.value / 360, saturation.value / 100, brightness.value / 100, 1)
    }

    function openFor(target) {
        field = target
        mode = 0
        useColor(/^#[0-9A-Fa-f]{6}$/.test(field.text) ? field.text : theme.accent)
        open()
    }

    title: field ? qsTr("Choose %1 color").arg(field.label) : qsTr("Choose color")
    anchors.centerIn: parent
    width: Math.min(parent.width - 34, 520)
    height: Math.min(parent.height - 28, 490)
    modal: true
    standardButtons: Dialog.Ok | Dialog.Cancel
    Overlay.modal: Rectangle { color: Qt.rgba(0, 0, 0, 0.52) }
    onOpened: hue.forceActiveFocus()
    onAccepted: field.text = String(chosen).toUpperCase()

    background: Rectangle {
        color: theme.colors.lighter_background || theme.background
        border.color: Qt.alpha(theme.foreground, 0.22)
        radius: Math.min(12, theme.radius)
    }

    contentItem: ColumnLayout {
        spacing: 10

        RowLayout {
            Layout.fillWidth: true
            spacing: 8

            Button {
                text: qsTr("Sliders")
                checked: picker.mode === 0
                checkable: true
                onClicked: picker.mode = 0
            }
            Button {
                objectName: "themeColorsTab"
                text: qsTr("Theme colors")
                checked: picker.mode === 1
                checkable: true
                onClicked: picker.mode = 1
            }
            Item { Layout.fillWidth: true }
            Rectangle {
                Layout.preferredWidth: 24
                Layout.preferredHeight: 24
                color: picker.chosen
                border.color: Qt.alpha(theme.foreground, 0.5)
                radius: Math.min(4, theme.radius)
            }
            Label {
                text: String(picker.chosen).toUpperCase()
                font.family: "monospace"
            }
        }

        StackLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            currentIndex: picker.mode

            ColumnLayout {
                spacing: 4
                Label { text: qsTr("Hue") }
                Slider {
                    id: hue
                    objectName: "hueSlider"
                    Layout.fillWidth: true
                    from: 0
                    to: 359.99
                    stepSize: 1
                    Accessible.name: qsTr("Hue")
                    background: Rectangle {
                        x: hue.leftPadding
                        y: hue.topPadding + (hue.availableHeight - height) / 2
                        width: hue.availableWidth
                        height: 6
                        radius: 3
                        gradient: Gradient {
                            orientation: Gradient.Horizontal
                            GradientStop { position: 0; color: "#FF0000" }
                            GradientStop { position: 1 / 6; color: "#FFFF00" }
                            GradientStop { position: 2 / 6; color: "#00FF00" }
                            GradientStop { position: 3 / 6; color: "#00FFFF" }
                            GradientStop { position: 4 / 6; color: "#0000FF" }
                            GradientStop { position: 5 / 6; color: "#FF00FF" }
                            GradientStop { position: 1; color: "#FF0000" }
                        }
                    }
                    onMoved: picker.updateFromSliders()
                }

                Label { text: qsTr("Saturation") }
                Slider {
                    id: saturation
                    objectName: "saturationSlider"
                    Layout.fillWidth: true
                    from: 0
                    to: 100
                    stepSize: 1
                    Accessible.name: qsTr("Saturation")
                    onMoved: picker.updateFromSliders()
                }

                Label { text: qsTr("Brightness") }
                Slider {
                    id: brightness
                    objectName: "brightnessSlider"
                    Layout.fillWidth: true
                    from: 0
                    to: 100
                    stepSize: 1
                    Accessible.name: qsTr("Brightness")
                    onMoved: picker.updateFromSliders()
                }
                Item { Layout.fillHeight: true }
            }

            Item {
                GridView {
                    id: swatches
                    objectName: "themeSwatches"
                    anchors.fill: parent
                    clip: true
                    boundsBehavior: Flickable.StopAtBounds
                    model: picker.suggested
                    cellWidth: width / 2
                    cellHeight: 52
                    ScrollBar.vertical: ScrollBar {}
                    delegate: ItemDelegate {
                        required property var modelData
                        objectName: "themeSwatch-" + modelData.name
                        width: swatches.cellWidth - 6
                        height: swatches.cellHeight - 3
                        text: modelData.name
                        Accessible.name: qsTr("%1 %2").arg(modelData.name).arg(modelData.value)
                        highlighted: String(picker.chosen) === String(modelData.value)
                        onClicked: picker.useColor(modelData.value)

                        contentItem: RowLayout {
                            spacing: 8
                            Rectangle {
                                Layout.preferredWidth: 23
                                Layout.preferredHeight: 23
                                color: modelData.value
                                border.color: Qt.alpha(theme.foreground, 0.4)
                                radius: Math.min(4, theme.radius)
                            }
                            ColumnLayout {
                                Layout.fillWidth: true
                                spacing: 1
                                Label {
                                    Layout.fillWidth: true
                                    text: modelData.name
                                    elide: Text.ElideRight
                                }
                                Label {
                                    text: String(modelData.value).toUpperCase()
                                    font.family: "monospace"
                                    font.pixelSize: 11
                                    opacity: 0.78
                                }
                            }
                        }
                    }
                }

                Label {
                    anchors.centerIn: parent
                    width: parent.width
                    visible: picker.suggested.length === 0
                    text: qsTr("No active Omarchy theme colors were found.")
                    horizontalAlignment: Text.AlignHCenter
                    wrapMode: Text.Wrap
                }
            }
        }
    }
}
