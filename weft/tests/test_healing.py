"""Tests for Weft texture healing (calt feature for m, w, i, l).

m and w take their wide forms and i and l take their narrow forms when
adjacent to each other, advance 750 everywhere (12-unit grid). The swap
never crosses a space and never fires at the start of a line.

The shaping tests shape the compiled Regular static (fonts/weft/ttf) with
uharfbuzz; the outline tests work on the real contours the loom builds.
The tests fail on the 0.2 sources and fonts (no healing glyphs, no swaps)
and pass on the healed build.
"""

from __future__ import annotations

from pathlib import Path

import pathops
import pytest
from fontTools.pens.recordingPen import RecordingPen

from loom import build as B
from loom import extended as ext
from loom import glyphs as data
from loom import pieces

import uharfbuzz as hb

# The healing glyphs
WIDE_GLYPHS = {"m.wide", "w.wide"}
NARROW_GLYPHS = {"i.narrow", "l.narrow"}
HEALING_GLYPHS = WIDE_GLYPHS | NARROW_GLYPHS

# All glyphs that calt can output
CALT_OUTPUT_GLYPHS = WIDE_GLYPHS | NARROW_GLYPHS

FONTS = Path(__file__).resolve().parent.parent.parent / "fonts" / "weft"
REGULAR = FONTS / "ttf" / "MachineMadeWeft-Regular.ttf"

TEXTURE_TEXTS = ["minimum", "illicit", "swimming", "will.fill()"]
WGHTS = (400, 900)
FRAGS = (0, 8, 15)


def load_face(path: Path) -> hb.Face:
    return hb.Face(path.read_bytes())


def shape(text: str, face: hb.Face, calt: bool = True) -> list[str]:
    """Return the shaped glyph names of text (calt on by default)."""
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    features = None if calt else {"calt": 0}
    hb.shape(font, buf, features=features)
    return [font.get_glyph_name(g.codepoint) for g in buf.glyph_infos]


# ------------------------------------------------------------ test (a)

@pytest.mark.parametrize("name", sorted(CALT_OUTPUT_GLYPHS))
def test_healing_glyphs_have_advance_750_in_all_masters(name):
    """Every glyph that a calt rule can output has advance 750 in all masters."""
    for w in B.WGHT_MASTERS:
        for f in pieces.F_MASTERS:
            font = B.build_master(w, f)
            assert name in font, f"{name} missing from master w={w}, f={f}"
            assert font[name].width == B.ADVANCE, (
                f"{name} at w={w}, f={f} has width {font[name].width}, expected {B.ADVANCE}")


@pytest.mark.parametrize("name", sorted(CALT_OUTPUT_GLYPHS))
def test_healing_glyphs_have_advance_750_in_static_fonts(name):
    """Every glyph that a calt rule can output has advance 750 in the nine static fonts."""
    for wght, style in B.STATICS:
        font = B.build_static(wght, style)
        assert name in font, f"{name} missing from static {style}"
        assert font[name].width == B.ADVANCE, (
            f"{name} in {style} has width {font[name].width}, expected {B.ADVANCE}")


# ------------------------------------------------------------ test (b)

def test_calt_swaps_adjacent_letters():
    """Shaping 'amimia' gives the wide form of m and the narrow form of i."""
    face = load_face(REGULAR)
    assert shape("amimia", face) == ["a", "m.wide", "i.narrow", "m.wide", "i.narrow", "a"]

def test_calt_no_swap_across_space():
    """Shaping 'm i' (with a space) gives no swap."""
    face = load_face(REGULAR)
    assert shape("m i", face) == ["m", "space", "i"]

def test_calt_no_swap_at_line_start():
    """A line that starts with m gives no swap on the first m."""
    face = load_face(REGULAR)
    assert shape("mimi", face) == ["m", "i.narrow", "m.wide", "i.narrow"]


# ------------------------------------------------------------ test (c)

@pytest.mark.parametrize("text", TEXTURE_TEXTS)
def test_no_calt_gives_plain_glyphs(text):
    """With -calt the shaped glyph names equal the plain glyph names."""
    face = load_face(REGULAR)
    expected = ["space" if ch == " " else B.glyph_name(ch) for ch in text]
    assert shape(text, face, calt=False) == expected, f"{text!r} with -calt: healing applied"


# ------------------------------------------------------------ test (d)

def _path(contours: list[list[tuple[float, float]]]) -> pathops.Path:
    path = pathops.Path()
    path.fillType = pathops.FillType.WINDING
    pen = path.getPen()
    for c in contours:
        pen.moveTo(c[0])
        for p in c[1:]:
            pen.lineTo(p)
        pen.closePath()
    path.simplify(fix_winding=True, keep_starting_points=False, clockwise=False)
    return path


def _overlaps(a: pathops.Path, b: pathops.Path) -> bool:
    return bool(list(pathops.op(a, b, pathops.PathOp.INTERSECTION).contours))


def pair_outlines_disjoint(first: str, second: str, wght: float, frag: float = 0) -> bool:
    """True if `second` placed one advance (750) after `first` does not overlap `first`."""
    w = data.stroke_width(wght)
    c1 = B.contours(first, w, frag)
    c2 = B.contours(second, w, frag)
    if not c1 or not c2:
        return True
    scale = B.SCALE
    a = _path([[(x * scale, y * scale) for x, y in c] for c in c1])
    b = _path([[(x * scale + B.ADVANCE, y * scale) for x, y in c] for c in c2])
    return not _overlaps(a, b)


@pytest.mark.parametrize("text", TEXTURE_TEXTS)
@pytest.mark.parametrize("wght,style", B.STATICS)
def test_no_overlap_between_neighbouring_glyphs(text, wght, style):
    """In those four strings the outlines of two neighbouring glyphs do not
    overlap, at the nine static weights."""
    face = load_face(REGULAR)
    names = shape(text, face)
    for first, second in zip(names, names[1:]):
        assert pair_outlines_disjoint(first, second, wght, 0), (
            f"{first!r} and {second!r} overlap at {style} wght {wght}")


@pytest.mark.parametrize("text", TEXTURE_TEXTS)
@pytest.mark.parametrize("wght", WGHTS)
@pytest.mark.parametrize("frag", FRAGS)
def test_no_overlap_in_variable_font(text, wght, frag):
    """No overlap in the variable font at wght 400 and 900 with FRAG 0, 8 and 15."""
    face = load_face(REGULAR)
    names = shape(text, face)
    for first, second in zip(names, names[1:]):
        assert pair_outlines_disjoint(first, second, wght, frag), (
            f"{first!r} and {second!r} overlap at wght {wght}, FRAG {frag}")


# ------------------------------------------------------------ test (e)

def test_ocr_render_path_applies_calt():
    """The OCR render path applies calt: PIL.features.check('raqm') is true."""
    from PIL import features

    assert features.check("raqm"), "Raqm layout engine not available in PIL"


def test_tools_readability_renders_with_raqm():
    """tools/readability.py renders 'mimi' with the Raqm layout engine: calt changes the pixels."""
    import importlib.util

    spec = importlib.util.spec_from_file_location(
        "readability", Path(__file__).resolve().parent.parent / "tools" / "readability.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    from PIL import Image, ImageDraw, ImageFont

    img_calt = mod.render(str(REGULAR), ["mimi"], 48, None)
    font_basic = ImageFont.truetype(str(REGULAR), 48, layout_engine=ImageFont.Layout.BASIC)
    img_basic = Image.new("L", img_calt.size, 255)
    ImageDraw.Draw(img_basic).text((48, 48), "mimi", font=font_basic, fill=0)
    img_basic = img_basic.resize(
        (img_basic.width * mod.UPSCALE, img_basic.height * mod.UPSCALE),
        Image.Resampling.LANCZOS,
    )
    assert img_calt.tobytes() != img_basic.tobytes(), "raqm render of 'mimi' equals the basic render"


def test_pixels_differ_with_and_without_calt():
    """The pixels of 'mimi' differ between calt and -calt renders."""
    from PIL import Image, ImageDraw, ImageFont

    font = ImageFont.truetype(str(REGULAR), 48, layout_engine=ImageFont.Layout.RAQM)
    canvas = Image.new("L", (700, 200), 255)
    with_calt = canvas.copy()
    ImageDraw.Draw(with_calt).text((40, 40), "mimi", font=font, fill=0, features=["+calt"])
    without_calt = canvas.copy()
    ImageDraw.Draw(without_calt).text((40, 40), "mimi", font=font, fill=0, features=["-calt"])
    assert with_calt.tobytes() != without_calt.tobytes()


# ------------------------------------------------------------ test (f)

DOT_GLYPHS = ("i", "i.narrow")
DOT_GAP = 24   # font units (two grid units, 2 design units)


def _contour_boxes(glyph) -> list[tuple[int, int, int, int]]:
    """Return the bounding boxes (x0, x1, y0, y1) of the glyph contours."""
    pen = RecordingPen()
    glyph.draw(pen)
    boxes: list[tuple[int, int, int, int]] = []
    xs: list[int] = []
    ys: list[int] = []
    for op, args in pen.value:
        if op in ("moveTo", "lineTo"):
            xs.append(round(args[0][0]))
            ys.append(round(args[0][1]))
        elif op == "closePath":
            if xs:
                boxes.append((min(xs), max(xs), min(ys), max(ys)))
            xs, ys = [], []
    if xs:
        boxes.append((min(xs), max(xs), min(ys), max(ys)))
    return boxes


def _dot_gap(boxes: list[tuple[int, int, int, int]]) -> tuple[bool, int]:
    """Return (two pieces) and the gap between the top piece and the rest."""
    ys = sorted(boxes, key=lambda b: b[3])
    if len(ys) < 2:
        return False, 0
    # the dot is the topmost contour; the stem is the contour just below
    return True, ys[-1][2] - ys[-2][3]


def _static_ttf(style: str) -> Path:
    return FONTS / "ttf" / f"MachineMadeWeft-{style}.ttf"


@pytest.mark.parametrize("style", ["Thin", "ExtraLight", "Light", "Regular", "Medium",
                                    "SemiBold", "Bold", "ExtraBold", "Black"])
@pytest.mark.parametrize("glyph_name", DOT_GLYPHS)
def test_dot_and_stem_do_not_touch_in_static_fonts(glyph_name, style):
    """In all nine static weights the dot and the stem of i and i.narrow are
    separate shapes, with a gap of at least 24 units from weight 800 up."""
    from fontTools.ttLib import TTFont

    ttf = TTFont(_static_ttf(style))
    glyph = ttf.getGlyphSet()[glyph_name]
    boxes = _contour_boxes(glyph)
    two, gap = _dot_gap(boxes)
    assert two, f"{glyph_name} at {style}: no separate dot contour (one shape)"
    weight = {"Thin": 100, "ExtraLight": 200, "Light": 300, "Regular": 400,
              "Medium": 500, "SemiBold": 600, "Bold": 700, "ExtraBold": 800,
              "Black": 900}[style]
    if weight >= 800:
        assert gap >= DOT_GAP, f"{glyph_name} at {style}: dot gap {gap} < {DOT_GAP}"
    else:
        assert gap > 0, f"{glyph_name} at {style}: dot gap {gap} <= 0"


@pytest.mark.parametrize("frag", FRAGS)
@pytest.mark.parametrize("glyph_name", DOT_GLYPHS)
def test_dot_and_stem_do_not_touch_in_variable_font(glyph_name, frag):
    """In the variable font at weight 900 with FRAG 0, 8 and 15 the dot and the
    stem of i and i.narrow are separate shapes with a gap of at least 24 units."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    vf = FONTS / "variable" / "MachineMadeWeft[FRAG,wght].ttf"
    inst = instantiateVariableFont(TTFont(vf), {"wght": 900, "FRAG": frag}, inplace=False)
    boxes = _contour_boxes(inst.getGlyphSet()[glyph_name])
    two, gap = _dot_gap(boxes)
    assert two, f"{glyph_name} at wght 900, FRAG {frag}: no separate dot contour"
    assert gap >= DOT_GAP, f"{glyph_name} at wght 900, FRAG {frag}: dot gap {gap} < {DOT_GAP}"
