import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader.textlog import (KIND_MESSAGE, KIND_PORTRAIT, KIND_REPLY, KIND_SHOW_REPLIES, KIND_TEXT, Dialogue,
                                 TextBuffer, TextRecord, parse_records, shown, writing)


def record(kind, text="", value=0, pointer=0):
    data = text.encode("cp437")
    return bytes((0xFE, kind)) + struct.pack("<IHH", pointer, value, len(data)) + data


class ParseTests(unittest.TestCase):
    def test_records(self):
        data = record(KIND_PORTRAIT, value=119) + record(KIND_TEXT, "Watch and enjoy! ", 115)
        self.assertEqual(parse_records(data), [TextRecord(KIND_PORTRAIT, 0, 119, ""),
                                               TextRecord(KIND_TEXT, 0, 115, "Watch and enjoy! ")])

    def test_buffer_wraps_around(self):
        mem = bytearray(0x3000)
        hdr, buf, size = 0x100, 0x1000, 64
        struct.pack_into("<H", mem, hdr + 20, 0)  # header at offset 0 of its segment
        struct.pack_into("<HHH", mem, hdr + 126, 50, buf - hdr, size)
        tb = TextBuffer(lambda a, n: bytes(mem[a:a + n]), hdr)
        rec = record(KIND_MESSAGE, "NO PATH FROM HERE")  # 27 bytes, from position 50: wraps at 64
        for i, b in enumerate(rec):
            mem[buf + (50 + i) % size] = b
        struct.pack_into("<H", mem, hdr + 126, 50 + len(rec))
        self.assertEqual(tb.poll(), [TextRecord(KIND_MESSAGE, 0, 0, "NO PATH FROM HERE")])
        self.assertEqual(tb.poll(), [])

    def test_an_overrun_finds_the_first_whole_record(self):
        """#1130: two bytes lost from the first record bare an FE in its pointer, with a length no
        helper writes: that is no mark, and the twenty whole records after it are all read."""
        mem = bytearray(0x4000)
        hdr, buf, size = 0x100, 0x1000, 2048
        struct.pack_into("<HHH", mem, hdr + 126, 0, buf - hdr, size)
        tb = TextBuffer(lambda a, n: bytes(mem[a:a + n]), hdr)
        stream = record(KIND_MESSAGE, "AB" + "x" * 38, pointer=0x300002FE)
        stream += b"".join(record(KIND_MESSAGE, f"{n:02d}" + "y" * 88) for n in range(20))
        self.assertEqual(len(stream), size + 2)
        for i, b in enumerate(stream):
            mem[buf + i % size] = b
        struct.pack_into("<H", mem, hdr + 126, len(stream) % 0x10000)
        got = tb.poll()
        self.assertEqual(tb.missed, 2)
        self.assertEqual([r.text[:2] for r in got], [f"{n:02d}" for n in range(20)])

    def test_a_cut_record_too_short_still_stops(self):
        whole = record(KIND_TEXT, "z" * 30)
        self.assertEqual(parse_records(whole[:-5], cut=True), [])
        self.assertEqual(parse_records(whole, cut=True), [TextRecord(KIND_TEXT, 0, 0, "z" * 30)])


class DialogueTests(unittest.TestCase):
    def test_pieces_make_one_entry_per_window(self):
        d = Dialogue()
        out = []
        for rec in (TextRecord(KIND_PORTRAIT, 0, 119, ""), TextRecord(KIND_TEXT, 0, 115, "Do not worry, "),
                    TextRecord(KIND_TEXT, 0, 115, "Gerakis"), TextRecord(KIND_TEXT, 0, 115, ". Stand back."),
                    TextRecord(KIND_TEXT, 0, 115, "END"), TextRecord(KIND_TEXT, 0, 115, "CLOSE")):
            out += d.add(rec, 1.0)
        self.assertEqual([(e.portrait, e.text) for e in out], [(119, "Do not worry, Gerakis. Stand back.")])

    def test_a_face_named_before_the_words_end_is_theirs(self):
        """Some scripts name the speaker between the words and their END (Wake's GPL 173, "But, Romila...."): the
        window shows them under that face, and so does the Journal. The emblem (0) starts a new talk."""
        d = Dialogue()
        out = []
        for face, text in ((151, ""), (0, "It is a blow."), (0, "END"), (0, "But, Romila...."), (110, ""),
                           (0, " How can we hope to fight him?"), (0, "END"), (0, "We will."), (151, ""), (0, "END"),
                           (0, "Halt!"), (None, ""), (0, "You see a door."), (0, "END")):
            rec = (TextRecord(KIND_TEXT, 0, 115, text) if text else TextRecord(KIND_PORTRAIT, 0, face or 0, ""))
            out += d.add(rec, 1.0)
        self.assertEqual([(e.portrait, e.text) for e in out], [
            (151, "It is a blow."), (110, "But, Romila.... How can we hope to fight him?"), (151, "We will."),
            (151, "Halt!"), (0, "You see a door.")])

    def test_replies_and_idle(self):
        d = Dialogue()
        d.add(TextRecord(KIND_PORTRAIT, 0, 7, ""), 1.0)
        d.add(TextRecord(KIND_TEXT, 0, 115, "Who goes there?"), 1.0)
        d.add(TextRecord(KIND_REPLY, 0, 0, "Answer"), 1.0)  # the list's title comes first
        d.add(TextRecord(KIND_REPLY, 0, 0, "A friend"), 1.0)
        d.add(TextRecord(KIND_REPLY, 0, 0, "Leave us alone"), 1.0)
        self.assertEqual(d.idle(1.5), [])
        (entry,) = d.idle(3.0)
        self.assertEqual((entry.portrait, entry.text, entry.title, entry.replies),
                         (7, "Who goes there?", "Answer", ["A friend", "Leave us alone"]))

    def test_showing_the_replies_completes_the_entry(self):
        d = Dialogue()
        d.add(TextRecord(KIND_PORTRAIT, 0, 0, ""), 1.0)
        d.add(TextRecord(KIND_TEXT, 0, 98, "Yell something back at the Announcer?"), 1.0)
        for text in ("Answer Yes or No", "Yes", "No"):
            d.add(TextRecord(KIND_REPLY, 0, 0, text), 1.0)
        (entry,) = d.add(TextRecord(KIND_SHOW_REPLIES, 0, 0, ""), 1.0)
        self.assertEqual((entry.title, entry.replies), ("Answer Yes or No", ["Yes", "No"]))

    def test_words_before_their_speakers_face(self):
        """Matthias answers the Lord Warrior: his face comes up after his words, before the click (GPL 164 at 54Fh)."""
        d = Dialogue()
        out = []
        for kind, value, text in (
                (KIND_PORTRAIT, 47, ""), (KIND_TEXT, 115, "Simple fools!"), (KIND_TEXT, 115, "END"),
                (KIND_TEXT, 115, "You are the fool, "), (KIND_TEXT, 115, "Lord Warrior!"), (KIND_PORTRAIT, 8, ""),
                (KIND_TEXT, 115, "END"), (KIND_PORTRAIT, 47, ""), (KIND_TEXT, 115, "Old toad!"), (KIND_TEXT, 115, "END"),
                (KIND_TEXT, 98, "You give her the coins."), (KIND_PORTRAIT, 77, ""), (KIND_TEXT, 115, "\n"),
                (KIND_TEXT, 98, "Eat it in good health."), (KIND_TEXT, 115, "END")):
            out += d.add(TextRecord(kind, 0, value, text), 1.0)
        self.assertEqual([(e.portrait, e.text) for e in out],
                         [(47, "Simple fools!"), (8, "You are the fool, Lord Warrior!"), (47, "Old toad!"),
                          (47, "You give her the coins."), (77, "Eat it in good health.")])

    def test_a_page_of_writing_is_an_entry_of_its_own(self):
        """Wake of the Ravager sends BOOK before a letter's or a book's words, and MAP and a number for a drawn map."""
        d = Dialogue()
        out = []
        for text in ("A letter lies here.", "BOOK", "Bakula,", "\n", "You are to meet him.", "END", "MAP 21950",
                     "MAP of Tyr", "END"):
            out += d.add(TextRecord(KIND_TEXT, 0, 98, text), 1.0)
        self.assertEqual([e.text for e in out],
                         ["A letter lies here.", "BOOKBakula,\nYou are to meet him.", "MAP of Tyr"])
        self.assertEqual([writing(e.text) for e in out], [None, "Bakula,\nYou are to meet him.", None])
        self.assertEqual([shown(e.text) for e in out],
                         ["A letter lies here.", "Bakula,\nYou are to meet him.", "MAP of Tyr"])


if __name__ == "__main__":
    unittest.main()
