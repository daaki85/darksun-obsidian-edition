"""The spell review's descriptions for the sequel (ravtexts): Shattered Lands' mended texts for the spells whose
rules were ported, and the 8th- and 9th-level spells' own in place of the game's placeholders."""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import gff, ravager, ravtexts, spelltexts  # noqa: E402

WOTR = os.environ.get("DSUN_WOTR")


def box_lines(text, first=20, width=25):
    """TEXT wrapped as the USE box wraps it, about: 25 letters a line, fewer beside the icon (read off the boxes of
    Bigby's Clenched Fist, Mass Charm and Mind Blank, played 2026-12-17: Mind Blank's 165 letters took 8 lines)."""
    lines, line = [], ""
    for word in text.replace(":  ", ":\0").split():
        word = word.replace("\0", "  ")
        room = first if not lines else width
        if line and len(line) + 1 + len(word) > room:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}" if line else word
    return lines + [line]



class TextsTests(unittest.TestCase):
    def test_game_form(self):
        for (kind, number), text in ravtexts.chunks().items():
            self.assertEqual(kind, "SPIN")
            self.assertTrue(text.endswith(b"\r\n"), number)
            self.assertLessEqual(len(text), 190, number)  # (the USE box: 7 lines of about 26 letters)
            self.assertRegex(text.decode("ascii"), r"^[A-Z',. -]+:  \S", number)
            self.assertNotIn(b"%", text, number)  # (the game's box prints none)
            if number - 1 in ravtexts.OWN:  # (Shattered Lands' shared texts: checked in play, the report)
                self.assertLessEqual(len(box_lines(text.decode("ascii"))), 7, number)


    def test_shared_are_shattered_lands(self):
        got = ravtexts.chunks()
        self.assertEqual(got[("SPIN", 24)], spelltexts.MANUAL_TEXTS[24].encode() + b"\r\n")  # Strength
        self.assertEqual(got[("SPIN", 137)], spelltexts.SIZE_TEXTS[87].encode() + b"\r\n")  # priest Hold Person
        self.assertEqual(got[("SPIN", 216)], spelltexts.TEXTS[210].encode() + b"\r\n")  # Water of Life

    def test_shared_spell_descriptions(self):
        # SPIN numbers in the two games, checked independently of ravtexts.SHARED.
        sl, wake = spelltexts.chunks(), ravtexts.chunks()
        for first, second, name, details in (
            (9, 9, "MAGIC MISSILE", ("1 missile at 1st level", "1 more every 2 levels", "up to 5", "2 to 5 pts")),
            (18, 18, "INVISIBILITY", ("Foes who can't see", "-4 to hit", "attacks or casts a spell at an enemy")),
            (20, 20, "MIRROR IMAGE", ("1 to 4 images", "1 for every 3 caster levels")),
            (75, 121, "INVISIBILITY TO UNDEAD", ("from undead until it attacks or casts a spell at an enemy",)),
            (164, 261, "EGO WHIP", ("can't attack or cast harmful spells for 1 to 4 rounds",)),
            (166, 263, "INTELLECT FORTRESS", ("party members within 1 square", "psionicist pays the PSP cost")),
        ):
            with self.subTest(name=name):
                raw = sl["SPIN", first]
                self.assertEqual(raw, wake["SPIN", second])
                self.assertTrue(raw.endswith(b"\r\n"))
                text = raw[:-2].decode("ascii")
                self.assertTrue(text.startswith(name + ":  "))
                for detail in details:
                    self.assertIn(detail, text)
                self.assertLessEqual(len(text), 163)
                self.assertLessEqual(len(box_lines(text)), 7, text)
                self.assertNotRegex(text.lower(), r"stun|movement|friendly|thac0|6 rounds|all minds")
        self.assertNotRegex(sl["SPIN", 20].lower(), rb"maximum|up to|at most")

    def test_names_match(self):
        """Each text names its own spell (the sequel's 2: Charm Person; 94, Mass Charm, had Charm Person's)."""
        got = ravtexts.chunks()
        self.assertTrue(got[("SPIN", 3)].startswith(b"CHARM PERSON:"))
        self.assertTrue(got[("SPIN", 95)].startswith(b"MASS CHARM:"))
        self.assertTrue(got[("SPIN", 96)].startswith(b"MIND BLANK:"))
        self.assertNotIn(b"psionicist", got[("SPIN", 96)])

    def test_turn_undead(self):
        """The Turn Undead button's description, and the three patches that bring its right click there: what the
        button asks for passes the item powers' compare as less than 140h, and comes out as its element's icon."""
        import struct
        text = ravtexts.chunks()[("SPIN", 1000)].decode("ascii")
        self.assertTrue(text.startswith("TURN UNDEAD:  "))
        self.assertLessEqual(len(box_lines(text.strip())), 7)
        now = {p.name: p.replacement for p in ravager.PATCHES if p.name.startswith("turn_info")}
        asked = struct.unpack_from("<H", now["turn_info_ask"], 1)[0]
        self.assertGreater(asked, 0x7FFF)  # (JL: less than 140h as a signed number)
        self.assertEqual(now["turn_info_pass"], b"\x7c")
        self.assertEqual(struct.unpack_from("<H", now["turn_info_icon"], 2)[0], asked - 1)

    def test_switch(self):
        self.assertEqual(ravtexts.SKIP, "spell_texts")


@unittest.skipUnless(WOTR, "needs DSUN_WOTR (Wake of the Ravager's folder)")
class CopyTests(unittest.TestCase):
    def test_in_the_copy(self):
        with open(os.path.join(WOTR, "RESOURCE.GFF"), "rb") as f:
            data = f.read()
        game = gff.read_gff(data)
        names = {s: game[("DATA", s)][0x20:0x40].split(b"\0", 1)[0].strip() for s in ravtexts.OWN}
        out, done = ravager.resources_fixed(data)
        chunks = gff.read_gff(out)
        self.assertIn(ravtexts.SKIP, done)
        for spell in ravtexts.OWN:
            self.assertNotEqual(chunks[("SPIN", spell + 1)], game[("SPIN", spell + 1)], spell)
            first = names[spell].split(b" ")[0].rstrip(b"'S").rstrip(b",")
            self.assertIn(first[:4], chunks[("SPIN", spell + 1)], spell)
        out, done = ravager.resources_fixed(data, skip={ravtexts.SKIP})
        self.assertEqual(gff.read_gff(out)[("SPIN", 94)], game[("SPIN", 94)])


if __name__ == "__main__":
    unittest.main()
