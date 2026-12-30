# Type releases

| Family | Version | Variable axes |
| --- | --- | --- |
| [Weft](weft/STATUS.md) | 0.3.0 | Weight, fragmentation |
| [Sans](sans/STATUS.md) | 0.2.0 | Weight |
| [Heddle](heddle/STATUS.md) | 0.2.0 | Weight, width |
| [Warp](warp/STATUS.md) | 0.3.0 | Weight |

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
  eight accepted side-bearing warnings.
- Weft and Sans share line metrics. Tall accents can touch adjacent lines
  with tight line spacing.
- Fontspector runs offline. Checks that require network access are skipped.
- For previous results and known limitations, see each family's status page
  above and the [changelog](CHANGELOG.md).
