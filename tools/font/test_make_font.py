# SPDX-License-Identifier: AGPL-3.0-or-later
"""Checks the font generator: run with .venv/bin/python -m unittest discover tools/font"""
import tempfile
import unittest
from pathlib import Path

from fontTools.ttLib import TTFont

import make_font as mf


class FontTest(unittest.TestCase):
    def test_ghosts_cover_every_segment(self):
        # The ghost layer only lines up if "8" / "~" light every segment the others can.
        digit_segs = set("".join(mf.DIGITS.values()))
        self.assertLessEqual(digit_segs, set(mf.DIGITS["8"]))
        letter_segs = {s for v in mf.LETTERS.values() for s in v.split()}
        self.assertLessEqual(letter_segs, set(mf.ALL_14.split()))

    def test_characters_the_watch_face_needs(self):
        needed = "0123456789:/%-! ~" + "MODIFRSATUWEH"  # digits, date, battery, weekdays DE/EN
        for style, t in mf.STYLES.items():
            shapes = mf.glyph_shapes(t)
            for ch in needed:
                self.assertIn(ch, shapes, f"{style} misses {ch!r}")

    def test_digits_are_monospaced(self):
        shapes = mf.glyph_shapes(mf.STYLES["Bold"])
        widths = {shapes[c][0] for c in "0123456789 !~" + "".join(mf.LETTERS)}
        self.assertEqual(widths, {mf.DIGIT_ADVANCE})

    def test_segments_stay_inside_the_cell(self):
        for t in mf.STYLES.values():
            for ch, (adv, polys) in mf.glyph_shapes(t).items():
                for x, y in (p for poly in polys for p in poly if p != "hole"):
                    self.assertTrue(0 <= x <= adv and mf.BOTTOM <= y <= mf.TOP, f"{ch!r} at {x},{y}")

    def test_built_font_maps_lower_case_and_metrics(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "f.ttf"
            mf.build("Bold", mf.STYLES["Bold"], path)
            font = TTFont(path)
            cmap = font.getBestCmap()
            self.assertEqual(cmap[ord("f")], cmap[ord("F")])
            self.assertEqual((font["hhea"].ascent, font["hhea"].descent), (1000, 0))


if __name__ == "__main__":
    unittest.main()
