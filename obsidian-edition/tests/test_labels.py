"""Names floating over figures (labels.py): their masks, and the slots in DSCLOG's header."""

import struct
import unittest
from unittest import mock

from dsloader import combatlog, dicelog, labels, shadows

HDR, BASE, DAC, TAIL, SLOTS_OFF = 0x2000, 0x1F00, 0x3000, 0x350, 0x20


class Font:
    """Every letter 3 pixels wide, ink in its middle column, 9 rows high."""
    height = 9

    def glyph(self, ch):
        return 3, bytes((0, combatlog.FONT_INK, 0) * self.height)


class Guest:
    def __init__(self):
        self.mem = bytearray(0x4000)
        self.writes = []
        struct.pack_into("<H", self.mem, HDR + combatlog.TSR_HDR_OFF, HDR - BASE)
        struct.pack_into("<H", self.mem, HDR + combatlog.TSR_DAC, DAC - BASE)
        struct.pack_into("<H", self.mem, HDR + combatlog.TSR_FAR_SEG, BASE // 16)  # (DAC's: the far block)
        struct.pack_into("<H", self.mem, HDR + labels.TSR_TAIL_SEG, TAIL)  # (the slots': the tail)
        struct.pack_into("<H", self.mem, HDR + labels.TSR_LABELS, SLOTS_OFF)
        for i in range(256):
            self.mem[DAC + i * 3:DAC + i * 3 + 3] = bytes((i // 4,) * 3)  # (a grey ramp)

    def read(self, at, n):
        return bytes(self.mem[at:at + n])

    def write(self, at, data):
        self.writes.append((at, bytes(data)))
        self.mem[at:at + len(data)] = data


def slot(guest, n):
    return guest.read(TAIL * 16 + SLOTS_OFF + n * labels.SIZE, labels.SIZE)


class LabelTests(unittest.TestCase):
    def test_masks(self):
        """The ink where the font's is, a pixel in from the edge; the edge round it, not on it."""
        w, h, ink, edge = labels.masks(Font(), "ab")
        self.assertEqual((w, h), (8, 11))
        bit = lambda mask, x, y: bool(mask[y * labels.ROW + x // 8] >> (x % 8) & 1)
        self.assertEqual([x for x in range(w) if bit(ink, x, 5)], [2, 5])
        self.assertEqual([x for x in range(w) if bit(edge, x, 5)], [1, 3, 4, 6])
        self.assertTrue(bit(edge, 2, 0) and bit(edge, 2, 10) and not bit(ink, 2, 0))

    def test_long_names_fit(self):
        font = Font()
        self.assertEqual(labels.fit(font, "Miss"), "Miss")
        name = labels.fit(font, "Conjure Lesser Water Elemental Protection From Everything At Once")
        self.assertLessEqual(labels.width(font, name), labels.WIDTH_MOST)
        self.assertTrue(name.startswith("Lesser Water Elem."))

    def test_none_under_the_load_window(self):
        """F9 soon after F5: "Quick save" over the leader came off with the LOAD window up, and the map was drawn over it."""
        guest = Guest()
        log = object.__new__(dicelog.DiceLog)
        log.proficient = mock.Mock(**{"mind.pending": False})
        log.__dict__.update(_trip=None, _quick_dir="there", game_dir="there", tsr_hdr=HDR, guest=guest, floating_names=True,
                            game=mock.Mock(guest=guest), _labels=labels.Labels(), _labels_font_tried=True, _panel=mock.Mock(),
                            _shadows=mock.Mock(), _big=mock.Mock(), _large=mock.Mock(), species=mock.Mock(), _casts=mock.Mock(), hit_hover=True)
        log._labels.font = Font()
        log.game.whose_turn.return_value = 0
        log.quicksave = mock.Mock(log_going=False, load_up=False, label="Quick save", **{"tick.return_value": []})
        log._quick_pass(False, 1.0)
        self.assertTrue(slot(guest, 0)[0])
        guest.write(HDR + shadows.TSR_VIEW_REDRAW, b"\0\0")
        log.quicksave.log_going = log.quicksave.load_up = True
        log.quicksave.label = "Quick save"  # (a save that ends in the pass that asks for the window)
        log.quicksave.log_hidden.side_effect = lambda gd: self.assertEqual(  # (off, and the map drawn again, before the window)
            (slot(guest, 0)[0], guest.read(HDR + shadows.TSR_VIEW_REDRAW, 2)), (0, b"\1\0"))
        log._quick_pass(False, 1.5)
        log.quicksave.log_hidden.assert_called_once()
        guest.writes.clear()
        log.quicksave.log_going = False
        log._quick_pass(False, 1.6)
        self.assertEqual(log._drawn(9.0), [])
        log._hover_pass(9.0)
        log._usable_key(9.0)
        self.assertEqual(guest.writes, [])
        log._big.update.assert_called_once()  # (the rules' tables go on)

    def test_a_slow_pass_does_not_eat_a_text(self):
        """The first spell after a start: the pass took longer than its texts last, and they were off before they were seen."""
        guest = Guest()
        log = object.__new__(dicelog.DiceLog)
        log.__dict__.update(tsr_hdr=HDR, floating_names=True, game=mock.Mock(guest=guest), _labels=labels.Labels(), _labels_font_tried=True,
                            quicksave=mock.Mock(load_up=False), _by_the_clock=True)
        log._labels.font = Font()
        with mock.patch.object(dicelog.time, "monotonic", return_value=13.0):
            log._float(5, "Slow", labels.RESULT_INK, 10.0)
        log._labels.tick(guest, HDR, 13.1)
        self.assertTrue(slot(guest, 0)[0])
        log._labels.tick(guest, HDR, 13.0 + labels.SHOW_FOR)
        self.assertFalse(slot(guest, 0)[0])

    def test_show_and_tick(self):
        """A label's slot: its number written last (DSCLOG never puts a half-written one); the same
        text over the same figure kept longer; a full set's oldest taken; gone when its time is up."""
        guest, lab = Guest(), labels.Labels()
        lab.font = Font()
        lab.show(guest, HDR, 0x25, "Miss", labels.MISS_INK, 10.0)
        number, w, h, up, ink, edge, thing = struct.unpack_from("<BBBBBBH", slot(guest, 0))
        self.assertEqual((number, w, h, up, thing), (1, 14, 11, labels.UP, 0x25))
        self.assertEqual((ink, edge), (combatlog.nearest(guest.read(DAC, 768), labels.MISS_INK),
                                       combatlog.nearest(guest.read(DAC, 768), labels.EDGE)))
        self.assertEqual(guest.writes[0], (TAIL * 16 + SLOTS_OFF, b"\0"))
        self.assertEqual(guest.writes[-1], (TAIL * 16 + SLOTS_OFF, b"\1"))
        lab.show(guest, HDR, 0x25, "Miss", labels.MISS_INK, 11.0)  # (kept longer, not written again)
        self.assertEqual(slot(guest, 0)[0], 1)
        lab.show(guest, HDR, 2, "Enlarge", labels.SPELL_INK, 11.2)
        lab.show(guest, HDR, 3, "Friends", labels.SPELL_INK, 11.4)
        lab.show(guest, HDR, 4, "Bless", labels.SPELL_INK, 11.5)
        lab.show(guest, HDR, 5, "Haste", labels.SPELL_INK, 11.6)  # (the oldest's slot: the miss's)
        things = [struct.unpack_from("<H", slot(guest, n), 6)[0] for n in range(labels.SLOTS)]
        self.assertEqual(things, [5, 2, 3, 4])
        lab.tick(guest, HDR, 11.2 + labels.SHOW_FOR)
        self.assertEqual([slot(guest, n)[0] for n in range(labels.SLOTS)], [5, 0, 3, 4])
        lab.on = False
        lab.tick(guest, HDR, 11.3)
        self.assertEqual(slot(guest, 0)[0], 0)
        lab.show(guest, HDR, 2, "Enlarge", labels.SPELL_INK, 12.0)  # (switched off: none)
        self.assertEqual([slot(guest, n)[0] for n in range(2)], [0, 0])

    def test_charge_first(self):
        """A charge used stays CHARGE_FOR seconds and no "Miss" or spell's name replaces it, over its
        figure or as the oldest of a full set; a newer charge over the same figure does."""
        guest, lab = Guest(), labels.Labels()
        lab.font = Font()
        thing = lambda n: struct.unpack_from("<H", slot(guest, n), 6)[0]
        text_ink = lambda n: slot(guest, n)[4]
        lab.show(guest, HDR, 0x25, "Armor: 7 left", labels.CHARGE_INK, 10.0, priority=1)
        lab.show(guest, HDR, 0x25, "Miss", labels.MISS_INK, 10.5)  # (left out: the charge shows)
        self.assertEqual(text_ink(0), combatlog.nearest(guest.read(DAC, 768), labels.CHARGE_INK))
        lab.show(guest, HDR, 2, "Miss", labels.MISS_INK, 10.6)
        lab.show(guest, HDR, 3, "Miss", labels.MISS_INK, 10.7)
        lab.show(guest, HDR, 4, "Miss", labels.MISS_INK, 10.8)
        lab.show(guest, HDR, 5, "Miss", labels.MISS_INK, 10.9)  # (the oldest miss's slot, not the charge's)
        self.assertEqual([thing(n) for n in range(labels.SLOTS)], [0x25, 5, 3, 4])
        lab.show(guest, HDR, 0x25, "Armor: 6 left", labels.CHARGE_INK, 11.0, priority=1)
        lab.tick(guest, HDR, 11.0 + labels.SHOW_FOR)
        self.assertEqual([slot(guest, n)[0] != 0 for n in range(2)], [True, False])
        lab.tick(guest, HDR, 11.0 + labels.CHARGE_FOR)
        self.assertEqual(slot(guest, 0)[0], 0)

    def test_a_name_can_be_clicked(self):
        """LBL_CLICK: a bit for each slot with a thing's name in it, off while the slot is rewritten and for any other label."""
        guest, lab = Guest(), labels.Labels()
        lab.font = Font()
        mask = lambda: guest.read(TAIL * 16 + SLOTS_OFF + labels.CLICK, 1)[0]
        lab.show(guest, HDR, 2, "Miss", labels.MISS_INK, 1.0)
        self.assertEqual(mask(), 0)
        lab.names(guest, HDR, [(5, "Door", labels.MISS_INK, 20), (6, "Chest", labels.MISS_INK, 30)], 1.0)
        self.assertEqual((mask(), lab.named()), (0b110, {5: 20, 6: 30}))
        guest.writes.clear()
        lab.names(guest, HDR, [(5, "Door", labels.MISS_INK, 32), (6, "Chest", labels.MISS_INK, 30)], 1.1)  # (moved up)
        self.assertEqual((mask(), lab.named(), slot(guest, 1)[3]), (0b110, {5: 32, 6: 30}, 32))
        at = TAIL * 16 + SLOTS_OFF
        self.assertEqual(guest.writes[:2], [(at + labels.CLICK, b"\4"), (at + labels.SIZE, b"\0")])
        self.assertEqual(guest.writes[-1], (at + labels.CLICK, b"\6"))
        lab.show(guest, HDR, 7, "Miss", labels.MISS_INK, 1.2)
        lab.show(guest, HDR, 8, "Miss", labels.MISS_INK, 1.2)  # (no slot free: a name's)
        self.assertEqual(bin(mask()).count("1"), 1)
        lab.names(guest, HDR, [], 1.3)
        self.assertEqual((mask(), lab.named()), (0, {}))

    def test_a_restarted_loader_clears_the_clicks(self):
        guest, lab = Guest(), labels.Labels()
        guest.mem[TAIL * 16 + SLOTS_OFF + labels.CLICK] = 0b1010
        lab.tick(guest, HDR, 1.0)
        self.assertEqual(guest.read(TAIL * 16 + SLOTS_OFF + labels.CLICK, 1), b"\0")

    def recompiled(self):
        """The labels with Recompiled as the program, and what it does with a label it takes."""
        guest, lab = Guest(), labels.Labels()
        lab.font, lab.recompiled = Font(), True

        def take():
            out = []
            for n in range(labels.SLOTS):
                s = slot(guest, n)
                if s[0] and s[labels.MARK] and not s[labels.MARK + 1] & labels.TAKEN:
                    guest.mem[TAIL * 16 + SLOTS_OFF + n * labels.SIZE + labels.MARK + 1] |= labels.TAKEN
                    out.append((struct.unpack_from("<H", s, 6)[0], s[labels.MARK], s[labels.MARK + 1]))
            return out
        return guest, lab, take

    def test_recompiled_takes_every_blow(self):
        """Six misses at one figure, and a number: each written with its mark, its slot free once it is taken."""
        guest, lab, take = self.recompiled()
        for i in range(6):
            lab.show(guest, HDR, 5, "Miss", labels.MISS_INK, 10.0 + i / 100)
        self.assertEqual(take(), [(5, labels.WORD, 12)] * 4)
        lab.show(guest, HDR, 6, "17", labels.DAMAGE_INK, 10.1, number=True)
        self.assertEqual(take(), [(5, labels.WORD, 12)] * 2 + [(6, labels.NUMBER, 12)])
        lab.tick(guest, HDR, 10.2)
        self.assertEqual([slot(guest, n)[0] for n in range(labels.SLOTS)], [0] * 4)
        lab.hover(guest, HDR, 5, "65%", labels.MISS_INK, 10.3)  # (the pointer's chance waits for them)
        self.assertFalse(slot(guest, 0)[0])
        lab.hover(guest, HDR, 5, "65%", labels.MISS_INK, 11.4)
        self.assertEqual((slot(guest, 0)[0] != 0, slot(guest, 0)[labels.MARK]), (True, 0))
        lab.clear(guest, HDR)  # (a window: those the program keeps go too)
        self.assertEqual(take(), [(0, labels.NONE, 1)])

    def test_the_same_colors_in_both_games(self):
        """Recompiled gets the ink in full color, whatever the palette has; DOSBox gets a green of the palette's for healing."""
        guest, lab, _ = self.recompiled()
        lab.show(guest, HDR, 5, "+4", labels.HEAL_INK, 10.0, number=True)
        s, at = slot(guest, 0), labels.MARK_FULL
        self.assertEqual((s[at:at + 2], s[at + labels.ROW:at + labels.ROW + 2]), (bytes((85, 255)), bytes((85, 1))))
        dac = bytearray(768)
        dac[100 * 3:100 * 3 + 3] = bytes((43, 42, 35))  # (the grey that was nearest in Tyr)
        dac[120 * 3:120 * 3 + 3] = bytes((1, 50, 0))
        self.assertEqual(labels.ink(bytes(dac), labels.HEAL_INK, 32), 120)
        dac[120 * 3:120 * 3 + 3] = bytes(3)
        self.assertEqual(labels.ink(bytes(dac), labels.HEAL_INK, 32), 100)

    def test_standing_names_in_full_color(self):
        """A program that takes it gets a standing name's full color and the palette's nearest, where its ink never has any; others don't."""
        guest = Guest()
        lab = labels.Labels()
        lab.font = Font()
        lab.names(guest, HDR, [(5, "Chest", (255, 236, 170), labels.UP)], 10.0)
        self.assertEqual(slot(guest, 0)[labels.STANDS:labels.STANDS + labels.ROW], bytes(labels.ROW))
        with mock.patch.object(combatlog, "takes_colors", return_value=True):
            lab.names(guest, HDR, [(5, "Chest", (255, 236, 170), labels.UP + 3)], 10.1)
        s = slot(guest, 0)
        near = combatlog.dac_rgb(guest.read(DAC, 768), s[4])
        self.assertEqual(s[labels.STANDS:labels.STANDS + labels.ROW], bytes((1, 255, 236, 170, *near)) + bytes(labels.ROW - 7))
        self.assertFalse(any(labels.masks(lab.font, "Wq|")[2][:labels.ROW]))

    def test_a_program_that_takes_none(self):
        """An older Recompiled, or its window with another screen up: the labels stand in their slots as in DOSBox."""
        guest, lab, take = self.recompiled()
        lab.show(guest, HDR, 5, "Miss", labels.MISS_INK, 10.0)
        lab.tick(guest, HDR, 10.6)
        self.assertIs(lab.moves, False)
        lab.show(guest, HDR, 5, "Miss", labels.MISS_INK, 10.7)
        lab.show(guest, HDR, 5, "Bless", labels.SPELL_INK, 10.8)
        self.assertEqual([slot(guest, n)[0] != 0 for n in range(2)], [True, False])
        self.assertEqual(len(take()), 1)  # (the map's screen back)
        lab.tick(guest, HDR, 10.9)
        self.assertIs(lab.moves, True)

    def test_dosbox_gets_no_mark(self):
        guest, lab = Guest(), labels.Labels()
        lab.font = Font()
        lab.show(guest, HDR, 5, "Miss", labels.MISS_INK, 10.0)
        self.assertEqual(slot(guest, 0)[labels.MARK:labels.MARK + 2], b"\0\0")

    def test_what_came_of_a_spell_is_never_cut(self):
        font = Font()
        self.assertEqual(labels.about(font, "Slow", "saved"), "Slow: saved")
        text = labels.about(font, "Conjure Lesser Water Elemental From Everything", "unaffected")
        self.assertTrue(text.endswith(".: unaffected"), text)
        self.assertLessEqual(labels.width(font, text), labels.MARKED_MOST)

    def test_place(self):
        """As DSCLOG's LABEL_WHERE: over the feet, kept on the screen; under the feet near the view's top."""
        self.assertEqual(labels.place((100, 150), (40, 11), 34), (80, 105))
        self.assertEqual(labels.place((5, 150), (40, 11), 34), (0, 105))
        self.assertEqual(labels.place((315, 150), (40, 11), 34), (280, 105))
        self.assertEqual(labels.place((100, 60), (40, 11), 34), (80, 62))
        self.assertIsNone(labels.place((100, -5), (40, 11), 34))
        self.assertEqual(labels.box(Font(), "ab"), labels.masks(Font(), "ab")[:2])


if __name__ == "__main__":
    unittest.main()
