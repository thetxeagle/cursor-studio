# Cursor Studio agent guide

Cursor Studio is a Qt Quick app that previews, generates, and installs Bibata Modern
cursor palettes. Read this file first, then [Contributing](CONTRIBUTING.md) and any
task-specific repository notes.

## Repository map

- `app/` contains the Qt application, CMake build, desktop entry, and tests.
- `tools/presets.json` defines bundled palettes. The rest of `tools/` builds,
  tests, previews, and exports the cursor assets.
- `vendor/bibata/` contains the pinned upstream art and renderer. Record
  downstream changes in [NOTICE.md](NOTICE.md).
- `docs/` holds setup, validation, release notes, and screenshots.

## Build and verify

~~~bash
cmake -S app -B app/build -DCMAKE_BUILD_TYPE=Release
cmake --build app/build --parallel 4
ctest --test-dir app/build --output-on-failure
~~~

Use the dependencies in [the README](README.md#install). Run `make validate`
for the standalone Neutral build. Check light and dark previews after changing a
palette or cursor geometry.

## Change boundaries

Keep IDs, aliases, hotspots, and animation timing compatible. Run UI and
install tests with isolated configuration and icon paths. Keep installation and
next-login selection as explicit actions. Preserve the current session when
testing. Review the complete diff and preserve unrelated work.

In the internal checkout, use version branches and Conventional Commits.
Update `CHANGELOG.md` for user-visible changes. When `sessions/` and
`SCRATCHPAD.md` are present, record validation in the active session and refresh
the scratchpad link before committing and pushing the validated slice.
Follow the local `session-log`, `changelog-update`, and `git-sync` skills when
installed. Use `gen-docs` for larger documentation changes.

Use the [release guide](docs/releasing.md) for a public snapshot. Keep personal
logs, internal URLs, and desktop diagnostics outside the snapshot. Confirm the
publication destination and review the export before any external push.
