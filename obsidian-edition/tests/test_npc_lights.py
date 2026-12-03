"""Placement identity and combat loot in the two native map record formats."""
import struct
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from dsloader import game, npclights, ravlog, targeting, worldlights


class PlacementTests(unittest.TestCase):
    def test_approved_placements(self):
        for rv in (False, True):
            if rv:
                ravlog.apply_layout()
            try:
                for area, rules in (npclights.RAV if rv else npclights.SL).items():
                    for (entity, obj), (kind, _, _) in rules.items():
                        with self.subTest(rv=rv, area=area, entity=entity):
                            self.check_placement(rv, area, entity, obj, kind)
            finally:
                if rv:
                    ravlog.restore_layout()

    def test_workers_keep_their_lantern_after_the_native_region_sort_and_a_walk(self):
        gd = Mock()
        area, obj, size = 0x0E, 251, targeting.MAP_THING_SIZE
        table = bytearray(3 * size)
        for i, (entity, x, y) in enumerate(((60, 1016, 88), (61, 1352, 88), (168, 1992, 408))):
            struct.pack_into('<H', table, i*size+1, entity)
            struct.pack_into('<HH', table, i*size+9, x, y)
            struct.pack_into('<h', table, i*size+26, obj)
        expected = {(60, obj): 2, (168, obj): 2}
        self.assertEqual(npclights.live_rules(gd, False, area, table), expected)
        struct.pack_into('<HH', table, 9, 1032, 104)
        struct.pack_into('<HH', table, size+9, 1016, 88)
        self.assertEqual(npclights.live_rules(gd, False, area, table), expected)

    def check_placement(self, rv, area, entity, obj, kind):
        gd = Mock()
        gd.staged_npc_lights = {}
        gd.ds = 0
        gd.region.return_value = area
        size = targeting.MAP_THING_SIZE
        data = bytearray(size * game.MAP_THING_COUNT)
        at = size * 17
        struct.pack_into("<H", data, at+1, entity)
        struct.pack_into("<h", data, at+(27 if rv else 26), obj)
        data[at+(20 if rv else 19)] = 30
        data[at+size:at+2*size] = data[at:at+size]
        struct.pack_into("<H", data, at+size+1, 999)
        gd.guest.read.side_effect = lambda addr, n: data[addr-targeting.MAP_THINGS:addr-targeting.MAP_THINGS+n]
        gd.combatant_creature.return_value = 12
        actor = bytearray(game.CREATURE_SIZE)
        actor[0] = 10
        gd.creature.return_value = actor
        before = worldlights.profiles(gd, rv)
        self.assertEqual(before[34:38], bytes([kind, 10 if kind == 1 else 20, 0, 0]))
        self.assertEqual(worldlights.profiles(gd, rv, daytime_sky=lambda square: True), worldlights.EMPTY)
        self.assertEqual(worldlights.profiles(gd, rv, daytime_sky=lambda square: False), before)
        actor[0] = 0
        self.assertEqual(worldlights.profiles(gd, rv), worldlights.EMPTY)
        actor[0] = 10
        with TemporaryDirectory() as folder, patch('dsloader.launch.DOS_DIR', folder), \
                patch.object(npclights.rings, 'enemies', return_value=[]) as enemies, \
                patch.object(npclights, '_template', return_value=bytes(game.ITEM_SIZE)), \
                patch('dsloader.shopstock.held_pictures', return_value=set()) as inventory, \
                patch.object(npclights.ring, 'Items') as items, patch.object(npclights.itemgate, 'hold'), patch.object(npclights.npcitems, 'add_to') as add:
            items.return_value.word.return_value = 80
            Path(folder, 'OBJEX2.GFF' if rv else 'SEGOBJEX.GFF').touch()
            gd.in_combat.return_value = True
            npclights.give_loot(gd, rv)
            add.assert_not_called()
            enemies.return_value = [17, 18]
            npclights.give_loot(gd, rv)
            add.assert_called_once()
            self.assertEqual(add.call_args.args[1], 12)
            self.assertEqual(add.call_args.args[2][14], 60 if kind == 1 else 0)
            inventory.return_value = {npclights.ravitems.own_object(o) if rv else o for o in (2750, 2752)}
            npclights.give_loot(gd, rv)
            add.assert_called_once()
            # Keep a pre-existing matching light. Only the record allocated by this
            # pass may be withdrawn when the native side or fight flag changes.
            picture = add.call_args.args[2]
            staged = bytearray(picture)
            obj = npclights.lightart.TORCH if kind == 1 else npclights.lightart.LANTERN
            struct.pack_into('<h', staged, 0, -(npclights.ravitems.own_object(obj) if rv else obj))
            gd._worn.return_value = [(42, staged, b''), (80, staged, b'')]
            with patch.object(npclights.ring, 'held'), patch.object(npclights.ring, 'unlink') as unlink:
                enemies.return_value = []
                npclights.give_loot(gd, rv)
                self.assertEqual(unlink.call_args.args[2], 80)
                self.assertFalse(gd.staged_npc_lights)
                enemies.return_value = [17]
                npclights.give_loot(gd, rv)
                add.assert_called_once()
                inventory.return_value = set()
                npclights.give_loot(gd, rv)
                gd.in_combat.return_value = False
                npclights.give_loot(gd, rv, enabled=False)
                self.assertEqual(unlink.call_count, 2)
                self.assertFalse(gd.staged_npc_lights)
