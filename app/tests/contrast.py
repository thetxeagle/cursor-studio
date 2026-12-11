"""Check rendered cursor visibility at small desktop sizes on both surfaces."""

import ctypes as c
import json
from functools import lru_cache
from pathlib import Path
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from validate import XImage, XImages, binding, library  # noqa: E402


def linear(channel):
    value = channel / 255
    return value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4


LINEAR = tuple(map(linear, range(256)))
WEIGHTS = (0.2126, 0.7152, 0.0722)
BACKGROUNDS = ((246, 247, 250), (26, 30, 37))
SIZES = (24, 38, 48)


def luminance(rgb):
    return sum(LINEAR[channel] * weight for channel, weight in zip(rgb, WEIGHTS))


@lru_cache(maxsize=16384)
def visible_on(argb, background):
    alpha = argb >> 24
    channels = ((argb >> 16) & 255, (argb >> 8) & 255, argb & 255)
    composite = tuple(min(255, value + (base * (255 - alpha) + 127) // 255)
                      for value, base in zip(channels, background))
    first, second = sorted((luminance(composite), luminance(background)))
    return (second + 0.05) / (first + 0.05) >= 3


def frame_visibility(image: XImage):
    size = image.width * image.height
    pixels = [pixel for pixel in image.pixels[:size] if pixel >> 24 >= 128]
    return tuple(sum(visible_on(pixel, background) for pixel in pixels) / len(pixels)
                 for background in BACKGROUNDS) if pixels else (0, 0)


def light_edge_visibility(image: XImage):
    width, height = image.width, image.height
    pixels = image.pixels[:width * height]
    alpha = [pixel >> 24 for pixel in pixels]
    count = visible = 0
    for index, opacity in enumerate(alpha):
        if opacity < 128:
            continue
        x, y = index % width, index // width
        if (x == 0 or x == width - 1 or y == 0 or y == height - 1
                or any(alpha[index + delta] < 128 for delta in (-1, 1, -width, width))):
            count += 1
            visible += visible_on(pixels[index], BACKGROUNDS[0])
    return visible / count if count else 0


def main(path):
    xcursor = library("Xcursor")
    load = binding(xcursor, "XcursorFilenameLoadImages", c.POINTER(XImages), c.c_char_p, c.c_int)
    destroy = binding(xcursor, "XcursorImagesDestroy", None, c.POINTER(XImages))
    config = tomllib.loads((ROOT / "vendor/bibata/config/build.toml").read_text())
    roles = [role["x11_name"] for role in config["cursors"].values() if "x11_name" in role]
    catalog = json.loads((ROOT / "tools/presets.json").read_text())
    presets = [path / entry["id"] for entry in catalog]
    assert presets
    worst = (1, ())
    light_edge = (1, ())
    failures = []
    for preset in presets:
        for role in roles:
            for size in SIZES:
                images = load(bytes(preset / "cursors" / role), size)
                assert images, (preset.name, role, size)
                try:
                    count = images.contents.count
                    for frame in sorted({0, count // 2, count - 1}):
                        image = images.contents.images[frame].contents
                        ratio = min(frame_visibility(image))
                        edge = light_edge_visibility(image)
                        detail = (preset.name, role, size, frame)
                        worst = min(worst, (ratio, detail))
                        light_edge = min(light_edge, (edge, detail))
                        if ratio < 0.15 or edge < 0.20:
                            failures.append((ratio, edge, detail))
                finally:
                    destroy(images)
    print(f"Visibility checked for {len(presets)} presets, {len(roles)} roles, and {len(SIZES)} sizes.")
    print(f"Weakest sampled frame: {worst[0]:.1%} high-contrast pixels across both surfaces ({worst[1]}).")
    print(f"Weakest light-surface edge: {light_edge[0]:.1%} high-contrast pixels ({light_edge[1]}).")
    assert not failures, f"Too few visible pixels in {len(failures)} cases, including {sorted(failures)[:8]}"


if __name__ == "__main__":
    main(Path(sys.argv[1]))
