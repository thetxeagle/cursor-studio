#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only

"""Build, install and queue Cursor Studio themes using user-owned paths."""

import argparse
import fcntl
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

from build import ROOT, build_theme


PRESETS = json.loads((ROOT / "tools/presets.json").read_text())
HEX = re.compile(r"#[0-9a-fA-F]{6}")
IDENTIFIER = re.compile(r"(?:Omarchy-[A-Za-z]+(?:-Contrast)?|Cursor-Studio-[a-z0-9-]+-[0-9a-f]{12})")
OWNER = "# Managed by Cursor Studio\n"
ROLES = ("left_ptr", "hand2", "xterm", "left_ptr_watch")


def xdg(name, fallback):
    path = Path(os.environ.get(name, ""))
    return path if path.is_absolute() else Path.home() / fallback


def icon_directory():
    return xdg("XDG_DATA_HOME", ".local/share") / "icons"


def fragment():
    return xdg("XDG_CONFIG_HOME", ".config") / "uwsm/env-hyprland.d/90-cursor-studio"


def palette(outline, fill, accent):
    if not all(HEX.fullmatch(color) for color in (outline, fill, accent)):
        raise ValueError("Enter colors as six-digit hex values, for example #A6C85F.")
    return dict(zip(("#0000FF", "#00FF00", "#32A0DA"), (outline, fill, accent)))


def validate(theme):
    subprocess.run([sys.executable, str(ROOT / "tools/validate.py"), str(theme)], check=True)


def make_preset(output, preset):
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output) as directory:
        name = preset["id"]
        colors = palette(*(preset[key] for key in ("outline", "fill", "accent")))
        candidate = build_theme(
            Path(directory), name, f'Omarchy {preset["name"]} Contrast', colors, contrast=True,
        )
        validate(candidate)
        destination = output / name
        previous = Path(directory) / "previous"
        if destination.exists():
            destination.rename(previous)
        try:
            candidate.rename(destination)
        except OSError:
            if previous.exists():
                previous.rename(destination)
            raise


@contextmanager
def directory_lock(directory):
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / ".cursor-studio.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        yield


def install_locked(source, destination):
    if os.path.lexists(destination):
        if destination.is_symlink() or not destination.is_dir():
            raise RuntimeError(f"Cursor destination is already in use: {destination}")
        if not all((destination / entry).is_dir() for entry in ("cursors", "cursors_scalable", "hyprcursors")):
            raise RuntimeError(f"Cursor folder exists but is incomplete: {destination}")
        return
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix=".cursor-studio-") as directory:
        candidate = Path(directory) / destination.name
        shutil.copytree(source, candidate, symlinks=True)
        candidate.rename(destination)


def install(presets, identifier):
    if identifier not in {preset["id"] for preset in PRESETS}:
        raise ValueError("Unknown preset.")
    source = presets / identifier
    if not source.is_dir():
        raise RuntimeError("The app’s prebuilt cursor files are missing.")
    icons = icon_directory()
    with directory_lock(icons):
        install_locked(source, icons / identifier)
    print(identifier)


def generate(name, colors):
    name = name.strip()
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 -]{0,39}", name):
        raise ValueError("Use 1–40 letters, numbers, spaces, or hyphens for the name.")
    replacements = palette(*colors)
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
    signature = "|".join(("contrast", name, *[color.lower() for color in colors]))
    identifier = f"Cursor-Studio-{slug}-{hashlib.sha256(signature.encode()).hexdigest()[:12]}"
    with tempfile.TemporaryDirectory(prefix="cursor-studio-build-") as directory:
        candidate = build_theme(Path(directory), identifier, f"Cursor Studio · {name}", replacements, contrast=True)
        validate(candidate)
        icons = icon_directory()
        with directory_lock(icons):
            install_locked(candidate, icons / identifier)
    print(identifier)


def selection_text(identifier):
    return f"{OWNER}export HYPRCURSOR_THEME={identifier}\nexport XCURSOR_THEME={identifier}\n"


def current_selection(path):
    if path.is_symlink():
        raise RuntimeError("The Cursor Studio selection path is a symbolic link.")
    if not path.exists():
        return ""
    text = path.read_text()
    match = re.fullmatch(
        re.escape(OWNER) + r"export HYPRCURSOR_THEME=([^\n]+)\nexport XCURSOR_THEME=\1\n", text
    )
    if not match or not IDENTIFIER.fullmatch(match[1]):
        raise RuntimeError("The selection file has local changes. Move it before using Cursor Studio.")
    return match[1]


def select(identifier):
    if not IDENTIFIER.fullmatch(identifier):
        raise ValueError("Invalid theme identifier.")
    if not (icon_directory() / identifier / "index.theme").is_file():
        raise RuntimeError("Install this cursor set before selecting it.")
    if shutil.which("uwsm") is None:
        raise RuntimeError("Next-login selection requires UWSM. Use your desktop’s cursor settings.")
    path = fragment()
    with directory_lock(path.parent):
        current_selection(path)
        with tempfile.TemporaryDirectory(dir=path.parent, prefix=".cursor-studio-") as directory:
            candidate = Path(directory) / path.name
            candidate.write_text(selection_text(identifier))
            candidate.replace(path)
    print(identifier)


def restore():
    path = fragment()
    if path.parent.exists():
        with directory_lock(path.parent):
            if current_selection(path):
                path.unlink()


def index(presets):
    installed = []
    for path in sorted(icon_directory().glob("Cursor-Studio-*")):
        if path.is_symlink() or not IDENTIFIER.fullmatch(path.name):
            continue
        metadata = path / "index.theme"
        if not metadata.is_file():
            continue
        for line in metadata.read_text().splitlines():
            if line.startswith("Name=Cursor Studio · "):
                installed.append({"id": path.name, "name": line.removeprefix("Name=Cursor Studio · "), "path": str(path), "installed": True})
                break
    try:
        selection = current_selection(fragment())
        selection_error = {}
    except (OSError, RuntimeError) as error:
        selection = ""
        selection_error = {"selectionError": str(error)}
    print(json.dumps({
        **selection_error,
        "presets": [
            {**preset, "path": str(presets / preset["id"]),
             "installed": (icon_directory() / preset["id"] / "index.theme").is_file()}
            for preset in PRESETS
        ],
        "custom": installed,
        "selected": selection,
        "canSelect": shutil.which("uwsm") is not None and not selection_error,
        "canGenerate": all(shutil.which(command) for command in ("rsvg-convert", "xcursorgen")),
    }))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("presets", "index", "install", "generate", "select", "restore"))
    parser.add_argument("values", nargs="*")
    args = parser.parse_args()
    arity = {"presets": 1, "index": 1, "install": 2, "generate": 4, "select": 1, "restore": 0}
    if len(args.values) != arity[args.command]:
        parser.error(f"{args.command} expects {arity[args.command]} argument(s)")
    try:
        match args.command, args.values:
            case "presets", [output]:
                with ThreadPoolExecutor(max_workers=2) as workers:
                    for _ in workers.map(lambda preset: make_preset(Path(output).resolve(), preset), PRESETS):
                        pass
            case "index", [directory]:
                index(Path(directory))
            case "install", [directory, identifier]:
                install(Path(directory), identifier)
            case "generate", [name, *colors]:
                generate(name, colors)
            case "select", [identifier]:
                select(identifier)
            case "restore", []:
                restore()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        sys.exit(str(error))


if __name__ == "__main__":
    main()
