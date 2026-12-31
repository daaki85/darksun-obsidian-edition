"""Drive the Loader from the recovery records produced by each game's rest routine."""
import struct
import unittest
from contextlib import nullcontext
from unittest.mock import Mock, patch

from dsloader import dicelog, game, lightart, ravitems, ravlog, torchfuel


class TorchRestTests(unittest.TestCase):
    def test_rest_in_both_games(self):
        for ravager in (False, True):
            with self.subTest(ravager=ravager):
                try:
                    if ravager:
                        ravlog.apply_layout()
                    self.check_rest(ravager)
                finally:
                    if ravager:
                        ravlog.restore_layout()

    def check_rest(self, ravager):
        log_class = ravlog.RavDiceLog if ravager else dicelog.DiceLog
        log = object.__new__(log_class)
        log.deaths, log.proficient = Mock(), Mock()
        log.game = Mock()
        log._items_writable = nullcontext
        log._name = lambda member: "Carrier"
        log._hp = {}
        log._night_tint = False  # (not the setter: it would turn stealth.CLOCK off for the tests after)
        torch = ravitems.own_object(lightart.TORCH) if ravager else lightart.TORCH
        lantern = ravitems.own_object(lightart.LANTERN) if ravager else lightart.LANTERN
        mem = bytearray(game.ITEM_SIZE * 8)
        owners = {0: [0, 1], 1: [2], 2: [3], 3: [4], 4: [5]}
        # The burnt-out record at index 6 has been unlinked by burn().
        for i, (obj, slot, fuel) in enumerate(((torch, 10, 4), (torch, 14, 18),
                                               (torch, 25, 12), (lantern, 55, 9),
                                               (torch, 3, 60), (torch, 3, 8), (torch, 3, 1))):
            off = i * game.ITEM_SIZE
            struct.pack_into("<h", mem, off, -obj)
            mem[off + game.ITEM_SLOT] = slot
            mem[off + torchfuel.CHARGES] = fuel

        def inventory(member):
            for i in owners[member]:
                yield i, mem[i * game.ITEM_SIZE:(i + 1) * game.ITEM_SIZE], None

        def write(addr, data):
            mem[addr:addr + len(data)] = data

        log.game._worn.side_effect = inventory
        log.game.guest.write.side_effect = write
        heal = Mock(raw=dicelog.REST_HEAL)
        heal.arg.side_effect = dict(zip((6, 8, 10, 12, 14, 16), (0, 10, 0, 10, 10, 10))).get
        before = bytes(mem)
        with patch.object(torchfuel.ring, "held", return_value=Mock(items=0)):
            # A broken rest never reaches the recovery pass. A clock jump alone cannot relight it.
            log.game.game_time.return_value = 8 * 3600
            self.assertEqual(log._torch_pass(False), [])
            self.assertEqual(mem, before)
            log._rest(heal, 0)
            log._rest(heal, 0)
            self.assertEqual(log._torch_pass(False), ["The party's torches are relit at the fire."])
            self.assertEqual(list(mem[torchfuel.CHARGES::game.ITEM_SIZE]), [60, 60, 60, 9, 60, 8, 1, 0])
            self.assertEqual(log._torch_pass(False), [])
            log._rest(heal, 0)
            self.assertEqual(log._torch_pass(False), [])
