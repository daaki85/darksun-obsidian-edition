"""The lanterns of Continual Light and Continual Darkness (the user's, 2026-12-22): the dark's patch as both helpers
draw it, its rules in a fight (DARK_HIT, DARK_REAR and UNSEEN, run in Unicorn), who sheds it (the party's bearers and
a creature that wears one, the false patriarch's true form), and where the two lanterns lie."""
import json
import os
import struct
import sys
import unittest
from unittest.mock import Mock

TESTS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(TESTS))
sys.path.insert(0, TESTS)

from dsloader import daynight, game, lightart, names, nighttint, npclights, ravager, ravgear, ravitems, widesheet, \
    worldgear, worldlights
import test_nighttint
import test_unseen_helpers as helpers

DARK, CONTINUAL = worldlights.DARKNESS, worldlights.CONTINUAL
AREAS = os.path.join(os.path.dirname(TESTS), "areas", "sl")
COOL_TORCH, COOL_LANTERN = worldlights.COOL_TORCH, worldlights.COOL_LANTERN
COIN_BANDS, TORCH_BANDS, LANTERN_BANDS = (60, 42, 22), (30, 20, 9), (44, 29, 14)
BANDS = {1: TORCH_BANDS, 2: LANTERN_BANDS, CONTINUAL: COIN_BANDS, DARK: COIN_BANDS, COOL_TORCH: TORCH_BANDS,
         COOL_LANTERN: LANTERN_BANDS}


def shade(lights, x, y):
    """The table (0 the hour's, 1-5 the lights', 9-11 the dark's) at a pixel among LIGHTS [(kind, x, y)]."""
    inside = lambda kind, cx, cy, r: worldlights.reaches((cx, cy, r), (x, y))
    out = 0
    for band in range(3):
        for kind, cx, cy in lights:
            if kind != DARK and inside(kind, cx, cy, BANDS[kind][band]):
                out = ((1, 2, 3) if kind in (1, 2) else (1, 4, 5))[band]
    dark = [band for band in range(3) for kind, cx, cy in lights
            if kind == DARK and inside(kind, cx, cy, BANDS[kind][band])]
    if not dark:
        return out
    if any(kind == 3 and inside(kind, cx, cy, 60) for kind, cx, cy in lights):
        return 0
    return nighttint.DARK_PAGE + max(dark)


@unittest.skipIf(helpers.Uc is None or not helpers.shutil.which("nasm"), "needs unicorn and nasm")
class DrawnTests(unittest.TestCase):
    def check(self, case, lights):
        """The whole screen, each pixel in the table SHADE gives, on every VGA plane."""
        case.setUpClass() if hasattr(case, "setUpClass") else None
        pass_ = case()
        s = pass_.scene()
        rav = case.ASM is not None
        objects, count = (0x67b7, 0x264e) if rav else (0x6690, 0x1f72)
        s.ds(objects, struct.pack("<HH", 0, 0x5000))
        s.ds(count, struct.pack("<H", len(lights)))
        equipment = bytearray(4)
        # (the page's corner on the map: a figure at (1040, 538) of page 4 is lit round (40, 30))
        for i, (kind, x, y) in enumerate(lights):
            s.mu.mem_write(0x50000 + 8 * i, struct.pack("<HHHH", 1000 + x, 508 + y, 0, i))
            if rav:
                s.ds(0x67bb + 0x25 * i + 1, struct.pack("<H", i))
            equipment[i] = kind
        put = lambda name, data: test_nighttint.put_tail(s, name, data, case.ASM)
        put("light_equipment", bytes(equipment))
        put("night_tab", bytes([100]) * 256)
        put("light_tables", b"".join(bytes([100 + v]) * 256 for v in range(1, 6)))
        put("dark_tables", b"".join(bytes([109 + v]) * 256 for v in range(3)))
        pass_.run_site(s, 3)
        screen = s.screen()
        wrong = [(x, y, screen[y * 320 + x] - 100, shade(lights, x, y)) for y in range(200) for x in range(320)
                 if screen[y * 320 + x] - 100 != shade(lights, x, y)]
        self.assertEqual(wrong[:5], [], len(wrong))

    def test_the_dark_over_every_light_but_continual_light(self):
        for case in (test_nighttint.NightPassTests, test_nighttint.RavNightPassTests):
            for lights in ([(DARK, 160, 100)], [(DARK, 5, 190)], [(DARK, 161, 99), (1, 190, 100)],
                           [(DARK, 150, 100), (CONTINUAL, 213, 113)],
                           [(CONTINUAL, 90, 80), (DARK, 131, 60), (DARK, 200, 90), (1, 140, 60)],
                           # the small blue-white lights (gearlight.py)
                           [(COOL_TORCH, 160, 100)], [(COOL_LANTERN, 161, 99)],
                           [(COOL_LANTERN, 100, 100), (COOL_TORCH, 130, 110), (2, 150, 90), (1, 200, 100)],
                           [(COOL_LANTERN, 120, 100), (DARK, 160, 110), (CONTINUAL, 60, 90)]):
                with self.subTest(case=case.__name__, lights=lights):
                    self.check(case, lights)


@unittest.skipIf(helpers.Uc is None or not helpers.shutil.which("nasm"), "needs unicorn and nasm")
class RulesTests(unittest.TestCase):
    ATTACKER, TARGET = 7, 12

    def place(self, g, attacker, target):
        for thing, dark in ((self.ATTACKER, attacker), (self.TARGET, target)):
            g.cpu.mem_write(g.profiles + 2 * thing, bytes([worldlights.IN_DARK * dark]))

    def call(self, g, name, **registers):
        g.word(helpers.STACK * 16 + 0x6FE, 0xFFF0)
        state = dict(cs=g.cs, ds=g.ds, ss=helpers.STACK, sp=0x6FE, es=0x7100, bx=0x100, cx=0x2222, dx=0x3333,
                     si=self.ATTACKER, di=self.TARGET, bp=0x0800)
        g.set(**{**state, **registers})
        g.cpu.emu_start(helpers.IMAGE + g.sym[name], helpers.IMAGE + 0xFFF0, count=3000)
        self.assertEqual([g.get(k) for k in ("sp", "cx", "dx", "si", "di", "bp", "ds")],
                         [0x700, 0x2222, 0x3333, self.ATTACKER, self.TARGET, 0x0800, g.ds])

    def test_to_hit(self):
        """4 worse for an attacker in it, 4 easier against a target in it, both cancel; the night's own penalty is
        not added besides, and an undead's +1 at night stays (daynight.dark_to_hit, what the dice log says)."""
        for sequel in (False, True):
            g = helpers.Game(sequel)
            g.word(g.ds * 16 + (0x4206 if sequel else 0x494A), self.TARGET)
            g.word(helpers.STACK * 16 + 0x818, self.ATTACKER)
            for attacker in (False, True):
                for target in (False, True):
                    self.place(g, attacker, target)
                    for night in (0, 1, -1, -3):
                        with self.subTest(sequel=sequel, attacker=attacker, target=target, night=night):
                            self.call(g, "dark_hit", ax=night & 0xFFFF)
                            shroud = daynight.dark_to_hit(attacker, target)
                            want = sum(v for _, v in shroud) + (max(night, 0) if shroud else night)
                            self.assertEqual(struct.unpack("<h", struct.pack("<H", g.get("ax")))[0], want)

    def test_night_vision(self):
        """A thief with Night Vision (NIGHT_EYES) has no moonlight's or starlight's penalty; magical darkness and an
        undead's +1 are as anyone's, and a target's own Night Vision does nothing."""
        for sequel in (False, True):
            g = helpers.Game(sequel)
            g.word(g.ds * 16 + (0x4206 if sequel else 0x494A), self.TARGET)
            g.word(helpers.STACK * 16 + 0x818, self.ATTACKER)
            for mine, its, night, want in ((1, 0, -1, 0), (1, 0, -3, 0), (1, 0, 1, 1), (1, 0, 0, 0), (0, 1, -3, -3),
                                           (2, 0, -3, -daynight.DARK_BLIND), (1, 2, -3, daynight.DARK_BLIND)):
                for thing, state in ((self.ATTACKER, mine), (self.TARGET, its)):
                    g.cpu.mem_write(g.profiles + 2 * thing, bytes([(0, worldlights.NIGHT_EYES, worldlights.NIGHT_EYES | worldlights.IN_DARK)[state]]))
                with self.subTest(sequel=sequel, mine=mine, its=its, night=night):
                    self.call(g, "dark_hit", ax=night & 0xFFFF)
                    self.assertEqual(struct.unpack("<h", struct.pack("<H", g.get("ax")))[0], want)

    def test_no_backstab(self):
        for sequel in (False, True):
            g = helpers.Game(sequel)
            flag, thac0 = (0x21, 0x1E) if sequel else (0x24, 0x20)
            base = helpers.STACK * 16 + 0x800
            for attacker, target, stab in ((a, t, s) for a in (0, 1) for t in (0, 1) for s in (0, 1)):
                self.place(g, attacker, target)
                g.cpu.mem_write(base - flag, bytes([stab]) + (b"" if sequel else b"\0"))
                g.word(base - thac0, 12)
                with self.subTest(sequel=sequel, attacker=attacker, target=target, stab=stab):
                    self.call(g, "dark_rear")
                    lost = stab and (attacker or target)
                    self.assertEqual(g.cpu.mem_read(base - flag, 1)[0], 0 if lost else stab)
                    self.assertEqual(g.read(base - thac0), 14 if lost else 12)

    def test_no_shot(self):
        """No shot into or out of it, by day too and for any race; a neighbour can be struck."""
        for sequel in (False, True):
            g = helpers.Game(sequel)
            g.night(0x2F)
            for site, pair in helpers.UnseenTests.PAIRS.items():
                for thing in pair:
                    g.fighter(thing, 2)
                for dark in ((0, 0), (1, 0), (0, 1), (1, 1)):
                    for thing, shrouded in zip(pair, dark):
                        g.cpu.mem_write(g.profiles + 2 * thing, bytes([worldlights.IN_DARK * shrouded]))
                    with self.subTest(sequel=sequel, site=site, dark=dark):
                        self.assertEqual(g.unseen(site), (0xFFFF if any(dark) else 0, pair))
                        self.assertEqual(g.unseen(site, distance=1), (0, pair))


def worn(obj, slot, sequel=False):
    rec = bytearray(game.ITEM_SIZE)
    struct.pack_into("<h", rec, 0, -(ravitems.own_object(obj) if sequel else obj))
    rec[game.ITEM_SLOT] = slot
    return 0, rec, None


class BearerTests(unittest.TestCase):
    LIGHT, WAIST, NECK = game.LIGHT_SLOT, game.EQUIP_SLOTS.index("waist"), game.EQUIP_SLOTS.index("neck")

    def test_the_party_s(self):
        gd = Mock()
        gd.combatant_creature.side_effect = lambda thing: 0 if thing == 0 else None
        gd.creature.return_value = bytes(game.CREATURE_STATUS + 1)
        light, dark, coin, oil = (worn(obj, slot) for obj, slot in (
            (lightart.LIGHT_LANTERN, self.LIGHT), (lightart.DARK_LANTERN, self.LIGHT), (lightart.COIN, self.NECK),
            (lightart.LANTERN, self.WAIST)))
        for items, kind in (([light], CONTINUAL), ([dark], DARK), ([worn(lightart.DARK_LANTERN, 255)], 0),
                            ([light, coin], CONTINUAL), ([dark, coin], 0), ([dark, coin, oil], 2)):
            gd._worn.return_value = items
            self.assertEqual(nighttint.carriers(gd, 0), bytes((kind, 0, 0, 0)))

    def test_a_creature_s(self):
        """A foe sheds what it wears while it lives and is on the map (in the sequel, what it carries); a neutral
        doesn't: a merchant may have a lantern the party sold."""
        for sequel in (False, True):
            layout = npclights.RAV_THING if sequel else npclights.SL_THING
            offset = ravitems.own_object(lightart.COIN) - lightart.COIN if sequel else 0
            gd = Mock(ds=0)
            rec, member = bytearray(game.CREATURE_SIZE), bytearray(game.CREATURE_SIZE)
            member[game.CREATURE_SIDE] = 1
            gd.creature.side_effect = lambda index: bytes(rec if index else member)
            gd.combatants.return_value = {0: 0, 9: 20}
            gd._worn.return_value = [worn(lightart.DARK_LANTERN, self.WAIST, sequel)]
            data = {layout.things + 9 * layout.size + layout.height: bytes([36])}
            gd.guest.read.side_effect = lambda at, n: data[at]
            drawn = {0, 9}
            with unittest.mock.patch.object(worldlights, "listed", lambda *_: drawn):
                for hp, status, on_map, side, want in (
                        (5, 1, True, 2, {9: (DARK, 24)}), (0, 1, True, 2, {}), (5, 1, False, 2, {}),
                        (5, nighttint.rings.STATUS_DEAD, True, 2, {}), (5, 1, True, nighttint.NEUTRAL, {}),
                        (5, 1, True, 1, {})):
                    struct.pack_into("<h", rec, 0, hp)
                    rec[game.CREATURE_SIDE] = side
                    rec[game.CREATURE_STATUS] = status
                    drawn = {0, 9} if on_map else {0}
                    self.assertEqual(nighttint.bearers(gd, sequel, offset), want)
                drawn, rec[game.CREATURE_SIDE], rec[game.CREATURE_STATUS] = {0, 9}, 2, 1
                gd._worn.return_value = [worn(lightart.DARK_LANTERN, 19, sequel)]  # (in its backpack)
                self.assertEqual(nighttint.bearers(gd, sequel, offset), {9: (DARK, 24)} if sequel else {})

    def test_who_stands_in_it(self):
        size = npclights.SL_THING.size
        data = bytearray(worldlights.COUNT * size)
        for thing, x in ((0, 100), (5, 155), (6, 165), (7, 210)):
            struct.pack_into("<hh", data, thing * size + npclights.SL_THING.feet, x, 108)
        gd = Mock(ds=0)
        gd.guest.read.side_effect = lambda at, n: bytes(data[at - npclights.SL_THING.things:][:n])
        gd.combatants.return_value = {0: 0, 5: 9, 6: 10, 7: 11}
        self.assertEqual(worldlights.dark_things(gd, False, worldlights.EMPTY, bytes((DARK, 0, 0, 0))), {0, 5})
        self.assertEqual(worldlights.lit_things(gd, False, worldlights.EMPTY, bytes((DARK, 0, 0, 0))), set())
        world = bytearray(worldlights.EMPTY)  # (continual light on a creature at 210: it reaches 150)
        world[14:16] = bytes((CONTINUAL, 0))
        struct.pack_into("<hh", data, 7 * size + 3, 210, 100)
        self.assertEqual(worldlights.dark_things(gd, False, bytes(world), bytes((DARK, 0, 0, 0))), {0})
        marked = worldlights.with_lit(worldlights.EMPTY, {5}, {0})
        self.assertEqual((marked[0], marked[10]), (worldlights.IN_DARK, worldlights.LIT))

    def test_by_day(self):
        """The pass comes on by day for the dark alone: the hour's table plain, the three dark ones written, the
        lights' tables left as bright as the day; off again once it is put away."""
        gd = test_nighttint.game(4 * 3600)
        hdr, at = test_nighttint.HDR, test_nighttint.TAIL * 16 + test_nighttint.NIGHT
        gd.guest.write(at - 10, b"LIGHTNIGHT")
        gd.guest.write(at + nighttint.LIGHT_BYTES, b"WLD1")
        gd.guest.write(at + nighttint.DARK_AT, b"DARK")
        items = [worn(lightart.DARK_LANTERN, self.LIGHT)]
        gd.ds, gd.combatant_creature = 0, lambda thing: 0 if thing == 0 else None
        gd.creature = lambda index: bytes(game.CREATURE_STATUS + 1)
        gd._worn = lambda member: items
        nt = nighttint.NightTint()
        nt.update(gd, hdr, True, 1, 1.0)
        palette = bytes(gd.guest.read(test_nighttint.FAR * 16 + test_nighttint.DAC, 768))
        steady = bytearray(palette)
        for i in nt.keep:
            steady[3 * i:3 * i + 3] = bytes(3)
        plain = nighttint.night_table(bytes(steady), nighttint.light(12 * 3600), nt.keep)  # (the hour's own)
        self.assertEqual(gd.guest.read(at, 1), b"\x01")
        self.assertEqual(gd.guest.read(at + 1, 256), plain)
        self.assertEqual(gd.guest.read(at + 1 + 1024, 512), plain * 2)  # (the coin's two)
        self.assertEqual(gd.guest.read(at + nighttint.LIGHT_BYTES - 4, 4), bytes((DARK, 0, 0, 0)))
        for band in range(3):
            table = gd.guest.read(at + 1 + 256 * (nighttint.DARK_PAGE + band), 256)
            before, after = (sum(palette[3 * i + k] for i in t for k in range(3)) for t in (plain, table))
            self.assertLess(after, before * (0.8, 0.65, 0.55)[band])
        items = []
        nt.update(gd, hdr, True, 1, 2.0)
        self.assertEqual(gd.guest.read(at + nighttint.LIGHT_BYTES - 4, 4), bytes(4))
        self.assertFalse(nt.dark)


class WornTests(unittest.TestCase):
    def test_put_on_by_whoever_carries_one(self):
        """People (people.py) wear a continual lantern from the start, in the lantern square; a plain one stays packed."""
        from dsloader import people
        kind = bytearray(20)
        kind[people.TYPE_WORN] = game.LIGHT_CLASS
        for obj, want in ((lightart.DARK_LANTERN, [(5, game.LIGHT_SLOT)]), (lightart.LIGHT_LANTERN, [(5, game.LIGHT_SLOT)]),
                          (lightart.LANTERN, [])):
            self.assertEqual(people.plan([(5, bytes(worn(obj, 14)[1]), bytes(kind))], set()), want)

    def test_chance_shown(self):
        """The chance shown counts the dark: 4 worse out of it, 4 better into it, no backstab and no shot offered."""
        import test_hitchance
        from dsloader import hitchance
        log = test_hitchance.fight()
        plain = hitchance.predict(log.game, 0, test_hitchance.FOE)
        for dark, change in (((True, False), 4), ((False, True), -4), ((True, True), 0)):
            swings = hitchance.predict(log.game, 0, test_hitchance.FOE, dark=dark)
            self.assertEqual([s.thac0 for s in swings], [s.thac0 + change for s in plain if not s.missile])
            self.assertFalse(any("backstab" in (s.how, s.behind_how) for s in swings))


class ItemTests(unittest.TestCase):
    def test_names(self):
        for entry, mod, full, blurb in ((worldgear.LIGHT_LANTERN_NAME, 419, "Lantern of Continual Light", "light lantern"),
                                        (worldgear.DARK_LANTERN_NAME, 420, "Lantern of Continual Darkness", "dark lantern")):
            name = names.NAMES[entry].decode()
            self.assertEqual(ravager.mod_name(entry), mod)
            self.assertEqual(widesheet.FULL_NAMES[name], full)
            self.assertLess(len(widesheet.BLURBS[blurb]), 128)
            table = ravager.item_names()
            self.assertEqual(table[(mod - 256) * 16:].split(b"\0", 1)[0].decode(), name)
        self.assertEqual(ravager.item_names()[(417 - 256) * 16:].split(b"\0", 1)[0], b"Eternal Light Coin")

    def test_places(self):
        """The light in the lamp keeper's trapped box; the dark on the false patriarch's true form, the disguise
        carrying nothing, so it falls as he changes."""
        with open(os.path.join(AREAS, "tsalaxa-outpost.json")) as f:
            patriarch = [a for a in json.load(f)["actors"] if {"gift": "Lantern of Continual Darkness"} in a.get("loot", ())]
        self.assertEqual([a["at"][2]["art"] for a in patriarch], ["grey-isles/patriarch"])
        self.assertIn("unmasked", patriarch[0])
        with open(os.path.join(AREAS, "collapsed-tunnel.json")) as f:
            box = [a for a in json.load(f)["actors"]
                   if {"give": {"gift": "Lantern of Continual Light"}} in a.get("use", {}).get("actions", ())]
        self.assertEqual([a["at"][:2] for a in box], [[200, 600]])
        self.assertTrue(box[0]["use"]["trap"])
        placed = [k for keys in ravgear.WHERE.values() for k in keys if k.startswith("lantern of")]
        self.assertEqual(sorted(placed), ["lantern of continual darkness", "lantern of continual light"])


if __name__ == "__main__":
    unittest.main()
