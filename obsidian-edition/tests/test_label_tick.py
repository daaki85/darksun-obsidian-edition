"""The helpers' timer work on the labels (LABEL_STAMP in dos/dsclog.asm and dos/dsclog2.asm, run from
the timer's interrupt as well as the map's loop) must leave the interrupted game as it was, all 32 bits
of every register: LP_VROW and LABEL_PUT work in EAX and ECX, and with PUSHA alone (2026-11-28 to
2026-11-29) the high words of those were lost under the game's own long arithmetic. A Wake of the
Ravager fight with the dice log attached (the Loader writing "Miss" and spell names) then hung, died on
"Illegal GRP4 Call", printed "Stack overflow!" or wrote over the game's data and the helper itself.

The sequel's LABEL_STAMP reaches the tail's LABEL_PUT through TAIL_CALL and FAR_NEAR, whose call word is
one for all callers: FAR_NEAR must set it in one instruction and give back the word it found, or a tick
between the game's setting and its call would send the game's call to LABEL_PUT."""

import os
import re
import unittest

DOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "dos")
TOP = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*:")


def _text(asm):
    return open(os.path.join(DOS, asm), encoding="latin-1").read()


def routine(asm, name):
    """The lines of routine NAME (from its label to the next top-level label), comments cut."""
    lines = _text(asm).splitlines()
    start = lines.index(name + ":")
    body = []
    for line in lines[start + 1:]:
        if TOP.match(line):
            break
        body.append(line.split(";")[0].strip().lower())
    return body


class LabelStampTests(unittest.TestCase):
    def test_stamp_keeps_all_32_bits(self):
        for asm in ("dsclog.asm", "dsclog2.asm"):
            with self.subTest(asm=asm):
                stamp = routine(asm, "label_stamp")
                self.assertIn("pushad", stamp)
                self.assertIn("popad", stamp)
                self.assertNotIn("pusha", stamp)

    def test_far_near_survives_an_interrupt(self):
        body = _text("dsclog2.asm").split("%macro FAR_NEAR 0", 1)[1].split("%endmacro", 1)[0]
        lines = [l.split(";")[0].strip() for l in body.splitlines()]
        self.assertIn("xchg ax, [cs:%%to]", lines)
        self.assertNotIn("mov [cs:%%to], ax", lines)
        self.assertIn("pop word [cs:%%to]", lines)          # (the word an interrupted one set, given back)


if __name__ == "__main__":
    unittest.main()
