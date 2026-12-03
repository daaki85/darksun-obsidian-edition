import unittest

from wide_speaker_review import check_table, validate_heading


class SpeakerHeadingTests(unittest.TestCase):
    def test_absent_heading(self):
        validate_heading(None)
        check_table(["| dynamic | none | inherited |"])

    def test_reject_displayed_placeholders(self):
        for text in ("", "   ", "Portrait", "Portrait 123", "NPC", "Actor 42", "GPL 17", "unknown"):
            with self.subTest(text=text), self.assertRaises(ValueError):
                check_table([f"| 1 | {text} | GPL 1 |"])

    def test_real_name_needs_approved_disclosure_condition(self):
        with self.assertRaises(ValueError):
            check_table(["| 1 | Uhubito | GPL 1 |"])
