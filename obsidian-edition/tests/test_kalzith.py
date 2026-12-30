"""Kalzith, the slave pens' defiler: his records, his place, his conversation and his scrolls."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, gpl, kalzith, ring


def labels_land(ops) -> bool:
    """Every jump in the script lands on the start of a command."""
    starts = {o.at for o in ops}
    for o in ops:
        if o.code in (0x13, 0x3E, 0x3F, 0x63, 0x64) and o.args[0][1] not in starts:
            return False
        if o.code == 0x48 and any(r["goto"][1] not in starts for r in o.args[0]["replies"]):
            return False
    return True


class StockGame:
    """The game's memory as kalzith.stock reads it: the pens, Kalzith the tenth creature."""
    def __init__(self, result=5): self.flags, self.result = set(), result
    def region(self): return kalzith.REGION
    def number(self, n): return self.result if n == 138 else 0  # (celgor.RESULT: 5, GONE, Celgor won the show)
    def flag(self, n): return n in self.flags
    def flags_ready(self): return True
    def set_flag(self, n, on=True): self.flags.add(n)
    def creatures(self, count):
        t = bytearray(count * game.CREATURE_SIZE)
        at = 9 * game.CREATURE_SIZE + game.CREATURE_NAME
        t[at:at + 8] = b"Kalzith\0"
        return bytes(t)


class Room:
    """The game's free lists with room for anything (ring.held's answer)."""
    def spare_items(self, more=0): return True
    def spare_things(self, more=0): return True


class KalzithTests(unittest.TestCase):
    def test_entity(self):
        """In his pen, once, at the end: every entry of the game's keeps its place (scripts name
        the pens' people by it)."""
        e = kalzith.ENTITY
        etab = e.pack(10, 100, 0, 11, -5) + e.pack(10, 2000, 0, 11, -6)
        out = kalzith.with_entity(etab)
        entries = [e.unpack_from(out, i) for i in range(0, len(out), e.size)]
        self.assertEqual(out[:len(etab)], etab)
        self.assertEqual(entries[2], (*kalzith.PEN, 0, kalzith.ENTITY_FLAGS, -kalzith.OBJECT))
        self.assertEqual(kalzith.with_entity(out), out)

    def test_talk(self):
        """The master script runs his conversation when he is talked to: his command last, before
        the end, once; every command of the game's keeps its offset (the pens' script has an "if"
        skipping on to one)."""
        master = gpl.encode([(0x6E, [("n", 369), ("n", 139), ("n", -183)]), (0x65, [("n", 1), ("n", 2), ("n", 3)]),
                             (0x31, [])])
        out = kalzith.with_talk(master)
        ops = gpl.decode(out, b"")
        self.assertEqual([o.code for o in ops], [0x6E, 0x65, 0x6E, 0x31])
        self.assertEqual(out[:len(master) - 1], master[:-1])
        self.assertEqual((ops[2].code, ops[2].args), (0x6E, [("n", kalzith.START), ("n", kalzith.SCRIPT), ("n", -kalzith.OBJECT)]))
        self.assertEqual(ops[-1].code, 0x31)
        self.assertEqual(kalzith.with_talk(out), out)

    def test_entry(self):
        """His talk is in the game's table of entry points (saves keep talk commands by number),
        numbered after the game's own, once."""
        e = kalzith.ENTRY
        table = e.pack(0, 0, 0) + e.pack(1, 1, 1) + e.pack(2, 369, 139)
        out = kalzith.with_entry(table)
        self.assertEqual(out[:len(table)], table)
        self.assertEqual(e.unpack_from(out, len(table)), (3, kalzith.START, kalzith.SCRIPT))
        self.assertEqual(kalzith.with_entry(out), out)

    def test_conversation(self):
        """It reads as the game's own: every jump lands on a command, his portrait first, the shop
        his own, the lines no longer than the game's, every way out of it ends it."""
        ops = gpl.decode(kalzith.conversation(), b"")
        self.assertTrue(labels_land(ops))
        # opening as the game's scripts do, and talking starting after that, at his own portrait
        self.assertEqual(ops[0].code, kalzith.BEGIN)
        self.assertEqual(ops[1].at, kalzith.START)
        # (Celgor's own face once he won the arena's show, Kalzith's otherwise: celgor.FACE)
        from dsloader import celgor
        won = [("expr", [("var", 0x87, celgor.RESULT), "==", ("n", celgor.GONE)])]
        self.assertEqual((ops[1].code, ops[1].args), (0x18, won))
        portraits = [o.args for o in ops[2:6] if o.code == 0x54]
        self.assertEqual(portraits, [[("n", celgor.FACE)], [("n", kalzith.PORTRAIT)]])
        self.assertIn((0x24, [kalzith.SPEAKER]), [(o.code, o.args) for o in ops])  # (his own shop)
        texts = [s for o in ops for s in gpl.strings(o.args)]
        self.assertTrue(all(len(s) <= kalzith.LINE + 1 for s in texts if not s.startswith("  ")))
        self.assertFalse(any("Kalzith" in s for s in texts))  # (Celgor in his place: Daaki's, 2026-12-15)
        self.assertTrue(any("Celgor" in s for s in texts))
        replies = [r["text"][1] for o in ops if o.code == 0x48 for r in o.args[0]["replies"]]
        self.assertTrue(all(len(r) <= kalzith.REPLY for r in replies), [r for r in replies if len(r) > kalzith.REPLY])
        self.assertEqual(sum(1 for o in ops if o.code == 0x31), 1)  # (one end; parts are subroutines)
        # the friendly flag set before the shop's menu, the cold one only on the threat
        sets = [o.args for o in ops if o.code == 0x16]
        self.assertIn([("n", 1), ("var", 13, kalzith.FRIENDLY)], sets)
        self.assertIn([("n", 1), ("var", 13, kalzith.COLD)], sets)
        # (the game's global flags are bits: none set to anything but 0 or 1, none the game's own)
        flags = [a for a in sets if a[1][1] == 13]
        self.assertTrue(all(a[0][1] in (0, 1) and a[1][2] > 755 for a in flags), flags)

    def test_only_a_scroll_sale_gets_the_warning(self):
        ops = gpl.decode(kalzith.conversation(), b"")
        shop, = [i for i, op in enumerate(ops) if op.code == 0x24]
        # Two fresh counts per visit, one on either side of the shop.
        scrolls = range(1440, 1446)
        for start, slot in ((shop - 7, 0), (shop + 1, 1)):
            self.assertEqual(ops[start].args, [("n", 0), ("var", 2, slot)])
            for i, obj in enumerate(scrolls, 1):
                add = ops[start + i]
                self.assertEqual(add.code, 0x16)
                self.assertEqual(add.args[1], ("var", 2, slot))
                terms = add.args[0][1]
                self.assertEqual(terms[:3], [("var", 130, slot), "+", "("])
                query = terms[3][1]
                self.assertEqual(query.code, 0x33)
                self.assertEqual(query.args, [kalzith.SPEAKER, 77, 80, [(72, 4, ("n", -obj)), (72, 3, None)]])
        test, skip, warn = ops[shop + 8:shop + 11]
        self.assertEqual(test.code, 0x18)
        self.assertEqual(test.args, [("expr", [("var", 130, 0), ">", ("var", 130, 1)])])
        self.assertEqual(skip.code, 0x3E)
        self.assertIn("Learn them well", warn.args[1][1])
        # Without a sale he speaks too: the shop leaves the talk's box empty (Daaki's report, 2026-12-30).
        past, *other = ops[shop + 11:shop + 14]
        self.assertEqual((skip.args[0][1], past.code), (past.at, 0x3F))
        self.assertEqual([o.code for o in other], [0x4F, 0x4F])
        self.assertIn("Anything else?", other[0].args[1][1])
        self.assertEqual(next(o.code for o in ops if o.at == past.args[0][1]), 0x67)

    def test_alarm(self):
        """With the escape's alarm sounding (the game's flag 20, only read), a line for the party by
        how he stands with them, and no menu before it."""
        ops = gpl.decode(kalzith.conversation(), b"")
        first_test = [o for o in ops if o.code == 0x18][1]  # (after the portrait's: test_conversation)
        self.assertEqual(first_test.args, [("expr", [("var", 0x8D, kalzith.ALARM), "==", ("n", 1)])])
        lines = " ".join(s for o in ops for s in gpl.strings(o.args))
        for text in (kalzith.ALARM_FRIENDLY, kalzith.ALARM_COLD, kalzith.ALARM_STRANGER):
            self.assertIn(text.split()[0], lines)
        sets = [o.args for o in ops if o.code == 0x16]
        self.assertNotIn(kalzith.ALARM, [a[1][2] for a in sets if a[1][1] == 13])  # (never set)

    def test_menus(self):
        """Each menu is the game's kind: in a loop (63h ... 64h), and each reply a subroutine
        returning to it (15h) before anything ends the talk or shows a menu."""
        ops = gpl.decode(kalzith.conversation(), b"")
        at = {o.at: k for k, o in enumerate(ops)}
        menus = [k for k, o in enumerate(ops) if o.code == 0x48]
        self.assertGreaterEqual(len(menus), 4)
        for k in menus:
            self.assertEqual((ops[k - 1].code, ops[k + 1].code), (0x63, 0x64))
            for r in ops[k].args[0]["replies"]:
                after = [o.code for o in ops[at[r["goto"][1]]:]]
                ends = [c for c in after if c in (0x15, 0x31, 0x48)]
                self.assertEqual(ends[0], 0x15, r["text"])

    def test_ifs_closed(self):
        """Structured as the game's scripts: each "if" (18h, 3Eh) ends with one 67h; 3Eh goes on
        to an "else" (3Fh) or that end; 3Fh is only an "else", going on to an end. (A 67h too
        many or too few ends the script with "BAD GPL EXIT"; a 3Fh anywhere else does nothing.)"""
        ops = gpl.decode(kalzith.conversation(), b"")
        at = {o.at: k for k, o in enumerate(ops)}
        ifs = [k for k, o in enumerate(ops) if o.code == 0x18 and ops[k + 1].code == 0x3E]
        self.assertEqual(sum(1 for o in ops if o.code == 0x67), len(ifs))
        elses = set()
        for k in ifs:
            target = ops[at[ops[k + 1].args[0][1]]]
            self.assertIn(target.code, (0x3F, 0x67))
            if target.code == 0x3F:
                elses.add(target.at)
                self.assertEqual(ops[at[target.args[0][1]]].code, 0x67)
        self.assertEqual({o.at for o in ops if o.code == 0x3F}, elses)

    def test_apology(self):
        """The 50 ceramic apology is offered only to a party with them, and takes them."""
        ops = gpl.decode(kalzith.conversation(), b"")
        menus = [r for o in ops if o.code == 0x48 for r in o.args[0]["replies"]]
        pay = next(r for r in menus if "50 ceramic" in r["text"][1])
        self.assertEqual(pay["if"], ("expr", [kalzith.MONEY, ">=", ("n", 50)]))
        self.assertIn((0x0C, [("n", -50)]), [(o.code, o.args) for o in ops])

    def test_objects(self):
        """His record a slave's (Dinos's) with his name, his own number and a defiler's class; his
        object a person's (Dinos's) with the arena Defiler's picture."""
        dinos = bytearray(159)
        dinos[kalzith.RDFF_NAME:kalzith.RDFF_NAME + 6] = b"Dinos\0"
        struct.pack_into("<h", dinos, kalzith.RDFF_SELF, -kalzith.DINOS)
        chunks = {("RDFF", kalzith.DINOS): bytes(dinos), ("OJFF", kalzith.DINOS): bytes(range(16)),
                  ("OJFF", kalzith.DEFILER): bytes(range(100, 116)), ("BMP ", kalzith.DEFILER): b"bmp"}
        out = kalzith.object_chunks(chunks)
        rec = out[("RDFF", kalzith.OBJECT)]
        self.assertEqual(rec[kalzith.RDFF_NAME:kalzith.RDFF_NAME + 8], b"Kalzith\0")
        self.assertEqual(struct.unpack_from("<h", rec, kalzith.RDFF_SELF)[0], -kalzith.OBJECT)
        self.assertEqual(rec[kalzith.RDFF_CLASS], kalzith.DEFILER_CLASS)
        p = kalzith.OJFF_PICTURE
        self.assertEqual(out[("OJFF", kalzith.OBJECT)], bytes(range(p)) + bytes(range(100 + p, 102 + p)) + bytes(range(p + 2, 16)))
        self.assertNotIn(("BMP ", kalzith.OBJECT), out)
        icon_owner = struct.pack("<H", kalzith.SCROLL_OBJECT + 2).rjust(kalzith.OJFF_PICTURE + 2, b"\0") + b"rest"
        out = kalzith.object_chunks({**chunks, ("OJFF", kalzith.SCROLL_FROM): b"scroll", ("BMP ", kalzith.SCROLL_FROM): b"map",
                                     ("BMP ", kalzith.SCROLL_OBJECT + 2): b"its icon", ("OJFF", 1383): icon_owner})
        numbers = [kalzith.SCROLL_OBJECT + k for k in range(6)]
        self.assertTrue(all(n in kalzith.SCROLL_LEARNED for n in numbers))  # (the game teaches from these)
        self.assertEqual([out.get(("OJFF", n)) for n in numbers], [b"scroll"] * 6)
        self.assertEqual([out.get(("BMP ", n)) for n in numbers], [b"map"] * 6)  # (on the map: a scroll)
        moved = kalzith.MOVED_ICONS + 2  # (the picture another object used as its icon, moved)
        self.assertEqual(out[("BMP ", moved)], b"its icon")
        self.assertEqual(struct.unpack_from("<H", out[("OJFF", 1383)], kalzith.OJFF_PICTURE)[0], moved)
        self.assertEqual([out.get(("OJFF", kalzith.OLD_SCROLL_OBJECT + k)) for k in range(6)], [b"scroll"] * 6)
        with self.assertRaises(KeyError):  # (a number taken: none of his, rather than a wrong one)
            kalzith.object_chunks({**chunks, ("OJFF", kalzith.SCROLL_FROM): b"scroll", ("BMP ", kalzith.SCROLL_FROM): b"map",
                                   ("OJFF", kalzith.SCROLL_OBJECT): b"the game's"})
        self.assertGreaterEqual(kalzith.OBJECT, 520)  # (past the game's object table)
        self.assertEqual(kalzith.object_chunks({}), {})

    def test_portrait(self):
        """His own face (kalzithface.py), 32 x 32, at a number the game leaves free, in colours the
        game's portraits use without animating them or a region changing them."""
        from dsloader import icons, kalzithface
        rows = icons.decode(kalzith.portrait_chunk({}))
        self.assertEqual(rows, [list(r) for r in kalzithface.FACE])
        self.assertEqual((len(rows), {len(r) for r in rows}), (32, {32}))
        self.assertTrue(all(16 <= v <= 79 or 128 <= v <= 223 for r in rows for v in r))
        self.assertEqual(kalzith.PORTRAIT, 101)

    def test_scroll(self):
        """The game's own spell scroll, teaching the spell at the price (named one past the
        game's number for it, as the game's scrolls name theirs: 33 is Lightning Bolt's, 32)."""
        rec = kalzith.scroll(32, 500, 4)
        self.assertEqual(struct.unpack_from("<h", rec, 0)[0], -(kalzith.SCROLL_OBJECT + 4))  # (each his own object)
        self.assertEqual(struct.unpack_from("<H", rec, kalzith.ITEM_LINK)[0], game.NO_ITEM)
        self.assertEqual(len(rec), game.ITEM_SIZE)
        self.assertEqual(struct.unpack_from("<H", rec, game.ITEM_TYPE)[0], kalzith.SCROLL_TYPE)
        self.assertEqual(struct.unpack_from("<H", rec, kalzith.ITEM_SPELL)[0], 33)
        self.assertEqual(rec[kalzith.ITEM_SPELL_AGAIN], 33)
        self.assertEqual(struct.unpack_from("<H", rec, kalzith.ITEM_VALUE)[0], 500)
        self.assertEqual(rec[game.ITEM_SLOT], 0xFF)

    def test_stock(self):
        """Once a game (the game's flag STOCKED), found by name: his gear, worn (DRESSED), and his
        scrolls; Cat's Grace only with its rule."""
        from unittest import mock
        from dsloader import npcitems
        Game = StockGame
        gd, given = Game(), []
        with mock.patch.object(npcitems, "add_to", lambda g, i, rec, slot=None: given.append((i, rec, slot)) or True), \
                mock.patch("dsloader.ring.held", lambda g: Room()):
            self.assertEqual(kalzith.stock(gd, new_spells=False), ["Quarterstaff", "Cloak", "Ashen Robe", "Bracers of Defense AC 8"]
                             + [n for s, n, _ in kalzith.SCROLLS if s not in game.NEW_SPELLS])
            self.assertEqual({i for i, _, _ in given}, {9})
            self.assertEqual([slot for _, _, slot in given[:4]], [kalzith.RIGHT_HAND, game.CLOAK_SLOT, 9, 0])
            bracers = given[3][1]  # (as the sequel's shops sell: AC 8, +2, the DMG's 6,000)
            self.assertEqual(struct.unpack_from("<H", bracers, game.ITEM_TYPE)[0], game.BRACERS_TYPE)
            self.assertEqual(bracers[game.ITEM_PLUS], 2)
            self.assertEqual(struct.unpack_from("<H", bracers, kalzith.ITEM_VALUE)[0], 6000)
            self.assertTrue({kalzith.STOCKED, kalzith.DRESSED} <= gd.flags)
            self.assertEqual(kalzith.stock(gd, new_spells=True), [])  # (done this game)
            gd.flags.clear(); given.clear()
            self.assertEqual(len(kalzith.stock(gd, new_spells=True)), 4 + 6)
            # each scroll its own object
            self.assertEqual(len({struct.unpack_from("<h", r, 0)[0] for _, r, _ in given[4:]}), 6)

    def test_stock_only_celgor(self):
        """Only Celgor, back from his win in the show (RESULT GONE), is stocked: a game from before
        (UNDECIDED), or one where he died, loses its defiler (celgor.pens_part) and gets nothing."""
        from dsloader import celgor
        for result in (celgor.UNDECIDED, celgor.LOST, celgor.LOST_GONE, celgor.OLD_GONE, None):
            gd = StockGame(result)
            self.assertEqual(kalzith.stock(gd, new_spells=True), [])
            self.assertFalse(gd.flag(kalzith.STOCKED))

    def test_stock_waits_for_room(self):
        """Too few of the game's item records (or objects) free past its reserve for all he gets:
        nothing given and STOCKED left clear, all of it given in a later pass once there's room,
        not a part now and the rest never (Codex's #849)."""
        from unittest import mock
        from dsloader import npcitems
        gd, given = StockGame(), []
        free = {"items": 0, "things": 0}

        class Short:
            def spare_items(self, more=0): return free["items"] > ring.RESERVE + more
            def spare_things(self, more=0): return free["things"] > ring.RESERVE + more
        need = 4 + sum(1 for s, _, _ in kalzith.SCROLLS if s not in game.NEW_SPELLS)
        with mock.patch.object(npcitems, "add_to", lambda g, i, rec, slot=None: given.append(i) or True), \
                mock.patch("dsloader.ring.held", lambda g: Short()):
            for items, things in ((ring.RESERVE, 99), (ring.RESERVE + 1, 99), (ring.RESERVE + need - 1, 99),
                                  (99, ring.RESERVE + 2)):
                free.update(items=items, things=things)
                self.assertEqual(kalzith.stock(gd, new_spells=False), [])
                self.assertEqual(given, [])
                self.assertFalse({kalzith.STOCKED, kalzith.DRESSED} & gd.flags)
            free.update(items=ring.RESERVE + need, things=ring.RESERVE + 3)
            self.assertEqual(len(kalzith.stock(gd, new_spells=False)), need)
            self.assertEqual(len(given), need)
            self.assertTrue({kalzith.STOCKED, kalzith.DRESSED} <= gd.flags)

    def test_mend(self):
        """His scrolls stocked with the spell before their own are made to teach their own,
        wherever they are; right ones and anyone else's are left alone."""
        from unittest import mock
        from dsloader import ring
        k = 4  # Lightning Bolt's
        spell = kalzith.SCROLLS[k][0]
        old = bytearray(kalzith.scroll(spell, 500, k))
        struct.pack_into("<H", old, kalzith.ITEM_SPELL, spell)
        old[kalzith.ITEM_SPELL_AGAIN] = spell
        older = bytearray(kalzith.scroll(12, 250, 2))  # (an earlier build's: the object it cast from)
        struct.pack_into("<h", older, 0, -(kalzith.OLD_SCROLL_OBJECT + 2))
        records = [bytearray(old), bytearray(kalzith.scroll(8, 100, 0)), bytearray(old), older]
        struct.pack_into("<h", records[2], 0, -1403)  # (one of the game's scrolls)
        game_scroll = bytes(records[2])
        class Guest:
            def write(self, at, data): records[at // game.ITEM_SIZE][at % game.ITEM_SIZE:at % game.ITEM_SIZE + len(data)] = data
        class Items:
            items = 0
            def __init__(self, gd): pass
            def chain(self, thing):
                if thing == 0:
                    yield from ((i, bytes(r)) for i, r in enumerate(records))
        class Game:
            guest = Guest()
        with mock.patch.object(ring, "Items", Items):
            self.assertEqual(kalzith.mend(Game()), 3)
            self.assertEqual(bytes(records[0]), kalzith.scroll(spell, 9000, k))
            self.assertEqual(bytes(records[3]), kalzith.scroll(12, 6000, 2))  # (renumbered: it teaches now)
            self.assertEqual(bytes(records[1]), kalzith.scroll(9, 3000, 0))  # (Magic Missile: now Shield)
            self.assertEqual(bytes(records[2]), game_scroll)
            self.assertEqual(kalzith.mend(Game()), 0)

    def test_none_the_game_has(self):
        """None of his spells has a scroll in the game (its objects 1400-1418, by the Loader's
        spell numbers: Color Spray 4, Enlarge 5, Wall of Fog 11, Mirror Image 19, ...)."""
        game_scrolls = {4, 5, 11, 19, 24, 26, 28, 31, 33, 38, 44, 47, 50, 52, 53, 63, 65, 66}
        self.assertFalse(game_scrolls & {s for s, _, _ in kalzith.SCROLLS})

    def test_six_scrolls(self):
        """Two of each level 1-3, at the game's prices (its own scroll of the spell's, else 3000 a level)."""
        self.assertEqual([p for _, _, p in kalzith.SCROLLS], [3000, 3000, 6000, 6000, 9000, 9000])
        self.assertIn(game.GRACE_SPELL, [s for s, _, _ in kalzith.SCROLLS])


class DeathTests(unittest.TestCase):
    def _gd(self, name, hp, status=0):
        size = game.CREATURE_SIZE
        rec = bytearray(size)
        struct.pack_into("<h", rec, 0, hp)
        rec[game.CREATURE_STATUS] = status
        rec[game.CREATURE_NAME:game.CREATURE_NAME + len(name) + 1] = name.encode() + b"\0"

        class GD:
            table, flags = bytes(size * game.PARTY_SIZE) + bytes(rec), set()

            def creatures(self, count):
                return self.table

            def flag(self, n):
                return n in self.flags

            def set_flag(self, n, on=True):
                self.flags.add(n)
        return GD()

    def test_dead(self):
        self.assertFalse(kalzith.dead(self._gd("Kalzith", 16), "Kalzith"))
        self.assertTrue(kalzith.dead(self._gd("Kalzith", 0), "Kalzith"))
        self.assertTrue(kalzith.dead(self._gd("Kalzith", 3, status=5), "Kalzith"))
        self.assertFalse(kalzith.dead(self._gd("Kalzithx", 0), "Kalzith"))
        party = self._gd("Kalzith", 0)  # (a party member the player named so: not him)
        party.table = party.table[game.PARTY_SIZE * game.CREATURE_SIZE:]
        self.assertFalse(kalzith.dead(party, "Kalzith"))

    def test_watch(self):
        gd = self._gd("Kalzith", -2)
        self.assertTrue(kalzith.watch(gd))
        self.assertIn(kalzith.DIED, gd.flags)
        self.assertFalse(kalzith.watch(gd))


if __name__ == "__main__":
    unittest.main()
