#pragma once

#include <QEventLoopLocker>
#include <QObject>
#include <QProcess>
#include <QUrl>
#include <QVariantList>
#include <memory>

class Backend : public QObject {
    Q_OBJECT
    Q_PROPERTY(QVariantList palettes MEMBER m_palettes NOTIFY changed)
    Q_PROPERTY(QString selection MEMBER m_selection NOTIFY changed)
    Q_PROPERTY(QString generatedId MEMBER m_generatedId NOTIFY changed)
    Q_PROPERTY(QString status MEMBER m_status NOTIFY changed)
    Q_PROPERTY(bool busy READ busy NOTIFY changed)
    Q_PROPERTY(bool canSelect MEMBER m_canSelect NOTIFY changed)
    Q_PROPERTY(bool canGenerate MEMBER m_canGenerate NOTIFY changed)

public:
    explicit Backend(const QString &data, const QString &presets, QObject *parent = nullptr);
    bool busy() const { return m_job.state() != QProcess::NotRunning; }

    Q_INVOKABLE void refresh();
    Q_INVOKABLE void install(const QString &id);
    Q_INVOKABLE void generate(const QString &name, const QString &outline, const QString &fill, const QString &accent);
    Q_INVOKABLE void select(const QString &id);
    Q_INVOKABLE void restore();
    Q_INVOKABLE QUrl preview(const QString &folder, int role, const QString &outline = {},
                             const QString &fill = {}, const QString &accent = {}) const;

signals:
    void changed();

private:
    void run(const QString &command, const QStringList &args, const QString &progress = {});
    void finished(int exitCode, QProcess::ExitStatus result);

    QString m_data;
    QString m_presets;
    QProcess m_job;
    QString m_command;
    std::unique_ptr<QEventLoopLocker> m_work;
    QVariantList m_palettes;
    QString m_selection;
    QString m_generatedId;
    QString m_status;
    bool m_canSelect = false;
    bool m_canGenerate = false;
};
