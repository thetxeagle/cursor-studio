#include "backend.h"

#include <QDir>
#include <QFile>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>
#include <QRegularExpression>

Backend::Backend(const QString &data, const QString &presets, QObject *parent)
    : QObject(parent), m_data(data), m_presets(presets) {
    connect(&m_job, &QProcess::finished, this, &Backend::finished);
    connect(&m_job, &QProcess::errorOccurred, this, [this](QProcess::ProcessError error) {
        if (error == QProcess::FailedToStart) {
            m_status = tr("Could not start Python 3. %1").arg(m_job.errorString());
            m_work.reset();
            emit changed();
        }
    });
}

void Backend::run(const QString &command, const QStringList &args, const QString &progress) {
    if (busy())
        return;
    m_command = command;
    if (!progress.isEmpty())
        m_status = progress;
    m_work = std::make_unique<QEventLoopLocker>();
    m_job.start("python3", QStringList{QDir(m_data).filePath("tools/studio.py"), command} + args);
    emit changed();
}

void Backend::refresh() { run("index", {m_presets}); }
void Backend::install(const QString &id) { run("install", {m_presets, id}, tr("Installing preset…")); }

void Backend::generate(const QString &name, const QString &outline, const QString &fill, const QString &accent) {
    run("generate", {name, outline, fill, accent}, tr("Building and checking all three cursor formats…"));
}

void Backend::select(const QString &id) { run("select", {id}, tr("Saving selection…")); }
void Backend::restore() { run("restore", {}, tr("Clearing selection…")); }

void Backend::finished(int exitCode, QProcess::ExitStatus result) {
    const QByteArray output = m_job.readAllStandardOutput();
    const QString error = QString::fromUtf8(m_job.readAllStandardError()).trimmed();
    auto work = std::move(m_work);
    if (exitCode != 0 || result != QProcess::NormalExit) {
        m_status = error.isEmpty() ? tr("Cursor operation failed.") : error.section('\n', -1);
        emit changed();
        return;
    }
    if (m_command == "index") {
        const QJsonDocument response = QJsonDocument::fromJson(output);
        if (!response.isObject()) {
            m_status = tr("Could not load the palette library.");
        } else {
            const QJsonObject values = response.object();
            m_palettes = values["presets"].toArray().toVariantList() + values["custom"].toArray().toVariantList();
            m_selection = values["selected"].toString();
            m_canSelect = values["canSelect"].toBool();
            m_canGenerate = values["canGenerate"].toBool();
            if (values.contains("selectionError"))
                m_status = values["selectionError"].toString();
        }
        emit changed();
        return;
    }
    if (m_command == "generate") {
        m_generatedId = QString::fromUtf8(output).trimmed().section('\n', -1);
        m_status = tr("Custom palette installed.");
    } else if (m_command == "install") {
        m_status = tr("Preset installed.");
    } else if (m_command == "select") {
        m_status = tr("Selection saved. It takes effect on your next Omarchy login.");
    } else if (m_command == "restore") {
        m_status = tr("Selection cleared. Your previous cursor settings apply at the next login.");
    }
    refresh();
}

QUrl Backend::preview(const QString &folder, int role, const QString &outline,
                      const QString &fill, const QString &accent) const {
    static const QStringList names{"left_ptr", "hand2", "xterm", "left_ptr_watch"};
    if (role < 0 || role >= names.size())
        return {};
    const QString base = folder.isEmpty() ? QDir(m_presets).filePath("Omarchy-Neutral-Contrast") : folder;
    const QDir frames(QDir(base).filePath("cursors_scalable/" + names.at(role)));
    QFile metadata(frames.filePath("metadata.json"));
    if (!metadata.open(QIODevice::ReadOnly))
        return {};
    const auto framesList = QJsonDocument::fromJson(metadata.readAll()).array();
    if (framesList.isEmpty())
        return {};
    const QString file = framesList.at(qMin<qsizetype>(14, framesList.size() - 1)).toObject()["filename"].toString();
    if (file.isEmpty() || file.contains('/'))
        return {};
    if (!folder.isEmpty())
        return QUrl::fromLocalFile(frames.filePath(file));

    static const QRegularExpression hex("^#[0-9a-fA-F]{6}$");
    if (!hex.match(outline).hasMatch() || !hex.match(fill).hasMatch() || !hex.match(accent).hasMatch())
        return {};
    QFile source(frames.filePath(file));
    if (!source.open(QIODevice::ReadOnly))
        return {};
    const QString svg = QString::fromUtf8(source.readAll());
    static const QRegularExpression neutral("#272C34|#F6F7FA|#58718F");
    const QHash<QString, QString> colors{{"#272C34", fill}, {"#F6F7FA", outline}, {"#58718F", accent}};
    auto matches = neutral.globalMatch(svg);
    QString result;
    qsizetype offset = 0;
    while (matches.hasNext()) {
        const auto match = matches.next();
        result += svg.mid(offset, match.capturedStart() - offset) + colors.value(match.captured());
        offset = match.capturedEnd();
    }
    result += svg.mid(offset);
    return QUrl("data:image/svg+xml;base64," + QString::fromLatin1(result.toUtf8().toBase64()));
}
