# Validation

Run `make validate` to build the theme and verify it in isolation.

- Checks all canonical cursor roles and aliases in the scalable SVG and XCursor trees.
- Checks SVG frame metadata, hotspots and animation timing.
- Decodes the Hyprcursor and XCursor variants at the configured sizes through
  libhyprcursor and libXcursor.
- Leaves compositor, session, GTK and application settings untouched.

Native library checks passed on libhyprcursor 0.1.14 and libXcursor 1.2.3.
Each library loaded 145 names at 17 sizes, for 2,465 combinations per library.
Compositor login, reload, remote desktop, and hardware cursor paths need separate
testing. App-specific cursor handling and physical display scale may vary.

## Cursor Studio

Install the [build dependencies](../README.md#install) and `uwsm` for the next-login tests.
Configure CMake with `cmake -S app -B app/build`, build, then run
`ctest --test-dir app/build --output-on-failure`. Building the app compiles and
validates every bundled preset. The offscreen Qt test exercises the real window,
checks cursor previews and palette search, applies a swatch from a local theme
fixture, verifies slider and cancel behavior, reads a theme update without changing
the edited colors, installs a preset, and updates an isolated selection.
The workflow test also builds and decodes a custom palette, sources the generated
fragment in a disposable shell, verifies both theme names and the existing size,
and checks that a locally edited fragment is preserved.

The app saves a next-login selection in a dedicated UWSM fragment. It never
dispatches a cursor change to the running compositor. Full-session login and
application-specific cursor preferences require a desktop check.

The contrast test samples the first, middle and last XCursor frames for every
preset and role at 24, 38, and 48 pixels. It composites the actual pixels over
light and dark surfaces and checks both visible area and light-surface outline
coverage. Display scaling, textured backgrounds, and application-specific
cursor overrides still require a visual check.
