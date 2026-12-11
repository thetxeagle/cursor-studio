#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only

"""Build all three formats without writing to the desktop's icon directory."""

import fcntl
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
VENDOR = ROOT / "vendor" / "bibata"
DIST = ROOT / "dist"
THEME = "Omarchy-Neutral"


def build_theme(work, theme=THEME, display="Omarchy Neutral", palette=None, *, contrast=False):
    for command in ("rsvg-convert", "xcursorgen"):
        if shutil.which(command) is None:
            raise RuntimeError(f"Build dependency not found: {command}")

    command = [
        sys.executable, "src/cursor_utils.py", "--svg", "--hypr", "--x11",
        "--x11-symlink", "all", "--theme", theme, "--out-dir", str(work / "output"),
        "--log-level", "warn",
    ]
    if palette or contrast:
        source = json.loads((VENDOR / "config/render.json").read_text())[THEME]
        for color in source["colors"]:
            color["replace"] = (palette or {}).get(color["match"], color["replace"])
        source["contrast"] = contrast
        source["desc"] = f"{display} cursors based on Bibata Modern"
        config = work / "render.json"
        config.write_text(json.dumps({theme: source}))
        command.extend(("--render-config", str(config)))
    subprocess.run(command, cwd=VENDOR, check=True)

    candidate = work / "output" / theme
    index = candidate / "index.theme"
    index.write_text(index.read_text().replace(f"Name={theme}", f"Name={display}", 1))
    for document in ("LICENSE", "NOTICE.md"):
        shutil.copyfile(ROOT / document, candidate / document)
    return candidate


def main():
    DIST.mkdir(exist_ok=True)
    with (DIST / ".build.lock").open("a") as lock, tempfile.TemporaryDirectory(dir=DIST) as directory:
        fcntl.flock(lock, fcntl.LOCK_EX)
        work = Path(directory)
        candidate = build_theme(work)
        destination = DIST / THEME
        previous = work / "previous"
        if destination.exists():
            destination.rename(previous)
        try:
            candidate.rename(destination)
        except OSError:
            if previous.exists():
                previous.rename(destination)
            raise

    print(f"Built {DIST / THEME}")


if __name__ == "__main__":
    main()
