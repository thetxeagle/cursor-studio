# Attribution

Omarchy Neutral is a recoloring and packaging of **Bibata Modern**, originally designed
by Abdulkaiz Khatri (ful1e5). Its geometry, hotspots, and cursor naming data are
derived from [Bibata Cursor](https://github.com/ful1e5/Bibata_Cursor) through
[rtgiskard's Bibata Cursor port](https://github.com/rtgiskard/bibata_cursor),
commit [8c4c0f5](https://github.com/rtgiskard/bibata_cursor/commit/8c4c0f566562c92ad6a868c07e291cd2cfca12b6).

The retained tree under `vendor/bibata` contains the source artwork, metadata, generator,
and its upstream notices. This distribution changes the palette and XCursor sizes,
and patches the generator to use unique temporary files, check compiler errors,
write explicit image delays, produce reproducible Hyprcursor archives, and add
contrast borders to the Cursor Studio assets. The palette and renderer changes date to 2026-12-10.
On 2026-12-25 Cursor Studio sharpened the left and right pointer tips.
On 2026-12-26 Cursor Studio reshaped both arrows with a deeper curve and rounded wing ends.

Bibata also credits the Wedge Loading Animation, Adwaita, DMZ, and Yaru.
See the [original credits](https://github.com/ful1e5/Bibata_Cursor#credit).
The redistribution here is under GPL-3.0. The port's original GPL-3.0-or-later
notice remains in [its readme](vendor/bibata/readme.adoc). See [LICENSE](LICENSE)
for the full terms.

The Qt app under `app/` uses starter code from the Omarchy desktop app templates.
See [the MIT notice](app/LICENSE-MIT) for the template and the app code. Cursor
assets and their build tools remain under GPL-3.0.
