import struct
import types
import unittest
from unittest import mock

from dsloader import kitpages, celgor, game, gpl, kalzith, rings, robes, worldgear


def _show_script() -> bytes:
    """A script laid out as the game's arena script is round the show's end: filler up to
    STEP_TEST, then its test, the Announcer's "Step forward" lines, the "end if", a return, the end."""
    head = bytes((gpl.FILL,)) * celgor.STEP_TEST
    lines = [(0x54, [("n", celgor.ANNOUNCER)]),
             (0x4F, [("n", 115), ("str", "Gladiators: Step forward, into the arena! ")]),
             (0x16, [("n", 1), ("var", 13, 16)]),
             (0x16, [("n", 1), ("var", 7, 3)])]
    test = gpl.encode_op((0x18, [("expr", ["(", celgor.FIGHTING, "==", ("n", 0), ")"])]))
    body = b"".join(gpl.encode_op(op) for op in lines)
    end_if = gpl.encode_op((0x67, []))
    at = celgor.STEP_TEST + len(test) + 3
    skip = gpl.encode_op((0x3E, [("n", at + len(body))]))
    script = head + test + skip + body + end_if + gpl.encode_op((0x15, [])) + gpl.encode_op((0x31, []))
    assert celgor.STEP_TEST + len(test) + len(skip) == celgor.STEP_AT
    return script


class ShowScriptTests(unittest.TestCase):
    """The arena's script: the show's end waits for the Loader's word (RESULT), and a won show
    has the Announcer's line, Celgor's walk to the party and his word to them."""

    def setUp(self):
        self.script = _show_script()
        self.out = celgor.with_show(self.script)
        self.ops = gpl.decode(self.out, b"")

    def test_jump(self):
        """The game's test becomes a jump past its end; what was there is left to decode."""
        jump = next(o for o in self.ops if o.at == celgor.STEP_TEST)
        self.assertEqual((jump.code, jump.args), (0x64, [("n", len(self.script))]))
        self.assertEqual(self.out[:celgor.STEP_TEST], self.script[:celgor.STEP_TEST])
        self.assertEqual(self.out[celgor.STEP_AT:len(self.script)], self.script[celgor.STEP_AT:])

    def test_once(self):
        """Unchanged if the test isn't the game's (done already, or another script)."""
        self.assertEqual(celgor.with_show(self.out), self.out)
        self.assertEqual(celgor.with_show(b"\x31"), b"\x31")

    def test_lines_after_the_word(self):
        """The game's lines, copied, only once the outcome is told (or waited for long enough)."""
        added = [o for o in self.ops if o.at >= len(self.script)]
        says = [o for o in added if o.code == 0x4F and o.args[1][0] == "str"]
        texts = " ".join(o.args[1][1] for o in says)
        self.assertIn("Step forward", texts)
        self.assertIn("rampager falls", texts)
        self.assertIn("Somehow I'm still breathing", texts)
        tests = " ".join(str(o.args) for o in added if o.code == 0x18)
        self.assertIn(str(("var", 0x87, celgor.RESULT)), tests)
        self.assertIn(str(("n", celgor.WAIT)), tests)
        self.assertIn(str(("n", celgor.WALK_WAIT)), tests)

    def test_walk(self):
        """Won: Celgor put back on the map, neutral, walking to the party, his word on arrival
        (6Fh to a part of this script), and taken off the map after it (GONE)."""
        added = [o for o in self.ops if o.at >= len(self.script)]
        made = next(o for o in added if o.code == 0x25)
        self.assertEqual(made.args[:4], [("n", -celgor.OBJECT), ("n", 1), ("n", celgor.SHOW_SPOT[0]),
                                         ("n", celgor.SHOW_SPOT[1])])
        walk = next(o for o in added if o.code == celgor.WALK)
        self.assertEqual(walk.args, [("n", celgor.BY_PARTY[0]), ("n", celgor.BY_PARTY[1]), ("n", -celgor.OBJECT)])
        arrived = next(o for o in added if o.code == celgor.ARRIVED and o.args[0][1])
        self.assertEqual(arrived.args[1:], [("n", celgor.ARENA_SCRIPT), ("n", -celgor.OBJECT)])
        there = [o for o in self.ops if o.at >= arrived.args[0][1]]
        self.assertEqual(there[0].code, 0x18)  # (only while walking: a later 6Fh of a Defiler's does nothing)
        self.assertIn((0x54, [("n", celgor.PORTRAIT)]), [(o.code, o.args) for o in there])
        self.assertIn((0x16, [("n", celgor.GONE), ("var", 7, celgor.RESULT)]), [(o.code, o.args) for o in there])
        modes = [o for o in added if o.code == celgor.SET_FIELD]
        self.assertEqual([o.args for o in modes], [[("field", celgor.OBJECT, [celgor.SIDE]), ("n", celgor.NEUTRAL)],
                                                    [("field", celgor.OBJECT, [celgor.MODE]), ("n", celgor.MOVED)]])

    def test_numbers_free(self):
        """RESULT and WAITED: past the game's scripts' numbers (0-136) and the Loader's 137."""
        self.assertEqual((celgor.RESULT, celgor.WAITED), (138, 139))


class PensTests(unittest.TestCase):
    """The pens' master script: the defiler taken off the map once Celgor died in the show."""

    def test_part(self):
        master = gpl.encode_op((0x16, [("n", 0), ("var", 7, 13)])) + gpl.encode_op((kalzith.END, []))
        out = celgor.with_pens(master)
        ops = gpl.decode(out, b"")
        self.assertEqual(ops[-1].code, kalzith.END)
        self.assertEqual(ops[1].args, [("expr", ["(", ("var", 0x87, celgor.RESULT), "==", ("n", celgor.LOST), ")"])])
        self.assertIn((0x5E, [("n", -kalzith.OBJECT)] + [("n", v) for v in celgor.GONE_AT]),
                      [(o.code, o.args) for o in ops])
        self.assertIn((0x16, [("n", celgor.LOST_GONE), ("var", 7, celgor.RESULT)]), [(o.code, o.args) for o in ops])
        self.assertEqual(celgor.with_pens(out), out)

    def test_game_from_before(self):
        """A game whose show was the game's own (RESULT UNDECIDED) has no defiler in the pens either
        (Daaki's, 2026-12-15): taken off the map, RESULT then OLD_GONE."""
        master = gpl.encode_op((0x16, [("n", 0), ("var", 7, 13)])) + gpl.encode_op((kalzith.END, []))
        ops = gpl.decode(celgor.with_pens(master), b"")
        tests = [o.args for o in ops if o.args and o.args[0][0] == "expr"]
        self.assertIn([("expr", ["(", ("var", 0x87, celgor.RESULT), "==", ("n", celgor.UNDECIDED), ")"])], tests)
        self.assertIn((0x16, [("n", celgor.OLD_GONE), ("var", 7, celgor.RESULT)]), [(o.code, o.args) for o in ops])
        self.assertEqual(sum(o.code == 0x5E for o in ops), 2)
        self.assertNotIn(celgor.OLD_GONE, (celgor.UNDECIDED, celgor.WON, celgor.LOST, celgor.WALKING, celgor.GONE,
                                           celgor.LOST_GONE))
        self.assertEqual(celgor.KALZITH_OBJECT, kalzith.OBJECT)


class SheetTests(unittest.TestCase):
    def test_stronger(self):
        sheet = bytes(game.SHEET_SIZE)
        out = celgor.stronger_sheet(sheet)
        self.assertEqual(out[game.SHEET_CLASSES:game.SHEET_CLASSES + 3], bytes((18, 9, 0)))
        self.assertEqual(out[game.SHEET_LEVELS:game.SHEET_LEVELS + 3], bytes((10, 7, 0)))
        self.assertEqual(out[celgor.SHEET_STR], 18)
        self.assertEqual(out[game.SHEET_ATTACKS], 3)
        self.assertEqual(struct.unpack_from("<h", out, game.SHEET_MAX_HP)[0], 45)
        self.assertEqual(len(out), len(sheet))

    def test_keeps_his_kit(self):
        """Issue #2066: an Arcanist before the show and after it, a Ravager in it."""
        sheet = bytearray(game.SHEET_SIZE)
        sheet[game.SHEET_RACE], sheet[game.SHEET_CLASSES], sheet[game.SHEET_LEVELS] = 1, 18, 9
        sheet[kitpages.KIT_BYTE] = 3 | 0x40
        out = celgor.stronger_sheet(bytes(sheet))
        self.assertEqual((kitpages.kit_names(bytes(sheet)), kitpages.kit_ids(out)), (["Arcanist"], [kitpages.KIT_IDS["Arcanist"]]))
        self.assertEqual(out[kitpages.KIT_BYTE] & 0xF0, 0x40)
        self.assertEqual(celgor.stronger_sheet(out), out)  # (each pass in the pens)

    def test_robe_no_bravery(self):
        """The Ashen Robe carries no spell (Daaki's, 2026-12-14: no Cloak of Bravery)."""
        item = robes.item(robes.ASHEN)
        self.assertEqual(item, celgor.robe())
        self.assertEqual(item[worldgear.ITEM_SPELL], 0)


class _Gd:
    """Just enough of a game for watch's outcome: creatures by index, the numbers, a fight."""

    def __init__(self, recs, fighting=True, area=celgor.AREA, numbers=None):
        self.recs, self.fighting, self.area = recs, fighting, area
        self.numbers = numbers if numbers is not None else {}

    def in_combat(self):
        return self.fighting

    def region(self):
        return self.area

    def creature(self, index):
        return self.recs.get(index, bytes(game.CREATURE_SIZE))

    def creatures(self, seen):
        return b"".join(self.creature(i) for i in range(seen))

    def number(self, n):
        return self.numbers.get(n, 0)


def _rec(obj, name=b"", hp=10, status=1, side=2):
    rec = bytearray(game.CREATURE_SIZE)
    struct.pack_into("<h", rec, 0, hp)
    struct.pack_into("<h", rec, game.CREATURE_OBJECT, -obj)
    rec[game.CREATURE_NAME:game.CREATURE_NAME + len(name) + 1] = name + b"\0"
    rec[game.CREATURE_STATUS] = status
    rec[game.CREATURE_SIDE] = side
    return bytes(rec)


class WatchTests(unittest.TestCase):
    """RESULT from the show's two fighters, found once by their objects and told by their numbers
    after (a dead creature's object is 0 at once)."""

    def setUp(self):
        self.written = {}
        patch = mock.patch.object(celgor.Show, "_result", staticmethod(
            lambda gd, value: self.written.setdefault(celgor.RESULT, value)))
        patch.start()
        self.addCleanup(patch.stop)
        mock.patch.object(celgor.Show, "_strengthen", lambda *a: None).start()
        self.addCleanup(mock.patch.stopall)

    def _gd(self, celgor_rec, rampager_rec, **kw):
        recs = {0: _rec(32000, b"Gerakis", side=rings.SIDE_NEUTRAL), 6: celgor_rec, 7: rampager_rec}
        return _Gd(recs, **kw)

    def test_won(self):
        show = celgor.Show()
        show.watch(self._gd(_rec(celgor.OBJECT, b"Defiler"), _rec(celgor.RAMPAGER, b"Rampager")))
        self.assertEqual(show.fighters, (6, 7))
        show.watch(self._gd(_rec(celgor.OBJECT, b"Defiler"), _rec(0, b"Rampager", hp=0, status=5)))
        self.assertEqual(self.written, {celgor.RESULT: celgor.WON})

    def test_lost(self):
        show = celgor.Show()
        show.watch(self._gd(_rec(celgor.OBJECT, b"Defiler"), _rec(celgor.RAMPAGER, b"Rampager")))
        show.watch(self._gd(_rec(0, b"Defiler", hp=0, status=5), _rec(celgor.RAMPAGER, b"Rampager")))
        self.assertEqual(self.written, {celgor.RESULT: celgor.LOST})

    def test_told_at_the_end(self):
        """Missed in the fight: told by his record as it ends."""
        show = celgor.Show()
        show.watch(self._gd(_rec(celgor.OBJECT, b"Defiler"), _rec(celgor.RAMPAGER, b"Rampager")))
        mock.patch.object(celgor.Show, "_give_back", lambda *a: None).start()
        show.watch(self._gd(_rec(0, b"Defiler", hp=20), _rec(0, b"Rampager", hp=0, status=5), fighting=False))
        self.assertEqual(self.written, {celgor.RESULT: celgor.WON})
        self.assertIsNone(show.fighters)

    def test_not_the_show(self):
        """The arena's later bouts (the party's leader on its side) and other areas: nothing."""
        show = celgor.Show()
        gd = self._gd(_rec(celgor.OBJECT, b"Defiler"), _rec(celgor.RAMPAGER, b"Rampager"))
        gd.recs[0] = _rec(32000, b"Gerakis", side=1)
        show.watch(gd)
        self.assertIsNone(show.fighters)
        with mock.patch.object(celgor, "mend_slaves", return_value=False):  # (test_ownsheet.py has it)
            show.watch(self._gd(_rec(celgor.OBJECT, b"Defiler"), _rec(celgor.RAMPAGER, b"Rampager"), area=0x29))
        self.assertIsNone(show.fighters)


class NamesTests(unittest.TestCase):
    def test_named(self):
        """The pens' defiler is found by either name."""
        self.assertTrue(kalzith.named(_rec(kalzith.OBJECT, b"Kalzith")))
        self.assertTrue(kalzith.named(_rec(kalzith.OBJECT, b"Celgor")))
        self.assertFalse(kalzith.named(_rec(kalzith.OBJECT, b"Celgorr")))

    def test_conversation(self):
        """His talk tells Celgor's story; Kalzith's is gone (Daaki's, 2026-12-15: never in the pens now)."""
        texts = " ".join(gpl.strings(gpl.decode(kalzith.conversation(), b"")))
        self.assertIn("The name is Celgor. I've been a gladiator in Draj", texts)
        self.assertIn("So you survived the arena as well.", texts)
        self.assertNotIn("Kalzith", texts)
        self.assertIn("How did you beat a rampager?", texts)
        self.assertIn("Luck, mostly. I'm both a trained gladiator and an Arcanist.", texts)


if __name__ == "__main__":
    unittest.main()


class StrengthenRetryTests(unittest.TestCase):
    """A write refused (the game's table moving) leaves nothing marked done: the next pass writes
    STR and the hit points again; once both went in, damage taken later stays."""

    def test_retry(self):
        sheets, creatures = 0x10000, 0x20000
        mem = bytearray(0x30000)
        sheet = bytearray(game.SHEET_SIZE)
        sheet[game.SHEET_LEVELS] = celgor.GAME_LEVEL
        mem[sheets + 3 * game.SHEET_SIZE:sheets + 4 * game.SHEET_SIZE] = sheet
        rec = bytearray(_rec(celgor.OBJECT, b"Defiler", hp=18))
        struct.pack_into("<H", rec, game.CREATURE_SHEET_INDEX, 3)
        at = creatures + 6 * game.CREATURE_SIZE
        mem[at:at + game.CREATURE_SIZE] = rec
        refuse = {"hp": True}

        class Guest:
            def read(self, a, n):
                return bytes(mem[a:a + n])

            def write(self, a, data):
                if a == at and refuse["hp"]:
                    refuse["hp"] = False
                    raise RuntimeError("refused")
                mem[a:a + len(data)] = data

        gd = mock.Mock()
        gd.guest, gd.ds = Guest(), 0
        pointers = {game.SHEETS_PTR: sheets, game.CREATURES_PTR: creatures}
        show = celgor.Show()
        with mock.patch.object(game, "table_pointer", lambda g, ds, off: pointers[off]), \
                mock.patch.object(celgor.Show, "_effects", lambda *a: None), \
                mock.patch.object(celgor.Show, "_dress", lambda *a: None):
            with self.assertRaises(RuntimeError):
                show._strengthen(gd, 6, bytes(mem[at:at + game.CREATURE_SIZE]))
            self.assertEqual(show.done, set())
            show._strengthen(gd, 6, bytes(mem[at:at + game.CREATURE_SIZE]))
            self.assertEqual(struct.unpack_from("<h", mem, at)[0], celgor.HP)
            self.assertEqual(mem[at + game.CREATURE_ABILITIES], celgor.STR)
            struct.pack_into("<h", mem, at, 20)  # (a claw's damage)
            show._strengthen(gd, 6, bytes(mem[at:at + game.CREATURE_SIZE]))
            self.assertEqual(struct.unpack_from("<h", mem, at)[0], 20)


class NullTableTests(unittest.TestCase):
    """A table's pointer read null (the game rebuilding it): no write through it, and the sheet
    kept to give back next pass."""

    def _gd(self):
        gd = mock.Mock()
        gd.guest.read.return_value = bytes(4)  # (every far pointer null)
        gd.ds = 0
        return gd

    def test_give_back(self):
        show = celgor.Show()
        show.sheets[24] = bytes(game.SHEET_SIZE)
        gd = self._gd()
        with self.assertRaises(game.TableGone):
            show._give_back(gd)
        gd.guest.write.assert_not_called()
        self.assertIn(24, show.sheets)

    def test_rename(self):
        gd = _Gd({30: _rec(kalzith.OBJECT, b"Kalzith")}, area=celgor.PENS, numbers={celgor.RESULT: celgor.GONE})
        gd.guest, gd.ds = self._gd().guest, 0
        with self.assertRaises(game.TableGone):
            celgor.rename(gd)
        gd.guest.write.assert_not_called()


class SavesTests(unittest.TestCase):
    """His saves: each the better of a 7th-level fighter's and a 10th-level wizard's (the Handbook's)."""

    def test_saves(self):
        sheet = celgor.stronger_sheet(bytes(game.SHEET_SIZE))
        # (PPD, RSW, PP, BW, SP: the fighter's 10, 12, 11, 12, 13; the wizard's 13, 9, 11, 13, 10)
        self.assertEqual(list(sheet[game.SHEET_SAVES:game.SHEET_SAVES + 5]), [10, 9, 11, 12, 10])
        self.assertEqual(struct.unpack_from("<I", sheet, game.SHEET_XP_VALUE)[0], 2000)


class PensStatsTests(unittest.TestCase):
    """In the pens, with RESULT at GONE: Kalzith's creature named Celgor, at the arena's strength."""

    def test_rename_and_stats(self):
        sheets, creatures = 0x10000, 0x20000
        mem = bytearray(0x30000)
        sheet = bytearray(game.SHEET_SIZE)
        sheet[game.SHEET_CLASSES], sheet[game.SHEET_LEVELS] = 18, 5
        mem[sheets + 7 * game.SHEET_SIZE:sheets + 8 * game.SHEET_SIZE] = sheet
        rec = bytearray(_rec(kalzith.OBJECT, b"Kalzith", hp=16))
        struct.pack_into("<H", rec, game.CREATURE_SHEET_INDEX, 7)
        rec[game.CREATURE_THAC0] = 18
        at = creatures + 30 * game.CREATURE_SIZE
        mem[at:at + game.CREATURE_SIZE] = rec

        class Guest:
            def read(self, a, n):
                return bytes(mem[a:a + n])

            def write(self, a, data):
                mem[a:a + len(data)] = data

        gd = _Gd({}, area=celgor.PENS, numbers={celgor.RESULT: celgor.GONE})
        gd.creature = lambda i: bytes(mem[creatures + i * game.CREATURE_SIZE:creatures + (i + 1) * game.CREATURE_SIZE])
        gd.guest, gd.ds = Guest(), 0
        pointers = {game.SHEETS_PTR: sheets, game.CREATURES_PTR: creatures}
        with mock.patch.object(game, "table_pointer", lambda g, ds, off: pointers[off]):
            self.assertTrue(celgor.rename(gd))
            self.assertTrue(kalzith.named(gd.creature(30)))
            self.assertEqual(gd.creature(30)[game.CREATURE_NAME:game.CREATURE_NAME + 7], b"Celgor\0")
            self.assertEqual(struct.unpack_from("<h", mem, at)[0], celgor.HP)
            self.assertEqual(mem[at + game.CREATURE_THAC0], celgor.THAC0)
            self.assertEqual(mem[at + game.CREATURE_ABILITIES], celgor.STR)
            number, = struct.unpack_from("<H", mem, at + game.CREATURE_SHEET_INDEX)  # (his own: ownsheet.py)
            self.assertNotEqual(number, 7)
            got = mem[sheets + number * game.SHEET_SIZE:sheets + (number + 1) * game.SHEET_SIZE]
            self.assertEqual(got[game.SHEET_LEVELS:game.SHEET_LEVELS + 3], celgor.LEVELS)
            self.assertEqual(mem[at + game.CREATURE_ABILITIES + 1], celgor.DEX)
            self.assertEqual(struct.unpack_from("b", got, game.SHEET_BASE_AC)[0], celgor.BASE_AC)
            self.assertEqual(struct.unpack_from("<I", got, game.SHEET_XP_VALUE)[0], celgor.XP_VALUE)
            struct.pack_into("<h", mem, at, 30)  # (hurt later: not healed by the next pass)
            self.assertFalse(celgor.rename(gd))
            self.assertEqual(struct.unpack_from("<h", mem, at)[0], 30)
            gd.numbers[celgor.RESULT] = 0  # (a game from before: Kalzith as he was)
            self.assertFalse(celgor.rename(gd))


class ShowSpellsTests(unittest.TestCase):
    """Spirit Armor, Stoneskin (1d4 + 5) and Mirror Image (1d4 + 3) on him once a fight, Erdlu Claw each
    pass: a spell ended by the Rampager's blows is not cast again."""

    def test_once(self):
        mem = bytearray(0x10000)
        base = game.EFFECTS_OFF

        class Guest:
            def read(self, a, n):
                return bytes(mem[a:a + n])

            def write(self, a, data):
                mem[a:a + len(data)] = data

        gd = mock.Mock()
        gd.guest, gd.ds, gd.load_seg = Guest(), 0, -game.EFFECTS_SEG
        gd._word = lambda off: struct.unpack_from("<H", mem, off)[0]
        gd.combatants.return_value = {5: 5}
        show = celgor.Show()
        show._effects(gd, 5)
        count = gd._word(game.EFFECT_COUNT)
        got = {mem[base + i * 10 + 6]: mem[base + i * 10 + 8] for i in range(count)}
        self.assertEqual(set(got), {game.CLAW_EFFECT, game.EFFECT_SPIRIT_ARMOR, game.EFFECT_STONESKIN, game.MIRROR_EFFECT, game.BLUR_EFFECT})
        self.assertEqual(got[game.EFFECT_SPIRIT_ARMOR], 0)
        self.assertIn(got[48], range(6, 10))
        self.assertIn(got[game.MIRROR_EFFECT], range(4, 8))
        struct.pack_into("<H", mem, game.EFFECT_COUNT, 0)  # (all ended)
        show._effects(gd, 5)
        count = gd._word(game.EFFECT_COUNT)
        self.assertEqual({mem[base + i * 10 + 6] for i in range(count)}, {game.CLAW_EFFECT})

    def test_full_table_left(self):
        """192 records fill the game's table: none is written past it, and none moved."""
        mem = bytearray(0x10000)
        base = game.EFFECTS_OFF
        for i in range(game.EFFECTS_MAX):
            mem[base + i * 10:base + i * 10 + 10] = struct.pack("<hhhBBBb", i // 40, i // 40, 1, 2, i % 40, 0, 0)
        gd = mock.Mock()
        gd.guest = types.SimpleNamespace(read=lambda a, n: bytes(mem[a:a + n]), item_gate=None,
                                         write=lambda a, data: mem.__setitem__(slice(a, a + len(data)), data))
        gd.ds, gd.load_seg = 0, -game.EFFECTS_SEG
        gd._word = lambda off: struct.unpack_from("<H", mem, off)[0]
        gd.combatants.return_value = {5: 5}
        for count in (game.EFFECTS_MAX, 300, 0xFFFF):
            with self.subTest(count=count):
                struct.pack_into("<H", mem, game.EFFECT_COUNT, count)
                before = bytes(mem)
                celgor.Show()._effects(gd, 5)
                self.assertEqual(bytes(mem), before)

    def test_game_held_while_written(self):
        """The records are read again once the game is held still: an effect it added meanwhile is kept."""
        mem = bytearray(0x10000)
        base = game.EFFECTS_OFF
        added = struct.pack("<hhhBBBb", 9, 9, 1, 2, 7, 0, 0)

        def hold():
            if not struct.unpack_from("<H", mem, game.EFFECT_COUNT)[0]:
                mem[base:base + 10] = added
                struct.pack_into("<H", mem, game.EFFECT_COUNT, 1)

        gd = mock.Mock()
        gd.guest = types.SimpleNamespace(read=lambda a, n: bytes(mem[a:a + n]),
                                         item_gate=types.SimpleNamespace(open=hold),
                                         write=lambda a, data: mem.__setitem__(slice(a, a + len(data)), data))
        gd.ds, gd.load_seg = 0, -game.EFFECTS_SEG
        gd._word = lambda off: struct.unpack_from("<H", mem, off)[0]
        gd.combatants.return_value = {5: 5}
        celgor.Show()._effects(gd, 5)
        count = gd._word(game.EFFECT_COUNT)
        self.assertEqual(count, 6)  # (the game's one, his claw and his four spells)
        self.assertEqual(bytes(mem[base + 50:base + 60]), added)

    def test_base_ac(self):
        """A human's natural 10."""
        sheet = celgor.stronger_sheet(bytes(game.SHEET_SIZE))
        self.assertEqual(struct.unpack_from("b", sheet, game.SHEET_BASE_AC)[0], 10)


class OutcomeKeptTests(unittest.TestCase):
    """The show's end told while the numbers' table is away for a pass (the game rebuilding it): the
    outcome is kept and written once the table is back, unless the game decided it (Codex's #892)."""

    def setUp(self):
        mock.patch.object(celgor.Show, "_strengthen", lambda *a: None).start()
        mock.patch.object(celgor.Show, "_give_back", lambda *a: None).start()
        self.addCleanup(mock.patch.stopall)

    def run_show(self, celgor_end, decided=None):
        written = {}
        gd = _Gd({0: _rec(32000, b"Gerakis", side=rings.SIDE_NEUTRAL), 6: _rec(celgor.OBJECT, b"Defiler"),
                  7: _rec(celgor.RAMPAGER, b"Rampager")})
        gd.ptr = 0x5000
        gd.guest = types.SimpleNamespace(
            write=lambda at, data: written.__setitem__(at, data),
            read=lambda at, n: struct.pack("<h", gd.numbers.get((at - gd.ptr) // 2, celgor.UNDECIDED)))
        mock.patch.object(celgor.game, "numbers_pointer", lambda g: g.ptr).start()
        show = celgor.Show()
        show.watch(gd)
        gd.recs[6], gd.fighting, gd.ptr = celgor_end, False, 0  # (the fight over, the table away)
        show.watch(gd)
        self.assertEqual(written, {})
        gd.ptr = 0x5000
        if decided is not None:
            gd.numbers[celgor.RESULT] = decided
        show.watch(gd)
        show.watch(gd)
        self.assertIsNone(show.outcome)
        return written

    def test_won_and_lost_kept(self):
        for end, want in ((_rec(0, b"Defiler", hp=12), celgor.WON), (_rec(0, b"Defiler", hp=0, status=5), celgor.LOST)):
            with self.subTest(want=want):
                self.assertEqual(self.run_show(end), {0x5000 + celgor.RESULT * 2: struct.pack("<h", want)})

    def test_decided_by_the_game_kept(self):
        self.assertEqual(self.run_show(_rec(0, b"Defiler", hp=12), decided=celgor.LOST), {})

    def test_table_gone_between_reads(self):
        """The pointer found, then gone (or moved) as RESULT is read: not written, kept for the next pass
        (Codex's review of #893)."""
        written = {}
        reads = iter((0x5000, 0, 0x5000, 0x5000))
        gd = _Gd({})
        gd.guest = types.SimpleNamespace(write=lambda at, data: written.__setitem__(at, data),
                                         read=lambda at, n: struct.pack("<h", celgor.UNDECIDED))
        mock.patch.object(celgor.game, "numbers_pointer", lambda g: next(reads)).start()
        self.assertFalse(celgor.Show._result(gd, celgor.WON))
        self.assertEqual(written, {})
        self.assertTrue(celgor.Show._result(gd, celgor.WON))
        self.assertEqual(written, {0x5000 + celgor.RESULT * 2: struct.pack("<h", celgor.WON)})

    def test_reset_forgets(self):
        show = celgor.Show()
        show.outcome = celgor.WON
        show.reset()
        self.assertIsNone(show.outcome)


class GoneOnLoadTests(unittest.TestCase):
    """A game saved in the pens with their defiler still to go (RESULT UNDECIDED or LOST): his thing named
    to DSCLOG's THING_GONE, and RESULT as the pens' master script leaves it once he is gone (Daaki's,
    2026-12-20: no Kalzith at the load)."""

    HDR, NUMBERS = 0x1000, 0x8000

    def _gd(self, result, things, area=celgor.PENS):
        mem = bytearray(0x10000)
        struct.pack_into("<h", mem, self.NUMBERS + celgor.RESULT * 2, result)
        gd = _Gd({}, fighting=False, area=area, numbers={celgor.RESULT: result})
        gd.things = dict(things)
        gd.combatants = lambda: {t: c for t, (c, _) in gd.things.items()}
        gd.creature = lambda c: next((r for cc, r in gd.things.values() if cc == c), bytes(game.CREATURE_SIZE))
        gd.guest = types.SimpleNamespace(read=lambda at, n: bytes(mem[at:at + n]),
                                         write=lambda at, data: mem.__setitem__(slice(at, at + len(data)), data))
        gd.mem = mem
        return gd

    def _thing_gone(self, gd):
        return struct.unpack_from("<H", gd.mem, self.HDR + celgor.TSR_THING_GONE)[0]

    def _result(self, gd):
        return struct.unpack_from("<h", gd.mem, self.NUMBERS + celgor.RESULT * 2)[0]

    def test_old_game(self):
        show = celgor.Show()
        gd = self._gd(celgor.UNDECIDED, {220: (33, _rec(kalzith.OBJECT, b"Kalzith"))})
        with mock.patch.object(game, "numbers_pointer", lambda g: self.NUMBERS):
            self.assertTrue(show.gone_on_load(gd, self.HDR))
            self.assertEqual(self._thing_gone(gd), 220)
            self.assertFalse(show.gone_on_load(gd, self.HDR))  # (asked already: DSCLOG hasn't taken it yet)
            self.assertEqual(self._result(gd), celgor.UNDECIDED)
            gd.mem[self.HDR + celgor.TSR_THING_GONE:self.HDR + celgor.TSR_THING_GONE + 2] = bytes(2)
            del gd.things[220]  # (DSCLOG took it off the map)
            self.assertTrue(show.gone_on_load(gd, self.HDR))
            self.assertEqual(self._result(gd), celgor.OLD_GONE)

    def test_celgor_died(self):
        show = celgor.Show()
        gd = self._gd(celgor.LOST, {220: (33, _rec(kalzith.OBJECT, b"Kalzith"))})
        with mock.patch.object(game, "numbers_pointer", lambda g: self.NUMBERS):
            show.gone_on_load(gd, self.HDR)
            del gd.things[220]
            show.gone_on_load(gd, self.HDR)
            self.assertEqual(self._result(gd), celgor.LOST_GONE)

    def test_not_seen_yet(self):
        """No thing of his (the map not read in yet) and none asked: RESULT kept, so the master script
        still takes him away as the party comes."""
        show = celgor.Show()
        gd = self._gd(celgor.UNDECIDED, {})
        with mock.patch.object(game, "numbers_pointer", lambda g: self.NUMBERS):
            self.assertFalse(show.gone_on_load(gd, self.HDR))
        self.assertEqual(self._result(gd), celgor.UNDECIDED)

    def test_left_alone(self):
        """Celgor the pens' defiler (GONE), another area, or no helper: nothing written."""
        for result, area, hdr in ((celgor.GONE, celgor.PENS, self.HDR), (celgor.UNDECIDED, celgor.AREA, self.HDR),
                                  (celgor.UNDECIDED, celgor.PENS, None)):
            gd = self._gd(result, {220: (33, _rec(kalzith.OBJECT, b"Celgor"))}, area=area)
            self.assertFalse(celgor.Show().gone_on_load(gd, hdr))
            self.assertEqual(self._thing_gone(gd), 0)
