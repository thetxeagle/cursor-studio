#include "backend.h"
#include "theme.h"

#include <algorithm>
#include <QDir>
#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QQmlApplicationEngine>
#include <QQmlContext>
#include <QQuickItem>
#include <QQuickStyle>
#include <QQuickWindow>
#include <QTemporaryDir>
#include <QtTest>

class CursorStudioTests : public QObject {
    Q_OBJECT

private slots:
    void libraryAndBuilder() {
        QQuickStyle::setStyle("Material");
        QTemporaryDir home("/tmp/cstudio-XXXXXX");
        QVERIFY(home.isValid());
        qputenv("XDG_DATA_HOME", home.filePath("data").toUtf8());
        qputenv("XDG_CONFIG_HOME", home.filePath("config").toUtf8());

        QVERIFY(QDir().mkpath(home.filePath("appearance/theme")));
        QFile colors(home.filePath("appearance/theme/colors.toml"));
        QVERIFY(colors.open(QIODevice::WriteOnly));
        colors.write("mode = dark\nbackground = #07100b\nforeground = #dce8df\n"
                     "accent = #63c174\nbright_green = #83d795\nselection = #245535\n"
                     "orange = #d98c5f\nred = #df6b73\nblue = #6596d1\n");
        colors.close();

        Backend backend(STUDIO_SOURCE, STUDIO_PRESETS);
        Theme theme(home.filePath("appearance"));
        QQmlApplicationEngine engine;
        QStringList warnings;
        connect(&engine, &QQmlEngine::warnings, this, [&warnings](const QList<QQmlError> &errors) {
            for (const QQmlError &error : errors)
                warnings.append(error.toString());
        });
        engine.rootContext()->setContextProperty("backend", &backend);
        engine.rootContext()->setContextProperty("theme", &theme);
        engine.load(QUrl("qrc:/Main.qml"));
        QVERIFY2(!engine.rootObjects().isEmpty(), qPrintable(warnings.join('\n')));
        QObject *window = engine.rootObjects().first();
        auto lookup = [window](const char *name) { return window->findChild<QQuickItem *>(name); };

        backend.refresh();
        QFile catalog(QStringLiteral(STUDIO_SOURCE "/tools/presets.json"));
        QVERIFY(catalog.open(QIODevice::ReadOnly));
        const auto presets = QJsonDocument::fromJson(catalog.readAll()).array();
        QVERIFY(!presets.isEmpty());
        const auto obsidians = std::count_if(presets.begin(), presets.end(), [](const QJsonValue &palette) {
            return palette.toObject().value("name").toString().contains("obsidian", Qt::CaseInsensitive);
        });
        QTRY_COMPARE(backend.property("palettes").toList().size(), presets.size());
        lookup("paletteSearch")->setProperty("text", "obsidian");
        QTRY_COMPARE(lookup("paletteLibrary")->property("count").toInt(), obsidians);
        lookup("paletteSearch")->setProperty("text", "not in library");
        QTRY_COMPARE(lookup("paletteLibrary")->property("count").toInt(), 0);
        QVERIFY(!lookup("installPreset")->isVisible());
        lookup("paletteSearch")->setProperty("text", "Green Obsidian");
        QTRY_VERIFY(lookup("installPreset")->isVisible());
        QVERIFY(QMetaObject::invokeMethod(lookup("installPreset"), "clicked"));
        QTRY_VERIFY(lookup("queuePalette")->isVisible());
        QVERIFY(!QFileInfo::exists(home.filePath("config/uwsm/env-hyprland.d/90-cursor-studio")));
        QVERIFY(QMetaObject::invokeMethod(lookup("queuePalette"), "clicked"));
        QTRY_COMPARE(backend.property("selection").toString(), QString("Omarchy-GreenObsidian-Contrast"));
        QVERIFY(QMetaObject::invokeMethod(lookup("clearSelection"), "clicked"));
        QTRY_VERIFY(backend.property("selection").toString().isEmpty());

        QVERIFY(QMetaObject::invokeMethod(lookup("customTab"), "clicked"));
        QVERIFY(lookup("generatePalette")->isVisible());
        QVERIFY(!lookup("generatePalette")->isEnabled());
        lookup("paletteName")->setProperty("text", "Studio Test");
        QVERIFY(lookup("generatePalette")->isEnabled());
        lookup("outlineColor")->setProperty("text", "invalid");
        QVERIFY(!lookup("generatePalette")->isEnabled());
        QVERIFY(QMetaObject::invokeMethod(lookup("importColors"), "clicked"));
        QVERIFY(lookup("generatePalette")->isEnabled());

        QCOMPARE(lookup("outlineColor")->property("text").toString().toLower(), QString("#dce8df"));
        QCOMPARE(lookup("fillColor")->property("text").toString().toLower(), QString("#07100b"));
        QCOMPARE(lookup("accentColor")->property("text").toString().toLower(), QString("#63c174"));

        auto *picker = window->findChild<QObject *>("paletteColorDialog");
        QVERIFY(picker);
        QVERIFY(QMetaObject::invokeMethod(lookup("accentPicker"), "clicked"));
        QTRY_VERIFY(picker->property("opened").toBool());
        QVERIFY(QMetaObject::invokeMethod(picker->findChild<QObject *>("themeColorsTab"), "clicked"));
        auto *swatches = picker->findChild<QQuickItem *>("themeSwatches");
        QVERIFY(swatches);
        auto findSwatch = [swatches](const QString &name) -> QQuickItem * {
            auto *content = swatches->property("contentItem").value<QQuickItem *>();
            if (!content)
                return nullptr;
            for (auto *item : content->childItems())
                if (item->objectName() == name)
                    return item;
            return nullptr;
        };
        QTRY_VERIFY(findSwatch("themeSwatch-Bright green"));
        QVERIFY(QMetaObject::invokeMethod(findSwatch("themeSwatch-Bright green"), "clicked"));
        QVERIFY(QMetaObject::invokeMethod(picker, "accept"));
        QTRY_COMPARE(lookup("accentColor")->property("text").toString(), QString("#83D795"));

        QVERIFY(QMetaObject::invokeMethod(lookup("accentPicker"), "clicked"));
        QTRY_VERIFY(picker->property("opened").toBool());
        auto *slider = picker->findChild<QQuickItem *>("brightnessSlider");
        QVERIFY(slider);
        slider->setProperty("value", 0);
        QVERIFY(QMetaObject::invokeMethod(slider, "moved"));
        QCOMPARE(picker->property("chosen").value<QColor>().name(), QString("#000000"));
        QVERIFY(QMetaObject::invokeMethod(picker, "reject"));
        QTRY_COMPARE(lookup("accentColor")->property("text").toString(), QString("#83D795"));

        QVERIFY(colors.open(QIODevice::WriteOnly | QIODevice::Truncate));
        colors.write("accent = #d98c5f");
        colors.close();
        QTRY_COMPARE(theme.sourceColors().value("accent").value<QColor>().name(), QString("#d98c5f"));
        QCOMPARE(lookup("accentColor")->property("text").toString(), QString("#83D795"));

        int previews = 0;
        auto *quickWindow = qobject_cast<QQuickWindow *>(window);
        QVERIFY(quickWindow);
        auto items = quickWindow->contentItem()->childItems();
        while (!items.isEmpty()) {
            auto *item = items.takeLast();
            items.append(item->childItems());
            if (item->isVisible() && item->property("source").isValid() && item->property("source").toUrl().scheme() == "data") {
                QTRY_COMPARE(item->property("status").toInt(), 1);
                ++previews;
            }
        }
        QCOMPARE(previews, 8);
        QVERIFY2(warnings.isEmpty(), qPrintable(warnings.join('\n')));
    }
};

QTEST_MAIN(CursorStudioTests)
#include "cursor-studio_tests.moc"
