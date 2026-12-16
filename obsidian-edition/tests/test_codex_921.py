"""Codex's #921: "ns_effects" writes the effect records 113-118, not 113-116 as its descriptions said."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from dsloader import ravspells  # noqa: E402


class EffectPatchSpanTests(unittest.TestCase):
    def test_records_113_to_118(self):
        patch = ravspells.effect_patch()
        first = (patch.offset - ravspells.EFFECT_RECORDS_FILE) // ravspells.EFFECT_RECORD
        count = len(patch.replacement) // ravspells.EFFECT_RECORD
        self.assertEqual((first, first + count - 1), (113, 118))
        self.assertEqual(len(patch.replacement), 6 * ravspells.EFFECT_RECORD)

    def test_description_says_113_to_118(self):
        self.assertIn("113-118", ravspells.effect_patch.__doc__)


if __name__ == "__main__":
    unittest.main()
