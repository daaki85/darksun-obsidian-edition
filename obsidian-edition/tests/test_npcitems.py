"""Kurzak's, Legcrusher's and Pehtucl's things, of the Loader's own (npcitems.py)."""

import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import arms, game, npcitems, pickpocket, sell, ring
from test_dicelog import CREATURES, DS, HDR, ITEM_TYPES, ITEMS, LOAD_SEG, NAMES, far
from test_ring import THINGS, arena

KURZAK, LEGCRUSHER, PEHTUCL = 3, 4, 5
KEY = 0x40  # a name entry, made "Slavepen key"


def item_at(m, item):
    return bytes(m[ITEMS + item * game.ITEM_SIZE:ITEMS + (item + 1) * game.ITEM_SIZE])


class ReserveTests(unittest.TestCase):
    """What the Loader leaves the game (ring.RESERVE): no item record taken with that many free or
    fewer, no list made with that many things free or fewer."""

    def test_items_and_things_kept(self):
        from unittest import mock
        t = NpcItemTests()
        t.setUp()
        try:
            it = ring.Items(t.gd)
            with mock.patch.object(ring, "RESERVE", 20):
                self.assertFalse(it.spare_items())  # (ten free: kept for the game)
                self.assertFalse(npcitems.add_to(t.gd, 3, bytes(game.ITEM_SIZE)))
            with mock.patch.object(ring, "RESERVE", 5):
                self.assertTrue(it.spare_items())
            used = it.word(ring.THINGS_USED)
            with mock.patch.object(ring, "RESERVE", ring.DYNAMIC_THINGS - used):
                self.assertFalse(it.spare_things())
            with mock.patch.object(ring, "RESERVE", ring.DYNAMIC_THINGS - used - 1):
                self.assertTrue(it.spare_things())
        finally:
            t.doCleanups()


class NpcItemTests(unittest.TestCase):
    def setUp(self):
        from unittest import mock
        patch = mock.patch.object(ring, "RESERVE", 0)  # (a small fake game: ten free records; ReserveTests)
        patch.start()
        self.addCleanup(patch.stop)
        """In the pens: Kurzak (creature 3) with a key, Legcrusher (4) with a club, and a
        Templar (5), each one list (objects 401-403, items 80-82); items
        60-69 free; DSCLOG's types in."""
        self.log = log = arena()
        self.gd = log.game
        self.m = m = log.guest.mem
        struct.pack_into("<H", m, DS * 16 + game.REGION, 0x29)  # (the pens)
        for item in range(60, 70):
            struct.pack_into("<h", m, ITEMS + item * game.ITEM_SIZE + game.ITEM_NEXT, item + 1 if item < 69 else game.NO_ITEM)
        m[NAMES + 3 + KEY * 25:NAMES + 3 + KEY * 25 + 12] = b"Slavepen key"
        for creature, name, thing, item, item_name in ((KURZAK, b"Kurzak", 401, 80, KEY),
                                                        (LEGCRUSHER, b"Legcrusher", 402, 81, 0),
                                                        (PEHTUCL, b"Templar", 403, 82, 0)):
            rec = CREATURES + creature * game.CREATURE_SIZE
            m[rec + game.CREATURE_NAME:rec + game.CREATURE_NAME + 16] = name.ljust(16, b"\0")
            struct.pack_into("<h", m, rec, 30)
            struct.pack_into("<hhh", m, rec + 8, game.NO_ITEM, game.NO_ITEM, thing)
            struct.pack_into("<Bh", m, THINGS + thing * 3, game.THING_ITEM, item)
            struct.pack_into("<Bh", m, THINGS + (0x30 + creature) * 3, 2, creature)  # a combatant
            irec = bytearray(game.ITEM_SIZE)
            struct.pack_into("<HhH", irec, game.ITEM_NEXT, game.NO_ITEM, 0, 0)
            struct.pack_into("<H", irec, game.ITEM_NAME, item_name)
            irec[game.ITEM_SLOT] = 0x0E
            m[ITEMS + item * game.ITEM_SIZE:ITEMS + (item + 1) * game.ITEM_SIZE] = irec
        for number, rec in enumerate(npcitems.TYPES, game.GAME_TYPES):
            m[ITEM_TYPES + number * game.ITEM_TYPE_SIZE:ITEM_TYPES + (number + 1) * game.ITEM_TYPE_SIZE] = rec
        struct.pack_into("<H", m, HDR + npcitems.TSR_TYPES_FIRST, game.GAME_TYPES)
        m[HDR + npcitems.TSR_TYPES_PTR:HDR + npcitems.TSR_TYPES_PTR + 4] = far(ITEM_TYPES)

    def carried(self, creature):
        it = ring.Items(self.gd)
        thing, = struct.unpack_from("<h", self.gd.creature(creature), 8 + 4)
        return [(data[game.ITEM_SLOT], struct.unpack_from("<H", data, game.ITEM_NAME)[0],
                 struct.unpack_from("<H", data, game.ITEM_TYPE)[0], data[game.ITEM_PLUS]) for _, data in it.chain(thing)]

    def test_ready(self):
        self.assertTrue(npcitems.types_ready(self.gd, HDR))
        struct.pack_into("<H", self.m, HDR + npcitems.TSR_TYPES_FIRST, 0)
        self.assertFalse(npcitems.types_ready(self.gd, HDR))
        self.assertFalse(npcitems.types_ready(self.gd, None))

    def test_pens(self):
        """Kurzak's sword and helm, Legcrusher's armour, Pehtucl's ring, in their objects, and the
        cloak in the chest beside Pehtucl; the sword Shadowseeker with the magic weapons' switch,
        else plain."""
        objects = [obj for obj, _ in npcitems.pens()]
        self.assertEqual(objects, [29, 326, 37, 1568])
        name = lambda rec: struct.unpack_from("<H", rec, game.ITEM_NAME)[0]
        (_, (sword, helm)), (_, (armour,)), (_, (ring_,)), (_, (cloak,)) = npcitems.pens()
        self.assertEqual((sword[game.ITEM_PLUS], name(sword)), (1, arms.SWORD_NAME))
        self.assertEqual(npcitems.pens(False)[0][1], (npcitems.SWORD, npcitems.HELM))
        self.assertEqual((armour[game.ITEM_PLUS], cloak[game.ITEM_PLUS], ring_[game.ITEM_PLUS]), (1, 1, 1))
        self.assertEqual((name(cloak), name(ring_)), (npcitems.CLOAK, npcitems.RING))

    def give(self):
        """The three's items, as the game makes them from their objects and readies them (the
        helm, the armour and the cloak worn)."""
        worn = {npcitems.HELM: "head", npcitems.CHEST_ARMOR: "chest", npcitems.CLOAK_ITEM: "cloak"}
        for creature, (_, items) in zip((KURZAK, LEGCRUSHER, PEHTUCL), npcitems.pens(False)[:3]):
            for rec in items:
                slot = game.EQUIP_SLOTS.index(worn[rec]) if rec in worn else None
                self.assertTrue(npcitems.add_to(self.gd, creature, rec, slot))

    def test_lifted(self):
        """A thief can lift Kurzak's short sword (whatever its weight) and Pehtucl's ring, not
        the key, helm, armour or worn cloak."""
        self.give()
        for number, weight in ((5, 15), (6, 750), (game.RING_TYPE, 1)):
            struct.pack_into("<H", self.m, ITEM_TYPES + number * game.ITEM_TYPE_SIZE + pickpocket.TYPE_WEIGHT, weight)
        self.m[ITEM_TYPES + 5 * game.ITEM_TYPE_SIZE + pickpocket.TYPE_WORN] = 6  # the head
        self.m[ITEM_TYPES + 6 * game.ITEM_TYPE_SIZE + pickpocket.TYPE_WORN] = 1  # the chest
        it = ring.Items(self.gd)
        names = lambda c: sorted(struct.unpack_from("<H", it.item(i), game.ITEM_NAME)[0]
                                 for _, i, _ in pickpocket._carried(self.gd, it, c))
        self.assertEqual(names(KURZAK), [npcitems.SHORT_SWORD])
        self.assertEqual(names(LEGCRUSHER), [0])  # (the fake's club, weight 0)
        self.assertIn(npcitems.RING, names(PEHTUCL))
        self.assertNotIn(npcitems.CLOAK, names(PEHTUCL))

    def test_staged_light_in_occupied_pack(self):
        from unittest.mock import patch
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from dsloader import lightart, npclights, targeting

        gd, owner, thing = self.gd, PEHTUCL, 0x30 + PEHTUCL
        addr = gd.ds * 16 + targeting.MAP_THINGS + thing * targeting.MAP_THING_SIZE
        stock = item_at(self.m, 82)
        with TemporaryDirectory() as folder, patch('dsloader.launch.DOS_DIR', folder), \
                patch.object(npclights, 'region_homes', return_value={369: (37, 8, 88), 110: (293, 90, 28)}), \
                patch.object(gd, 'in_combat', return_value=True) as combat, \
                patch.object(npclights.rings, 'enemies', return_value=[thing]) as foes:
            Path(folder, 'SEGOBJEX.GFF').touch()
            for entry, actor, picture in ((369, 37, lightart.LANTERN), (110, 293, lightart.TORCH)):
                struct.pack_into('<H', self.m, addr+1, entry)
                struct.pack_into('<h', self.m, addr+26, actor)
                template = bytearray(game.ITEM_SIZE)
                struct.pack_into('<h', template, 0, -picture)
                with patch.object(npclights, '_template', return_value=template):
                    for outcome in ('friendly', 'fight ended', 'switch off after retreat', 'map actor removed'):
                        with self.subTest(picture=picture, outcome=outcome):
                            struct.pack_into('<Bh', self.m, THINGS + thing * 3, 2, owner)
                            combat.return_value = True
                            foes.return_value = [thing]
                            npclights.give_loot(gd, False)
                            npclights.give_loot(gd, False)
                            held = [(i, r[game.ITEM_SLOT]) for i, r, _ in gd._worn(owner)]
                            self.assertEqual(held, [(60, 15), (82, 14)])
                            if outcome == 'friendly':
                                foes.return_value = []
                            else:
                                combat.return_value = False
                            if outcome == 'map actor removed':
                                struct.pack_into('<Bh', self.m, THINGS + thing * 3, 0, game.NO_ITEM)
                            npclights.give_loot(gd, False, enabled=outcome != 'switch off after retreat')
                            self.assertEqual([i for i, _, _ in gd._worn(owner)], [82])
                            self.assertEqual(item_at(self.m, 82), stock)
                            self.assertEqual(ring.Items(gd).word(ring.FREE_ITEMS), 60)
                            self.assertFalse(gd.staged_npc_lights)

    def test_cloak_on_saves(self):
        """Worn by Dag: +1 on saves, as a ring of protection."""
        struct.pack_into("<hhh", self.m, CREATURES + 8, game.NO_ITEM, game.NO_ITEM, 404)
        struct.pack_into("<Bh", self.m, THINGS + 404 * 3, game.THING_ITEM, 83)
        self.m[ITEMS + 83 * game.ITEM_SIZE:ITEMS + 84 * game.ITEM_SIZE] = bytes.fromhex("00000000ffff0000ffff") + bytes(11)
        self.m[ITEMS + 83 * game.ITEM_SIZE + game.ITEM_SLOT] = 0x0E
        self.assertEqual(self.gd.ring_plus(0), 0)
        self.assertTrue(npcitems.add_to(self.gd, 0, npcitems.CLOAK_ITEM, game.CLOAK_SLOT))
        self.assertEqual(self.gd.ring_plus(0), 1)

    def test_worn_in_first_list(self):
        """Something worn by someone not of the party goes in the first list (+08h), where the game's
        own people keep theirs and its AC routine counts it, a weapon in the held one (+0Ah); a
        backpack item in the list they have (Pehtucl's +0Ch)."""
        lists = lambda c: struct.unpack_from("<hhh", self.gd.creature(c), 8)
        chest = game.EQUIP_SLOTS.index("chest")
        self.assertTrue(npcitems.add_to(self.gd, PEHTUCL, npcitems.CHEST_ARMOR, chest))
        first, held, pack = lists(PEHTUCL)
        self.assertEqual((held, pack), (game.NO_ITEM, 403))  # (no weapon yet)
        it = ring.Items(self.gd)
        self.assertEqual([d[game.ITEM_SLOT] for _, d in it.chain(first)], [chest])
        right = game.EQUIP_SLOTS.index("right hand")
        self.assertTrue(npcitems.add_to(self.gd, PEHTUCL, npcitems.SWORD, right))  # (a weapon: held)
        held = lists(PEHTUCL)[1]
        self.assertEqual([d[game.ITEM_SLOT] for _, d in ring.Items(self.gd).chain(held)], [right])
        self.assertTrue(npcitems.add_to(self.gd, PEHTUCL, npcitems.RING_ITEM))  # (a backpack cell)
        self.assertEqual(sorted(d[game.ITEM_SLOT] for _, d in ring.Items(self.gd).chain(403)), [0x0E, 0x0F])

    def test_mend_npc_lists(self):
        """An earlier version's worn gifts in the backpack's list moved to the first, for those
        picked (Kalzith); a backpack cell's item left; others not picked left."""
        chest = game.EQUIP_SLOTS.index("chest")
        for creature in (PEHTUCL, LEGCRUSHER):  # (as add_to put them before: in the list they had)
            it = ring.Items(self.gd)
            item = it.word(ring.FREE_ITEMS)
            self.assertTrue(npcitems.add_to(self.gd, creature, npcitems.CLOAK_ITEM, None))
            self.m[ITEMS + item * game.ITEM_SIZE + game.ITEM_SLOT] = chest
        out = pickpocket.mend_npc_lists(self.gd, lambda rec: rec[game.CREATURE_NAME:game.CREATURE_NAME + 7] == b"Templar")
        self.assertEqual(len(out), 1)
        self.assertIn("Templar's", out[0])
        first, held, pack = struct.unpack_from("<hhh", self.gd.creature(PEHTUCL), 8)
        it = ring.Items(self.gd)
        self.assertEqual([d[game.ITEM_SLOT] for _, d in it.chain(first)], [chest])
        self.assertEqual([d[game.ITEM_SLOT] for _, d in it.chain(pack)], [0x0E])
        self.assertEqual(struct.unpack_from("<hhh", self.gd.creature(LEGCRUSHER), 8)[0], game.NO_ITEM)
        self.assertEqual(len(pickpocket.mend_npc_lists(self.gd, lambda rec: True)), 1)  # (Legcrusher's, then)

    def test_mend_npc_lists_leaves_a_shops_stock(self):
        """An item in no slot (Celgor's scrolls for sale, 0FFh): nobody wears it, and nothing is moved or told."""
        it = ring.Items(self.gd)
        item = it.word(ring.FREE_ITEMS)
        self.assertTrue(npcitems.add_to(self.gd, PEHTUCL, npcitems.CLOAK_ITEM, None))
        self.m[ITEMS + item * game.ITEM_SIZE + game.ITEM_SLOT] = 0xFF
        self.assertEqual(pickpocket.mend_npc_lists(self.gd, lambda rec: True), [])

    def test_mend_npc_lists_leaves_an_open_shop(self):
        """A shop numbers its goods 1, 2, 3 in their slot bytes: they look worn, and moving them puts others behind the
        shelf's prices (a scroll of 3,000 for a cloak's 24, 2026-12-30)."""
        it = ring.Items(self.gd)
        item = it.word(ring.FREE_ITEMS)
        self.assertTrue(npcitems.add_to(self.gd, PEHTUCL, npcitems.CLOAK_ITEM, None))
        self.m[ITEMS + item * game.ITEM_SIZE + game.ITEM_SLOT] = 1
        flag = self.gd.ds * 16 + sell.SHOP_FLAG
        self.m[flag] = 1
        self.assertEqual(pickpocket.mend_npc_lists(self.gd, lambda rec: True), [])
        self.m[flag] = 0
        self.assertEqual(len(pickpocket.mend_npc_lists(self.gd, lambda rec: True)), 1)

    def test_mend_npc_lists_leaves_the_records_of_an_earlier_area(self):
        """Somebody not on the map: the record an earlier area left behind, its lists others' items now
        (Celgor's on the giants' isle came to Cermak's gear, moved to and fro for ever, 2026-12-24)."""
        from unittest import mock
        it = ring.Items(self.gd)
        item = it.word(ring.FREE_ITEMS)
        self.assertTrue(npcitems.add_to(self.gd, PEHTUCL, npcitems.CLOAK_ITEM, None))
        self.m[ITEMS + item * game.ITEM_SIZE + game.ITEM_SLOT] = game.EQUIP_SLOTS.index("chest")
        everyone = lambda rec: True
        with mock.patch.object(self.gd, "combatants", return_value={0: 0}):
            self.assertEqual(pickpocket.mend_npc_lists(self.gd, everyone), [])
        self.assertEqual(len(pickpocket.mend_npc_lists(self.gd, everyone)), 1)


class DepartedDefilerTests(unittest.TestCase):
    """#1550: a defiler an earlier area left behind, its pack's list Legcrusher's now, was given a scroll in a fight."""

    def check(self, obj):
        from unittest import mock
        from dsloader import defilerscrolls
        # (the fakes' places are Shattered Lands': this game's for the test)
        things = (LOAD_SEG + game.COMBATANTS_SEG) * 16 + game.COMBATANTS_OFF
        for module in map(sys.modules.get, (__name__, "test_ring", "test_dicelog")):
            patch = mock.patch.multiple(module, create=True, THINGS=things, DS=LOAD_SEG + game.DGROUP)
            patch.start()
            self.addCleanup(patch.stop)
        case = NpcItemTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        gd, m, gone = case.gd, case.m, CREATURES + 33 * game.CREATURE_SIZE
        for item in range(100, 130):
            struct.pack_into("<h", m, ITEMS + item * game.ITEM_SIZE + game.ITEM_NEXT, item + 1 if item < 129 else game.NO_ITEM)
        struct.pack_into("<H", m, gd.ds * 16 + ring.FREE_ITEMS, 100)
        struct.pack_into("<h", m, gone, 30)
        struct.pack_into("<h", m, gone + defilerscrolls.CREATURE_OBJECT, -obj)
        struct.pack_into("<hhh", m, gone + 8, game.NO_ITEM, 402, game.NO_ITEM)
        m[gone + game.CREATURE_NAME:gone + game.CREATURE_NAME + 8] = b"Defiler\0"
        before = case.carried(LEGCRUSHER)
        self.assertEqual(len(before), 1)
        with mock.patch.object(gd, "in_combat", return_value=True), mock.patch.object(gd, "spell_level", return_value=1):
            def watch():
                watcher = defilerscrolls.DefilerScrolls()
                watcher.watch(gd, True, roll=lambda: 1, choose=lambda pool: pool[0])
                return len(watcher.given)
            self.assertEqual((watch(), case.carried(LEGCRUSHER)), (0, before))
            struct.pack_into("<Bh", m, THINGS + 0x51 * 3, 2, 33)  # (on the map: his)
            self.assertEqual((watch(), len(case.carried(LEGCRUSHER))), (1, len(before) + 1))

    def test_shattered_lands(self):
        self.check(18)

    def test_wake(self):
        from dsloader import ravlog
        ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)
        self.check(363)


if __name__ == "__main__":
    unittest.main()
