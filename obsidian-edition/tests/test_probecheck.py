"""The script probes' check (playtest/probecheck.py, issue #1234): a probe a byte short is refused.

kalprobe.py (Shattered Lands) and ravprobe.py (Wake of the Ravager) both write the probe followed by return
and exit; a 5Eh move with a number a byte short swallows them and the game stops at the Talk."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "playtest"))
import probecheck  # noqa: E402


def probe(hexes):
    return bytes.fromhex(hexes) + probecheck.END


class ProbeCheck(unittest.TestCase):
    def test_whole_moves_pass(self):
        # The Cliff near Toma and the Far Sands camp (Shattered Lands), and the Cloud (Wake of the Ravager).
        for hexes in ("5e7ffe0001002f00398f00", "5e7ffe0013001f00238f00", "5e7ffe00420055000f8f00"):
            self.assertIsNone(probecheck.problem(probe(hexes)), hexes)

    def test_move_a_byte_short_is_refused(self):
        # The two jumps as #1233's log gave them: regions 256 and 4864, the return read as the last number.
        for hexes in ("5e7ffe01002f00398f00", "5e7ffe13001f00238f00"):
            self.assertIn("ate the probe's return", probecheck.problem(probe(hexes)), hexes)

    def test_ravjump_move_passes(self):
        import ravjump  # (Wake of the Ravager's jump, the same 5Eh move)
        code = ravjump.move(0x42, 85, 15)
        self.assertIsNone(probecheck.problem(code))

    def test_empty_probe_passes(self):
        self.assertIsNone(probecheck.problem(probecheck.END))


if __name__ == "__main__":
    unittest.main()
