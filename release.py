# SPDX-License-Identifier: Apache-2.0
"""Validate the font inventory shared by the site and the release archives."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import struct
import zipfile
from pathlib import Path

from fontTools.ttLib import TTFont

ROOT = Path(__file__).resolve().parent
VERSION = (ROOT / "VERSION").read_text().strip()
if not re.fullmatch(r"(0|[1-9]\d*)\.([0-9])\.(0|[1-9]\d?)", VERSION):
    raise ValueError("VERSION must fit the OpenType major.minor-patch revision")
TAG = f"v{VERSION}"
FAMILIES = ("weft", "sans", "heddle", "warp")
ARCHIVES = {k: f"machine-made-{k}.zip" for k in ("fonts", *FAMILIES)}
RELEASE_URL = f"https://github.com/machine-made/type/releases/tag/{TAG}"
DOWNLOAD = f"https://github.com/machine-made/type/releases/download/{TAG}/"


def check_version(path: Path) -> None:
    major, minor, patch = map(int, VERSION.split("."))
    revision = f"{major}.{minor * 100 + patch:03d}"
    with TTFont(path, lazy=True) as font:
        # fontRevision is a 16.16 fixed-point number at byte 4 of head.
        raw = struct.unpack_from(">i", font.getTableData("head"), 4)[0]
        if raw != round(float(revision) * 65536):
            raise ValueError(f"Wrong font revision in {path}")
        for index, prefix in ((3, revision + ";"), (5, "Version " + revision)):
            names = [n.toUnicode() for n in font["name"].names if n.nameID == index]
            if not names or any(
                not name.startswith(prefix)
                if index == 3
                else name.split(";", 1)[0] != prefix
                for name in names
            ):
                raise ValueError(f"Wrong name ID {index} in {path}")


def check_warp() -> None:
    """Compare the rebuilt variable fonts with both sets of Warp proofs."""
    ladder = json.loads((ROOT / "proofs/warp/ladder.json").read_text())
    release = json.loads((ROOT / "proofs/warp/release.json").read_text())
    for slope, suffix in (("Roman", ""), ("Italic", "-Italic")):
        measured = release["styles"][slope]
        pinned = ladder["styles"][slope]
        for extension, section in (("ttf", "variable_fonts"), ("woff2", "web_fonts")):
            path = ROOT / f"fonts/warp/vf/MachineMadeWarp{suffix}[wght].{extension}"
            expected = release[section][path.name]
            if (
                path.stat().st_size != expected["size_bytes"]
                or hashlib.sha256(path.read_bytes()).hexdigest() != expected["sha256"]
            ):
                raise ValueError(f"{path} differs from the release proof")
        ttf = release["variable_fonts"][f"MachineMadeWarp{suffix}[wght].ttf"]
        if (
            measured["file_size_bytes"] != ttf["size_bytes"]
            or measured["file_size_bytes"] != pinned["file_size_bytes"]
            or measured["source_outline_hashes_sha256"]
            != pinned["source_outline_hashes_sha256"]
            or not measured["numerical_passed"]
        ):
            raise ValueError(f"Warp {slope} differs from the inspected ladder")


def inventory() -> dict[str, list[Path]]:
    paths = {
        fam: sorted(p for p in (ROOT / "fonts" / fam).rglob("*") if p.is_file())
        for fam in FAMILIES
    }
    expected = (ROOT / "proofs/fonts.sha256").read_text().splitlines()
    actual = []
    for family, files in paths.items():
        if not files:
            raise ValueError(f"Missing fonts for {family}")
        for p in files:
            if p.suffix not in {".ttf", ".otf", ".woff2"} or p.is_symlink():
                raise ValueError(f"Unexpected font file {p}")
            actual.append(
                f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(ROOT).as_posix()}"
            )
    if sorted(actual) != sorted(expected):
        raise ValueError("Font files differ from proofs/fonts.sha256")
    check_warp()
    for files in paths.values():
        for path in files:
            check_version(path)
    return paths


def checksums(files: dict[str, bytes]) -> bytes:
    return "".join(
        f"{hashlib.sha256(data).hexdigest()}  {name}\n"
        for name, data in sorted(files.items())
    ).encode()


def archive(path: Path, files: dict[str, bytes]) -> None:
    with zipfile.ZipFile(path, "w") as z:
        for name, payload in sorted(files.items()):
            entry = zipfile.ZipInfo(f"{path.stem}/{name}")  # Fixed timestamp.
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            # Store entries so compression library versions cannot change the signed hashes.
            z.writestr(entry, payload)


def contents() -> dict[str, dict[str, bytes]]:
    paths = inventory()
    docs = {
        doc: (ROOT / doc).read_bytes() for doc in ("INSTALL.md", "RELEASE-NOTES.md")
    }
    if not docs["INSTALL.md"].strip():
        raise ValueError("Installation instructions are empty")
    if (
        docs["RELEASE-NOTES.md"].decode().partition("\n")[0]
        != f"# machine-made Fonts {TAG}"
    ):
        raise ValueError("Release notes do not match the release version")
    packages = {}
    combined = dict(docs)
    for family, fonts in paths.items():
        files = {
            p.relative_to(ROOT / "fonts" / family).as_posix(): p.read_bytes()
            for p in fonts
        }
        files["SHA256SUMS"] = checksums(files)
        files["OFL.txt"] = (ROOT / family / "OFL.txt").read_bytes()
        files["readability.json"] = (
            ROOT / "proofs" / family / "readability.json"
        ).read_bytes()
        if json.loads(files["readability.json"])["gate"]["pass"] is not True:
            raise ValueError(f"Readability failed for {family}")
        if family == "warp":
            files["release.json"] = (ROOT / "proofs/warp/release.json").read_bytes()
        if not all(files.values()):
            raise ValueError(f"Empty file in {family}")
        combined.update({f"{family}/{name}": data for name, data in files.items()})
        packages[family] = files | docs
    packages["fonts"] = combined
    return packages


def package(out: Path) -> None:
    packages = contents()
    out.mkdir(parents=True, exist_ok=True)
    for family, files in packages.items():
        archive(out / ARCHIVES[family], files)
    payloads = {name: (out / name).read_bytes() for name in ARCHIVES.values()}
    (out / "SHA256SUMS").write_bytes(checksums(payloads))


def verify(out: Path) -> None:
    """Verify downloaded ZIPs without extracting untrusted paths."""
    names = set(ARCHIVES.values())
    if {p.name for p in out.iterdir()} != names | {"SHA256SUMS"}:
        raise ValueError("Missing or unexpected release assets")
    payloads = {name: (out / name).read_bytes() for name in names}
    if checksums(payloads) != (out / "SHA256SUMS").read_bytes():
        raise ValueError("Release checksum mismatch")
    for family, files in contents().items():
        path = out / ARCHIVES[family]
        with zipfile.ZipFile(path) as z:
            if sorted(z.namelist()) != sorted(f"{path.stem}/{key}" for key in files):
                raise ValueError(f"Wrong file inventory in {path.name}")
            for key, data in files.items():
                entry = z.getinfo(f"{path.stem}/{key}")
                if entry.file_size != len(data) or z.read(entry) != data:
                    raise ValueError(f"Wrong contents for {entry.filename}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    parser.add_argument("--tag", choices=[TAG], default=TAG)
    parser.add_argument(
        "--verify",
        action="store_true",
        help="check downloaded assets against the checkout",
    )
    args = parser.parse_args()
    try:
        if args.verify:
            verify(args.out)
        else:
            package(args.out)
            verify(args.out)
    except (ValueError, KeyError, OSError) as exc:
        parser.error(str(exc))
