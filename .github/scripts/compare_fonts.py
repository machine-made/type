# SPDX-License-Identifier: Apache-2.0
"""Reproduce the v0.5.0 comparison against an extracted pre-release tree."""

import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

from fontTools.ttLib import TTFont

root = Path(sys.argv[1])
common = Counter()
hashes = {}
for path in sorted(Path("fonts").glob("*/*/*")):
    family = path.parts[1]
    prev = root / path
    version = "0.200" if family in ("sans", "heddle") else "0.300"
    digest = hashlib.sha256()
    with TTFont(prev, lazy=True) as a, TTFont(path, lazy=True) as b:
        if set(a.reader.keys()) != set(b.reader.keys()):
            raise ValueError(str(path))
        for tag in sorted(a.reader.keys()):
            before, after = a.reader[tag], b.reader[tag]
            if tag == "head":
                before = before[:4] + before[12:]
                after = after[:4] + after[12:]
            if tag in ("CFF ", "name"):
                for codec in ("ascii", "utf-16-be"):
                    before = before.replace(
                        version.encode(codec), "0.500".encode(codec)
                    )
            if before != after:
                raise ValueError(f"{path} table {tag} differs")
            common[tag] += 1
            digest.update(tag.encode("ascii") + len(after).to_bytes(4, "big") + after)
    hashes[path.as_posix()] = digest.hexdigest()
if len(hashes) != 91:
    raise ValueError("Expected 91 fonts")
print(
    json.dumps(
        {
            "base": "b79c3a2f089a5baf797452e6b91324c5d1c30615",
            "version": "0.5.0",
            "comparison": "All OpenType table tags and bytes match after the listed adjustments.",
            "adjustments": [
                "Omit bytes 4 through 11 of head (fontRevision and checkSumAdjustment).",
                "In name and CFF only, replace ASCII and UTF-16BE 0.200 (Sans and Heddle) or 0.300 (Weft and Warp) with 0.500 in the original.",
            ],
            "digest": "SHA-256 over sorted table tags, each followed by the adjusted length as a four-byte big-endian integer and the adjusted table bytes.",
            "tables_compared": sum(common.values()),
            "tables_by_tag": dict(sorted(common.items())),
            "matched_files": hashes,
        },
        indent=2,
    )
)
