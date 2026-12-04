# SPDX-License-Identifier: AGPL-3.0-or-later
"""Checks the font generator: run with .venv/bin/python -m unittest discover -s tools/font"""
import tempfile
import unittest
from pathlib import Path

from fontTools.ttLib import TTFont

import make_font as mf


def points(polys):
    return [p for poly in polys for p in poly if p != "hole"]


class FontTest(unittest.TestCase):
    def test_ghosts_cover_every_segment(self):
        # The ghost layer only lines up if "8" / "~" light every segment the others can.
        digit_segs = set("".join(mf.DIGITS.values()))
        self.assertLessEqual(digit_segs, set(mf.DIGITS["8"]))
        letter_segs = {s for v in mf.LETTERS.values() for s in v.split()}
        self.assertLessEqual(letter_segs, set(mf.ALL_14.split()))

    def test_characters_the_watch_face_needs(self):
        time_chars = "0123456789:8"
        info_chars = "0123456789/%" + "MODIFRSATUWEH" + "".join(mf.BATTERY) + mf.HEART + mf.STEPS + mf.BOLT + mf.BELL + mf.BATTERY_CHARGING
        fonts = mf.fonts()
        for name in ("ghost8_bold.ttf",):
            for ch in time_chars:
                self.assertIn(ch, fonts[name][1], f"{name} misses {ch!r}")
        for ch in info_chars:
            self.assertIn(ch, fonts["ghost8_prop.ttf"][1], f"prop misses {ch!r}")

    def test_time_digits_are_monospaced(self):
        shapes = mf.glyph_shapes(mf.BOLD)
        widths = {shapes[c][0] for c in "0123456789 !~" + "".join(mf.LETTERS)}
        self.assertEqual(widths, {mf.DIGIT_ADVANCE})

    def test_proportional_one_is_narrower(self):
        prop = mf.fonts()["ghost8_prop.ttf"][1]
        self.assertLess(prop["1"][0], prop["8"][0])
        for ch, (adv, polys) in prop.items():
            xs = [x for x, _ in points(polys)]
            if xs:  # ink starts at the side bearing and fits the advance
                self.assertAlmostEqual(min(xs), mf.PROP_BEARING, msg=ch)
                self.assertLessEqual(max(xs), adv, msg=ch)

    def test_segments_stay_inside_the_cell(self):
        for t in (mf.BOLD, 60):
            for ch, (adv, polys) in mf.glyph_shapes(t).items():
                for x, y in points(polys):
                    self.assertTrue(0 <= x <= adv and mf.BOTTOM <= y <= mf.TOP, f"{ch!r} at {x},{y}")

    def test_built_font_maps_lower_case_and_metrics(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "f.ttf"
            style, shapes = mf.fonts()["ghost8_prop.ttf"]
            mf.build(style, shapes, path)
            font = TTFont(path)
            cmap = font.getBestCmap()
            self.assertEqual(cmap[ord("f")], cmap[ord("F")])
            self.assertIn(ord(mf.HEART), cmap)
            self.assertEqual((font["hhea"].ascent, font["hhea"].descent), (1000, 0))


if __name__ == "__main__":
    unittest.main()
