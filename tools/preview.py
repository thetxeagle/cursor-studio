#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only

"""Render README previews from the cursor theme's shipped SVG frames."""

from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFont


ROLES = [
    ("left_ptr", "Pointer"), ("hand2", "Link"), ("xterm", "Text"),
    ("fleur", "Move"), ("crosshair", "Crosshair"), ("sb_h_double_arrow", "Resize"),
    ("crossed_circle", "Unavailable"), ("left_ptr_watch", "Working"),
]
DETAILS = ROLES + [
    ("grabbing", "Grabbing"), ("hand1", "Hand"), ("question_arrow", "Help"),
    ("copy", "Copy"), ("dnd-link", "Drag link"), ("dnd-copy", "Drag copy"),
    ("sb_v_double_arrow", "Resize vertical"), ("bd_double_arrow", "Resize diagonal"),
    ("right_ptr", "Right pointer"), ("watch", "Busy"),
    ("zoom-in", "Zoom in"), ("zoom-out", "Zoom out"),
]


def font(size, bold=False):
    name = "Liberation Sans:style=Bold" if bold else "Liberation Sans"
    path = subprocess.check_output(["fc-match", "-f", "%{file}", name], text=True)
    return ImageFont.truetype(path, size)


def art(theme, name, size, frame=0):
    cursor = theme / "cursors_scalable" / name
    frames = json.loads((cursor / "metadata.json").read_text())
    path = cursor / frames[frame]["filename"]
    rendered = subprocess.check_output(["rsvg-convert", "-w", str(size), "-h", str(size), str(path)])
    return Image.open(BytesIO(rendered)).convert("RGBA")


def centered(image, cursor, x, y):
    image.alpha_composite(cursor, (x - cursor.width // 2, y - cursor.height // 2))


def heading(image, title, subtitle):
    draw = ImageDraw.Draw(image)
    draw.text((54, 38), title, fill="#F6F7FA", font=font(54, True))
    draw.text((56, 110), subtitle, fill="#BCC7D6", font=font(23))


def overview(theme, output):
    image = Image.new("RGBA", (1280, 568), "#121721")
    heading(image, "Omarchy Neutral", "A Bibata Modern cursor set for light and dark desktops")
    draw = ImageDraw.Draw(image)
    icons = [art(theme, name, 88) for name, _ in ROLES]
    for y, background, text_color, caption in (
        (165, "#EEF0F4", "#283244", "LIGHT BACKGROUND"),
        (356, "#29313E", "#E7ECF4", "DARK BACKGROUND"),
    ):
        draw.rounded_rectangle((54, y, 1226, y + 166), radius=18, fill=background)
        draw.text((75, y + 14), caption, fill=text_color, font=font(13, True))
        for index, ((_, label), cursor) in enumerate(zip(ROLES, icons)):
            x = 132 + index * 143
            centered(image, cursor, x, y + 84)
            draw.text((x, y + 141), label, anchor="mm", fill=text_color, font=font(17))
    image.convert("RGB").save(output / "overview.png", optimize=True)


def role_grid(theme, output):
    image = Image.new("RGBA", (1280, 790), "#121721")
    heading(image, "Cursor roles", "Enlarged samples rendered from the shipped artwork")
    draw = ImageDraw.Draw(image)
    for index, (name, label) in enumerate(DETAILS):
        column, row = index % 5, index // 5
        left, top = 54 + 236 * column, 166 + 144 * row
        bg = "#283342" if (column + row) % 2 else "#E4E8EF"
        fg = "#F1F4FA" if (column + row) % 2 else "#283244"
        draw.rounded_rectangle((left, top, left + 224, top + 132), radius=14, fill=bg)
        centered(image, art(theme, name, 78), left + 112, top + 53)
        draw.text((left + 112, top + 107), label, anchor="mm", fill=fg, font=font(18))
    image.convert("RGB").save(output / "roles.png", optimize=True)


def animation(theme, output):
    names = ("watch", "left_ptr_watch")
    info = [
        json.loads((theme / "cursors_scalable" / name / "metadata.json").read_text())
        for name in names
    ]
    background = Image.new("RGBA", (600, 260), "#121721")
    draw = ImageDraw.Draw(background)
    draw.text((29, 24), "Busy and working", fill="#F6F7FA", font=font(30, True))
    for x, label in ((29, "Busy"), (312, "Working")):
        draw.rounded_rectangle((x, 77, x + 259, 230), radius=14, fill="#2C3644")
        draw.text((x + 129, 207), label, anchor="mm", fill="#F6F7FA", font=font(19))
    frames = []
    for index in range(max(map(len, info))):
        current = background.copy()
        for x, name, metadata in zip((159, 441), names, info):
            centered(current, art(theme, name, 104, index % len(metadata)), x, 142)
        frames.append(current.convert("RGB"))
    frames[0].save(
        output / "animation.gif", save_all=True, append_images=frames[1:],
        duration=[frame["delay"] for frame in max(info, key=len)], loop=0, optimize=True,
    )


def main():
    theme, output = map(Path, sys.argv[1:])
    output.mkdir(parents=True, exist_ok=True)
    overview(theme, output)
    role_grid(theme, output)
    animation(theme, output)


if __name__ == "__main__":
    main()
