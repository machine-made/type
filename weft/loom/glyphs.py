"""Weft glyph data: centre-line strokes from sketch 0.1.

This file holds plain data only. The outline code is in loom/outline.py.

Source: reference/weft-sketch-0.1.html (the glyph table `G`).
Every stroke is a centre line in design units:

* x is in a 7-unit design box. The box sits at x offset 2.5 in a
  12-unit advance (see METRICS["box_offset"]).
* y is from the baseline (0) up.

Stroke kinds:

* "open":   open polyline. The build adds square caps (each end extends
            by half the stroke width).
* "closed": closed polyline. The first point is not repeated at the end.
* "dot":    one point. The build draws a square with side = stroke width.

Do not trace, import or copy outlines from other fonts. All shapes come
from this table.

Licence: this table defines the font outlines, so it is Font Software
under the SIL Open Font License 1.1 (see weft/OFL.txt), Reserved Font Name
"machine-made". The rest of loom/ is Apache-2.0 (see LICENSE).
"""

# Vertical and horizontal metrics in design units.
METRICS = {
    "units_per_em": 16,  # 16 design units = 1 em
    "advance": 12,
    "box_offset": 2.5,
    "baseline": 0,
    "x_height": 8,
    "cap_height": 11,
    "ascender": 11.5,
    "descender": -3.5,
}

# Join and stroke rules from the sketch.
MITER_LIMIT = 2.4


def stroke_width(wght: float) -> float:
    """Return the stroke width in design units for a wght value."""
    return 0.6 + (wght - 100) / 800 * 2.0


# The dot centre of the i and j strokes (the only two dots at this height).
# The square dot has side = stroke width and the stem top is 8 + w/2, so
# at the sketch's fixed 10.6 centre the gap is DOT_Y - x_height - w, which
# reaches 0 (the dot touches the stem) at Black (w = 2.6).
#
# Up to Regular (wght 400) the dot sits exactly where main puts it.
# Above Regular the gap falls in a straight line with the stroke width,
# from GAP_REGULAR at Regular to GAP_BLACK at Black. All values are in
# design units (1 design unit = 62.5 font units, 12 per em of 750).
DOT_Y = 10.6          # design units above the baseline (sketch 0.1)
GAP_REGULAR = 1.25    # design units (= 78.125 font units), main's gap at Regular
GAP_BLACK = 0.496     # design units (= 31 font units) at Black
_W_REGULAR = stroke_width(400.0)
_W_BLACK = stroke_width(900.0)


def dot_gap(w: float) -> float:
    """Return the gap between the stem top and the dot bottom, in design units."""
    if w <= _W_REGULAR:
        return DOT_Y - METRICS["x_height"] - w  # exactly main's gap
    t = (w - _W_REGULAR) / (_W_BLACK - _W_REGULAR)
    return GAP_REGULAR + t * (GAP_BLACK - GAP_REGULAR)


def dot_centre(y: float, width: float) -> float:
    """Return the dot centre for a dot at nominal height y and stroke width width."""
    if abs(y - DOT_Y) > 1e-9:
        return y
    return METRICS["x_height"] + width + dot_gap(width)


# Characters in each build phase. Phase 1: one master, a-z, A-Z, 0-9.
PHASE1_CHARS = (
    "abcdefghijklmnopqrstuvwxyz"
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    "0123456789"
)

# Production glyph names (AGL) for characters that are not one letter.
GLYPH_NAMES = {
    "0": "zero", "1": "one", "2": "two", "3": "three", "4": "four",
    "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine",
    " ": "space", ".": "period", ",": "comma", ":": "colon",
    ";": "semicolon", "!": "exclam", "?": "question", "-": "hyphen",
    "–": "endash", "—": "emdash", "_": "underscore",
    "/": "slash", "\\": "backslash", "|": "bar", "(": "parenleft",
    ")": "parenright", "[": "bracketleft", "]": "bracketright",
    "'": "quotesingle", '"': "quotedbl", "+": "plus", "=": "equal",
    "*": "asterisk", "#": "numbersign", "<": "less", ">": "greater",
    "%": "percent",
}


def glyph_name(ch: str) -> str:
    """Return the production glyph name for a character."""
    return GLYPH_NAMES.get(ch, ch)


# The full sketch 0.1 table (88 characters). Phase 1 builds only
# PHASE1_CHARS; the other entries wait for later phases.
STROKES = {
    'a': [
        ("open", [(0.8, 8), (4.5, 8), (6.5, 6), (6.5, 0)]),
        ("open", [(6.5, 4.4), (2.1, 4.4), (0.5, 2.8), (0.5, 1.6), (2.1, 0), (6.5, 0)]),
    ],
    'b': [
        ("open", [(0.5, 11.5), (0.5, 0)]),
        ("open", [(0.5, 8), (4.5, 8), (6.5, 6), (6.5, 2), (4.5, 0), (0.5, 0)]),
    ],
    'c': [
        ("open", [(6.5, 8), (2.5, 8), (0.5, 6), (0.5, 2), (2.5, 0), (6.5, 0)]),
    ],
    'd': [
        ("open", [(6.5, 11.5), (6.5, 0)]),
        ("open", [(6.5, 8), (2.5, 8), (0.5, 6), (0.5, 2), (2.5, 0), (6.5, 0)]),
    ],
    'e': [
        ("open", [(0.5, 4.2), (6.5, 4.2), (6.5, 6), (4.5, 8), (2.5, 8), (0.5, 6), (0.5, 2), (2.5, 0), (6.2, 0)]),
    ],
    'f': [
        ("open", [(6.2, 11.5), (4, 11.5), (2.5, 10), (2.5, 0)]),
        ("open", [(0.5, 8), (5.8, 8)]),
    ],
    'g': [
        ("open", [(6.5, 8), (2.5, 8), (0.5, 6), (0.5, 2), (2.5, 0), (6.5, 0)]),
        ("open", [(6.5, 8), (6.5, -1.5), (4.5, -3.5), (0.8, -3.5)]),
    ],
    'h': [
        ("open", [(0.5, 11.5), (0.5, 0)]),
        ("open", [(0.5, 8), (4.5, 8), (6.5, 6), (6.5, 0)]),
    ],
    'i': [
        ("open", [(1.3, 8), (3.5, 8), (3.5, 0)]),
        ("open", [(1, 0), (6, 0)]),
        ("dot", [(3.5, 10.6)]),
    ],
    'j': [
        ("open", [(1.5, 8), (4.5, 8), (4.5, -1.5), (2.5, -3.5), (0.5, -3.5)]),
        ("dot", [(4.5, 10.6)]),
    ],
    'k': [
        ("open", [(0.5, 11.5), (0.5, 0)]),
        ("open", [(6.2, 8), (0.5, 3)]),
        ("open", [(2.7, 4.93), (6.5, 0)]),
    ],
    # Weft 0.2: the stem moves left and the tail is longer, so l does not
    # read as 1 (OCR look-alike test).
    'l': [
        ("open", [(1, 11.5), (3, 11.5), (3, 1.6), (4.6, 0), (6.4, 0)]),
    ],
    'm': [
        ("open", [(0, 0), (0, 8), (2.5, 8), (3.5, 7), (3.5, 0)]),
        ("open", [(3.5, 7), (4.5, 8), (6, 8), (7, 7), (7, 0)]),
    ],
    'n': [
        ("open", [(0.5, 0), (0.5, 8), (4.5, 8), (6.5, 6), (6.5, 0)]),
    ],
    'o': [
        ("closed", [(0.5, 2), (0.5, 6), (2.5, 8), (4.5, 8), (6.5, 6), (6.5, 2), (4.5, 0), (2.5, 0)]),
    ],
    'p': [
        ("open", [(0.5, 8), (0.5, -3.5)]),
        ("open", [(0.5, 8), (4.5, 8), (6.5, 6), (6.5, 2), (4.5, 0), (0.5, 0)]),
    ],
    # Weft 0.2: a spur at the foot, so q does not read as g.
    'q': [
        ("open", [(6.5, 8), (6.5, -2.5), (7.5, -3.5)]),
        ("open", [(6.5, 8), (2.5, 8), (0.5, 6), (0.5, 2), (2.5, 0), (6.5, 0)]),
    ],
    'r': [
        ("open", [(0.5, 0), (0.5, 8), (4.9, 8), (6.5, 6.4)]),
    ],
    's': [
        ("open", [(6.5, 8), (2.1, 8), (0.5, 6.4), (0.5, 5.6), (2.1, 4), (4.9, 4), (6.5, 2.4), (6.5, 1.6), (4.9, 0), (0.5, 0)]),
    ],
    't': [
        ("open", [(2.5, 10.6), (2.5, 2), (4.5, 0), (6.2, 0)]),
        ("open", [(0.5, 8), (5.8, 8)]),
    ],
    'u': [
        ("open", [(0.5, 8), (0.5, 2), (2.5, 0), (6.5, 0)]),
        ("open", [(6.5, 8), (6.5, 0)]),
    ],
    'v': [
        ("open", [(0.5, 8), (3, 0), (4, 0), (6.5, 8)]),
    ],
    'w': [
        ("open", [(0, 8), (1.3, 0), (2.2, 0), (3.5, 5.4), (4.8, 0), (5.7, 0), (7, 8)]),
    ],
    'x': [
        ("open", [(0.5, 8), (6.5, 0)]),
        ("open", [(6.5, 8), (0.5, 0)]),
    ],
    'y': [
        ("open", [(0.5, 8), (3.6, 1.2)]),
        ("open", [(6.5, 8), (1.6, -3.5), (0.4, -3.5)]),
    ],
    'z': [
        ("open", [(0.5, 8), (6.5, 8), (0.5, 0), (6.5, 0)]),
    ],
    'A': [
        ("open", [(0, 0), (0, 8.5), (2.5, 11), (4.5, 11), (7, 8.5), (7, 0)]),
        ("open", [(0, 5), (7, 5)]),
    ],
    'B': [
        ("open", [(0, 0), (0, 11)]),
        ("open", [(0, 11), (5, 11), (6.5, 9.5), (6.5, 7.3), (5, 5.8), (0, 5.8)]),
        ("open", [(5, 5.8), (7, 4.3), (7, 1.6), (5.4, 0), (0, 0)]),
    ],
    'C': [
        ("open", [(7, 11), (2.5, 11), (0, 8.5), (0, 2.5), (2.5, 0), (7, 0)]),
    ],
    'D': [
        ("closed", [(0, 0), (0, 11), (4, 11), (7, 8), (7, 3), (4, 0)]),
    ],
    'E': [
        ("open", [(7, 11), (0, 11), (0, 0), (7, 0)]),
        ("open", [(0, 5.8), (5.6, 5.8)]),
    ],
    'F': [
        ("open", [(7, 11), (0, 11), (0, 0)]),
        ("open", [(0, 5.8), (5.6, 5.8)]),
    ],
    'G': [
        ("open", [(7, 11), (2.5, 11), (0, 8.5), (0, 2.5), (2.5, 0), (7, 0), (7, 5.2), (3.8, 5.2)]),
    ],
    'H': [
        ("open", [(0, 0), (0, 11)]),
        ("open", [(7, 0), (7, 11)]),
        ("open", [(0, 5.8), (7, 5.8)]),
    ],
    # Weft 0.2: wider serifs (6 units), so I does not read as 1.
    'I': [
        ("open", [(0.5, 11), (6.5, 11)]),
        ("open", [(3.5, 11), (3.5, 0)]),
        ("open", [(0.5, 0), (6.5, 0)]),
    ],
    'J': [
        ("open", [(2.5, 11), (6.5, 11), (6.5, 2.5), (4, 0), (0.5, 0)]),
    ],
    'K': [
        ("open", [(0, 0), (0, 11)]),
        ("open", [(7, 11), (0, 4.5)]),
        ("open", [(2.4, 6.73), (7, 0)]),
    ],
    'L': [
        ("open", [(0, 11), (0, 0), (7, 0)]),
    ],
    'M': [
        ("open", [(0, 0), (0, 11), (3.5, 5.2), (7, 11), (7, 0)]),
    ],
    'N': [
        ("open", [(0, 0), (0, 11), (7, 0), (7, 11)]),
    ],
    'O': [
        ("closed", [(0, 2.5), (0, 8.5), (2.5, 11), (4.5, 11), (7, 8.5), (7, 2.5), (4.5, 0), (2.5, 0)]),
    ],
    'P': [
        ("open", [(0, 0), (0, 11), (5, 11), (7, 9), (7, 7.5), (5, 5.5), (0, 5.5)]),
    ],
    'Q': [
        ("closed", [(0, 2.5), (0, 8.5), (2.5, 11), (4.5, 11), (7, 8.5), (7, 2.5), (4.5, 0), (2.5, 0)]),
        ("open", [(4.4, 2.2), (7.4, -1)]),
    ],
    'R': [
        ("open", [(0, 0), (0, 11), (5, 11), (7, 9), (7, 7.5), (5, 5.5), (0, 5.5)]),
        ("open", [(4, 5.5), (7, 0)]),
    ],
    'S': [
        ("open", [(7, 11), (2.2, 11), (0, 8.8), (0, 7.8), (2.2, 5.6), (4.8, 5.6), (7, 3.4), (7, 2.2), (4.8, 0), (0, 0)]),
    ],
    'T': [
        ("open", [(0, 11), (7, 11)]),
        ("open", [(3.5, 11), (3.5, 0)]),
    ],
    'U': [
        ("open", [(0, 11), (0, 2.5), (2.5, 0), (4.5, 0), (7, 2.5), (7, 11)]),
    ],
    'V': [
        ("open", [(0, 11), (3, 0), (4, 0), (7, 11)]),
    ],
    'W': [
        ("open", [(0, 11), (1.2, 0), (2.2, 0), (3.5, 7), (4.8, 0), (5.8, 0), (7, 11)]),
    ],
    'X': [
        ("open", [(0, 11), (7, 0)]),
        ("open", [(7, 11), (0, 0)]),
    ],
    'Y': [
        ("open", [(0, 11), (3.5, 5.5), (7, 11)]),
        ("open", [(3.5, 5.5), (3.5, 0)]),
    ],
    'Z': [
        ("open", [(0, 11), (7, 11), (0, 0), (7, 0)]),
    ],
    # Weft 0.2: a longer slash. A narrower zero read no better in the OCR
    # test and closed up at Bold, so the width stays (5.8 units, O is 7).
    # The dotted zero is ss01.
    '0': [
        ("closed", [(0.6, 2.4), (0.6, 8.6), (3, 11), (4, 11), (6.4, 8.6), (6.4, 2.4), (4, 0), (3, 0)]),
        ("open", [(5, 8), (2, 3)]),
    ],
    # Weft 0.2: a longer flag and a wider base.
    '1': [
        ("open", [(0.5, 8.2), (3.5, 11), (3.5, 0)]),
        ("open", [(0.8, 0), (6.2, 0)]),
    ],
    '2': [
        ("open", [(0, 9), (2, 11), (5, 11), (7, 9), (7, 7), (0, 1.4), (0, 0), (7, 0)]),
    ],
    '3': [
        ("open", [(0, 11), (5, 11), (7, 9), (7, 7.8), (5.2, 6), (2.5, 6)]),
        ("open", [(5.2, 6), (7, 4.2), (7, 2), (5, 0), (0, 0)]),
    ],
    '4': [
        ("open", [(5.5, 0), (5.5, 11), (0, 3.2), (7, 3.2)]),
    ],
    '5': [
        ("open", [(7, 11), (0.5, 11), (0.5, 6.6), (5, 6.6), (7, 4.6), (7, 2), (5, 0), (0, 0)]),
    ],
    '6': [
        ("open", [(6.5, 11), (2.5, 11), (0, 8.5), (0, 2.5), (2.5, 0), (4.5, 0), (7, 2.5), (7, 4.6), (4.5, 7), (0, 7)]),
    ],
    '7': [
        ("open", [(0, 11), (7, 11), (7, 9.4), (2.6, 0)]),
    ],
    '8': [
        ("closed", [(0.6, 7.6), (0.6, 9.4), (2.2, 11), (4.8, 11), (6.4, 9.4), (6.4, 7.6), (4.8, 6), (2.2, 6)]),
        ("closed", [(0, 4.2), (0, 1.8), (1.8, 0), (5.2, 0), (7, 1.8), (7, 4.2), (5.2, 6), (1.8, 6)]),
    ],
    '9': [
        ("open", [(0.5, 0), (4.5, 0), (7, 2.5), (7, 8.5), (4.5, 11), (2.5, 11), (0, 8.5), (0, 6.4), (2.5, 4), (7, 4)]),
    ],
    '.': [
        ("dot", [(3.5, 0)]),
    ],
    ',': [
        ("open", [(3.6, 0.5), (3.6, 0), (2.4, -2)]),
    ],
    ':': [
        ("dot", [(3.5, 0)]),
        ("dot", [(3.5, 6.8)]),
    ],
    ';': [
        ("open", [(3.6, 0.5), (3.6, 0), (2.4, -2)]),
        ("dot", [(3.5, 6.8)]),
    ],
    '!': [
        ("open", [(3.5, 11), (3.5, 3.2)]),
        ("dot", [(3.5, 0)]),
    ],
    '?': [
        ("open", [(0.5, 9.4), (2.1, 11), (4.9, 11), (6.5, 9.4), (6.5, 7.6), (3.5, 5.2), (3.5, 3.2)]),
        ("dot", [(3.5, 0)]),
    ],
    '-': [
        ("open", [(1.5, 4.6), (5.5, 4.6)]),
    ],
    '–': [
        ("open", [(0.5, 4.6), (6.5, 4.6)]),
    ],
    '—': [
        ("open", [(-2, 4.6), (9, 4.6)]),
    ],
    '_': [
        ("open", [(-1, -2.4), (8, -2.4)]),
    ],
    '/': [
        ("open", [(6.2, 11.5), (0.8, -1.5)]),
    ],
    '\\': [
        ("open", [(0.8, 11.5), (6.2, -1.5)]),
    ],
    '|': [
        ("open", [(3.5, 12), (3.5, -3.5)]),
    ],
    '(': [
        ("open", [(5, 12), (3, 10), (3, -1.5), (5, -3.5)]),
    ],
    ')': [
        ("open", [(2, 12), (4, 10), (4, -1.5), (2, -3.5)]),
    ],
    '[': [
        ("open", [(5, 12), (2.5, 12), (2.5, -3.5), (5, -3.5)]),
    ],
    ']': [
        ("open", [(2, 12), (4.5, 12), (4.5, -3.5), (2, -3.5)]),
    ],
    "'": [
        ("open", [(3.5, 11), (3.5, 8.6)]),
    ],
    '"': [
        ("open", [(2.3, 11), (2.3, 8.6)]),
        ("open", [(4.7, 11), (4.7, 8.6)]),
    ],
    '+': [
        ("open", [(3.5, 1.8), (3.5, 7.4)]),
        ("open", [(0.8, 4.6), (6.2, 4.6)]),
    ],
    '=': [
        ("open", [(0.8, 3.2), (6.2, 3.2)]),
        ("open", [(0.8, 6), (6.2, 6)]),
    ],
    '*': [
        ("open", [(3.5, 11), (3.5, 6)]),
        ("open", [(1.2, 10), (5.8, 7)]),
        ("open", [(5.8, 10), (1.2, 7)]),
    ],
    '#': [
        ("open", [(2.4, 0), (3, 11)]),
        ("open", [(5, 0), (5.6, 11)]),
        ("open", [(0.3, 3.6), (7, 3.6)]),
        ("open", [(0, 7.4), (6.7, 7.4)]),
    ],
    '<': [
        ("open", [(6, 8.2), (1, 4.6), (6, 1)]),
    ],
    '>': [
        ("open", [(1, 8.2), (6, 4.6), (1, 1)]),
    ],
    '%': [
        ("open", [(6.6, 11), (0.4, 0)]),
        ("closed", [(0, 7), (0, 11), (2.6, 11), (2.6, 7)]),
        ("closed", [(4.4, 0), (4.4, 4), (7, 4), (7, 0)]),
    ],
}

# The .notdef glyph: an open box (closed rectangle stroke).
NOTDEF = [
    ("closed", [(0.5, 0), (0.5, 11), (6.5, 11), (6.5, 0)]),
]
