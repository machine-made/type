# SPDX-License-Identifier: Apache-2.0
"""Exercise the release archive and reject missing or altered variable fonts."""

from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path
from typing import TYPE_CHECKING

import pytest

if TYPE_CHECKING:
    from vf_ladder import Record

ROOT = Path(__file__).resolve().parents[2]


def package(root: Path, out: Path) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [
            sys.executable,
            str(root / "release.py"),
            str(out),
        ],
        cwd=root,
        check=False,
        capture_output=True,
        text=True,
    )


@pytest.fixture(scope="module")
def readability_report(tmp_path_factory: pytest.TempPathFactory) -> Path:
    report = tmp_path_factory.mktemp("ocr") / "readability.json"
    subprocess.run(
        [
            sys.executable,
            str(ROOT / "warp/tools/readability.py"),
            "--gate",
            "--out",
            str(report),
        ],
        cwd=ROOT,
        check=True,
        capture_output=True,
        text=True,
    )
    return report


def test_release_archive(tmp_path: Path, readability_report: Path) -> None:
    out = tmp_path / "release"
    out.mkdir()
    result = package(ROOT, out)
    assert result.returncode == 0, result.stderr
    with zipfile.ZipFile(out / "machine-made-warp.zip") as archive:
        archive.extractall(tmp_path / "unpacked")
    folder = tmp_path / "unpacked/machine-made-warp"
    expected = {
        p.relative_to(ROOT / "fonts/warp").as_posix()
        for p in (ROOT / "fonts/warp").rglob("*")
        if p.suffix in {".ttf", ".otf", ".woff2"}
    }
    assert len(expected) == 22
    sums = dict(
        line.split("  ", 1)[::-1]
        for line in (folder / "SHA256SUMS").read_text().splitlines()
    )
    assert set(sums) == expected
    for name, digest in sums.items():
        assert hashlib.sha256((folder / name).read_bytes()).hexdigest() == digest
        assert (folder / name).read_bytes() == (ROOT / "fonts/warp" / name).read_bytes()
    archived = (folder / "readability.json").read_bytes()
    assert archived == (ROOT / "proofs/warp/readability.json").read_bytes()
    shipped = json.loads(archived)
    measured = json.loads(readability_report.read_text())
    assert shipped["gate"]["pass"] and measured["gate"]["pass"]
    for key in ("paragraph", "sizes_px", "upscale"):
        assert shipped[key] == measured[key]
    # Different Tesseract builds or language models can change the error rate.
    for report in (shipped, measured):
        checks = {item["style"]: item for item in report["gate"]["checks"]}
        for style in ("Regular", "Italic"):
            assert report["warp"][style]["cer_mean"] == checks[style]["cer"]
            assert checks[style]["cer"] <= checks[style]["limit"]
    for name in ("OFL.txt", "RELEASE-NOTES.md", "INSTALL.md", "readability.json"):
        assert (folder / name).is_file()
    pins = json.loads((ROOT / "proofs/warp/release.json").read_text())
    for name, row in pins["variable_fonts"].items():
        assert sums[f"vf/{name}"] == row["sha256"]
    assert {f.name for f in out.iterdir()} == {
        f"machine-made-{name}.zip"
        for name in ("fonts", "weft", "heddle", "warp", "sans")
    } | {"SHA256SUMS"}
    with zipfile.ZipFile(out / "machine-made-fonts.zip") as combined:
        for family in ("weft", "heddle", "warp", "sans"):
            with zipfile.ZipFile(out / f"machine-made-{family}.zip") as separate:
                for name in separate.namelist():
                    rel = name.split("/", 1)[1]
                    if rel not in {"INSTALL.md", "RELEASE-NOTES.md"}:
                        rel = f"{family}/{rel}"
                    assert separate.read(name) == combined.read(
                        f"machine-made-fonts/{rel}"
                    )
        assert (
            sum(
                name.endswith((".woff2", ".otf", ".ttf"))
                for name in combined.namelist()
            )
            == 91
        )
        assert sum(name.endswith("OFL.txt") for name in combined.namelist()) == 4
    first_build = {p.name: p.read_bytes() for p in out.iterdir()}
    assert package(ROOT, out).returncode == 0  # Repeat in the same output folder.
    assert {p.name: p.read_bytes() for p in out.iterdir()} == first_build
    subprocess.run(
        ["sha256sum", "-c", "SHA256SUMS"],
        cwd=out,
        check=True,
        capture_output=True,
        text=True,
    )

    (out / "machine-made-weft.zip").write_bytes(first_build["machine-made-sans.zip"])
    verify = subprocess.run(
        [sys.executable, str(ROOT / "release.py"), "--verify", str(out)],
        capture_output=True,
        check=False,
        text=True,
    )
    assert verify.returncode != 0
    assert "Release checksum mismatch" in verify.stderr


@pytest.mark.parametrize("damage", ["missing", "hash", "web", "ladder"])
def test_release_rejects_damaged_variable_font(tmp_path: Path, damage: str) -> None:
    root = tmp_path / "tree"
    shutil.copytree(ROOT / "fonts", root / "fonts")
    for name in (
        "release.py",
        "VERSION",
        "INSTALL.md",
        "RELEASE-NOTES.md",
        "proofs/fonts.sha256",
        "proofs/warp/ladder.json",
        "proofs/warp/release.json",
    ):
        (root / name).parent.mkdir(exist_ok=True, parents=True)
        shutil.copy2(ROOT / name, root / name)
    for family in ("weft", "sans", "heddle", "warp"):
        for name in (f"{family}/OFL.txt", f"proofs/{family}/readability.json"):
            (root / name).parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(ROOT / name, root / name)
    out = tmp_path / "release"
    out.mkdir()
    font = root / "fonts/warp/vf/MachineMadeWarp[wght].ttf"
    if damage == "missing":
        font.unlink()
    elif damage == "hash":
        data = bytearray(font.read_bytes())
        data[-1] ^= 1  # Keep the size unchanged to exercise the hash check.
        font.write_bytes(data)
    elif damage == "web":
        shutil.copy2(
            root / "fonts/warp/vf/MachineMadeWarp-Italic[wght].woff2",
            font.with_suffix(".woff2"),
        )
    else:
        path = root / "proofs/warp/ladder.json"
        proof = json.loads(path.read_text())
        proof["styles"]["Roman"]["file_size_bytes"] += 1
        path.write_text(json.dumps(proof))
    result = package(root, out)
    assert result.returncode != 0
    expected = "inspected ladder" if damage == "ladder" else "proofs/fonts.sha256"
    assert expected in result.stderr
    assert not (out / "machine-made-warp.zip").exists()


@pytest.mark.parametrize("passed", [True, False])
def test_clean_measurement_preserves_inspected_proofs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, passed: bool
) -> None:
    sys.path.insert(0, str(ROOT / "warp/tools"))
    import vf_ladder

    proofs, out = tmp_path / "proofs", tmp_path / "output"
    shutil.copytree(ROOT / "proofs/warp", proofs)
    originals = {p.name: p.read_bytes() for p in proofs.iterdir() if p.is_file()}
    monkeypatch.setattr(vf_ladder, "PROOFS", proofs)
    seen = []

    def measure(
        italic: bool, folder: Path, executable: str | None, release_proof: Record
    ) -> tuple[Record, list[Record], Path]:
        assert executable is None
        seen.append(release_proof)
        path = folder / f"test-{italic}.ttf"
        path.write_bytes(b"measured")
        return (
            {
                "source_hashes_sha256": {},
                "source_outline_hashes_sha256": {},
                "file_size_bytes": 8,
                "instances": {},
                "fidelity": {},
                "numerical_passed": passed,
            },
            [],
            path,
        )

    monkeypatch.setattr(vf_ladder, "run_slope", measure)
    assert vf_ladder.main(["--skip-fontspector", "--out", str(out)]) == int(not passed)
    assert len(seen) == 2
    assert {
        p.name: p.read_bytes() for p in proofs.iterdir() if p.is_file()
    } == originals
    measured = json.loads((out / "release.json").read_text())
    assert "verdict" not in measured
    assert all("fontspector" not in row for row in measured["styles"].values())
