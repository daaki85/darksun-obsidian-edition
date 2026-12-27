"""Codex's #950: Celgor's questions to Dinos and the Trustee stayed in the menu after they were answered,
where the game's own questions and Semyon's go until the next talk. Celgor's now have flags of their own
(those Kalzith's questions had), cleared as each is answered. Checked on the game's own scripts."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gff, gpl, kalzith, pensasks
from dsloader.files import find_file

SL = os.getenv("DSUN_SL")
SET, MENU, FLAG, SET_FLAG = 0x16, 0x48, 0x8D, 13


@unittest.skipUnless(SL and find_file(SL, "GPLDATA.GFF"), "needs DSUN_SL")
class CelgorAskedOnceTests(unittest.TestCase):
    def test_each_answer_clears_its_flag(self):
        with open(find_file(SL, "GPLDATA.GFF"), "rb") as f:
            data = f.read()
        chunks = gff.read_gff(data)
        field_types = next((v for k, v in chunks.items() if k[0] == "GPLX"), b"")[gpl.FIELD_TYPES_AT:]
        for vulture in (True, False):
            out = kalzith.script_chunks(data, vulture=vulture)
            for number, asks in ((pensasks.DINOS_SCRIPT, pensasks.DINOS_ASKS),
                                 (pensasks.TRUSTEE_SCRIPT, pensasks.TRUSTEE_ASKS)):
                script = out[("GPL ", number)]
                for ask in asks:
                    with self.subTest(vulture=vulture, script=number, ask=ask.text.strip()):
                        self.assertIsNotNone(ask.flag)
                        start = len(chunks[("GPL ", number)])  # (the Loader's code, after the game's)
                        ops = gpl.decode(script[start:], field_types)
                        menu = next(o for o in ops if o.code == MENU
                                    and any(r["text"] == ("str", ask.text) for r in o.args[0]["replies"]))
                        reply = next(r for r in menu.args[0]["replies"] if r["text"] == ("str", ask.text))
                        self.assertEqual(reply["if"], ("var", FLAG, ask.flag))  # (shown by its flag)
                        # (an answer may be where the game's menu was: pensasks._in_old_menu; decoded from there
                        # to the end of the game's part, else from the Loader's)
                        at = reply["goto"][1]
                        body = gpl.decode(script[at:start] if at < start else script[at:], field_types)
                        body = body[:next(i for i, o in enumerate(body) if o.code == 0x15) + 1]
                        self.assertIn((SET, [("n", 0), ("var", SET_FLAG, ask.flag)]),
                                      [(o.code, o.args) for o in body])  # (answered: gone for this talk)
                        sets = [(o.code, o.args) for o in ops]
                        self.assertIn((SET, [("n", 1), ("var", SET_FLAG, ask.flag)]), sets)  # (set as the menu's part starts)

    def test_flags_distinct(self):
        flags = [a.flag for a in pensasks.DINOS_ASKS + pensasks.TRUSTEE_ASKS]
        self.assertEqual(sorted(flags), [766, 767, 768, 769, 773, 774])


if __name__ == "__main__":
    unittest.main()
