# SPDX-License-Identifier: Apache-2.0
"""Check the release links in the built HTML, including the no-script path."""

import json
import re
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import home
from home import ROOT, SITE, fonts


class DownloadTests(unittest.TestCase):
    def test_public_downloads(self) -> None:
        base = SITE / "_site"
        urls = {k: fonts.DOWNLOAD + name for k, name in fonts.ARCHIVES.items()}
        sums = fonts.DOWNLOAD + "SHA256SUMS"
        for name, keys in {
            "index.html": ("fonts",),
            "download/index.html": tuple(urls),
            **{f"{f}/index.html": (f, "fonts") for f in fonts.FAMILIES},
        }.items():
            with self.subTest(page=name):
                text = (base / name).read_text()
                links = re.findall(r'href="([^"]+/releases/download/[^"]+)"', text)
                expected = [urls[k] for k in keys]
                if name == "download/index.html":
                    expected.insert(1, sums)
                self.assertEqual(links, expected)
                self.assertIn("Download all fonts", text)
                self.assertNotIn("site-v", text)
                visible = home.visible_text(text)
                self.assertEqual(visible.count(fonts.VERSION), 1)
                self.assertNotRegex(visible, r"version \d+\.\d{3}")
        readme = (ROOT / "README.md").read_text()
        for url in [*urls.values(), sums, fonts.RELEASE_URL]:
            self.assertIn(f"({url})", readme)

    def test_package_inventory(self) -> None:
        home_text = home.visible_text((SITE / "_site/index.html").read_text())
        for fam, paths in fonts.inventory().items():
            names = [p.name for p in paths]
            statics = [p for p in paths if p.parent.name == "ttf"]
            self.assertEqual(len(home.statics(names)), len(statics))
            self.assertIn(f"{len(statics)} static styles", home_text)
            for path in paths:
                if path.suffix == ".woff2":
                    served = SITE / "_site/fonts" / fam / path.name
                    self.assertEqual(served.read_bytes(), path.read_bytes())

    def test_css_examples_match_webfonts(self) -> None:
        html = (SITE / "_site/download/index.html").read_text()
        for family in fonts.FAMILIES:
            block = html.split(f'id="css-{family}"><code>', 1)[1].split("</code>", 1)[0]
            names = re.findall(r'url\("/fonts/([^"]+)"\)', block)
            self.assertTrue(names)
            if family == "warp":
                self.assertIn("MachineMadeWarpDisplay-Italic.woff2", names)
            for name in names:
                self.assertTrue((SITE / "_site/fonts" / family / name).is_file(), name)

    def test_reject_stale_site_release(self) -> None:
        facts = json.loads((SITE / "facts.sample.json").read_text())
        facts["houses"]["machine-made"]["newest"] = [
            "2026-12-31",
            "type",
            "site-v0.4.2",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "facts.json"
            path.write_text(json.dumps(facts))
            with self.assertRaisesRegex(home.BuildError, "stale"):
                home.load_facts(path)

    def test_reject_wrong_font_revision(self) -> None:
        font = ROOT / "fonts/weft/ttf/MachineMadeWeft-Regular.ttf"
        with (
            patch.object(fonts, "VERSION", "1.0.0"),
            self.assertRaisesRegex(ValueError, "revision"),
        ):
            fonts.check_version(font)


if __name__ == "__main__":
    unittest.main()
