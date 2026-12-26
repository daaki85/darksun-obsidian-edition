"""Placement identity and combat loot in the two native map record formats."""
import os
import struct
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))  # (run alone from the repository's root too)
from dsloader import dataitems, game, hover, npclights, ravlog, targeting, worldlights

# Each game's map things as the game keeps them: the table's place in its data segment and a record's length
# (Shattered Lands', then Wake of the Ravager's)
THINGS = {False: (0x6694, 32), True: (0x67BB, 37)}


def memory(things, data, addr, n, drawn=None, rv=False):
    """N bytes of a game's memory at ADDR: its map things DATA at THINGS, the draw list holding DRAWN (at 1000h,
    its far pointer and count where the game keeps them) when given, nothing anywhere else."""
    if drawn is not None:
        pointer, count = worldlights.DRAW_LIST[rv]
        low = bytearray(things)
        struct.pack_into("<HH", low, pointer, 0x1000, 0)
        struct.pack_into("<H", low, count, len(drawn))
        for i, thing in enumerate(drawn):
            struct.pack_into("<hhBBH", low, 0x1000 + 8 * i, 0, 0, 0, 0, thing)
        if addr < things:
            return bytes(low[addr:addr + n]).ljust(n, b"\0")
    return (bytes(data[addr - things:addr - things + n]) if addr >= things else b"").ljust(n, b"\0")


class RegionTests(unittest.TestCase):
    def test_prepared_region_takes_precedence(self):
        from test_core import build_gff
        for rv, area, original, copy in [(False, 41, 'RGN29.GFF', 'RGN29.GFF'),
                                          (True, 1, 'RGN001.GFF', 'RGN0012.GFF')]:
            with self.subTest(rv=rv), TemporaryDirectory() as folder:
                install, dos = Path(folder, 'game'), Path(folder, 'dos')
                install.mkdir()
                dos.mkdir()
                stock = dataitems.ENTITY.pack(32, 48, 0, 15, -293)
                added = dataitems.ENTITY.pack(64, 80, 0, 15, -293)
                for path, table in [(install/original, stock), (dos/copy, stock+added)]:
                    path.write_bytes(build_gff({('ETAB', area): table}))
                with patch('dsloader.launch.DOS_DIR', str(dos)):
                    self.assertEqual(npclights.region_homes(rv, area, str(install)),
                                     {0: (293, 2, 3), 1: (293, 4, 5)})


class DrawListTests(unittest.TestCase):
    @patch.object(npclights, "live_rules", return_value={})
    def test_signal_pyre_has_light_only_when_lit(self, _rules):
        from dsloader.islesart import LIGHTS
        gd = Mock(ds=0)
        things, size = THINGS[False]
        data = bytearray(size * game.MAP_THING_COUNT)
        gd.guest.read.side_effect = lambda addr, n: memory(things, data, addr, n, [1], False)
        for name, frame, expected in (("signal-pyre", 0, 0), ("signal-pyre", 1, 1),
                                      ("lit-signal-pyre", 0, 1), ("signal-pyre", 0, 0)):
            struct.pack_into("<H", data, size + npclights.SL_THING.picture, LIGHTS[name])
            data[size + 0x11] = frame
            self.assertEqual(worldlights.profiles(gd, False)[2], expected)

    def test_a_lamp_off_the_draw_list_gives_no_light(self):
        """Issue #1162: a wick whose map record stays loaded but is off the draw list is not drawn, so it neither
        shines nor lights a combatant beside it (the bit that waives the dark's penalty), in both games."""
        for rv, picture in ((False, 206), (True, 3121)):
            with self.subTest(rv=rv), patch.object(npclights, "live_rules", return_value={}):
                layout = npclights.RAV_THING if rv else npclights.SL_THING
                things, size = THINGS[rv]
                data = bytearray(size * game.MAP_THING_COUNT)
                at = 48 * size
                struct.pack_into("<H", data, at + layout.picture, picture)
                struct.pack_into("<H", data, at + layout.slot, 3)
                struct.pack_into("<hh", data, at + 3, 1030, 520)
                data[at + layout.width] = 20
                struct.pack_into("<H", data, 7 * size + layout.slot, 0xFFFF)
                struct.pack_into("<hh", data, 7 * size + layout.feet, 1040, 538)
                drawn = [7, 48]
                gd = Mock()
                gd.ds = 0
                gd.region.return_value = 0
                gd.guest.read.side_effect = lambda addr, n: memory(things, data, addr, n, drawn, rv)
                gd.combatants.return_value = {7: 30}
                world = worldlights.profiles(gd, rv)
                self.assertEqual(world[96], 4)
                self.assertEqual(worldlights.lit_things(gd, rv, world, bytes(4)), {7})
                drawn.remove(48)
                world = worldlights.profiles(gd, rv)
                self.assertEqual(world, worldlights.EMPTY)
                self.assertEqual(worldlights.lit_things(gd, rv, world, bytes(4)), set())


class PlacementTests(unittest.TestCase):
    def setUp(self):
        patcher = patch.object(npclights, 'region_homes')
        self.homes = patcher.start()
        self.addCleanup(patcher.stop)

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

    def test_a_games_things_are_read_its_own_way_whatever_the_loaders_layout(self):
        """The lights are asked for a game (their `ravager`) and took a thing's offsets from it, but the table's
        place, a record's length and the picture's slot from the Loader's names of the moment (targeting's and
        hover's, which ravlog.apply_layout swaps): with the two apart every record was read askew. One layout
        a game now (npclights.SL_THING, RAV_THING): each game's placements still light and still drop their
        light with the Loader's names the other game's."""
        for rv in (False, True):
            ravlog.restore_layout()
            if not rv:
                ravlog.apply_layout()  # (Shattered Lands' things, the names the sequel's; and the other way)
            self.addCleanup(ravlog.restore_layout)
            self.assertNotEqual(THINGS[rv], (targeting.MAP_THINGS, targeting.MAP_THING_SIZE))
            for area, rules in (npclights.RAV if rv else npclights.SL).items():
                for (entity, obj), (kind, _, _) in rules.items():
                    with self.subTest(rv=rv, area=area, entity=entity):
                        self.check_placement(rv, area, entity, obj, kind)

    def test_workers_keep_their_lantern_after_the_native_region_sort_and_a_walk(self):
        gd = Mock()
        area, obj, size = 0x0E, 251, targeting.MAP_THING_SIZE
        table = bytearray(3 * size)
        for i, (entity, x, y) in enumerate(((60, 1016, 88), (61, 1352, 88), (168, 1992, 408))):
            struct.pack_into('<H', table, i*size+1, entity)
            struct.pack_into('<HH', table, i*size+9, x, y)
            struct.pack_into('<h', table, i*size+26, obj)
        gd.combatants.return_value = {0: 8, 1: 9, 2: 10}
        self.homes.return_value = {52: (obj, 63, 5), 54: (obj, 84, 5), 165: (obj, 124, 25)}
        expected = {(60, obj): 2, (168, obj): 2}
        self.assertEqual(npclights.live_rules(gd, False, area, table), expected)
        struct.pack_into('<HH', table, 9, 1032, 104)
        struct.pack_into('<HH', table, size+9, 1016, 88)
        self.assertEqual(npclights.live_rules(gd, False, area, table), expected)

    def test_cold_load_twins_and_two_same_area_reloads(self):
        for rv, area, obj, approved, other in [(False, 41, 293, 110, 112),
                                                (False, 14, 251, 52, 54),
                                                (True, 50, 136, 296, 307)]:
            with self.subTest(rv=rv, obj=obj):
                size = 37 if rv else 32
                if rv:
                    ravlog.apply_layout()
                    self.addCleanup(ravlog.restore_layout)
                table = bytearray(2 * size)
                gd = Mock()
                self.homes.return_value = {approved: (obj, 10, 20), other: (obj, 20, 20)}
                kind = (npclights.RAV if rv else npclights.SL)[area][approved, obj][0]
                for cycle, cols in enumerate(((12, 18), (18, 12), (15, 15))):
                    gd._light_region = None
                    gd.combatants.return_value = {0: 8 + cycle, 1: 22 - cycle}
                    for slot, col in enumerate(cols):
                        at = slot * size
                        struct.pack_into('<H', table, at+1, 40+slot)
                        struct.pack_into('<HH', table, at+9+rv, col*16, 20*16)
                        struct.pack_into('<h', table, at+26+rv, obj)
                    expected = {} if cycle == 2 else {(40 + cycle, obj): kind}
                    self.assertEqual(npclights.live_rules(gd, rv, area, table), expected)

    def test_verified_creature_rosters_survive_exchanged_positions_and_sorted_entities(self):
        for (rv, area, obj), roster in npclights._CREATURE_ROSTERS.items():
            size = 37 if rv else 32
            with self.subTest(rv=rv, area=area), patch.object(targeting, 'MAP_THING_SIZE', size):
                rows = {e: (obj, i, 20) for i, e in enumerate(roster)}
                self.homes.return_value = rows
                table = bytearray(size * len(rows))
                gd = Mock()
                gd.combatants.return_value = dict(enumerate(roster.values()))
                for i in range(len(rows)):
                    struct.pack_into('<H', table, i*size+1, 777-i)
                    struct.pack_into('<HH', table, i*size+9+rv, 16*(len(rows)-1-i), 320)
                    struct.pack_into('<h', table, i*size+26+rv, obj)
                placements = (npclights.RAV if rv else npclights.SL)[area]
                expected = {(777-i, obj): placements[e, obj][0] for i, e in enumerate(roster)
                            if (e, obj) in placements}
                self.assertEqual(npclights.live_rules(gd, rv, area, table), expected)
                # The fountain script spawns another guard of the same object.
                # It survives when the approved owner dies and occupies his square.
                extra = len(rows)
                table.extend(table[:size])
                struct.pack_into('<H', table, extra*size+1, 888)
                gd.combatants.return_value[extra] = 31
                self.assertEqual(npclights.live_rules(gd, rv, area, table), expected)
                del gd.combatants.return_value[0]
                expected.pop((777, obj), None)
                self.assertEqual(npclights.live_rules(gd, rv, area, table), expected)

    def test_partial_table_does_not_permanently_bind_the_first_twin(self):
        gd = Mock()
        self.homes.return_value = {110: (293, 90, 28), 112: (293, 88, 29)}
        size = targeting.MAP_THING_SIZE
        table = bytearray(2*size)
        def actor(slot, entity, col, row):
            at = slot*size
            struct.pack_into('<H', table, at+1, entity)
            struct.pack_into('<HH', table, at+9, col*16, row*16)
            struct.pack_into('<h', table, at+26, 293)
        actor(0, 117, 90, 28)
        gd.combatants.return_value = {0: 9}
        npclights.live_rules(gd, False, 41, table)
        actor(0, 117, 88, 29)
        actor(1, 113, 91, 28)
        gd.combatants.return_value[1] = 8
        self.assertEqual(npclights.live_rules(gd, False, 41, table), {(113, 293): 1})

    def test_unique_object_far_from_home_and_unlit_neighbour(self):
        gd = Mock()
        self.homes.return_value = {110: (293, 90, 28)}
        gd.combatants.return_value = {0: 8}
        table = bytearray(targeting.MAP_THING_SIZE*2)
        for slot in range(2):
            at = slot*targeting.MAP_THING_SIZE
            struct.pack_into('<H', table, at+1, 400+slot)
            struct.pack_into('<HH', table, at+9, (5+slot)*16, 80*16)
            struct.pack_into('<h', table, at+26, 293)
        self.assertEqual(npclights.live_rules(gd, False, 41, table), {(400, 293): 1})
        # A prepared ETAB with an additional guard at the visible NPC's position.
        gd._light_region = None
        self.homes.return_value[600] = (293, 5, 80)
        self.assertEqual(npclights.live_rules(gd, False, 41, table), {})

    def test_castle_guard_uses_prepared_object_or_stock_save(self):
        gd = Mock()
        self.homes.return_value = {121: (2560, 72, 66), 130: (55, 80, 80)}
        gd.combatants.return_value = {0: 8, 1: 9}
        size = targeting.MAP_THING_SIZE
        table = bytearray(2*size)
        for slot, col in enumerate((72, 80)):
            struct.pack_into('<H', table, slot*size+1, 400+slot)
            struct.pack_into('<HH', table, slot*size+9, col*16, (66 if slot == 0 else 80)*16)
        struct.pack_into('<h', table, size+26, 55)
        for obj in (2560, 55):
            gd._light_region = None
            struct.pack_into('<h', table, 26, obj)
            self.assertEqual(npclights.live_rules(gd, False, 0x1c, table), {(400, obj): 1})

    def band_table(self, rv, obj, count):
        size = targeting.MAP_THING_SIZE
        table = bytearray(size * (count + 4))
        for thing in range(4, 4 + count):
            struct.pack_into('<H', table, thing*size+1, 0)  # (a script's people: no ETAB entry of their own)
            struct.pack_into('<h', table, thing*size+(27 if rv else 26), obj)
        return table

    def test_bands_light_one_in_three_and_keep_them(self):
        """Daaki's 2026-12-09: more people with lights. A band of seven Renegades has three bearers, the first
        loaded first; one that dies keeps it (dark), and a new band (none of the old left) gets its own."""
        self.homes.return_value = {}
        for rv, obj in ((False, 289), (True, 204)):
            with self.subTest(rv=rv):
                if rv:
                    ravlog.apply_layout()
                    self.addCleanup(ravlog.restore_layout)
                gd = Mock()
                kind = (npclights.RAV_BANDS if rv else npclights.SL_BANDS)[obj]
                table = self.band_table(rv, obj, 7)
                gd.combatants.return_value = {4 + i: 40 + i for i in range(7)}
                rules = npclights.live_rules(gd, rv, 0x02 if not rv else 0x32, table)
                self.assertEqual(rules, {(npclights.BAND, 4): kind, (npclights.BAND, 5): kind,
                                         (npclights.BAND, 6): kind})
                size = targeting.MAP_THING_SIZE
                self.assertEqual(npclights.source(table, 5 * size, rules, rv), kind)
                self.assertIsNone(npclights.source(table, 7 * size, rules, rv))
                self.assertEqual(npclights.source(table[5*size:6*size], 0, rules, rv, 5), kind)
                del gd.combatants.return_value[4]  # (gone from the fight: still one of the band's)
                self.assertEqual(len(npclights.live_rules(gd, rv, 0x02 if not rv else 0x32, table)), 2)
                gd.combatants.return_value = {4: 90, 5: 91}  # (the next encounter's two)
                self.assertEqual(npclights.live_rules(gd, rv, 0x02 if not rv else 0x32, table),
                                 {(npclights.BAND, 4): kind})

    def test_a_band_gone_for_a_poll_is_a_new_band_in_an_old_slot(self):
        """Codex #699: a band in slots 8-10 (8 lit), a poll with none of them, then one of the next band in
        slot 9: the newcomer carries the band's light, not the absent slot 8."""
        self.homes.return_value = {}
        for rv, obj in ((False, 289), (True, 204)):
            with self.subTest(rv=rv):
                if rv:
                    ravlog.apply_layout()
                    self.addCleanup(ravlog.restore_layout)
                gd = Mock()
                area = 0x32 if rv else 0x02
                kind = (npclights.RAV_BANDS if rv else npclights.SL_BANDS)[obj]
                table = self.band_table(rv, obj, 3)
                gd.combatants.return_value = {4: 8, 5: 9, 6: 10}
                self.assertEqual(npclights.live_rules(gd, rv, area, table), {(npclights.BAND, 4): kind})
                gd.combatants.return_value = {}
                self.assertEqual(npclights.live_rules(gd, rv, area, table), {})
                gd.combatants.return_value = {4: 9}
                self.assertEqual(npclights.live_rules(gd, rv, area, table), {(npclights.BAND, 4): kind})

    def test_no_band_light_where_the_object_has_a_placement(self):
        gd = Mock()
        self.homes.return_value = {121: (55, 72, 66)}
        table = self.band_table(False, 55, 3)
        gd.combatants.return_value = {4: 40, 5: 41, 6: 42}
        rules = npclights.live_rules(gd, False, 0x1c, table)
        self.assertFalse([k for k in rules if k[0] == npclights.BAND])
        gd._light_region = None
        self.assertEqual(npclights.live_rules(gd, False, 0x1d, table), {(npclights.BAND, 4): 2})

    def test_the_opening_shows_defiler_carries_a_torch(self):
        """Daaki's 2026-12-13: the Defiler the Rampager kills in the arena's opening show (object 296, the party
        watching on no side) carries a torch, dropped on his body. Not the champions' Defiler or Kalzith (296 too,
        with the party on its side), and nowhere else."""
        from dsloader import rings
        self.homes.return_value = {}
        table = self.band_table(False, 296, 1)
        for area, side, want in ((0x2A, rings.SIDE_NEUTRAL, {(npclights.BAND, 4): 1}),
                                 (0x2A, 1, {}), (0x2B, rings.SIDE_NEUTRAL, {})):
            with self.subTest(area=area, side=side):
                gd = Mock()
                leader = bytearray(game.CREATURE_SIZE)
                leader[game.CREATURE_SIDE] = side
                gd.creature.return_value = bytes(leader)
                gd.combatants.return_value = {4: 6}
                rules = npclights.live_rules(gd, False, area, table)
                self.assertEqual(rules, want)
                if want:
                    self.assertEqual(npclights.source(table, 4 * targeting.MAP_THING_SIZE, rules, False), 1)

    def test_band_objects_are_people(self):
        """Every band's object is a person of the game's, by the name its record gives (with the games' files)."""
        import os
        from dsloader import gff
        names = {False: {289: 'Renegade', 290: 'Wild Mul', 195: 'Drajian Guard', 55: 'Castle Guard', 64: 'Low Warren Thug'},
                 True: {204: 'Draxan', 137: 'Mercenary', 135: 'Tyrian Soldier', 474: 'Guard', 369: 'Defiler'}}
        for rv, env, name, at in ((False, 'DSUN_SL', 'SEGOBJEX.GFF', 0x28), (True, 'DSUN_WOTR', 'OBJEX.GFF', 0x21)):
            folder = os.environ.get(env)
            if not folder:
                continue
            objects = gff.read_gff(Path(folder, name).read_bytes())
            bands = npclights.RAV_BANDS if rv else npclights.SL_BANDS
            for obj in bands:
                with self.subTest(rv=rv, obj=obj):
                    person = next(r.data for r in dataitems.records(objects['RDFF', obj])[0] if r.kind == 2)
                    got = person[at:at + 16].split(b'\0')[0].decode('latin1')
                    self.assertTrue(got)
                    if obj in names[rv]:
                        self.assertEqual(got, names[rv][obj])

    def check_placement(self, rv, area, entity, obj, kind):
        gd = Mock()
        gd.staged_npc_lights = {}
        gd.ds = 0
        gd.region.return_value = area
        things, size = THINGS[rv]
        data = bytearray(size * game.MAP_THING_COUNT)
        at = size * 17
        struct.pack_into("<H", data, at+1, entity)
        struct.pack_into("<h", data, at+(27 if rv else 26), obj)
        data[at+(20 if rv else 19)] = 30
        data[at+size:at+2*size] = data[at:at+size]
        struct.pack_into("<H", data, at+size+1, 999)
        drawn = [17, 18]
        gd.guest.read.side_effect = lambda addr, n: memory(things, data, addr, n, drawn, rv)
        gd.combatant_creature.return_value = 12
        actor = bytearray(game.CREATURE_SIZE)
        actor[0] = 10
        gd.creature.return_value = actor
        col, row = (npclights.RAV if rv else npclights.SL)[area][entity, obj][1:]
        self.homes.return_value = {entity: (obj, col, row), 999: (obj, col+8, row)}
        gd.combatants.return_value = {17: 12, 18: 13}
        struct.pack_into('<HH', data, at+9+rv, 16*(col+1), 16*row)
        struct.pack_into('<HH', data, at+size+9+rv, 16*(col+8), 16*row)
        before = worldlights.profiles(gd, rv)
        self.assertEqual(before[34:38], bytes([kind, 10 if kind == 1 else 20, 0, 0]))
        self.assertEqual(worldlights.profiles(gd, rv, daytime_sky=lambda square: True), worldlights.EMPTY)
        self.assertEqual(worldlights.profiles(gd, rv, daytime_sky=lambda square: False), before)
        actor[0] = 0
        self.assertEqual(worldlights.profiles(gd, rv), worldlights.EMPTY)
        actor[0] = 10
        drawn.remove(17)  # (taken off the draw list, its record still loaded: no light, issue #1162)
        self.assertEqual(worldlights.profiles(gd, rv), worldlights.EMPTY)
        drawn.insert(0, 17)
        self.assertEqual(worldlights.profiles(gd, rv), before)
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


class OneLayoutTests(unittest.TestCase):
    """A game's map things by its own layout (npclights.SL_THING, RAV_THING) wherever the Loader's names point."""

    def other_games_names(self, rv):
        ravlog.restore_layout()
        if not rv:
            ravlog.apply_layout()
        self.addCleanup(ravlog.restore_layout)

    def test_layouts_are_the_loaders_names(self):
        """Each layout's numbers are the ones the Loader's other readers go by: targeting's and hover's as they
        stand for Shattered Lands, and as ravlog.apply_layout sets them for the sequel."""
        for rv, layout in ((False, npclights.SL_THING), (True, npclights.RAV_THING)):
            ravlog.restore_layout()
            if rv:
                ravlog.apply_layout()
                self.addCleanup(ravlog.restore_layout)
            with self.subTest(rv=rv):
                self.assertEqual((layout.things, layout.size), THINGS[rv])
                self.assertEqual(
                    (layout.things, layout.size, layout.feet, layout.slot, layout.rise, layout.width, layout.height),
                    (targeting.MAP_THINGS, targeting.MAP_THING_SIZE, targeting.MAP_FEET, hover.MAP_PICTURE,
                     hover.MAP_RISE, hover.MAP_WIDTH, hover.MAP_HEIGHT))

    def test_a_bands_bearer_by_its_thing_number(self):
        """A band's rule is kept by the map thing's number, which source() works out from the record's place:
        thing 20 of the sequel's 37-byte records came out as 23 by Shattered Lands' 32."""
        for rv in (False, True):
            with self.subTest(rv=rv), patch.object(npclights, 'region_homes', return_value={}):
                self.other_games_names(rv)
                size = THINGS[rv][1]
                obj, kind = next(iter((npclights.RAV_BANDS if rv else npclights.SL_BANDS).items()))
                table = bytearray(size * 24)
                for thing in (20, 21, 22):
                    struct.pack_into('<h', table, thing * size + (27 if rv else 26), obj)
                gd = Mock()
                gd.combatants.return_value = {20: 40, 21: 41, 22: 42}
                rules = npclights.live_rules(gd, rv, 0x32 if rv else 0x02, table)
                self.assertEqual(rules, {(npclights.BAND, 20): kind})
                self.assertEqual(npclights.source(table, 20 * size, rules, rv), kind)
                self.assertIsNone(npclights.source(table, 21 * size, rules, rv))

    def test_who_stands_in_a_light(self):
        """worldlights.lit_things and its map lights' centres: a torch bearer's own light and a brazier's, each
        with one combatant inside it and one outside."""
        for rv in (False, True):
            with self.subTest(rv=rv):
                self.other_games_names(rv)
                things, size = THINGS[rv]
                data = bytearray(worldlights.COUNT * size)
                for thing, feet in ((0, (100, 108)), (5, (125, 108)), (6, (135, 108)), (7, (400, 300))):
                    struct.pack_into("<hh", data, thing * size + 9 + rv, *feet)
                struct.pack_into("<hh", data, 40 * size + 3, 390, 280)  # (a brazier: its left and top)
                data[40 * size + 0x12 + rv] = 20  # (its width)
                world = bytearray(worldlights.EMPTY)
                world[80:82] = bytes((1, 12))
                gd = Mock()
                gd.ds = 0
                gd.guest.read.side_effect = lambda addr, n: memory(things, data, addr, n)
                gd.combatants.return_value = {0: 0, 5: 9, 6: 10, 7: 11}
                self.assertEqual(worldlights.lit_things(gd, rv, bytes(world), bytes((1, 0, 0, 0))), {0, 5, 7})
                self.assertEqual(worldlights.centre(bytes(data), 40, (1, 12), rv), (400, 292))
