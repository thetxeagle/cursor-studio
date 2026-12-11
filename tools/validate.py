#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only

"""Check names, frame data, and native decoding without running a compositor."""

import ctypes as c
import ctypes.util
import json
import os
from pathlib import Path
import sys
import tempfile
import tomllib
from xml.etree import ElementTree


class XImage(c.Structure):
    _fields_ = [(name, c.c_uint) for name in (
        "version", "size", "width", "height", "xhot", "yhot", "delay",
    )] + [("pixels", c.POINTER(c.c_uint))]


class XImages(c.Structure):
    _fields_ = [
        ("count", c.c_int), ("images", c.POINTER(c.POINTER(XImage))), ("name", c.c_char_p),
    ]


class HyprImage(c.Structure):
    _fields_ = [("surface", c.c_void_p)] + [(name, c.c_int) for name in (
        "size", "delay", "hotspot_x", "hotspot_y",
    )]


class HyprStyle(c.Structure):
    _fields_ = [("size", c.c_uint)]


def binding(library, name, result, *arguments):
    function = getattr(library, name)
    function.restype = result
    function.argtypes = arguments
    return function


def library(name):
    path = ctypes.util.find_library(name)
    if path is None:
        raise RuntimeError(f"Missing native validation library: {name}")
    return c.CDLL(path)


def read_metadata(theme, cursors, defaults):
    scalar = theme / "cursors_scalable"
    names = {}
    for config in cursors.values():
        name = config.get("x11_name")
        if not name:
            continue
        for alias in (name, *config.get("x11_symlinks", ())):
            assert alias not in names, f"Duplicate cursor name: {alias}"
            names[alias] = name
        frames = json.loads((scalar / name / "metadata.json").read_text())
        assert frames, f"Empty scalable cursor: {name}"
        for frame in frames:
            assert frame["nominal_size"] == 256
            assert frame["hotspot_x"] == config.get("x_hotspot", defaults["x_hotspot"])
            assert frame["hotspot_y"] == config.get("y_hotspot", defaults["y_hotspot"])
            expected_delay = config.get("x11_delay", defaults["x11_delay"]) if len(frames) > 1 else 0
            assert frame["delay"] == expected_delay, name
            artwork = scalar / name / frame["filename"]
            assert ElementTree.parse(artwork).getroot().tag.endswith("}svg"), artwork
    for folder in (theme / "cursors", scalar):
        assert {item.name for item in folder.iterdir()} == names.keys(), folder
        for alias, canonical in names.items():
            if alias != canonical:
                assert os.readlink(folder / alias) == canonical, (folder, alias, canonical)
    return names


def validate_xcursor(theme, names, sizes):
    xcursor = library("Xcursor")
    load = binding(xcursor, "XcursorFilenameLoadImages", c.POINTER(XImages), c.c_char_p, c.c_int)
    destroy = binding(xcursor, "XcursorImagesDestroy", None, c.POINTER(XImages))
    for name, canonical in names.items():
        path = os.fsencode(theme / "cursors" / name)
        frames = json.loads((theme / "cursors_scalable" / canonical / "metadata.json").read_text())
        for size in sizes:
            images = load(path, size)
            assert images, (name, size)
            try:
                assert images.contents.count == len(frames), (name, size)
                for index, frame in enumerate(frames):
                    image = images.contents.images[index].contents
                    assert image.size == size and image.pixels, (name, size)
                    assert image.xhot == int(size * frame["hotspot_x"] / 256), (name, size)
                    assert image.yhot == int(size * frame["hotspot_y"] / 256), (name, size)
                    assert image.delay == frame["delay"], (name, size)
            finally:
                destroy(images)
    print(f"Xcursor loaded {len(names) * len(sizes):,} name and size combinations")


def validate_hyprcursor(theme, names, sizes):
    hypr = library("hyprcursor")
    cairo = library("cairo")
    surface_status = binding(cairo, "cairo_surface_status", c.c_int, c.c_void_p)
    width = binding(cairo, "cairo_image_surface_get_width", c.c_int, c.c_void_p)
    height = binding(cairo, "cairo_image_surface_get_height", c.c_int, c.c_void_p)
    image_array = c.POINTER(c.POINTER(HyprImage))
    create = binding(hypr, "hyprcursor_manager_create", c.c_void_p, c.c_char_p)
    valid = binding(hypr, "hyprcursor_manager_valid", c.c_int, c.c_void_p)
    load = binding(hypr, "hyprcursor_load_theme_style", c.c_int, c.c_void_p, HyprStyle)
    get = binding(
        hypr, "hyprcursor_get_cursor_image_data", image_array,
        c.c_void_p, c.c_char_p, HyprStyle, c.POINTER(c.c_int),
    )
    free = binding(hypr, "hyprcursor_cursor_image_data_free", None, image_array, c.c_int)
    done = binding(hypr, "hyprcursor_style_done", None, c.c_void_p, HyprStyle)
    destroy = binding(hypr, "hyprcursor_manager_free", None, c.c_void_p)

    with tempfile.TemporaryDirectory(prefix="omarchy-neutral-validate-") as directory:
        root = Path(directory)
        icons = root / ".local" / "share" / "icons"
        icons.mkdir(parents=True)
        (icons / theme.name).symlink_to(theme)
        os.environ.update(HOME=directory, XDG_DATA_HOME=str(icons.parent), XDG_DATA_DIRS=str(icons.parent))
        manager = create(theme.name.encode())
        assert manager, theme
        try:
            assert valid(manager), f"Native Hyprcursor could not find {theme.name}"
            for size in sizes:
                style = HyprStyle(size)
                assert load(manager, style), size
                try:
                    for name, canonical in names.items():
                        expected = json.loads(
                            (theme / "cursors_scalable" / canonical / "metadata.json").read_text()
                        )
                        count = c.c_int()
                        images = get(manager, name.encode(), style, c.byref(count))
                        assert images, (name, size)
                        try:
                            assert count.value == len(expected), (name, size, count.value)
                            for index, frame in enumerate(expected):
                                image = images[index].contents
                                assert image.surface and surface_status(image.surface) == 0, (name, size)
                                assert width(image.surface) == size and height(image.surface) == size, (name, size)
                                assert 0 <= image.hotspot_x < size and 0 <= image.hotspot_y < size, (name, size)
                                if len(expected) > 1:
                                    assert image.delay == frame["delay"], (name, size)
                        finally:
                            free(images, count.value)
                finally:
                    done(manager, style)
        finally:
            destroy(manager)
    print(f"Hyprcursor loaded {len(names) * len(sizes):,} name and size combinations")


def main():
    theme = Path(sys.argv[1]).resolve()
    config_file = Path(__file__).resolve().parents[1] / "vendor/bibata/config/build.toml"
    config = tomllib.loads(config_file.read_text())
    defaults = config["cursor_defaults"]
    names = read_metadata(theme, config["cursors"], defaults)
    sizes = defaults["x11_sizes"]
    print(f"Scalable SVG checked {len(set(names.values()))} roles and {len(names)} names")
    validate_xcursor(theme, names, sizes)
    validate_hyprcursor(theme, names, sizes)


if __name__ == "__main__":
    main()
