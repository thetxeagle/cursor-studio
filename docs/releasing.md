# Releasing Cursor Studio

## GitHub

1. Review the exact candidate and run the tests in [Validation](validation.md).
   For an Omarchy release, use the Omarchy privacy-review skill to check local data access, install behavior, and any
   optional data transfers before publishing.
2. From the reviewed commit, run `./tools/export-public.sh HEAD dist`. Inspect
   the archive and build it from a fresh extraction. The export uses an explicit
   file list and contains the matching buildable source and licenses.
3. Create the public repository from the reviewed snapshot. Tag that commit
   `vX.Y.Z` with the version from `app/CMakeLists.txt`. Create a draft release
   with the source archive, any validated packages, and SHA-256 checksums.
4. Verify the README, release assets, and CI on GitHub before publishing the
   draft. [Managing GitHub releases](https://docs.github.com/en/repositories/releasing-projects-on-github/managing-releases-in-a-repository)

Review public contributions on GitHub and apply merged changes to the maintainer
checkout before exporting the next release. Preserve the public repository’s
history when syncing a new snapshot.

## Omarchy package repository

Prepare a source-based recipe for `cursor-studio` against the public tag and
release assets. Set the source checksum to the exact archive that the recipe
downloads. Include `.omarchy/package.json` with a GitHub release watch.

Before opening or updating a package PR, compare the recipe's volatile
dependencies with `rebuild_on` in that metadata. The current recipe needs
`hyprcursor`, `qt6-base`, `qt6-declarative`, `qt6-svg`, and `qt6-wayland`.
Update the list when the recipe changes so Omarchy can rebuild Cursor Studio
when those packages are upgraded. In the package-repo checkout, validate with
`tests/package-metadata.sh` and `bin/sync-rebuilds --self-test`.
[Omarchy rebuild triggers](https://github.com/omacom/omarchy-pkgs/blob/master/docs/rebuild-triggers.md)

Build and test the recipe, then propose one package in a PR to
`omacom/omarchy-pkgs` against its `master` branch. The Omarchy maintainers
review and publish packages under their own channel process.
[Omarchy package contribution guide](https://github.com/omacom/omarchy-pkgs#contributing)

Cursor Studio is a standalone app. The Omarchy Plugin Marketplace submission
form is for shell plugins. The community Omarchy Apps catalog indexes
published packages from the official repository.
[Plugin requirements](https://github.com/omacom/omarchy-plugin-marketplace/blob/main/SUBMISSION.md) ·
[Omarchy Apps listings](https://omarchyapps.com/faq.html#how-do-apps-get-listed)
