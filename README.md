# Cursor Studio

Build and preview Bibata Modern cursors for Omarchy and other Linux desktops.

[Install](#install) · [Gallery](#gallery) · [Contribute](CONTRIBUTING.md) · [Changelog](CHANGELOG.md)

![Cursor Studio showing its palette library and cursor previews on light and dark backgrounds](docs/media/studio-palettes.png)

- Browse ready-made palettes, including the Obsidian colorways.
- Make your own palette with hex values, sliders, or swatches from the active Omarchy theme.
- Install Hyprcursor, XCursor, and scalable SVG together. On Omarchy, choose when the change takes effect.

## Install

On Arch or Omarchy, build and install to your user account:

~~~bash
sudo pacman -S --needed base-devel cmake python qt6-base qt6-declarative qt6-svg \
  qt6-wayland librsvg xorg-xcursorgen libxcursor hyprcursor
cmake -S app -B app/build -DCMAKE_BUILD_TYPE=Release
cmake --build app/build --parallel 4
cmake --install app/build --prefix "$HOME/.local"
~~~

Open **Cursor Studio** from your app launcher.

**Upgrading to 0.4.2** · Existing theme folders keep their artwork. To try the new arrows
with your current colors, open **Custom builder**, enter the palette colors and choose
a new name. Select **Build and install**, then choose the new theme for your next login.

1. Choose a preset and select **Install preset**, or use **Custom builder** and select **Build and install**.
2. On Omarchy, select **Use next login**. On other desktops, select the installed theme in your cursor settings.
3. Sign in again to try the new cursor. **Clear selection** removes Cursor Studio’s next-login choice.

Hyprland and XCursor get the same theme name. Cursor sizes stay as configured. GTK and apps with their own cursor preferences may need a separate selection. [Hyprland cursor documentation](https://wiki.hypr.land/hypr-ecosystem/user/hyprcursor/)

See [Linux cursor setup](docs/cursor-setup.md) for user paths, rollback, and a standalone cursor archive.

## Gallery

| [Theme swatches](docs/media/studio-theme-colors.png) | [Custom builder](docs/media/studio-builder.png) |
| --- | --- |
| ![Theme swatches for editing the cursor accent](docs/media/studio-theme-colors.png) | ![Cursor builder with outline, fill, and accent fields](docs/media/studio-builder.png) |

[Compare the presets at 48 px on both backgrounds](docs/media/preset-contrast.png)

[Cursor role sheet](docs/media/roles.png) · [Working and busy animation](docs/media/animation.gif)

## Contribute

New palettes are a one-file contribution. Compatibility fixes, translations, and clearer docs are welcome too. See [Contributing](CONTRIBUTING.md) and [Validation](docs/validation.md).

Cursor artwork and its build tools use [GPL-3.0](LICENSE). The Qt app uses [MIT](app/LICENSE-MIT). See [Attribution](NOTICE.md) for Bibata Modern and other upstream work.
