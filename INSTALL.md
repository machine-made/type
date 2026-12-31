# Install machine-made Fonts

Unzip the download. In the full package, open the folder for each family
you want to install. Each folder includes its own SIL Open Font License.

## On your computer

Choose the variable TTF files in `variable/` or `vf/` for Warp. They cover
the full range of weights. Install both upright and italic where available.
Warp Display comes separately in `ttf/`.

For applications that need fixed styles, choose the individual files in
`ttf/` or `otf/`. Avoid installing two formats of the same style.

- On macOS, open the files in Font Book and select Install.
- On Windows, select the files, right-click and choose Install.
- On Linux, copy the files to `~/.local/share/fonts/` and run `fc-cache`.

## On the web

Use WOFF2 files from `webfonts/`. Warp keeps its variable WOFF2 files in
`vf/`. See the [CSS examples](https://machine-made.github.io/type/download/).

## Verify the files

In a family folder, run `sha256sum --check SHA256SUMS` to verify every font.
