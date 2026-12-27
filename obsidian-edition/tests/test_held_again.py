"""What the Loader checked before it waited for the game to hold still, checked again once it does (#1776).

Holding the game (itemgate.hold) waits for its own item work to end, and the game goes on meanwhile: a spell lands, the fight
ends, somebody goes, a lock gives. Each test here lets one of those happen in that wait."""
import os
import struct
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import test_champions
import test_defilerscrolls
import test_pehtuclchest
import test_people
import test_ring
import test_shapeshift
from dsloader import champions, defilerscrolls, dicelog, game, itemgate, people, pehtuclchest, ring, wornpower
from dsloader import shapeshift as sh


def in_the_wait(happens):
    """itemgate.hold with HAPPENS done by the game the first time the Loader waits."""
    left = [happens]
    return mock.patch.object(itemgate, "hold", side_effect=lambda gd: left.pop()() if left else None)


class EffectTests(unittest.TestCase):
    def put_on(self, combatant):
        """Blur put on combatant 9 while the game puts it on COMBATANT: (the answer, the writes)."""
        gd = mock.Mock(ds=0, load_seg=0)
        gd._word.return_value, gd.guest.read.return_value = 0, b""

        def cast():
            gd._word.return_value = 1
            gd.guest.read.return_value = struct.pack("<hhhBBBb", combatant, 3, 12, game.BLUR_EFFECT, 7, 0, 0)
        with in_the_wait(cast):
            return wornpower.put_on(gd, 9, game.BLUR_EFFECT, 12), gd.guest.write.call_args_list

    def test_the_same_spell_lands(self):
        self.assertEqual(self.put_on(9), (False, []))

    def test_on_somebody_else(self):
        added, writes = self.put_on(4)
        self.assertTrue(added)
        self.assertEqual(writes[-1].args[1], struct.pack("<H", 2))


class PeopleTests(unittest.TestCase):
    def watch(self, happens, plans):
        """The items put in place for creature 7, HAPPENS (given the game) in the wait; PLANS each look at its pack in turn."""
        gd, placed = test_people.WatchFake(), []
        with mock.patch.object(people.People, "moves", side_effect=lambda g, i: plans.pop(0)), \
                mock.patch.object(people.pickpocket, "place", side_effect=lambda g, i, item, slot: placed.append(item) or True), \
                mock.patch.object(people.wornpower, "worn", return_value=[]), in_the_wait(lambda: happens(gd)):
            watcher = people.People()
            watcher.watch(gd)
        return placed, watcher.done

    def test_an_item_moved(self):
        """What the game took meanwhile isn't put on from the older look."""
        self.assertEqual(self.watch(lambda gd: None, [[(5, 9), (6, 10)], [(6, 10)]])[0], [6])

    def test_somebody_else_by_then(self):
        def another(gd):
            rec = bytearray(gd.rec)
            struct.pack_into("<h", rec, champions.CREATURE_OBJECT, -290)
            gd.rec = bytes(rec)
        self.assertEqual(self.watch(another, [[(5, 9)], [(5, 9)]]), ([], set()))


class ChampionTests(unittest.TestCase):
    def test_gone_by_then(self):
        case = test_champions.GearTests()
        case.setUp()
        self.addCleanup(case.doCleanups)
        case.make(champions.MUL, [champions.SCALE_CHEST, champions.SCALE_ARM])
        before = case.lists()
        with in_the_wait(lambda: struct.pack_into("<h", case.m, case.base + champions.CREATURE_OBJECT, -1)):
            champions.Gear().watch(case.gd)
        self.assertEqual(case.lists(), before)


class ChestTests(test_pehtuclchest.WatchTests):
    def test_the_lock_gives(self):
        """An older save's plain chest about to be shut, and the lock picked meanwhile: left a chest."""
        struct.pack_into("<H", self.mem, self.at + game.ITEM_TYPE, pehtuclchest.CHEST_TYPE)
        pehtuclchest._seen = None
        with in_the_wait(lambda: self.flags.add(pehtuclchest.UNLOCKED)):
            pehtuclchest.watch(self.gd, True)
        self.assertEqual(self.kind(), pehtuclchest.CHEST_TYPE)

    def test_the_record_used_for_something_else(self):
        self.flags.add(pehtuclchest.UNLOCKED)
        pehtuclchest._seen = None
        with in_the_wait(lambda: struct.pack_into("<h", self.mem, self.at, -5)):
            pehtuclchest.watch(self.gd, True)
        self.assertEqual(self.kind(), pehtuclchest.SHUT_TYPE)


class RingTests(unittest.TestCase):
    def test_found_by_then(self):
        """The ring no longer to be found once the game is held: no second one."""
        log = test_ring.arena()
        log.tsr_hdr, log.arena_ring = log.tsr_hdr or 0x100, True
        struct.pack_into("<H", log.guest.mem, log.tsr_hdr + dicelog.TSR_SWAP_SEQ, 1)
        found = []
        with mock.patch.object(ring, "ring_needed", side_effect=lambda gd: not found), \
                mock.patch.object(ring, "give_ring") as give, in_the_wait(lambda: found.append(True)):
            self.assertEqual(log._ring_search(), [])
        give.assert_not_called()


class ScrollTests(unittest.TestCase):
    def test_one_carried_by_then(self):
        rec = test_defilerscrolls.creature(b"Defiler")
        gd = mock.Mock(**{"in_combat.return_value": True, "region.return_value": 1, "combatants.return_value": {0x35: 5},
                          "creature.return_value": rec, "creatures.return_value": bytes(game.CREATURE_SIZE) * 5 + rec})
        watcher, carried, roll = defilerscrolls.DefilerScrolls(), [], mock.Mock(return_value=100)
        with mock.patch.object(watcher, "_is_defiler", return_value=True), \
                mock.patch.object(watcher, "_carries_one", side_effect=lambda g, i: bool(carried)), \
                in_the_wait(lambda: carried.append(True)):
            watcher.watch(gd, False, roll)
        roll.assert_not_called()


class ShapeTests(test_shapeshift.AnimationTests):
    """The druid's change in both games, with the helper's own turning back (SHAPE_UNDO, as a fight ends) in the wait."""

    def helper_undoes(self):
        gd = self.gd
        with mock.patch.object(itemgate, "hold"):
            sh.Shape._undo(self.shape, gd, test_shapeshift.HDR, self.shape.rows(gd, test_shapeshift.HDR), test_shapeshift.DRUID)
        gd.fighting = False
        self.after = gd.records()

    def test_the_fight_ends_as_the_animation_does(self):
        """Turned back twice, its STR and DEX were worked out from its own as if they were the beast's."""
        for wake in (False, True):
            for back in (False, True):
                with self.subTest(wake=wake, back=back):
                    gd, shape = self.start(wake)
                    self.ask()
                    if back:
                        test_shapeshift.ShapeshiftTests.ask(self, back=True)
                    else:  # (the first animation again: still to be ended)
                        struct.pack_into("<H", gd.guest.mem, gd.thing + gd.lay.picture, sh.shapeanim.picture(300 + self.FIGURE, "wyvern"))
                    shape._moving.pop(test_shapeshift.DRUID, None)
                    self.clock += 1000
                    with in_the_wait(self.helper_undoes):
                        shape.update(gd, test_shapeshift.HDR)
                    self.assertEqual(gd.records(), self.after)

    def mastyrial(self, wake):
        """A wounded druid as a mastyrial, a round further on: (its hit points now, what sets them)."""
        gd, shape = self.start(wake, level=13)
        self.ask()
        shape.update(gd, test_shapeshift.HDR)
        gd.time += 60
        return (lambda: struct.unpack_from("<h", gd.guest.mem, gd.at)[0]), (lambda hp: struct.pack_into("<h", gd.guest.mem, gd.at, hp))

    def test_no_healing_for_the_druid_itself(self):
        """The fight ends in the wait for the animation (#1824) or in the healing's own: the druid keeps its hit points."""
        for wake in (False, True):
            for animated in (False, True):
                with self.subTest(wake=wake, animated=animated):
                    hp, _ = self.mastyrial(wake)
                    gd, shape = self.gd, self.shape
                    if animated:
                        struct.pack_into("<H", gd.guest.mem, gd.thing + gd.lay.picture, sh.shapeanim.picture(300 + self.FIGURE, "mastyrial"))
                        shape._moving.pop(test_shapeshift.DRUID, None)
                        self.clock += 1000
                    with in_the_wait(self.helper_undoes):
                        shape.update(gd, test_shapeshift.HDR)
                    self.assertEqual((hp(), gd.records(), shape.mended), (32, self.after, {}))

    def test_a_blow_in_the_wait_is_kept(self):
        for wake in (False, True):
            for blow, want in ((20, 23), (-2, -2)):
                with self.subTest(wake=wake, blow=blow):
                    hp, put = self.mastyrial(wake)
                    with in_the_wait(lambda: put(blow)):
                        self.shape.update(self.gd, test_shapeshift.HDR)
                    self.assertEqual(hp(), want)


# (the classes these stand on have their own tests in their own files)
for _case in (ChestTests, ShapeTests):
    for _name in dir(_case):
        if _name.startswith("test_") and _name not in vars(_case):
            setattr(_case, _name, None)
del _case, _name  # (or pytest takes _case for one more class of tests)

if __name__ == "__main__":
    unittest.main()
