![type banner](https://raw.githubusercontent.com/machine-made/type/main/assets/readme-banner-v3.jpg)

[![Specimen site](https://github.com/machine-made/type/actions/workflows/site.yml/badge.svg?branch=main)](https://github.com/machine-made/type/actions/workflows/site.yml)
[![Python 3.14](https://img.shields.io/badge/Python-3.14-blue.svg)](mise.toml)
[![Licence](https://img.shields.io/badge/licence-OFL--1.1%20%7C%20Apache--2.0-blue.svg)](LICENSING.md)

`type` builds four open-source typefaces for code, technical writing and
scientific figures. Use **Weft** for code, **Sans** for reading, **Heddle**
for headings and **Warp** for text and equations.

[**Download all fonts**](https://github.com/machine-made/type/releases/download/v0.5.0/machine-made-fonts.zip) ·
[Try the fonts](https://machine-made.github.io/type/) ·
[Install on desktop or web](https://machine-made.github.io/type/download/)

## Download

[**machine-made Fonts v0.5.0**](https://github.com/machine-made/type/releases/tag/v0.5.0)
includes 40 static styles and six variable fonts. The full ZIP contains
all four families, their licences, [installation instructions](INSTALL.md)
and [release notes](RELEASE-NOTES.md). You can also download one family.

| Family ZIP | Variable fonts | Static styles | Formats |
| --- | --- | --- | --- |
| [Weft](https://github.com/machine-made/type/releases/download/v0.5.0/machine-made-weft.zip) | Weight and fragmentation | 9 | TTF, OTF, WOFF2 |
| [Sans](https://github.com/machine-made/type/releases/download/v0.5.0/machine-made-sans.zip) | Upright and italic | 14 | TTF, OTF, WOFF2 |
| [Heddle](https://github.com/machine-made/type/releases/download/v0.5.0/machine-made-heddle.zip) | Weight and width | 11 | TTF, WOFF2 |
| [Warp](https://github.com/machine-made/type/releases/download/v0.5.0/machine-made-warp.zip) | Roman and italic | 6, including Display | TTF, OTF, WOFF2 |

**Desktop.** Unzip the family and install the variable TTF from `variable/`
or, for Warp, `vf/`. If your application only supports fixed styles, choose
the files you need from `ttf/`.

**Web.** Copy the WOFF2 files from `webfonts/` to your site. Warp keeps its
variable WOFF2 files in `vf/`. The [CSS examples](https://machine-made.github.io/type/download/)
use the filenames inside the ZIPs.

**Verify a download** with the
[SHA256SUMS](https://github.com/machine-made/type/releases/download/v0.5.0/SHA256SUMS)
file from the same release. Save it beside your ZIP. These commands use
GNU Coreutils and Git. Run them in a clone with the signed tag and a
trusted signing key to compare the checksums with the signed release.

```sh
sha256sum --check --ignore-missing SHA256SUMS &&
git tag --verify v0.5.0 &&
git for-each-ref --format='%(contents:body)' refs/tags/v0.5.0 | grep -E '^[0-9a-f]{64}  machine-made-' | diff - SHA256SUMS
```

## machine-made Weft

[Try Weft](https://machine-made.github.io/type/weft/)

Weft draws each character on a 12-unit grid. In words such as `swimming`,
the **w** takes some of the space beside the **i**. The columns stay aligned.
[Compare the two settings](proofs/weft/weft-healing-before-after.png) or turn
off contextual alternates (`calt`) in your editor to keep the original forms.

Weight runs from 100 to 900. The fragmentation axis (`FRAG`) runs from
0 to 100. Start at 0 for code. Above 50, strokes break apart.

![Weft at increasing levels of fragmentation](proofs/weft/weft-frag-waterfall.png)

## machine-made Sans

[Try Sans](https://machine-made.github.io/type/sans/)

Sans shares Weft's line metrics, so prose and inline code can sit on the
same line. Both upright and italic range from weight 200 to 800.

The letters **a, j, p, q, r, y** use the straight forms by default. Choose
`ss01` for the original Plus Jakarta Sans forms, `ss02` for sharp forms
or `ss03` for swirls.

![Sans letterforms across the stylistic sets](proofs/sans/sans-stylistic-sets.png)

## machine-made Heddle

[Try Heddle](https://machine-made.github.io/type/heddle/)

Heddle is a display face for headlines, posters and large figures. Adjust
the width from 70 to 140 to fit a heading. The spaces inside the letters
change while the stems keep their thickness. Weight runs from 100 to 900.

![Heddle from compressed to extended](proofs/heddle/heddle-width-ladder.png)

## machine-made Warp

[Try Warp](https://machine-made.github.io/type/warp/)

Warp is a serif family with Greek letters, mathematical symbols and an
OpenType MATH table. The Roman and italic text fonts span weights 300 to
700. For titles, Warp Display comes in Regular and Italic.

![Equations set in Warp](proofs/warp/warp-equations.png)

## How we check the fonts

- The [Weft](proofs/weft/readability.json) and [Warp](proofs/warp/readability.json)
  reports compare OCR results with DejaVu Sans Mono and DejaVu Serif,
  respectively. Use the same Tesseract version when comparing runs.
- The [Sans comparison](proofs/sans/sans-alternates-before-after.png)
  shows the changes from Plus Jakarta Sans.
- The [Heddle proof](proofs/heddle/heddle-sketch-vs-font-charset.png)
  compares the generated characters with the reference drawing.
- The [Warp release report](proofs/warp/release.json) records the checks on
  the variable fonts. See [status and limitations](STATUS.md) for all four families.

## Test and build

Run the following command from the repository root. It tests all four
families and builds the specimen site in `site/_site/`.

```sh
mise run check
```

Install [mise](https://mise.jdx.dev/), [uv](https://docs.astral.sh/uv/),
Python 3.14, Node.js, Bash, Tesseract with English data, libraqm, `zip`,
`sha256sum` and the [GitHub CLI](https://cli.github.com/). The task creates
a separate Python environment for each family and the site.

For the login check, use a GitHub CLI that supports `gh auth status --no-refresh --json hosts`.
We tested this command with version 2.106.0.

With a GitHub login or token, the site reads live data about the three organisations. Without a
login, the check uses [a dated snapshot](site/facts.sample.json) and prints
its date. A failed request with configured credentials stops the check.

### Rebuild a family

The build scripts replace the corresponding files in [fonts/](fonts/).
Use [Fontspector 1.9.0](https://github.com/fonttools/fontspector/releases/tag/fontspector-v1.9.0)
for the font checks. The OCR checks also need the DejaVu reference fonts.
Set `DEJAVU_DIR` to the folder containing the DejaVu TTFs for Weft, Sans
and Heddle if they are outside the default Debian installation path.
For Sans, use the English tessdata_fast model supplied by Ubuntu.

For Weft, Heddle or Warp, start at the repository root in a fresh Python
3.14 environment. Replace `weft` with `heddle` or `warp` as needed.

```sh
cd weft
python -m pip install -e ".[test]"
python -m pytest -q
scripts/build.sh
scripts/check.sh fontspector
python tools/proof.py
```

Run these additional checks from the corresponding family directory.
The Heddle sketch comparison also needs `python -m pip install -e ".[compare]"`
and `python -m playwright install chromium`.

| Family | Command | Purpose |
| --- | --- | --- |
| Weft | `python tools/readability.py --gate` | Compare OCR results with DejaVu Sans Mono |
| Heddle | `python tools/drift.py` | Measure interpolation drift |
| Heddle | `python tools/sketch_compare.py` | Compare with the sketch using Playwright and Chromium |
| Warp | `python tools/fidelity.py --gate` | Compare outlines with the pen model |
| Warp | `python tools/readability.py --gate` | Compare OCR results with DejaVu Serif |

For Sans, follow the [Sans build guide](sans/README.md#how-to-build).
It includes the Python 3.13 environment for OTF hinting and the upstream
revision for comparison tests.

### Build the release

The [version](VERSION) covers all four families. The
[font inventory](proofs/fonts.sha256) records the exact files the site
and downloads use. From the repository root, install the site dependencies
and create all five ZIPs with their checksums.

```sh
python -m pip install -r site/requirements.txt
python release.py build/release
python release.py --verify build/release
```

Sign an annotated `vX.Y.Z` tag on checked main with the five lines of
`SHA256SUMS` in the tag body. Verify the signature locally, then push the
tag with `git push origin refs/tags/vX.Y.Z`, replacing X.Y.Z with the value
in `VERSION`. Wait for the Fonts workflow to pass. It checks each family
on that exact commit, runs any missing or pending builds and compares all five archives
with the signed checksums. Stage those six files
in a draft. Verify the downloaded draft with `python release.py --verify DIRECTORY`
before publishing it as Latest. The site deploys after the published
downloads match the source. Site edits use the current release.
See the [changelog](CHANGELOG.md) for previous versions.

### Build the specimen site

From the repository root, use a GitHub login for live data about the three organisations.

```sh
python -m pip install -r site/requirements.txt
python site/build.py
```

For a local preview without a login, run
`python site/build.py --facts site/facts.sample.json` instead.
[Browser checks](site/shots.py) use Playwright and Chromium.

## Licence and credits

The fonts and glyph tables use the SIL Open Font License 1.1 with the
Reserved Font Name “machine-made”. The remaining generator code and the
site use the [Apache License 2.0](LICENSE).
[Licensing by path](LICENSING.md) covers the glyph tables, sources and proofs.

The Sans family is based on [Plus Jakarta Sans](https://github.com/tokotype/PlusJakartaSans).
See the [Sans credits](sans/README.md#credit) for attribution.

AI agents wrote the generators, tests and site. People set the goals and
review the proofs.
