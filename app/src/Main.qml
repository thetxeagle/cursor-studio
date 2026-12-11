import QtQuick
import QtQuick.Controls
import QtQuick.Controls.Material
import QtQuick.Layouts

ApplicationWindow {
    id: window
    objectName: "cursorStudio"
    width: 900
    height: 646
    minimumWidth: 660
    minimumHeight: 550
    visible: true
    title: qsTr("Cursor Studio")
    color: theme.background

    Material.theme: theme.light ? Material.Light : Material.Dark
    Material.accent: theme.accent
    Material.background: theme.background
    Material.foreground: theme.foreground

    component PrimaryButton: Button {
        id: action
        implicitHeight: 44
        leftPadding: 16
        rightPadding: 16

        contentItem: Label {
            text: action.text
            color: action.enabled ? theme.accentForeground : Qt.alpha(theme.foreground, 0.68)
            horizontalAlignment: Text.AlignHCenter
            verticalAlignment: Text.AlignVCenter
        }

        background: Rectangle {
            radius: Math.min(12, theme.radius)
            color: action.enabled ? theme.accent : Qt.tint(theme.background, Qt.alpha(theme.foreground, 0.1))
            opacity: action.down ? 0.85 : action.hovered ? 0.93 : 1
            border.width: action.visualFocus ? 2 : 0
            border.color: theme.foreground
        }
    }

    property int mode: 0
    property string activeId: ""
    property string lastGeneratedId: ""
    readonly property var visiblePalettes: {
        const query = paletteSearch.text.trim().toLowerCase()
        return query ? backend.palettes.filter(p => p.name.toLowerCase().includes(query)) : backend.palettes
    }
    readonly property var current: visiblePalettes.find(p => p.id === activeId) || visiblePalettes[0] || null
    readonly property string queuedName: backend.palettes.find(p => p.id === backend.selection)?.name || backend.selection
    readonly property bool validColors: [outline.text, fill.text, accent.text].every(c => /^#[0-9A-Fa-f]{6}$/.test(c))
    readonly property var sampleSources: {
        if (mode === 0 && !current)
            return []
        if (mode === 1 && !validColors)
            return []
        return [0, 1, 2, 3].map(role => mode === 0
            ? backend.preview(current.path, role)
            : backend.preview("", role, outline.text, fill.text, accent.text))
    }

    Connections {
        target: backend
        function onChanged() {
            const id = backend.generatedId
            if (id && id !== window.lastGeneratedId && backend.palettes.some(p => p.id === id)) {
                window.lastGeneratedId = id
                paletteSearch.clear()
                window.activeId = id
                window.mode = 0
            }
        }
    }

    Shortcut { sequence: "Ctrl+1"; onActivated: window.mode = 0 }
    Shortcut { sequence: "Ctrl+2"; onActivated: window.mode = 1 }
    Shortcut { sequence: "Ctrl+F"; enabled: !colorPicker.opened; onActivated: { window.mode = 0; paletteSearch.forceActiveFocus() } }
    Shortcut { sequence: "Ctrl+Q"; onActivated: window.close() }
    Shortcut { sequence: "F1"; onActivated: shortcuts.open() }

    Dialog {
        id: shortcuts
        title: qsTr("Keyboard shortcuts")
        anchors.centerIn: parent
        modal: true
        standardButtons: Dialog.Close
        Label { text: qsTr("Ctrl+1  Palettes\nCtrl+2  Custom builder\nCtrl+F  Find palettes\nCtrl+Q  Close") }
    }

    PaletteColorDialog { id: colorPicker }

    Item {
        anchors.fill: parent
        LayoutMirroring.enabled: Qt.application.layoutDirection === Qt.RightToLeft
        LayoutMirroring.childrenInherit: true

        ColumnLayout {
            anchors.fill: parent
            anchors.margins: 20
            spacing: 13

            RowLayout {
                Layout.fillWidth: true
                spacing: 15

                Label {
                    Layout.fillWidth: true
                    text: qsTr("Cursor Studio")
                    font.pixelSize: 27
                    font.bold: true
                }
                Button {
                    objectName: "libraryTab"
                    text: qsTr("Palettes")
                    checkable: true
                    checked: window.mode === 0
                    onClicked: window.mode = 0
                }
                Button {
                    objectName: "customTab"
                    text: qsTr("Custom builder")
                    checkable: true
                    checked: window.mode === 1
                    onClicked: window.mode = 1
                }
            }

            RowLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                spacing: 16

                Rectangle {
                    Layout.preferredWidth: 226
                    Layout.minimumWidth: 188
                    Layout.fillHeight: true
                    radius: Math.min(12, theme.radius)
                    color: theme.colors.lighter_background || Qt.tint(theme.background, Qt.alpha(theme.foreground, 0.055))

                    StackLayout {
                        anchors.fill: parent
                        anchors.margins: 12
                        currentIndex: window.mode

                        ColumnLayout {
                            spacing: 6
                            TextField {
                                id: paletteSearch
                                objectName: "paletteSearch"
                                Layout.fillWidth: true
                                placeholderText: qsTr("Find a palette")
                                Accessible.name: placeholderText
                            }

                            ListView {
                                id: library
                                objectName: "paletteLibrary"
                                Layout.fillWidth: true
                                Layout.fillHeight: true
                                spacing: 2
                                clip: true
                                boundsBehavior: Flickable.StopAtBounds
                                model: window.visiblePalettes
                                ScrollBar.vertical: ScrollBar {}
                                delegate: ItemDelegate {
                                    required property var modelData
                                    width: ListView.view.width
                                    height: 50
                                    highlighted: window.current?.id === modelData.id
                                    text: modelData.name
                                    onClicked: window.activeId = modelData.id
                                    contentItem: RowLayout {
                                        spacing: 9
                                        Rectangle {
                                            visible: !!modelData.accent
                                            Layout.preferredWidth: 15
                                            Layout.preferredHeight: 15
                                            color: modelData.accent || "transparent"
                                            border.color: modelData.outline || theme.foreground
                                            radius: 8
                                        }
                                        ColumnLayout {
                                            Layout.fillWidth: true
                                            spacing: 1
                                            Label { Layout.fillWidth: true; text: modelData.name; elide: Text.ElideRight }
                                            Label {
                                                text: backend.selection === modelData.id ? qsTr("Next login")
                                                    : modelData.installed ? qsTr("Installed") : qsTr("Preset")
                                                font.pixelSize: 11
                                                opacity: 0.72
                                            }
                                        }
                                    }
                                }
                                Label {
                                    anchors.centerIn: parent
                                    width: parent.width
                                    visible: library.count === 0 && paletteSearch.text.trim().length > 0
                                    horizontalAlignment: Text.AlignHCenter
                                    wrapMode: Text.Wrap
                                    text: qsTr("No matching palettes")
                                }
                            }
                        }

                        ScrollView {
                            clip: true
                            contentWidth: availableWidth
                            ColumnLayout {
                                width: parent.width
                                spacing: 5

                                Label { text: qsTr("Palette name") }
                                TextField {
                                    id: paletteName
                                    objectName: "paletteName"
                                    Layout.fillWidth: true
                                    maximumLength: 40
                                    placeholderText: qsTr("My palette")
                                    Accessible.name: qsTr("Palette name")
                                }

                                PaletteColorField {
                                    id: outline
                                    fieldId: "outline"
                                    label: qsTr("Outline")
                                    Layout.fillWidth: true
                                    text: "#F6F7FA"
                                    onChooseRequested: colorPicker.openFor(outline)
                                }

                                PaletteColorField {
                                    id: fill
                                    fieldId: "fill"
                                    label: qsTr("Fill")
                                    Layout.fillWidth: true
                                    text: "#272C34"
                                    onChooseRequested: colorPicker.openFor(fill)
                                }

                                PaletteColorField {
                                    id: accent
                                    fieldId: "accent"
                                    label: qsTr("Accent")
                                    Layout.fillWidth: true
                                    text: "#58718F"
                                    onChooseRequested: colorPicker.openFor(accent)
                                }

                                Button {
                                    objectName: "importColors"
                                    Layout.fillWidth: true
                                    text: qsTr("Use desktop colors")
                                    enabled: Object.keys(theme.sourceColors).length > 0
                                    onClicked: {
                                        const colors = theme.sourceColors
                                        const edge = theme.light ? colors.background : colors.foreground
                                        const body = theme.light ? colors.foreground : colors.background
                                        if (edge)
                                            outline.text = String(edge).toUpperCase()
                                        if (body)
                                            fill.text = String(body).toUpperCase()
                                        if (colors.accent)
                                            accent.text = String(colors.accent).toUpperCase()
                                    }
                                }
                            }
                        }
                    }
                }

                ColumnLayout {
                    Layout.fillWidth: true
                    Layout.fillHeight: true
                    spacing: 10

                    Label {
                        Layout.fillWidth: true
                        text: window.mode === 0 ? (window.current?.name || qsTr("Cursor preview")) : qsTr("Custom preview")
                        font.pixelSize: 19
                        font.bold: true
                        elide: Text.ElideRight
                    }

                    CursorSample {
                        Layout.fillWidth: true
                        sources: window.sampleSources
                        caption: qsTr("Light background")
                        surface: "#edf0f4"
                        ink: "#222b38"
                    }
                    CursorSample {
                        Layout.fillWidth: true
                        sources: window.sampleSources
                        caption: qsTr("Dark background")
                        surface: "#26313e"
                        ink: "#e7eef5"
                    }

                    Label {
                        Layout.fillWidth: true
                        wrapMode: Text.Wrap
                        text: window.mode === 1
                            ? (backend.canGenerate ? qsTr("Enter hex values or click a color swatch to use sliders or theme colors.")
                                                   : qsTr("Custom builds need rsvg-convert and xcursorgen. Presets are ready to install."))
                            : (backend.canSelect ? qsTr("Installed palettes can be selected for your next Omarchy login.")
                                                 : qsTr("Use your desktop’s cursor settings to select an installed palette."))
                        opacity: 0.78
                    }

                    Item { Layout.fillHeight: true }

                    RowLayout {
                        Layout.fillWidth: true
                        Item { Layout.fillWidth: true }
                        PrimaryButton {
                            objectName: "installPreset"
                            text: qsTr("Install preset")
                            visible: window.mode === 0 && !!window.current && !window.current.installed
                            enabled: !backend.busy
                            onClicked: backend.install(window.current.id)
                        }
                        PrimaryButton {
                            objectName: "queuePalette"
                            text: qsTr("Use next login")
                            visible: window.mode === 0 && !!window.current?.installed && backend.canSelect
                            enabled: !backend.busy && backend.selection !== window.current?.id
                            onClicked: backend.select(window.current.id)
                        }
                        PrimaryButton {
                            objectName: "generatePalette"
                            text: qsTr("Build and install")
                            visible: window.mode === 1
                            enabled: !backend.busy && backend.canGenerate && window.validColors
                                && /^[A-Za-z0-9][A-Za-z0-9 -]{0,39}$/.test(paletteName.text.trim())
                            onClicked: backend.generate(paletteName.text, outline.text, fill.text, accent.text)
                        }
                    }
                }
            }

            Rectangle { Layout.fillWidth: true; height: 1; color: Qt.alpha(theme.foreground, 0.18) }
            RowLayout {
                Layout.fillWidth: true
                spacing: 10
                BusyIndicator {
                    running: backend.busy
                    visible: running
                    Layout.preferredWidth: 24
                    Layout.preferredHeight: 24
                }
                ColumnLayout {
                    Layout.fillWidth: true
                    spacing: 3
                    Label {
                        Layout.fillWidth: true
                        visible: text.length > 0
                        text: backend.status
                        wrapMode: Text.Wrap
                    }
                    Label {
                        Layout.fillWidth: true
                        text: backend.selection.length > 0 ? qsTr("Next login: %1").arg(window.queuedName)
                                                           : qsTr("No next-login override")
                        wrapMode: Text.Wrap
                        opacity: 0.82
                    }
                }
                Button {
                    objectName: "clearSelection"
                    visible: backend.selection.length > 0
                    enabled: !backend.busy
                    text: qsTr("Clear selection")
                    onClicked: backend.restore()
                }
            }
        }
    }
}
