# Contribute to Cursor Studio

Palette ideas, compatibility fixes, translations, and documentation improvements
are welcome. If you have a palette idea and do not build code, open an issue
with its name, three hex colors, and a description of what you want it to look like.

## Add a palette

1. Fork the repository and create a branch for one palette.
2. Add an entry to [the preset catalog](tools/presets.json). Use a unique name
   and an ID in the form `Omarchy-YourPalette-Contrast`. Keep existing IDs stable.
3. [Build the app](README.md#install). Open the new palette and capture its
   light and dark previews. Check the pointer, link, text, resize, and working roles.
4. Run `ctest --test-dir app/build --output-on-failure`. Open a pull request
   with your screenshots, test results, and a link to any palette inspiration.

For example, a blue-green palette can start with these values:

~~~json
{
  "id": "Omarchy-Juniper-Contrast",
  "name": "Juniper",
  "outline": "#B4E9D0",
  "fill": "#102721",
  "accent": "#62C4A0"
}
~~~

The build generates all three cursor formats from the catalog. Include your
source colors and previews in the PR. Generated cursor packages stay in the
release assets.

## Report a bug or change code

Include the Cursor Studio version, desktop or compositor, cursor size, steps to
reproduce, and the expected result. Screenshots and concise logs are helpful.
Remove personal details before uploading captures.

For a fix, keep the pull request focused, run the tests, and explain any change
to install or next-login behavior. Use contribution materials that can be
redistributed under the license for the relevant part of the project.
[License and attribution](README.md#contribute)
