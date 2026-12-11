#!/usr/bin/env bash
set -euo pipefail

cd "$(git rev-parse --show-toplevel)"
ref=$(git rev-parse --verify "${1:-HEAD}^{commit}")
output=${2:-dist}
version=$(git show "$ref:app/CMakeLists.txt" | sed -nE 's/^project\(cursor-studio VERSION ([0-9]+\.[0-9]+\.[0-9]+) .*/\1/p')
[[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || { echo "Missing Cursor Studio version" >&2; exit 1; }
timestamp=$(git show -s --format=%cI "$ref")
mkdir -p -- "$output"
archive="$output/cursor-studio-$version-source.tar.gz"
temporary=$(mktemp "$output/.cursor-studio.XXXXXX")
trap 'rm -f -- "$temporary"' EXIT

git archive --format=tar --mtime="$timestamp" --prefix="cursor-studio-$version/" "$ref^{tree}" -- \
  .github .gitignore AGENTS.md CHANGELOG.md CONTRIBUTING.md LICENSE Makefile NOTICE.md README.md \
  app docs/cursor-setup.md docs/media docs/releasing.md docs/validation.md tools vendor |
  gzip -n > "$temporary"
chmod 644 "$temporary"
mv -- "$temporary" "$archive"
printf '%s\n' "$archive"
