"""The Ring +1: found on the Tied-up Prisoner's body in the arena, named, and counted on saving throws."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import dicelog, game, pickpocket, ring
from test_dicelog import CREATURES, DS, ITEM_TYPES, ITEMS, LOAD_SEG, NAMES, make_game

THINGS = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
def arena():
    """The arena, the ring still to be found; item 60 first on the free item list (then 61 and
    340-379), object 505
    first on the free object list; Dag (creature 0) leads."""
    log = make_game()
    m = log.guest.mem
    struct.pack_into("<H", m, DS * 16 + game.REGION, ring.ARENA)
    struct.pack_into("<HH", m, DS * 16 + ring.FREE_ITEMS, 60, 0)
    struct.pack_into("<h", m, ITEMS + 60 * game.ITEM_SIZE + game.ITEM_NEXT, 61)
    # (the list's rest, ended as the game ends it: 61 -> 340 ... 379 -> none; zero-filled records
    # would loop on record 0, a damaged list nothing is taken from, #897)
    for item, nxt in [(61, 340)] + [(n, n + 1 if n < 379 else game.NO_ITEM) for n in range(340, 380)]:
        struct.pack_into("<H", m, ITEMS + item * game.ITEM_SIZE + game.ITEM_NEXT, nxt)
    struct.pack_into("<H", m, DS * 16 + ring.FREE_THINGS, 505)
    free_objects(m)
    struct.pack_into("<H", m, DS * 16 + ring.THINGS_USED, 15)
    struct.pack_into("<H", m, DS * 16 + game.WHOSE_TURN, 0)
    # (the fake's creatures' lists: none)
    for index in range(8):
        struct.pack_into("<hhh", m, CREATURES + index * game.CREATURE_SIZE + 8, *(game.NO_ITEM,) * 3)
    return log


def free_objects(m, objects=range(505, 495, -1)):
    """OBJECTS (505 down to 496) the fake's free objects, each naming the next, the last ended as the
    game ends its list: zero-filled ones would loop on object 0, a damaged list nothing is taken from
    (Codex's #1035)."""
    objects = list(objects)
    for thing, nxt in zip(objects, objects[1:] + [game.NO_ITEM]):
        struct.pack_into("<Bh", m, THINGS + thing * 3, 0, nxt)


def word(m, addr):
    return struct.unpack_from("<H", m, addr)[0]


class SearchTests(unittest.TestCase):
    def test_ring_requires_distinct_free_records(self):
        """A repeated index is not another spare. Never put a free record in the backpack.
        (Codex's test, from #898.)"""
        for count, loop in ((1, True), (2, True), (20, True), (21, True), (20, False), (21, False)):
            with self.subTest(count=count, loop=loop):
                log = arena()
                m = log.guest.mem
                for index in range(60, 60 + count):
                    following = index + 1 if index < 59 + count else (60 if loop else game.NO_ITEM)
                    struct.pack_into("<H", m, ITEMS + index * game.ITEM_SIZE + game.ITEM_NEXT, following)
                before = bytes(m)
                message = ring.give_ring(log.game)
                if loop or count <= ring.RESERVE:
                    self.assertIsNone(message)
                    self.assertEqual(bytes(m), before)
                else:
                    self.assertEqual(message, ring.MESSAGE.format(who=log.game.creature_name(0)))
                    self.assertEqual(word(m, DS * 16 + ring.FREE_ITEMS), 61)
                    self.assertFalse(ring.ring_needed(log.game))

    def test_found_on_the_body(self):
        """Looked for on the body: into the leader's backpack (its first cell), and then no
        more is needed."""
        log = arena()
        m = log.guest.mem
        self.assertTrue(ring.ring_needed(log.game))
        self.assertEqual(ring.give_ring(log.game), ring.MESSAGE.format(who=log.game.creature_name(0)))
        thing, = struct.unpack_from("<h", m, CREATURES + pickpocket.PACK_LIST)  # (the backpack's list)
        self.assertEqual(struct.unpack_from("<Bh", m, THINGS + thing * 3), (game.THING_ITEM, 60))
        rec = bytearray(ring.RING)
        rec[game.ITEM_SLOT] = 14
        struct.pack_into("<H", rec, game.ITEM_NEXT, game.NO_ITEM)
        self.assertEqual(bytes(m[ITEMS + 60 * game.ITEM_SIZE:ITEMS + 61 * game.ITEM_SIZE]), bytes(rec))
        self.assertFalse(ring.ring_needed(log.game))

    def test_repaint_reaches_later_items_after_a_container_cycle(self):
        """A damaged container before the ring must not abort the region's icon pass."""
        from dsloader import icons

        for contents in (game.NO_ITEM, 505, 400, 401):
            with self.subTest(contents=contents):
                log = arena()
                m = log.guest.mem
                ring.give_ring(log.game)  # object 505, item 60
                at = ITEMS + 60 * game.ITEM_SIZE
                struct.pack_into("<HH", m, at + icons.PICTURE_CACHE, 1234, 5678)
                # Empty, a valid nested list, a self-link, or 400 -> 401 -> 400.
                for thing, item, child in ((400, 70, contents), (401, 71, 400 if contents == 401 else game.NO_ITEM)):
                    struct.pack_into("<Bh", m, THINGS + 3 * thing, game.THING_ITEM, item)
                    record = ITEMS + game.ITEM_SIZE * item
                    struct.pack_into("<H", m, record + ring.ITEM_CONTENTS, child)
                    struct.pack_into("<H", m, record + game.ITEM_NEXT, game.NO_ITEM)
                self.assertEqual(icons.repaint(log.game, True), 1)
                self.assertEqual(word(m, at), icons.picture("Ring of Protection +1", True))
                self.assertEqual(struct.unpack_from("<HH", m, at + icons.PICTURE_CACHE), (0, 5678))
                self.assertEqual(icons.repaint(log.game, True), 0)
                self.assertEqual(icons.repaint(log.game, False), 1)
                self.assertEqual(word(m, at), ring.RING_PICTURE)

    def test_its_own_icon_at_once(self):
        """With the game's copy of the objects open, the ring is given with its own icon (the
        fire-coloured one) and an empty picture cache, not the plain ring's until a later pass
        (the inventory drew the plain one and kept it until the ring was clicked); without the
        copy, the plain one."""
        from dsloader import icons
        for open_, want in ((True, icons.picture("Ring of Protection +1", True)), (False, ring.RING_PICTURE)):
            with self.subTest(copy_open=open_):
                log = arena()
                icons.COPY_OPEN = open_
                try:
                    ring.give_ring(log.game)
                finally:
                    icons.COPY_OPEN = False
                self.assertEqual(word(log.guest.mem, ITEMS + 60 * game.ITEM_SIZE), want)

    def test_no_list_keeps_the_record_free(self):
        """No backpack list to be had (no free object to make one): no ring given, and the item
        record stays first on the free list, not taken and lost."""
        log = arena()
        m = log.guest.mem
        struct.pack_into("<H", m, DS * 16 + ring.FREE_THINGS, ring.THING_COUNT)  # (no free object)
        self.assertIsNone(ring.give_ring(log.game))
        self.assertEqual(word(m, DS * 16 + ring.FREE_ITEMS), 60)
        self.assertEqual(struct.unpack_from("<h", m, ITEMS + 60 * game.ITEM_SIZE + game.ITEM_NEXT)[0], 61)

    def test_party_has_it(self):
        """Dag carries a Ring +1 already (his list starting at object 401)."""
        log = arena()
        m = log.guest.mem
        struct.pack_into("<Bh", m, THINGS + 401 * 3, game.THING_ITEM, 70)
        struct.pack_into("<h", m, CREATURES + 8, 401)
        m[ITEMS + 70 * game.ITEM_SIZE:ITEMS + 71 * game.ITEM_SIZE] = ring.RING
        self.assertFalse(ring.ring_needed(log.game))

    def test_elsewhere(self):
        log = arena()
        struct.pack_into("<H", log.guest.mem, DS * 16 + game.REGION, 0x2B)
        self.assertFalse(ring.ring_needed(log.game))



class ContainerLoopTests(unittest.TestCase):
    """Codex's #842: a damaged list whose container leads back to itself, or to one walked already, is walked
    once; the walk ends, and the items after it are still reached."""

    def put(self, m, thing, item, nxt=game.NO_ITEM, contents=game.NO_ITEM):
        struct.pack_into("<Bh", m, THINGS + thing * 3, game.THING_ITEM, item)
        at = ITEMS + item * game.ITEM_SIZE
        struct.pack_into("<h", m, at + game.ITEM_NEXT, nxt)
        struct.pack_into("<H", m, at + ring.ITEM_CONTENTS, contents)

    def items(self, build):
        log = arena()
        build(log.guest.mem)
        return [index for index, _ in ring.Items(log.game).chain(400)]

    def test_a_container_holding_itself(self):
        def build(m):
            self.put(m, 400, 70, nxt=71, contents=400)
            self.put(m, 402, 71)  # (an item after the container, in the same list)
            struct.pack_into("<Bh", m, THINGS + 400 * 3, game.THING_ITEM, 70)
        self.assertEqual(self.items(build), [70, 71])

    def test_two_containers_holding_each_other(self):
        def build(m):
            self.put(m, 400, 70, nxt=72, contents=401)
            self.put(m, 401, 71, contents=400)
            self.put(m, 403, 72)
        self.assertEqual(self.items(build), [70, 71, 72])

    def test_nesting_still_walked(self):
        def build(m):
            self.put(m, 400, 70, nxt=72, contents=401)
            self.put(m, 401, 71, contents=402)
            self.put(m, 402, 73)
            self.put(m, 403, 72)
        self.assertEqual(self.items(build), [70, 71, 73, 72])

class NameTests(unittest.TestCase):
    def test_rule_names(self):
        """Helms and boots by the game's own names, the rule on or off (the item box shows a helm's
        AC as AC BONUS), and an earlier version's "Helm (AC 1)" and "Boots (Speed+1)" put back."""
        log = arena()
        m = log.guest.mem
        for entry, text in ((6, b"Helm (AC 1)"), (43, b"Boots (Speed+1)")):
            m[NAMES + 3 + entry * game.ITEM_NAME_SIZE:NAMES + 3 + entry * game.ITEM_NAME_SIZE + len(text)] = text
        ring.name_items(log.game, game.RULE_HELMS)
        self.assertEqual((log.game.item_name(6), log.game.item_name(43)), ("Helm", "Boots"))
        ring.name_items(log.game, 0)
        self.assertEqual((log.game.item_name(6), log.game.item_name(43)), ("Helm", "Boots"))

    def test_old_boots_name(self):
        """Boots earlier versions named for their movement ("Boots (+1 Move)", "Boots (Speed+1)")
        get the game's own name back."""
        log = arena()
        m = log.guest.mem
        at = NAMES + 3 + 43 * game.ITEM_NAME_SIZE
        for old in (b"Boots (+1 Move)", b"Boots (Speed+1)"):
            m[at:at + 15] = old
            ring.name_items(log.game, game.RULE_HELMS)
            self.assertEqual(log.game.item_name(43), "Boots")

    def test_rule_names_fit_the_look_box(self):
        """Names the rule would make longer than 15 letters stay the game's own (and one an
        earlier version made that long goes back)."""
        log = arena()
        m = log.guest.mem
        for entry, text in ((236, b"Helm of Might (AC 1)"), (286, b"Serpent Boots")):
            at = NAMES + 3 + entry * game.ITEM_NAME_SIZE
            m[at:at + game.ITEM_NAME_SIZE] = text.ljust(game.ITEM_NAME_SIZE, b"\0")
        ring.name_items(log.game, game.RULE_HELMS)
        self.assertEqual((log.game.item_name(236), log.game.item_name(286)), ("Helm of Might", "Serpent Boots"))


class WornTests(unittest.TestCase):
    def setUp(self):
        """Dag wears the Ring +1 (item 70, from object 401)."""
        self.log = arena()
        m = self.log.guest.mem
        struct.pack_into("<Bh", m, THINGS + 401 * 3, game.THING_ITEM, 70)
        struct.pack_into("<h", m, CREATURES + 0x0C, 401)
        m[ITEMS + 70 * game.ITEM_SIZE:ITEMS + 71 * game.ITEM_SIZE] = ring.RING
        m[ITEMS + 70 * game.ITEM_SIZE + game.ITEM_SLOT] = game.FINGER
        m[ITEM_TYPES + game.RING_TYPE * game.ITEM_TYPE_SIZE + 0x08] = game.NO_MATERIAL_BIT

    def test_named(self):
        self.assertEqual(self.log.game.equipment(0), [("finger", "Ring/Protection +1")])

    def test_saves(self):
        self.assertEqual(self.log.game.ring_plus(0), 1)
        self.assertIn((1, "Ring of Protection"), self.log.game.save_modifiers(0, 0x29, 27, 3))

    def test_carried_only(self):
        self.log.guest.mem[ITEMS + 70 * game.ITEM_SIZE + game.ITEM_SLOT] = 0xFF
        self.assertEqual(self.log.game.ring_plus(0), 0)

    def test_either_hand(self):
        """The inventory screen has a ring on each hand: slots 4 and 11."""
        self.log.guest.mem[ITEMS + 70 * game.ITEM_SIZE + game.ITEM_SLOT] = 11
        self.assertEqual(self.log.game.ring_plus(0), 1)


if __name__ == "__main__":
    unittest.main()


class XpTests(unittest.TestCase):
    def _body(self) -> bytes:
        """A script laid out as the arena's (script 5): the body's routine at BODY_AT - 1 (clear,
        the line, the click, clear, the end)."""
        from dsloader import gpl
        pad_to = ring.BODY_AT - 1
        sets, ends = divmod(pad_to, 5)
        pad = gpl.encode([(0x16, [("n", 0), ("var", 14, 1)])] * sets + [(0x31, [])] * ends)
        self.assertEqual(len(pad), pad_to)
        return pad + gpl.encode([(0x2A, []), (ring.PRINT, [("n", 98), ("str", ring.NOTHING + " ")]),
                                 (ring.PRINT, [("n", 98), ("var", 134, 2)]),
                                 (ring.PRINT, [("n", 98), ("var", 134, 3)]), (0x31, []), (0x31, [])])

    def test_with_xp(self):
        """The line becomes a jump to the line, the click and the clearing, then, the first time
        (XP_GIVEN), 50 XP by the game's routine for one person, and back to the routine's end; nothing of the
        game's moves; once only; from the game's script when another change made it undecodable."""
        from dsloader import gpl
        script = self._body()
        out = ring.with_xp(script)
        self.assertEqual(out[:ring.BODY_AT], script[:ring.BODY_AT])
        end = next(op.at for op in gpl.decode(script, b"") if op.at > ring.BODY_AT)  # (the command's rest filled)
        self.assertEqual(out[ring.BODY_AT + 3:end], bytes((gpl.FILL,)) * (end - ring.BODY_AT - 3))
        self.assertEqual(out[end:len(script)], script[end:])
        r = gpl._Reader(out, b"")
        r.i = ring.BODY_AT
        jump = gpl._op(r)
        self.assertEqual((jump.code, jump.args), (ring.GOTO, [("n", len(script))]))
        added = [(o.code, o.args) for o in gpl.decode(out[len(script):], b"")]
        self.assertEqual(added[0], (ring.PRINT, [("n", 98), ("str", ring.NOTHING + " ")]))
        self.assertEqual([c for c, _ in added[1:3]], [ring.PRINT, ring.PRINT])
        self.assertEqual(added[3], (0x18, [("expr", ["(", ("var", 0x8D, ring.XP_GIVEN), "==", ("n", 0), ")"])]))
        self.assertIn((0x16, [("n", 1), ("var", 13, ring.XP_GIVEN)]), added)
        self.assertIn((0x16, [("n", ring.XP_REWARD), ring.XP_AMOUNT]), added)
        self.assertIn((ring.CALL, list(ring.XP_ROUTINE)), added)
        end = len(gpl.encode([(0x2A, []), (ring.PRINT, [("n", 98), ("str", ring.NOTHING + " ")]),
                              (ring.PRINT, [("n", 98), ("var", 134, 2)]), (ring.PRINT, [("n", 98), ("var", 134, 3)])]))
        self.assertEqual(added[-1], (ring.GOTO, [("n", ring.BODY_AT - 1 + end)]))
        self.assertEqual(ring.with_xp(out, b"", script), out)
        other = script[:ring.BODY_AT] + gpl.encode([(0x31, [])] * 45)
        self.assertEqual(ring.with_xp(other), other)


class FlagsTests(unittest.TestCase):
    def test_numbers(self):
        """A global number: a word at the numbers' far pointer; None while the pointer is null."""
        log = arena()
        m = log.guest.mem
        struct.pack_into("<HH", m, (log.game.load_seg + game.MONEY_SEG) * 16 + game.LIVE_NUMBERS, 4, 0x6000)
        struct.pack_into("<h", m, 0x60004 + game.ARENA_FIGHTS * 2, 7)
        self.assertEqual(log.game.number(game.ARENA_FIGHTS), 7)
        struct.pack_into("<I", m, (log.game.load_seg + game.MONEY_SEG) * 16 + game.LIVE_NUMBERS, 0)
        self.assertIsNone(log.game.number(game.ARENA_FIGHTS))

    def test_arena_count_remembered_for_the_header(self):
        """Between fights in the arena, the panel's header gets the count last read: the numbers
        are in memory only now and then, and before any read it is not shown (the time instead)."""
        log = arena()
        m = log.guest.mem
        seen = []

        class Panel:
            open, first, level, font = True, None, None, None

            def update(self, *args, dated, area):
                seen.append(args[-2:] + (dated,))

        log._panel, log._font_tried = Panel(), True
        log._map_up = lambda: True
        log.game.game_time = lambda: 3600  # a visible date until the arena count is known
        log.tsr_hdr = log.tsr_hdr or 0x100
        struct.pack_into("<I", m, (log.game.load_seg + game.MONEY_SEG) * 16 + game.LIVE_NUMBERS, 0)
        log._update_panel(0.0)
        struct.pack_into("<HH", m, (log.game.load_seg + game.MONEY_SEG) * 16 + game.LIVE_NUMBERS, 4, 0x6000)
        struct.pack_into("<h", m, 0x60004 + game.ARENA_FIGHTS * 2, 3)
        log._update_panel(0.0)
        struct.pack_into("<I", m, (log.game.load_seg + game.MONEY_SEG) * 16 + game.LIVE_NUMBERS, 0)
        log._update_panel(0.0)
        self.assertEqual(seen, [(None, False, True), (3, True, False), (3, True, False)])

    def test_search_kept_when_giving_fails(self):
        """An error while the ring is given (memory half made): the search stays to answer at a
        later pass, not marked answered with no ring."""
        from unittest import mock
        log = arena()
        m = log.guest.mem
        log.tsr_hdr, log.arena_ring = log.tsr_hdr or 0x100, True
        struct.pack_into("<H", m, log.tsr_hdr + dicelog.TSR_SWAP_SEQ, 1)
        with mock.patch.object(ring, "give_ring", side_effect=struct.error("half made")):
            with self.assertRaises(struct.error):
                log._ring_search()
        out = log._ring_search()
        self.assertTrue(out and "ring" in out[0].lower(), out)

    def test_no_flags_in_memory(self):
        """With the flags' pointer null (the arena outside a script's run): no flag, and nothing
        written (low memory left alone)."""
        log = arena()
        m = log.guest.mem
        struct.pack_into("<I", m, (log.game.load_seg + game.MONEY_SEG) * 16 + game.LIVE_FLAGS, 0)
        low = bytes(m[:0x400])
        self.assertFalse(log.game.flag(ring.XP_GIVEN))
        log.game.set_flag(ring.XP_GIVEN)
        self.assertEqual(bytes(m[:0x400]), low)
