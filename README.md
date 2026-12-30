![type banner](https://raw.githubusercontent.com/machine-made/type/main/assets/readme-banner-v3.jpg)

[![License](https://img.shields.io/badge/license-OFL--1.1%20(fonts%20and%20glyph%20tables)%20%7C%20Apache--2.0%20(other%20code)-blue.svg)](LICENSING.md)

`type` holds four typefaces made by code, free under the SIL Open Font License.

- **machine-made Weft**: a grid-built monospace. Variable font with a
  weight axis (`wght` 100 to 900) and a fragmentation axis (`FRAG` 0
  to 100, from clean text to broken marks). Every shape comes from a
  table of centre-line strokes.
- **machine-made Sans**: a reading sans with the same line metrics as
  Weft. Upright and italic, variable weight (`wght` 200 to 800).
  machine-made Sans is based on Plus Jakarta Sans by Gumpita Rahayu,
  Tokotype.
- **machine-made Heddle**: a Swiss display grotesk for posters,
  headlines and big figures. Variable font with a weight axis (`wght`
  100 to 900) and a width axis (`wdth` 70 to 140, Compressed to
  Extended). Every letter is built from four parts (rect, superellipse
  ring, parallelogram, V) and level cuts.
- **machine-made Warp**: a Modern serif for science, drawn by a pen
  model: a level nib sweeps a few centre-lines per letter. Regular,
  Italic, Bold and Bold Italic for text, and **machine-made Warp
  Display** (Regular, Italic) for titles. Full basic Greek, maths
  symbols, small capitals, old-style and lining figures.

Specimen site: <https://machine-made.github.io/type/>

## Download

| Family | Release | Contents |
| --- | --- | --- |
| machine-made Weft 0.3 | [weft-v0.3.0](https://github.com/machine-made/type/releases/tag/weft-v0.3.0) | Variable TTF and WOFF2, 9 static TTF and 9 static OTF (Thin, ExtraLight, Light, Regular, Medium, SemiBold, Bold, ExtraBold, Black) in the zip, 2 static WOFF2 (Bold, Regular), zip, checksums, readability report |
| machine-made Sans 0.2 | [sans-v0.2.0](https://github.com/machine-made/type/releases/tag/sans-v0.2.0) | 2 variable TTF and WOFF2, 14 static TTF and 14 static OTF (hinted) in the zip, zip, checksums |
| machine-made Heddle 0.2 | [heddle-v0.2.0](https://github.com/machine-made/type/releases/tag/heddle-v0.2.0) | Variable TTF and WOFF2, 11 static TTF (Thin, ExtraLight, Light, Regular, Medium, SemiBold, Bold, ExtraBold, Black, CompressedBold, ExtendedBold) in the zip, 2 static WOFF2 (Bold, Regular), zip, checksums |
| machine-made Warp 0.3 | [warp-v0.3.0](https://github.com/machine-made/type/releases/tag/warp-v0.3.0) | 6 static TTF and 6 static OTF (text and Display) in the zip, 6 static WOFF2, 2 variable TTF and WOFF2 (weights 300 to 700), zip, checksums, readability report |

The same files are in this repository in `fonts/weft/`,
`fonts/sans/`, `fonts/heddle/` and `fonts/warp/`. Each release has build provenance attestations: check a
file with `gh attestation verify FILE --repo machine-made/type`.

## machine-made Weft

![Weft FRAG waterfall](proofs/weft/weft-frag-waterfall.png)

Weft 0.3 adjusts adjacent wide and narrow letters while keeping text
columns aligned. [Compare the forms](proofs/weft/weft-healing-before-after.png)
or disable contextual alternates (`calt`) to keep the original forms.

Use FRAG 0 to 15 for body text and 16 to 50 for headings. Above 50,
pieces drift and drop out. The [OCR report](proofs/weft/readability.json)
compares Weft with DejaVu Sans Mono at FRAG 0, 8 and 15.
See the [release notes](weft/RELEASE-NOTES-0.3.md).

## machine-made Sans

![Sans stylistic sets](proofs/sans/sans-stylistic-sets.png)

Straight (Lurus) forms of a, j, p, q, r, y are the defaults. Stylistic
set ss02 gives the sharp (Lancip) forms, ss01 the original Plus
Jakarta Sans forms, ss03 the swirl (Lingkar) forms. Details:
`sans/README.md` and `sans/RELEASE-NOTES-0.2.md`.

## machine-made Heddle

![Heddle width ladder](proofs/heddle/heddle-width-ladder.png)

Width changes the counters, not the stems. The 70 characters of the
approved sketch match the sketch engine at every corner of the
designspace (`proofs/heddle/heddle-sketch-vs-font-charset.png`).
Details: `heddle/RELEASE-NOTES-0.2.md`.

## machine-made Warp

![Warp equations](proofs/warp/warp-equations.png)

Every letter is a few centre-lines with a pressure per node, swept by
one level nib; the vertical stress, hairlines, serifs and teardrops
come out of the pen. The font matches the approved sketch engine
(`proofs/warp/warp-sketch-vs-font-regular.png`), every glyph matches
its pen sweep (`proofs/warp/fidelity.json`), and an OCR gate compares
it with DejaVu Serif (`proofs/warp/readability.json`). Warp 0.2 made it a
maths font: an OpenType MATH table in all six fonts, plus Central
European coverage. Warp 0.3 adds Roman and Italic variable fonts
(weights 300 to 700) as TTF and WOFF2; the six static styles remain.
Details: `warp/RELEASE-NOTES-0.3.md`.

## How to check

Run the generator tests of all four families and the specimen site build
from the repository root with [mise](https://mise.jdx.dev/) and
[uv](https://docs.astral.sh/uv/):

```sh
mise run check
```

The task creates a Python 3.14 virtual environment per family and for
the site, runs the `pytest` suite of Weft, Sans, Heddle and Warp, and
builds `site/_site/`. Needs Python 3.14, Node.js, `tesseract` (English
data), `libraqm`, `bash`, `zip`, `sha256sum` (the Warp release tests) and `gh` signed in to GitHub (or `GH_TOKEN`).

## How to build

Needs Python 3.14 and, for the checks, the
[Fontspector](https://github.com/fonttools/fontspector) 1.9.0 binary.
All builds are byte-reproducible: a build on the committed sources
gives the committed fonts.

Weft (from `weft/`):

```sh
cd weft
python -m pip install -e ".[test]"
python -m pytest -q             # generator tests
scripts/build.sh                # fonts/weft/{variable,ttf,otf,webfonts}
scripts/check.sh fontspector    # Fontspector, universal profile
python tools/readability.py --gate   # OCR gate (needs tesseract-ocr, fonts-dejavu-core)
python tools/proof.py           # proofs/weft/
```

Sans (from the repository root):

```sh
python -m pip install -r sans/requirements.txt
# OTF hinting also needs otfautohint (afdko, Python 3.13): see sans/README.md
sans/scripts/build.sh                    # fonts/sans/{variable,ttf,otf,webfonts}
sans/scripts/check.sh fontspector        # Fontspector and varLib.interpolatable
git clone https://github.com/tokotype/PlusJakartaSans /tmp/pjs
git -C /tmp/pjs checkout 18d1cd2f7ea10481919d2f05c1f7064b7307fc26
SANS_UPSTREAM=/tmp/pjs python -m pytest -q sans/tests
python sans/scripts/proof.py --upstream /tmp/pjs/fonts --weft fonts/weft/ttf/MachineMadeWeft-Regular.ttf
```

Heddle (from `heddle/`):

```sh
cd heddle
python -m pip install -e ".[test]"
python -m pytest -q             # generator tests (one needs node)
scripts/build.sh                # fonts/heddle/{variable,ttf,webfonts}
scripts/check.sh fontspector    # Fontspector, universal profile
python tools/proof.py           # proofs/heddle/
python tools/drift.py           # proofs/heddle/drift.json
python tools/sketch_compare.py  # sketch engine vs font (needs Playwright and Chromium)
```

Warp (from `warp/`):

```sh
cd warp
python -m pip install -e ".[test]"
python -m pytest -q             # generator tests (some need node)
scripts/build.sh                # fonts/warp/{ttf,otf,webfonts}
scripts/check.sh fontspector    # Fontspector, universal profile
python tools/fidelity.py --gate     # outlines against the pen sweep
python tools/readability.py --gate  # OCR gate (needs tesseract-ocr, fonts-dejavu-core)
python tools/proof.py           # proofs/warp/ (needs node)
```

Site (from the repository root):

```sh
python -m pip install -r site/requirements.txt
python site/build.py            # site/_site/; reads the newest releases through gh (set GH_TOKEN)
uv run --with playwright==1.65.1 playwright install chromium          # once, or pass --chrome PATH
uv run --with playwright==1.65.1 python3 site/shots.py --axe axe.min.js   # browser check, by hand
```

The home page and the 404 page follow the design system of the four
machine-made sites. `site/assets/system.css` is copied unchanged from
machine-made/machine-made.github.io; its first line names the commit.

## Repository layout

| Path | Content |
| --- | --- |
| `weft/` | Weft generator (`loom/`), tools, tests, brief, notes, `OFL.txt` |
| `sans/` | Sans sources (fork of Plus Jakarta Sans), scripts, tests, upstream credits, notes, `OFL.txt` |
| `heddle/` | Heddle generator (`loom/`), tools, tests, sketch reference, brief, notes, `OFL.txt` |
| `warp/` | Warp generator (`loom/`), tools, tests, sketch reference, brief, notes, `OFL.txt` |
| `site/` | Specimen site generator, pages and assets |
| `fonts/weft/`, `fonts/sans/`, `fonts/heddle/`, `fonts/warp/` | Committed build outputs: `variable/`, `ttf/`, `otf/` (Weft, Sans, Warp), `webfonts/` |
| `proofs/weft/`, `proofs/sans/`, `proofs/heddle/`, `proofs/warp/` | Proof sheets, the Weft and Warp readability reports, the Heddle and Warp sketch comparisons, the Heddle drift report, the Warp fidelity report |
| `.github/workflows/` | `weft.yml`, `sans.yml`, `heddle.yml`, `warp.yml` (checks), `site.yml` (Pages deploy), `release.yml` (releases on tags) |

## Licence

- **Fonts**: SIL Open Font License 1.1 with the Reserved Font Name
  "machine-made". Weft: `weft/OFL.txt`. Sans: `sans/OFL.txt`, which
  also keeps the Plus Jakarta Sans copyright line. Heddle:
  `heddle/OFL.txt`. Warp: `warp/OFL.txt`.
- **Code** (generators, scripts, tests, CI, site): Apache-2.0, see
  `LICENSE`.

`LICENSING.md` lists which licence covers which path.

machine-made Sans is based on Plus Jakarta Sans by Gumpita Rahayu,
Tokotype (<https://github.com/tokotype/PlusJakartaSans>).

## Made by agents

AI agents wrote the generators, the fonts, the tests, the CI and the
site. People set the goals and review the proofs. See `STATUS.md`.
