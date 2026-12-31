# machine-made Fonts v0.5.0

| Family | Static styles | Variable axes |
| --- | --- | --- |
| [Weft](weft/STATUS.md) | 9 | Weight, fragmentation |
| [Sans](sans/STATUS.md) | 14 | Weight |
| [Heddle](heddle/STATUS.md) | 11 | Weight, width |
| [Warp](warp/STATUS.md) | 6 | Weight |

The [release](RELEASE-NOTES.md) includes 91 files in TTF, OTF and WOFF2 formats.
The [specimen site](https://machine-made.github.io/type/) shows the four
families. See the [download table](README.md#download) for release links.
Run `mise run check` for family tests and the site build. The release
workflow also rebuilds the fonts and compares them with the committed files.

## Checks and limitations

- Tesseract versions can change the OCR results. Compare fonts with the same
  engine and reference font. The [Weft report](proofs/weft/readability.json)
  records both.
- Warp has a weight axis. Display remains a separate family. The
  [inspection record](proofs/warp/accepted_findings.json) explains the
  eight accepted Fontspector findings.
- Weft and Sans share line metrics. Tall accents can touch adjacent lines
  with tight line spacing.
- Fontspector runs offline and skips checks that require network access.
- For previous results and known limitations, see each family's status page
  above and the [changelog](CHANGELOG.md).
