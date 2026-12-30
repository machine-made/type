# Weft 0.3 release notes (draft)

Texture healing adjusts neighbouring glyphs while keeping every advance on
the 750-unit grid. It gives m, w, M, W, æ and œ wider forms beside narrow
candidates, and gives i, l, j, r, t, f, I, J, 1 and selected punctuation
narrower forms. Wide forms need a preceding glyph, so they stay plain at the
start of a line. A space breaks the context. Combining marks follow the moved
anchors on each alternate.

Healing uses the OpenType `calt` feature and is on by default. In an editor,
disable **Contextual Alternates** or turn off `calt` to use the plain forms.
The weight and FRAG axes remain available with either setting.
