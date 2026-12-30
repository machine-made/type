# Weft 0.3 release notes (draft)

Texture healing keeps base characters on the 750-unit grid.
Combining marks attach to their base and have zero advance.
The letters m, w, M, W, æ and œ get wider beside narrow characters.
The letters i, l, j, r, t, f, I and J, the digit 1 and some punctuation
can take narrower forms. Wide forms need a preceding character, so they
stay plain at the start of a line. Spaces break the sequence.
Combining marks let it continue.

Healing uses the OpenType `calt` feature and is on by default. In an editor,
disable **Contextual Alternates** or turn off `calt` to use the plain forms.
The weight and FRAG axes remain available with either setting.
