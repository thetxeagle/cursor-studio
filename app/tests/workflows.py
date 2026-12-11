#!/usr/bin/env python3
"""Exercise real generation, installation, and UWSM selection in an isolated home."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
PRESETS = Path(sys.argv[1])


def main():
    with tempfile.TemporaryDirectory(prefix="cursor-studio-tests-") as directory:
        home = Path(directory)
        config = home / "config"
        icons = home / "data/icons"
        fragment = config / "uwsm/env-hyprland.d/90-cursor-studio"
        hyprland = config / "hypr"
        hyprland.mkdir(parents=True)
        old = 'hl.env("HYPRCURSOR_SIZE", "48")\nhl.env("XCURSOR_SIZE", "48")\n'
        (hyprland / "hyprland.lua").write_text(old)
        env = {**os.environ, "HOME": str(home), "XDG_CONFIG_HOME": str(config), "XDG_DATA_HOME": str(icons.parent)}

        def studio(*args, expect=0):
            call = subprocess.run(
                [sys.executable, ROOT / "tools/studio.py", *args], env=env, capture_output=True,
                text=True, check=False,
            )
            assert call.returncode == expect, (args, call.stdout, call.stderr)
            return call.stdout.strip()

        presets = json.loads(studio("index", PRESETS))["presets"]
        catalog = json.loads((ROOT / "tools/presets.json").read_text())
        assert len({entry["name"].casefold() for entry in catalog}) == len(catalog)
        assert len({entry["id"] for entry in catalog}) == len(catalog)
        assert [entry["id"] for entry in presets] == [entry["id"] for entry in catalog]
        green = next(preset for preset in presets if preset["id"] == "Omarchy-GreenObsidian-Contrast")
        assert (green["outline"], green["fill"], green["accent"]) == ("#8CDB9A", "#142D20", "#63C174")
        for preset in presets:
            assert (PRESETS / preset["id"] / "manifest.hl").is_file(), preset["id"]
        assert not icons.exists() and not fragment.exists()
        legacy = icons / "Omarchy-Moss"
        legacy.mkdir(parents=True)
        (legacy / "index.theme").write_text("Existing theme")
        studio("select", "Omarchy-Moss")
        saved = fragment.read_bytes()
        studio("select", "Omarchy-Moss-Contrast", expect=1)
        studio("install", PRESETS, "Omarchy-Moss-Contrast")
        assert (legacy / "index.theme").read_text() == "Existing theme"
        assert fragment.read_bytes() == saved
        studio("restore")
        studio("install", PRESETS, "Omarchy-Moss-Contrast")
        assert not fragment.exists()
        assert (icons / "Omarchy-Moss-Contrast/cursors/default").is_symlink()

        studio("generate", "../escape", "#FFFFFF", "#111111", "#121212", expect=1)
        studio("generate", "Test", "blue", "#FFFFFF", "#336699", expect=1)
        generated = studio("generate", "Test Palette", "#00FF00", "#0000FF", "#D27831").splitlines()[-1]
        artifact = icons / generated / "cursors_scalable/left_ptr"
        frame = json.loads((artifact / "metadata.json").read_text())[0]["filename"]
        artwork = (artifact / frame).read_text()
        neutral = PRESETS / "Omarchy-Neutral-Contrast/cursors_scalable/left_ptr" / frame
        expected = neutral.read_text().replace("#F6F7FA", "#00FF00").replace("#272C34", "#0000FF")
        assert artwork == expected
        assert not fragment.exists()

        studio("select", generated)
        assert (hyprland / "hyprland.lua").read_text() == old
        assert json.loads(studio("index", PRESETS))["selected"] == generated
        result = subprocess.check_output(
            ["sh", "-c", '. "$1"; printf "%s\n" "$HYPRCURSOR_THEME" "$XCURSOR_THEME" "$XCURSOR_SIZE"', "sh", fragment],
            env={**env, "XCURSOR_SIZE": "48"}, text=True,
        ).splitlines()
        assert result == [generated, generated, "48"], result
        studio("select", "Omarchy-Moss-Contrast")
        assert json.loads(studio("index", PRESETS))["selected"] == "Omarchy-Moss-Contrast"
        studio("restore")
        assert not fragment.exists() and (icons / generated).is_dir()

        fragment.write_text("# locally edited\n")
        studio("select", "Omarchy-Moss-Contrast", expect=1)
        studio("restore", expect=1)
        assert fragment.read_text() == "# locally edited\n"
        assert json.loads(studio("index", PRESETS))["selectionError"]


if __name__ == "__main__":
    main()
