"""Tests for Weft texture healing across the full requested glyph set.

Wide and narrow forms keep advance 750 everywhere (12-unit grid). A swap
never crosses a space, and wide forms stay plain at the start of a line.

The shaping tests shape the compiled Regular static (fonts/weft/ttf) with
uharfbuzz; the outline tests work on the real contours the loom builds.
The tests fail on the 0.2 sources and fonts (no healing glyphs, no swaps)
and pass on the healed build.
"""

from __future__ import annotations

from pathlib import Path

import pathops
import pytest
import uharfbuzz as hb
from fontTools.pens.recordingPen import RecordingPen
from loom import build as B
from loom import extended as ext
from loom import glyphs as data
from loom import pieces
from tools.proof import HEALING_TEXTS

# The healing glyphs
NEW_WIDE = {"M.wide", "W.wide", "ae.wide", "oe.wide"}
NEW_NARROW = {"j.narrow", "r.narrow", "t.narrow", "f.narrow",
              "I.narrow", "J.narrow", "one.narrow", "period.narrow",
              "comma.narrow", "colon.narrow", "semicolon.narrow",
              "quotesingle.narrow", "quotedbl.narrow"}
WIDE_GLYPHS = {"m.wide", "w.wide"} | NEW_WIDE
NARROW_GLYPHS = {"i.narrow", "l.narrow"} | NEW_NARROW
HEALING_GLYPHS = WIDE_GLYPHS | NARROW_GLYPHS

# All glyphs that calt can output
CALT_OUTPUT_GLYPHS = WIDE_GLYPHS | NARROW_GLYPHS

FONTS = Path(__file__).resolve().parent.parent.parent / "fonts" / "weft"
REGULAR = FONTS / "ttf" / "MachineMadeWeft-Regular.ttf"

TEXTURE_TEXTS = ["minimum", "illicit", "swimming", "will.fill()",
                 "Mr. WW jift", "cœur, æther", "IJ 11; f(t):", '"it\'s"']
# The outline checks place each glyph in a separate cell. Mark attachment
# uses zero advances and is checked separately with HarfBuzz.
TEXTURE_TEXTS.extend(text for text in HEALING_TEXTS if not set(text).intersection(ext.COMBINING))
WGHTS = (400, 900)
FRAGS = (0, 8, 15)


def load_face(path: Path) -> hb.Face:
    return hb.Face(path.read_bytes())


def shape(text: str, face: hb.Face, calt: bool = True, *, ss01: bool = False) -> list[str]:
    """Return the shaped glyph names of text (calt on by default)."""
    font = hb.Font(face)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    features = {"ss01": 1} if ss01 else {}
    if not calt:
        features["calt"] = 0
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


@pytest.mark.parametrize("name", sorted(NEW_WIDE | NEW_NARROW))
def test_new_healing_class_exists(name: str) -> None:
    """Every new alternate is in the glyph order."""
    assert name in B.glyph_order()


# ------------------------------------------------------------ test (b)

def test_proof_shows_every_healing_alternate() -> None:
    face = load_face(FONTS / "variable" / "MachineMadeWeft[FRAG,wght].ttf")
    shown = {name for text in HEALING_TEXTS for name in shape(text, face)}
    assert HEALING_GLYPHS <= shown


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


@pytest.mark.parametrize("prefix", ["!", "é", "→", "0"])
def test_calt_after_non_space(prefix: str) -> None:
    assert shape(prefix + "Mi", load_face(REGULAR)) == [
        B.glyph_name(prefix), "M.wide", "i.narrow"
    ]


@pytest.mark.parametrize("text", ["...", "i.", "1,2", "f:", "l;", "I'", 'J"'])
def test_punctuation_needs_a_wide_neighbour(text: str) -> None:
    face = load_face(REGULAR)
    assert shape(text, face) == shape(text, face, calt=False)


def test_calt_after_dotted_zero() -> None:
    assert shape("0Mi", load_face(REGULAR), ss01=True) == ["zero.ss01", "M.wide", "i.narrow"]


def test_calt_skips_marks_but_respects_boundaries() -> None:
    face = load_face(REGULAR)
    assert shape("am\u0301i", face) == ["a", "m.wide", "acutecomb", "i.narrow"]
    assert shape("a\u0326Mi", face) == ["a", "uni0326", "M.wide", "i.narrow"]
    assert shape("m\u0301i", face) == ["m", "acutecomb", "i.narrow"]
    assert shape("am\u0301 i", face) == ["a", "m", "acutecomb", "space", "i"]
    assert shape("a\u00a0Mi", face) == ["a", "space", "M", "i.narrow"]


@pytest.mark.parametrize("base,alt", [("M", "M.wide"), ("W", "W.wide"),
                                      ("æ", "ae.wide"), ("œ", "oe.wide")])
def test_new_wide_forms_need_a_previous_glyph(base: str, alt: str) -> None:
    face = load_face(REGULAR)
    assert shape(f"a{base}i", face)[1] == alt
    assert shape(f"{base}i", face)[0] == B.glyph_name(base)
    assert shape(f"a {base}i", face)[2] == B.glyph_name(base)


@pytest.mark.parametrize("base,alt", [("j", "j.narrow"), ("r", "r.narrow"),
                                      ("t", "t.narrow"), ("f", "f.narrow"),
                                      ("I", "I.narrow"), ("J", "J.narrow"),
                                      ("1", "one.narrow"), (".", "period.narrow"),
                                      (",", "comma.narrow"), (":", "colon.narrow"),
                                      (";", "semicolon.narrow"),
                                      ("'", "quotesingle.narrow"),
                                      ('"', "quotedbl.narrow")])
def test_new_narrow_forms_follow_healing_candidates(base: str, alt: str) -> None:
    face = load_face(REGULAR)
    assert shape(f"m{base}", face)[1] == alt
    assert shape(f"{base}m", face)[0] == alt
    assert shape(f"m {base}", face)[2] == B.glyph_name(base)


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
    if first == "space" or second == "space":
        return True
    # This also decomposes compound glyphs such as quotedbl and oe.
    c1 = B.static_contours(first, wght, frag)
    c2 = B.static_contours(second, wght, frag)
    if not c1 or not c2:
        return True
    a = _path(c1)
    b = _path([[(x + B.ADVANCE, y) for x, y in c] for c in c2])
    return not _overlaps(a, b)


@pytest.mark.parametrize("text", TEXTURE_TEXTS)
@pytest.mark.parametrize("wght,style", B.STATICS)
def test_no_overlap_between_neighbouring_glyphs(text, wght, style):
    """In every proof string neighbouring outlines do not overlap at nine weights."""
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


@pytest.mark.parametrize("wght", WGHTS)
@pytest.mark.parametrize("frag", FRAGS)
def test_healing_forms_have_positive_side_gap_in_every_pair(wght: int, frag: int) -> None:
    """Any two alternates retain a strict lateral gap on adjacent cells."""
    bounds = {}
    for name in HEALING_GLYPHS:
        xs = [x for contour in B.static_contours(name, wght, frag)
              for x, _ in contour]
        bounds[name] = (min(xs), max(xs))
    for left in HEALING_GLYPHS:
        for right in HEALING_GLYPHS:
            gap = bounds[right][0] + B.ADVANCE - bounds[left][1]
            assert gap > 0, (left, right, wght, frag, gap)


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

DOT_GLYPHS = ("i", "i.narrow", "j.narrow")
DOT_GAP = 24   # font units (0.384 design units; 1 design unit = 62.5 font units)
STYLE_WEIGHT = {"Thin": 100, "ExtraLight": 200, "Light": 300, "Regular": 400,
                "Medium": 500, "SemiBold": 600, "Bold": 700,
                "ExtraBold": 800, "Black": 900}
STYLES = list(STYLE_WEIGHT)
# Expected dot gap (font units) per weight: main's gap up to Regular
# (2.6 - w design units), then a straight line with the stroke width
# down to 31 at Black.
EXPECTED_DOT_GAP = {100: 125, 200: 109, 300: 94, 400: 78,
                    500: 69, 600: 59, 700: 50, 800: 40, 900: 31}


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


@pytest.mark.parametrize("glyph_name", DOT_GLYPHS + ("j",))
@pytest.mark.parametrize("style", STYLES)
def test_dot_gap_follows_the_weight_curve(glyph_name, style):
    """The static dot gap at each of the nine weights is within 2 font units
    of the expected curve: main's gap up to Regular, then a straight line
    with the stroke width from 78 at Regular to 31 at Black."""
    from fontTools.ttLib import TTFont

    ttf = TTFont(_static_ttf(style))
    boxes = _contour_boxes(ttf.getGlyphSet()[glyph_name])
    two, gap = _dot_gap(boxes)
    assert two, f"{glyph_name} at {style}: no separate dot contour (one shape)"
    expected = EXPECTED_DOT_GAP[STYLE_WEIGHT[style]]
    # The expected values are rounded to whole units, and so are both box edges.
    assert abs(gap - expected) <= 2, \
        f"{glyph_name} at {style}: dot gap {gap}, expected about {expected}"


@pytest.mark.parametrize("glyph_name", DOT_GLYPHS + ("j",))
@pytest.mark.parametrize("style", [s for s in STYLES if STYLE_WEIGHT[s] <= 400])
def test_dot_gap_equals_main_up_to_regular(glyph_name, style):
    """From Thin to Regular the dot gap equals the gap on main:
    (DOT_Y - x_height - stroke_width) design units."""
    from fontTools.ttLib import TTFont

    scale = B.ADVANCE / data.METRICS["advance"]  # 62.5 font units per design unit
    main_gap = (data.DOT_Y - data.METRICS["x_height"]
                - data.stroke_width(STYLE_WEIGHT[style])) * scale
    ttf = TTFont(_static_ttf(style))
    boxes = _contour_boxes(ttf.getGlyphSet()[glyph_name])
    two, gap = _dot_gap(boxes)
    assert two, f"{glyph_name} at {style}: no separate dot contour (one shape)"
    # Both box edges are rounded to whole units: at most 0.5 each.
    assert abs(gap - main_gap) <= 1, \
        f"{glyph_name} at {style}: dot gap {gap}, main has {main_gap:.1f}"


@pytest.mark.parametrize("glyph_name", DOT_GLYPHS)
@pytest.mark.parametrize("style", STYLES)
def test_dot_top_not_above_l_top(glyph_name, style):
    """The top of the dot is never above the top of l, at any weight."""
    from fontTools.ttLib import TTFont

    ttf = TTFont(_static_ttf(style))
    dot_top = max(b[3] for b in _contour_boxes(ttf.getGlyphSet()[glyph_name]))
    l_top = max(b[3] for b in _contour_boxes(ttf.getGlyphSet()["l"]))
    assert dot_top <= l_top, \
        f"{glyph_name} at {style}: dot top {dot_top} is above the top of l ({l_top})"


def test_narrow_double_quote_strokes_stay_separate_at_black() -> None:
    from fontTools.ttLib import TTFont

    boxes = sorted(_contour_boxes(TTFont(_static_ttf("Black"))
                                  .getGlyphSet()["quotedbl.narrow"]))
    assert len(boxes) == 2
    assert boxes[0][1] < boxes[1][0], boxes


@pytest.mark.parametrize("glyph_name", DOT_GLYPHS)
@pytest.mark.parametrize("wght", (400, 700, 900))
def test_variable_dot_gap_matches_static(glyph_name, wght):
    """At wght 400, 700 and 900 with FRAG 0 the variable font gap agrees with
    the static font within 2 font units."""
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont

    style = {400: "Regular", 700: "Bold", 900: "Black"}[wght]
    static_boxes = _contour_boxes(TTFont(_static_ttf(style)).getGlyphSet()[glyph_name])
    vf = FONTS / "variable" / "MachineMadeWeft[FRAG,wght].ttf"
    inst = instantiateVariableFont(TTFont(vf), {"wght": wght, "FRAG": 0}, inplace=False)
    var_boxes = _contour_boxes(inst.getGlyphSet()[glyph_name])
    _, static_gap = _dot_gap(static_boxes)
    _, var_gap = _dot_gap(var_boxes)
    # Two gaps from two rounded box edges each: at most 4 x 0.5 units.
    assert abs(var_gap - static_gap) <= 2, \
        f"{glyph_name} at wght {wght}: variable gap {var_gap}, static {static_gap}"


# ------------------------------------------------------------ test (g)
# Marks on the healing alternates: the alternates carry the mark anchors of
# their base letter, moved with the shape (the narrow forms stand 62.5 font
# units further right), and they are GDEF bases.

MARK = "\u0326"      # combining comma below, no precomposed letter for i or l
MARK_NAME = "uni0326"


def _shape_positions(text: str) -> tuple[list[str], list[tuple[int, int]]]:
    """Shape text with calt and return (glyph names, (x_offset, y_offset))."""
    face = load_face(REGULAR)
    font = hb.Font(face)
    font.scale = (face.upem, face.upem)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(font, buf)
    names = [font.get_glyph_name(g.codepoint) for g in buf.glyph_infos]
    offsets = [(p.x_offset, p.y_offset) for p in buf.glyph_positions]
    return names, offsets


@pytest.mark.parametrize("base, alt, text", [("i", "i.narrow", f"m i{MARK}"),
                                            ("l", "l.narrow", f"m l{MARK}")])
def test_combining_mark_attaches_to_the_narrow_form(base, alt, text):
    """A swapped letter followed by a combining mark (no precomposed
    character) attaches to the narrow form, moved with the shape: the mark
    offset is 62.5 font units (one design unit) right of the offset on the
    plain base letter."""
    plain_names, plain_off = _shape_positions(base + MARK)
    assert plain_names == [base, MARK_NAME], plain_names
    assert plain_off[1] == (0, 0), f"the mark does not sit on plain {base}: {plain_off}"

    swap_names, swap_off = _shape_positions(text.replace(" ", ""))
    assert swap_names == ["m", alt, MARK_NAME], swap_names
    x_off, y_off = swap_off[2]
    assert (x_off, y_off) != (0, 0), \
        f"no mark attachment to {alt} (offset 0, 0): the mark falls back to basic positioning"
    # The font stores whole units, so 62.5 is rounded in both anchors and in the advance.
    assert abs(x_off - 62.5) <= 2, \
        f"{alt}: mark x offset {x_off}, expected 62.5 (the anchor did not move with the shape)"
    assert abs(y_off) <= 2, f"{alt}: mark y offset {y_off}, expected 0"


def test_healing_alternates_are_gdef_bases():
    """m.wide, w.wide, i.narrow and l.narrow are in the GDEF base class,
    so marks and features treat them like their base letters."""
    from fontTools.ttLib import TTFont

    classes = TTFont(REGULAR)["GDEF"].table.GlyphClassDef.classDefs
    for name in sorted(HEALING_GLYPHS):
        assert classes.get(name) == 1, f"{name} is not a GDEF base (class {classes.get(name)})"


@pytest.mark.parametrize("alt,base_dx", sorted(ext.ANCHOR_ALTERNATES.items()))
def test_all_alternate_anchors_follow_their_base(alt: str, base_dx: tuple[str, float]) -> None:
    """Every alternate carries each base mark anchor, translated with its drawing."""
    base, dx = base_dx
    font = B.build_master(400, 0)
    original = {a.name: (a.x, a.y) for a in font[B.glyph_name(base)].anchors}
    shifted = {a.name: (a.x, a.y) for a in font[alt].anchors}
    assert original.keys() == shifted.keys()
    for name, (x, y) in original.items():
        # Each anchor is rounded after translation, so the two integer
        # coordinates can differ by one unit from a sum of rounded parts.
        assert abs(shifted[name][0] - x - B.u(dx)) <= 1, (alt, name, shifted[name])
        assert shifted[name][1] == y, (alt, name, shifted[name])
