# Linux cursor setup

Cursor Studio installs themes under `$XDG_DATA_HOME/icons`, which defaults to
`~/.local/share/icons`. Each theme includes Hyprcursor, XCursor, and scalable SVG.

On Omarchy, **Use next login** writes the cursor theme names to
`$XDG_CONFIG_HOME/uwsm/env-hyprland.d/90-cursor-studio`, with `~/.config` as the
default configuration root. Sign out and back in to apply them. **Clear selection**
removes this file and returns the next session to your existing cursor settings.
The app leaves cursor sizes and compositor configuration alone. A manual
Hyprland, GTK, or application-specific theme setting can take precedence.

The current preset IDs end in `-Contrast`, so they can coexist with an earlier
installation. The exact ID for Neutral is `Omarchy-Neutral-Contrast`.

## Standalone Neutral archive

The standalone build produces the original Neutral palette. It is useful if
you want the cursor set without installing the app.

~~~bash
make package
cd dist
sha256sum -c SHA256SUMS
tar -xzf Omarchy-Neutral-0.1.0.tar.gz
icons="${XDG_DATA_HOME:-$HOME/.local/share}/icons"
mkdir -p "$icons"
test ! -e "$icons/Omarchy-Neutral" && test ! -L "$icons/Omarchy-Neutral" &&
  cp -a Omarchy-Neutral "$icons/"
~~~

Select **Omarchy Neutral** in your desktop settings. For a standalone UWSM
Hyprland setup, set both `HYPRCURSOR_THEME` and `XCURSOR_THEME` to
`Omarchy-Neutral` in your session environment. Choose that same ID in GTK
cursor settings if a GTK app uses a different pointer.
[Hyprland cursor setup](https://wiki.hypr.land/hypr-ecosystem/user/hyprcursor/)
