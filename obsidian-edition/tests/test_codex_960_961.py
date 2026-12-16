"""Codex's #960 and #961, the dice log's HP lines.

#960 (both games): one creature record read short in a pass (a cut read) took its HP and a half-read name for the
creature's own, so the next whole read saw no fall and the wound went unlogged; a two-byte record raised IndexError.
Now a short record tells that pass nothing, and the last whole one is kept for the next.
#961: the readable log left the HP slot of a hit before a record reset open (the reset line, #954's, went in as
plain text), so the first wound after the reset filled the old attack's row. The reset now gives that slot up."""

import os
import struct
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dsloader import game, ledger, ravlog  # noqa: E402
import test_dicelog as td  # noqa: E402  (modules: their test classes not run again here)
import test_ravlog as tr  # noqa: E402
import test_record_reset as trr  # noqa: E402
from test_dicelog import CREATURES, STALKER, make_game  # noqa: E402


def wound(sequel, cut):
    """25 HP then 18, the pass's snapshot of that record read cut at CUT (None: whole): the lines of that pass
    and the next (whole)."""
    if sequel:
        fixture = tr.ChangeLineTests()
        guest, log = fixture.make()
        index, addr = 0, fixture.CREATURES
    else:
        log = make_game()
        guest = log.guest
        index, addr = STALKER, CREATURES + STALKER * game.CREATURE_SIZE
    log.game.combatants = lambda: {0: index}
    struct.pack_into("<h", guest.mem, addr, 25)
    log.hp_changes(1.0)
    struct.pack_into("<h", guest.mem, addr, 18)
    read = guest.read

    def partial(at, size):
        data = read(at, size)
        if cut and at == addr and size == game.CREATURE_SIZE:
            return data[:game.CREATURE_NAME if cut == "name" else cut]
        return data
    with patch.object(guest, "read", partial):
        log._snapshot = log._records_now()
    return log.hp_changes(1.1) + log.hp_changes(1.2)


class ShortSnapshotTests(unittest.TestCase):
    def test_wound_kept(self):
        for sequel in (False, True):
            try:
                full = wound(sequel, None)
                self.assertEqual(len(full), 1)
                self.assertIn("(-7)", full[0])
                for cut in ("name", 2):
                    with self.subTest(sequel=sequel, cut=cut):
                        self.assertEqual(wound(sequel, cut), full)
            finally:
                ravlog.restore_layout()


def last_blow(sequel, short):
    """25 HP, then the creature gone from the fight's table at 0 HP, its record read a byte short at the first
    pass after (SHORT) and whole at the next: the lines of both passes."""
    if sequel:
        fixture = tr.ChangeLineTests()
        guest, log = fixture.make()
        index, addr = 0, fixture.CREATURES
    else:
        log = make_game()
        guest = log.guest
        index, addr = STALKER, CREATURES + STALKER * game.CREATURE_SIZE
    table = {0: index}
    log.game.combatants = lambda: dict(table)
    struct.pack_into("<h", guest.mem, addr, 25)
    log.hp_changes(1.0)
    table.clear()
    struct.pack_into("<h", guest.mem, addr, 0)
    read = guest.read

    def partial(at, size):
        data = read(at, size)
        return data[:-1] if short and at == addr and size == game.CREATURE_SIZE else data
    with patch.object(guest, "read", partial):
        first = log.hp_changes(1.1)
    return first + log.hp_changes(1.2)


class LastBlowShortTests(unittest.TestCase):
    def test_last_blow_kept(self):
        for sequel in (False, True):
            try:
                whole = last_blow(sequel, False)
                self.assertEqual(len(whole), 1, whole)
                self.assertIn("now 0", whole[0])
                with self.subTest(sequel=sequel):
                    self.assertEqual(last_blow(sequel, True), whole)
            finally:
                ravlog.restore_layout()


class ResetSlotTests(unittest.TestCase):
    def ops_after(self, reset):
        """A hit on the Mountain Stalker (25/45) through the readable log, then (RESET) its record set anew at 18/18
        and a wound to 12, else a wound to 19/45: the readable log's ops for the last HP line."""
        t = trr.RecordResetTests("test_reset_out_of_a_spell")
        t.setUp()
        log, lg = t.log, ledger.Ledger({"Dag"}.__contains__)
        for line in log.describe(td.AttackTests().attack(18, 8, 4, 5, 9, after_f1=9, hit_bonus=1)):
            lg.feed(line)
        if reset:
            t.set(18, 18)
            lines = log.hp_changes(1.1)
            self.assertEqual(lines, ["  Mountain Stalker now 18/18 HP (its record set anew: was 25/45)"])
            ops = [op for line in lines for op in lg.feed(line)]
            self.assertFalse(any(isinstance(op, ledger.Fill) for op in ops), ops)
            t.set(12, 18)
        else:
            t.set(19, 45)
        lines = log.hp_changes(1.2)
        self.assertEqual(len(lines), 1, lines)
        return [op for line in lines for op in lg.feed(line)]

    def test_wound_after_reset_on_its_own_row(self):
        ops = self.ops_after(True)
        self.assertFalse(any(isinstance(op, ledger.Fill) for op in ops), ops)
        self.assertTrue(any(isinstance(op, ledger.Row) and "12/18" in "".join(p.text for p in op.pieces)
                            for op in ops), ops)

    def test_control_wound_fills_the_hit(self):
        self.assertTrue(any(isinstance(op, ledger.Fill) for op in self.ops_after(False)))

    def test_other_targets_slot_kept(self):
        lg = ledger.Ledger({"Dag"}.__contains__)
        lg._slots[("hp", "Gerakis")] = ("s1", 0)
        lg.feed("  Mountain Stalker now 18/18 HP (its record set anew: was 25/45)")
        self.assertIn(("hp", "Gerakis"), lg._slots)


if __name__ == "__main__":
    unittest.main()
