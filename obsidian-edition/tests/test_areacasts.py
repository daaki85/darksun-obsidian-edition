"""Spells of its own for a creature of the area editor's maps (dsloader/areacasts.py): the list a layout gives, the
numbers and the marker it is kept by, the table the Loader writes, and both helpers' OWN SPELLS at the games'
patched places in an emulated CPU, on fake creatures. The game's files (DSUN_SL, DSUN_WOTR) and unicorn where needed."""
import json
import os
import shutil
import struct
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dsloader import areaart, areacasts, areanumbers, areas, areastory, dataitems, game, gamepatch, ravager, shapeshift  # noqa: E402

try:
    from unicorn import Uc, UC_ARCH_X86, UC_HOOK_INTR, UC_MODE_16
    from unicorn import x86_const as r
except ImportError:
    Uc = None

GAMES = {"sl": os.environ.get("DSUN_SL"), "wotr": os.environ.get("DSUN_WOTR")}
FILES = unittest.skipUnless(all(GAMES.values()), "DSUN_SL and DSUN_WOTR not set")
CASTER = {"sl": 258, "wotr": 369}  # (a defiler of each game)
# A list of each game: an attack of the game's own, one of the mod's, a spell for itself, a heal.
SPELLS = {"sl": [8, 200, 12, 71], "wotr": [8, 322, 12, 117]}
TSR, DS, SS, CODE = 0x1000, 0x6000, 0x7000, 0x5000
CREATURES, SHEETS, WEIGHTS = 0x4000, 0x4200, 0x4400


class Machine:
    """The helper of GAME in an emulated CPU, with one creature (thing 5) whose sheet has SET."""
    SL = dict(things=0x3972 - 0x4356, creature=0xC37, state=0x1C, sides=(2, 1), levels=0x24, creatures=0x1665, size=0x3A, sheets=0x1661, sheet=0x47, set=0x3E,
              effects=(0x3BF6 - 0x4356, 0x106, 0x1E24, 10), places=(0x669D, 0x20), after=(0x3931 - 0x4356, 0x1DD))
    WOTR = dict(things=0x3F49 - 0x47E0, creature=0xC34, state=0x14, sides=(7, 0), levels=0x1E,
                creatures=0x19C9, size=0x31, sheets=0x19C5, sheet=ravager.SHEET_SIZE, set=0x38,
                effects=(0x3E71 - 0x47E0, 0x24D, 0x2100, 10), places=(0x67C5, 0x25), after=(0x3E71 - 0x47E0, 0xAC6))

    def __init__(self, variant, casts, chosen, hp=(20, 20), effect=None):
        from test_dsclog import HDR_SIG, install_at, load_image, real_mode_interrupt
        self.wake = variant == "wotr"
        at = self.at = self.WOTR if self.wake else self.SL
        mu = self.mu = Uc(UC_ARCH_X86, UC_MODE_16)
        mu.mem_map(0, 0x100000)
        mu.hook_add(UC_HOOK_INTR, real_mode_interrupt)
        if self.wake:
            from dsloader import ravlog
            from test_dsclog_drawing import build
            from test_ravkits import ASM
            exe, sym = build(ASM)
            image = bytearray(exe[struct.unpack_from("<H", exe, 8)[0] * 16:])
            hdr, vector, handler = image.find(ravlog.HDR_SIG), ravager.VEC_SITE, sym["site_int"]
            struct.pack_into("<H", image, hdr + areacasts.TAIL_SEG, TSR + sym["TAIL_PARAS"])
        else:
            image = bytearray(load_image())
            hdr, vector = image.find(HDR_SIG), gamepatch.VEC_CR_SPELLS
            handler, level = (struct.unpack_from("<H", image, install_at(image, n) + 4)[0]
                              for n in (vector, gamepatch.VEC_SPELL_LEVEL))
            mu.mem_write(gamepatch.VEC_SPELL_LEVEL * 4, struct.pack("<HH", level, TSR))
            struct.pack_into("<H", image, hdr + areacasts.TAIL_SEG,
                             TSR + struct.unpack_from("<H", image, hdr + areacasts.TAIL_SEG + 2)[0])
        mu.mem_write(TSR * 16, bytes(image))
        mu.mem_write(vector * 4, struct.pack("<HH", handler, TSR))
        guest = SimpleNamespace(read=lambda a, n: bytes(mu.mem_read(a, n)), write=lambda a, b: mu.mem_write(a, b),
                                allow=lambda spans: None)
        self.helper = TSR * 16 + hdr
        areacasts.Table(variant).update(SimpleNamespace(own_casts=casts, rules=game.RULE_NEW_SPELLS, guest=guest),
                                        TSR * 16 + hdr)
        mu.mem_write((DS + at["things"]) * 16 + at["creature"] + 5 * 3, struct.pack("<H", 7))
        mu.mem_write(DS * 16 + at["creatures"], struct.pack("<HH", 0, CREATURES))
        mu.mem_write(DS * 16 + at["sheets"], struct.pack("<HH", 0, SHEETS))
        creature = CREATURES * 16 + 7 * at["size"]
        mu.mem_write(creature, struct.pack("<h", hp[0]))
        mu.mem_write(creature + 4, struct.pack("<H", 3))
        sheet = SHEETS * 16 + 3 * at["sheet"]
        mu.mem_write(sheet + 8, struct.pack("<h", hp[1]))
        mu.mem_write(sheet + at["set"], bytes((chosen,)))
        mu.mem_write(sheet + at["levels"], bytes((4, 9, 2)))
        if effect:
            seg, off, count, _ = at["effects"]
            row = bytearray(10)
            struct.pack_into("<H", row, 0, 5)
            row[6] = effect
            mu.mem_write((DS + seg) * 16 + off, bytes(row))
            mu.mem_write(DS * 16 + count, struct.pack("<H", 1))
        self.stands(5, 7, at["sides"][0])
        self.places = {}
        for patch in (ravager.PATCHES if self.wake else gamepatch.PATCHES):
            if patch.name.startswith("own_spells") or patch.name in ("spell_level", "kit_cast_level"):
                self.places[patch.offset] = patch

    def run(self, at, outs=(), frame=(), parent=None, **regs):
        """The patched place AT (a file offset): (the place it goes on at, its registers). FRAME: {[BP+n]: word}."""
        mu, patch = self.mu, self.places[at]
        start = CODE * 16 + 0x4000
        for offset in (at + len(patch.replacement), *outs):
            mu.mem_write(start + offset - at, b"\xF4")
        mu.mem_write(start, patch.replacement)
        bp, over = 0x600, 0x700
        mu.mem_write(SS * 16 + bp, struct.pack("<H", over))
        for base, words in ((bp, dict(frame)), (over, {6: 5} if parent is None else parent)):
            for n, value in words.items():
                mu.mem_write(SS * 16 + base + n, struct.pack("<H", value & 0xFFFF))
        kept = dict(eax=0x1111, ebx=0x2222, ecx=0x3333, edx=0x4444, esi=0x5555, edi=0x6666)
        kept.update(regs)
        for name, value in dict(cs=CODE, ds=DS, ss=SS, esp=0x500, ebp=bp, eflags=0x202, **kept).items():
            mu.reg_write(getattr(r, "UC_X86_REG_" + name.upper()), value)
        mu.emu_start(start, 0, count=200000)
        got = {name: mu.reg_read(getattr(r, "UC_X86_REG_" + name.upper())) & 0xFFFF
               for name in ("eax", "ebx", "ecx", "edx", "esi", "edi", "es", "ds", "ebp", "esp", "ip")}
        assert (got["ds"], got["ebp"], got["esp"]) == (DS, bp, 0x500), got
        on = got["ip"] - 1 - 0x4000 + at
        return on, got, kept

    def stands(self, thing, creature, side, state=0):
        """THING is CREATURE, on SIDE and in STATE (3 and more: out of the fight)."""
        at, mu = self.at, self.mu
        mu.mem_write((DS + at["things"]) * 16 + at["creature"] - 1 + thing * 3, struct.pack("<BH", 2, creature))
        mu.mem_write(CREATURES * 16 + creature * at["size"] + at["state"], bytes((state, side)))

    def square(self, thing, at):
        base, size = self.at["places"]
        self.mu.mem_write(DS * 16 + base + thing * size, struct.pack("<HH", *(16 * n + 8 for n in at)))

    def fight(self, own, foe):
        """The creature stands on square OWN, and is after thing 9, on FOE (None: after nobody)."""
        seg, off = self.at["after"]
        self.mu.mem_write((DS + seg) * 16 + off + 7 * 2, struct.pack("<h", 9 if foe else -1))
        self.square(5, own)
        self.square(9, foe or own)

    def word(self, segment, at):
        return struct.unpack("<H", self.mu.mem_read(segment * 16 + at, 2))[0]


CASTS = {"sl": {12: [(8, 40, 0), (200, 25, 0), (136, 50, 0), (1, 20, 0x21), (71, 30, 0xFF), (203, 60, 0xFE)], 10: [(9, 1, 0)]},
         "wotr": {14: [(8, 40, 0), (322, 30, 0), (208, 50, 0), (1, 20, 0x21), (117, 30, 0xFF), (211, 60, 0xFE)], 13: [(9, 1, 0)]}}


@unittest.skipIf(Uc is None or not shutil.which("nasm"), "needs unicorn and nasm")
class HelperTests(unittest.TestCase):
    def machine(self, variant, chosen=None, **more):
        return Machine(variant, CASTS[variant], (12 if variant == "sl" else 14) if chosen is None else chosen, **more)

    def test_the_list_is_counted_out(self):
        """SL 5DB0Bh: DX the spell in place CL of the sheet's list. The game's own set 3 comes from its table."""
        m = self.machine("sl")
        at = 0x5DB0B
        m.mu.mem_write(CREATURES * 16 + 0x110 + 3 * 14 + 2, struct.pack("<H", 27))
        for chosen, place, spell in ((12, 0, 8), (12, 2, 136), (12, 4, 71), (12, 6, 0xFFFF), (3, 1, 27), (99, 0, 0xFFFF)):
            on, got, kept = m.run(at, ebx=chosen * 14 + place * 2, es=CREATURES)
            self.assertEqual((on, got["edx"]), (at + 5, spell), (chosen, place))
            self.assertEqual([got[k] for k in ("eax", "ebx", "ecx", "esi", "edi", "es")],
                             [kept["eax"], kept["ebx"], kept["ecx"], kept["esi"], kept["edi"], CREATURES])

    def test_a_spells_place_in_the_list(self):
        """SL 5DCBEh: a set of the game's goes on to its search; one of ours is answered, past 127 too."""
        m, at = self.machine("sl"), 0x5DCBE
        outs = (0x5DCC9, 0x5DCF4)
        self.assertEqual(m.run(at, outs, {6: 3, 8: 8})[0], 0x5DCC9)
        for spell, place in ((8, 0), (200, 1), (136, 2), (71, 4), (9, 0xFFFF)):
            on, got, _ = m.run(at, outs, {6: 12, 8: spell})
            self.assertEqual((on, got["eax"]), (0x5DCF4, place), spell)

    def test_wakes_list(self):
        """Wake's far pointer to the sheet's list, wherever it is read; ours ends in FFFFh."""
        m = self.machine("wotr")
        m.mu.mem_write(CREATURES * 16 + 0x14 + 3 * 4, struct.pack("<HH", 0x1234, 0x4321))
        for at in (0x622A4, 0x622EF, 0x624C2, 0x624E1, 0x62E94, 0x62ED8, 0x62F80, 0x62FC4):
            on, got, kept = m.run(at, ebx=14 * 4, es=CREATURES)
            self.assertEqual(on, at + 5)
            self.assertEqual([m.word(got["es"], got["ebx"] + 2 * i) for i in range(7)], [8, 322, 208, 1, 117, 211, 0xFFFF])
            self.assertEqual([got[k] for k in ("eax", "ecx", "edx", "esi", "edi")],
                             [kept[k] for k in ("eax", "ecx", "edx", "esi", "edi")])
            _, got, _ = m.run(at, ebx=3 * 4, es=CREATURES)
            self.assertEqual((got["es"], got["ebx"]), (0x4321, 0x1234))
            _, got, _ = m.run(at, ebx=99 * 4, es=CREATURES)
            self.assertEqual(m.word(got["es"], got["ebx"]), 0xFFFF)

    def weight(self, m, spell):
        for at in ((0x5EF46, 0x5EF73) if m.wake else (0x5A45E, 0x5A48B)):
            on, got, _ = m.run(at, esi=spell, es=WEIGHTS)
            assert on == at + 5
        return got["eax"] & 0xFF

    def test_weights(self):
        """The list's weight for a spell of its own; the game's for another's or a stock creature's."""
        for variant, ours, heal in (("sl", 200, 71), ("wotr", 322, 117)):
            with self.subTest(variant):
                m = self.machine(variant)
                m.mu.mem_write(WEIGHTS * 16, bytes(range(256)))
                self.assertEqual([self.weight(m, n) for n in (8, ours, 1, 30)], [40, dict(sl=25, wotr=30)[variant], 20, 30])
                self.assertEqual(self.weight(m, heal), 0)  # (unhurt)
                m = self.machine(variant, hp=(10, 20), effect=0x21)
                self.assertEqual((self.weight(m, heal), self.weight(m, 1)), (30, 0))  # (half left, the effect on it)
                m = self.machine(variant, chosen=3)
                m.mu.mem_write(WEIGHTS * 16, bytes(range(256)))
                self.assertEqual([self.weight(m, n) for n in (8, 1)], [8, 1])

    def test_a_touch_needs_a_foe_beside_it(self):
        """A touch has its weight only with the one the creature is after on a square next to its own; its aim is the
        game's. And a caster steps back from a foe nearer than five squares, unless it has a touch spell."""
        for variant, touch, aim, own, near, cast, back in (("sl", 203, 0x5A4A2, 0x5A729, 0x57AD5, 0x57B4F, 0x57ADB),
                                                           ("wotr", 211, 0x5EF8A, 0x5F3B9, 0x5BE32, 0x5BEAC, 0x5BE38)):
            with self.subTest(variant):
                m = self.machine(variant)
                for foe, weight in (((11, 21), 60), ((9, 20), 60), ((10, 20), 60), ((12, 20), 0), ((10, 18), 0), (None, 0)):
                    m.fight((10, 20), foe)
                    self.assertEqual(self.weight(m, touch), weight, foe)
                on, got, kept = m.run(aim, (own,), {6: 5, 8: touch, 0x0A: 0x900, 0x0C: 0x902})
                self.assertEqual((on, got["eax"]), (aim + 5, kept["eax"]))
                plain = 10 if variant == "sl" else 13
                for chosen, far, goes in ((None, 3, cast), (None, 5, cast), (plain, 4, back), (plain, 5, cast), (3, 4, back), (3, 9, cast)):
                    m = self.machine(variant, chosen)
                    on, got, kept = m.run(near, (cast,), {-0x0A: far}, esi=5)
                    self.assertEqual(on, goes, (chosen, far))
                    self.assertEqual([got[k] for k in ("eax", "ebx", "ecx", "edx", "edi")],
                                     [kept[k] for k in ("eax", "ebx", "ecx", "edx", "edi")])

    def test_a_druid_in_a_beasts_shape_casts_nothing(self):
        """Under Computer Control a changed druid cast its own spells (Slay Living as a fire drake, 2026-12-26): it goes on
        past the cast, as one with no spell left, however near a foe is. Anyone else casts as before."""
        for variant, near, cast, none, back in (("sl", 0x57AD5, 0x57B4F, 0x57B86, 0x57ADB), ("wotr", 0x5BE32, 0x5BEAC, 0x5BEE3, 0x5BE38)):
            live = shapeshift.Shape(variant == "wotr").layout.live
            for thing, beasts, far, goes in ((2, 4, 7, none), (2, 4, 1, none), (2, 0b1011, 7, cast), (2, 0b1011, 1, back), (2, 0, 7, cast),
                                             (5, 0xFFFF, 7, cast), (18, 0xFFFF, 7, cast)):
                with self.subTest(variant, thing=thing, beasts=beasts, far=far):
                    m = self.machine(variant, 3)
                    m.mu.mem_write(m.helper + live, struct.pack("<H", beasts))
                    on, got, kept = m.run(near, (cast, none), {-0x0A: far}, esi=thing)
                    self.assertEqual(on, goes)
                    self.assertEqual([got[k] for k in ("eax", "ebx", "ecx", "edx", "esi", "edi")],
                                     [kept[k] for k in ("eax", "ebx", "ecx", "edx", "esi", "edi")])

    def test_a_touch_turns_to_the_foe_beside_it(self):
        """One with a touch spell of its own goes after a foe standing next to it, not one of its friends nor one out of
        the fight, when the one the game picked for it stands further off; anyone else keeps the game's."""
        for variant, near, cast in (("sl", 0x57AD5, 0x57B4F), ("wotr", 0x5BE32, 0x5BEAC)):
            hostile, party = (Machine.WOTR if variant == "wotr" else Machine.SL)["sides"]
            for chosen, beside, state, after in ((None, 11, 0, 11), (None, 11, 3, 9), (None, 9, 0, 9), (3, 11, 0, 9)):
                with self.subTest(variant, chosen=chosen, beside=beside, state=state):
                    m = self.machine(variant, chosen)
                    m.fight((10, 20), (11, 20) if beside == 9 else (17, 20))
                    for thing, side, its in ((8, hostile, 0), (9, party, 0), (11, party, state)):
                        m.stands(thing, thing, side, its)
                    m.square(8, (10, 21))
                    m.square(11, (9, 19))
                    on, _, _ = m.run(near, (cast,), {-0x0A: 7, -4: 9}, esi=5)
                    seg, off = m.at["after"]
                    self.assertEqual((on, m.word(SS, 0x600 - 4), m.word(DS + seg, off + 7 * 2)), (cast, after, after))
                    self.assertEqual(m.word(SS, 0x600 - 0x0A), 1 if after == 11 else 7)

    def test_a_spell_of_no_class_is_cast_at_its_own_level(self):
        """The level a spell is cast at for its dice and rounds is 0 when none of the caster's classes has it: one with
        spells of its own casts it at the best level it has."""
        for variant, at in (("sl", 0x5E3D1), ("wotr", 0x629FE)):
            for chosen, found, level in ((None, 0, 9), (None, 4, 4), (3, 0, 0), (3, 4, 4)):
                with self.subTest(variant, chosen=chosen, found=found):
                    m = self.machine(variant, chosen)
                    _, got, kept = m.run(at, (), {-2: 0x0200, 6: 5, 8: 8}, edi=found)
                    self.assertEqual(got["eax" if variant == "sl" else "edi"], level)
                    self.assertEqual([got[k] for k in ("ebx", "ecx", "edx", "esi")], [kept[k] for k in ("ebx", "ecx", "edx", "esi")])

    def test_aim(self):
        """A spell for itself goes to its own square; any other is aimed by the game."""
        for variant, at, own, answer, counter in (("sl", 0x5A4A2, 0x5A729, 0x669D + 5 * 0x20, -0x16),
                                                  ("wotr", 0x5EF8A, 0x5F3B9, 0x67C5 + 5 * 0x25, -0x14)):
            with self.subTest(variant):
                m = self.machine(variant)
                m.mu.mem_write(DS * 16 + answer, struct.pack("<HH", 300, 210))
                frame = {6: 5, 8: 1, 0x0A: 0x900, 0x0C: 0x902, counter: 0x7777}
                on, got, _ = m.run(at, (own,), frame)
                self.assertEqual((on, got["eax"] & 0xFF, m.word(DS, 0x900), m.word(DS, 0x902)), (own, 1, 18, 13))
                on, got, kept = m.run(at, (own,), {**frame, 8: 8})
                self.assertEqual((on, m.word(SS, 0x600 + counter), got["eax"]), (at + 5, 0, kept["eax"]))


class RuleTests(unittest.TestCase):
    def test_what_an_actor_can_have(self):
        self.assertEqual(areacasts.check({"loot": []}), [])
        self.assertEqual(areacasts.check({"mood": "hostile", "spells": [8, 27]}), [8, 27])
        for actor, words in (({"mood": "hostile", "spells": 8}, "list of whole numbers"),
                             ({"mood": "hostile", "spells": [True]}, "list of whole numbers"),
                             ({"loot": [], "spells": [8]}, "Only a creature"),
                             ({"mood": "hostile", "spells": [8, 8]}, "each spell once"),
                             ({"mood": "hostile", "spells": [8], "sheet": {"spell set": 1}}, "not both")):
            with self.subTest(actor), self.assertRaisesRegex(ValueError, words):
                areacasts.check(actor)

    def test_the_stock_list_gives_way(self):
        actor = {"spells": [8], "sheet": {"class 1": 11}}
        self.assertEqual(areacasts.changed(actor), {"class 1": 11, "spell set": 0})
        self.assertEqual(actor["sheet"], {"class 1": 11})
        self.assertEqual(areacasts.changed({"sheet": {"spell set": 2}}), {"spell set": 2})
        self.assertEqual(areacasts.changed({}), {})

    def test_the_markers_row(self):
        casts = {12: [[8, 40, 0], [71, 30, 255]]}
        for row in (None, ["open", 5], ["open", 5, [], 6], [None, None, [], None, {"20001": "torch"}]):
            self.assertIs(areacasts.marked(row, {}), row)
            made = json.loads(json.dumps(areacasts.marked(row, casts)))
            self.assertEqual(made[:len(row or [])], row or [])
            self.assertEqual(areacasts.read(made), {12: [(8, 40, 0), (71, 30, 255)]})
        self.assertEqual(areacasts.read(["open", 5]), {})

    def sets(self, numbers, *casters, variant="sl"):
        """The spell sets of CASTERS, (their part, their spells) each, in order."""
        actors = [({"mood": "hostile", "spells": list(spells)} if spells else {"loot": []}, part) for part, spells in casters]
        given = areacasts.spell_sets(variant, numbers, actors)
        numbers.keep()
        return [given.get(part) for part, _ in casters]

    def test_the_numbers_stay(self):
        for variant in GAMES:
            book = areanumbers.Book(shipped={"17": {}})
            first = areacasts.FIRST[variant]
            casters = ("orc @1,1", (8,)), ("orc @2,2", (27,))
            self.assertEqual(self.sets(book.of(17), *casters, variant=variant), [first, first + 1])
            self.assertEqual(self.sets(book.of(18), *casters[:1], variant=variant), [first + areacasts.ROWS])
            again = book.of(17)
            again.moved(areanumbers.LIST, [("orc", "3,3"), ("orc", "2,2")])
            self.assertEqual(self.sets(again, ("orc @3,3", (8,)), casters[1], variant=variant), [first, first + 1])

    def test_a_shared_number_stays_with_each_creature(self):
        """#1552: what is done to one creature leaves the others' number and spells as a save has them."""
        x, y, z = (8, 27), (27,), (12,)
        for change, then in (((("a @1", ()), ("b @2", x)), [None, 42]),  # its spells taken away
                             ((("a @1", y), ("b @2", x)), [43, 42]),  # changed: the others keep the number
                             ((("a @1", x), ("b @2", y)), [42, 43]),
                             ((("b @2", x),), [42]),  # not on the map now
                             ((("b @2", x), ("a @1", x)), [42, 42]),
                             ((("a @1", y), ("b @2", y)), [42, 42]),  # both changed alike
                             ((("a @1", y), ("b @2", z)), [42, 43]),
                             ((("c @3", x), ("a @1", x), ("b @2", x)), [42, 42, 42])):
            with self.subTest(change=change):
                book = areanumbers.Book()
                self.assertEqual(self.sets(book.of(17), ("a @1", x), ("b @2", x)), [42, 42])
                self.assertEqual(self.sets(book.of(17), *change), then)
                self.assertEqual(self.sets(book.of(17), *change), then)

    def test_two_creatures_given_the_same_spells_keep_their_numbers(self):
        """The save of before has a sheet with each of them."""
        book = areanumbers.Book()
        self.assertEqual(self.sets(book.of(17), ("a @1", (8,)), ("b @2", (27,))), [42, 43])
        self.assertEqual(self.sets(book.of(17), ("a @1", (27,)), ("b @2", (27,)), ("c @3", (27,))), [42, 43, 42])

    def test_a_number_is_given_again_when_none_is_left(self):
        """A map whose casters were changed over and over: the gone ones' numbers go round."""
        book = areanumbers.Book()
        count = areacasts.LAST["sl"] - areacasts.FIRST["sl"] + 1
        many = [(f"orc @{i}", (i + 1,)) for i in range(count)]
        given = self.sets(book.of(17), *many)
        self.assertEqual((min(given), max(given), len(set(given))), (10, 127, count))
        self.assertIn(self.sets(book.of(17), ("elf @1", (999,)))[0], given)
        self.assertEqual(self.sets(book.of(17), *many[5:]), given[5:])
        with self.assertRaisesRegex(ValueError, "No numbers left"):
            self.sets(book.of(17), *many, ("elf @2", (998,)))

    def test_the_table(self):
        """Its size is the helper's, and the mod's spells go when their switch is off."""
        for variant, size in (("sl", 22), ("wotr", 64)):
            self.assertEqual(len(areacasts.table({}, variant)), areacasts.ROWS * size)
        sl = areacasts.table({12: [(8, 40, 0), (200, 25, 0), (71, 30, 255)]}, "sl")
        self.assertEqual(sl[:22], bytes((12, 8, 200, 71, 0, 0, 0, 0, 40, 25, 30, 0, 0, 0, 0, 0, 0, 255, 0, 0, 0, 0)))
        self.assertEqual(areacasts.table({12: [(8, 40, 0), (200, 25, 0)]}, "sl", False)[:3], bytes((12, 8, 0)))
        wake = areacasts.table({14: [(8, 40, 0), (322, 30, 7)]}, "wotr")
        self.assertEqual(struct.unpack_from("<17H", wake), (14, 8, 322, *[0xFFFF] * 14))
        self.assertEqual((wake[34:36], wake[49:51]), (bytes((40, 30)), bytes((0, 7))))

    def test_it_is_written_when_it_changes(self):
        memory = bytearray(0x20000)
        struct.pack_into("<H", memory, 0x100 + areacasts.TAIL_SEG, 0x1000)
        struct.pack_into("<H", memory, 0x100 + areacasts.HEADER["sl"], 0x500)
        writes = []
        def write(at, data):
            writes.append(at)
            memory[at:at + len(data)] = data
        gd = SimpleNamespace(own_casts={}, rules=game.RULE_NEW_SPELLS,
                             guest=SimpleNamespace(read=lambda a, n: bytes(memory[a:a + n]), write=write))
        table = areacasts.Table("sl")
        table.update(SimpleNamespace(), 0x100)
        table.update(gd, 0x100)
        gd.own_casts = {12: [(8, 40, 0)]}
        table.update(gd, 0x100)
        self.assertEqual(writes, [])  # (a helper from before the table: no mark)
        memory[0x10500 - 5:0x10500] = areacasts.MARK
        table.update(gd, 0x100)
        table.update(gd, 0x100)
        self.assertEqual((writes, memory[0x10500:0x10502]), ([0x10500], bytes((12, 8))))
        gd.own_casts = {}
        table.update(gd, 0x100)
        self.assertEqual(memory[0x10500], 0)


SOURCE, AREA, AT = {"sl": 2, "wotr": 50}, {"sl": 17, "wotr": 64}, {"sl": (1504, 448), "wotr": (704, 560)}


def layout(name, *actors):
    rows = [([AT[name][0], AT[name][1] + 32 * i, n], extra) for i, (n, extra) in enumerate(actors)]
    return {"version": 1, "game": name, "source": SOURCE[name], "area": AREA[name], "name": "Shore",
            "objects": [[None, [x, y, 0, 0, n]] for (x, y, n), _ in rows],
            "actors": [{"at": at, "mood": "hostile", **extra} for at, extra in rows]}


@FILES
class FileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.stocks = {name: areas.Stock(folder, name, GAMES["wotr" if name == "sl" else "sl"])
                      for name, folder in GAMES.items()}

    def test_the_choices(self):
        """Every spell offered has a name, a level, a weight the computer picks by and a kind its list can hold; the
        mod's are there; a summons or a detection isn't."""
        for name, count in (("sl", 93), ("wotr", 105)):
            known = areacasts.choices(self.stocks[name])
            self.assertEqual(len(known), count)
            for n, spell in known.items():
                self.assertFalse(spell.name.isdigit(), n)
                self.assertTrue(1 <= spell.level <= 10 and 0 < spell.weight < 128 and 0 <= spell.kind < 256, spell)
            self.assertLessEqual(set(areacasts.OWN[name]), set(known))
            self.assertFalse(set(areacasts.LEFT_OUT[name]) & set(known))
        self.assertEqual(areacasts.choices(self.stocks["sl"])[8][:4], ("Magic Missile", "wizard", 1, 40))
        self.assertEqual({areacasts.choices(self.stocks[name])[n].kind for name, n in (("sl", 203), ("wotr", 211), ("sl", 72))},
                         {areacasts.TOUCH})
        self.assertEqual(areacasts.choices(self.stocks["sl"])[200][:3], ("Spook", "wizard", 1))
        self.assertEqual(areacasts.choices(self.stocks["wotr"])[69][:4], ("Chain Lightning", "wizard", 6, 60))

    def compiled(self, name, one, borrowed):
        """(the region of layout ONE built, every chunk with it)."""
        stock = self.stocks[name]
        scripts = dict(stock.scripts)
        region, art = stock.build(one, borrowed=borrowed)
        areas.apply_art(scripts, one, art)
        areas.doorway(scripts, one)
        return region, {**stock.objects, **borrowed.chunks, **areastory.compile_story(borrowed, region, scripts)}

    def built(self, name, *actors):
        """(the built map, {place: its sheet's (spell set, own word)}, the lists)."""
        stock = self.stocks[name]
        borrowed = areaart.Imports(stock, stock.objects)
        region, chunks = self.compiled(name, layout(name, *actors), borrowed)
        found = {}
        for x, y, _, _, obj in areas.OBJECT.iter_unpack(region["ETAB", AREA[name]]):
            if x == AT[name][0] and y >= AT[name][1] and ("RDFF", abs(obj)) in chunks and abs(obj) not in stock.names:
                records = dataitems.records(chunks["RDFF", abs(obj)])[0]
                at = 0x38 if name == "wotr" else 0x3E
                found[(y - AT[name][1]) // 32] = (records[1].data[at], struct.unpack_from("<h", records[1].data, 14 if name == "wotr" else 16)[0])
        return found, borrowed.casts

    def test_the_built_creature_has_its_list(self):
        for name, spells in SPELLS.items():
            with self.subTest(name):
                first = areacasts.FIRST[name] + areacasts.ROWS
                found, casts = self.built(name, (CASTER[name], {"spells": spells}), (CASTER[name], {}),
                                          (CASTER[name], {"spells": spells}), (CASTER[name], {"spells": spells[:1]}))
                self.assertEqual({found[0][0], found[2][0]}, {first})
                self.assertEqual(found[3][0], first + 1)
                self.assertNotIn(found.get(1, (0, 0))[0], (first, first + 1))
                self.assertEqual(sorted(casts), [first, first + 1])
                self.assertEqual([row[0] for row in casts[first]], spells)
                self.assertEqual(casts[first][3][2], areacasts.HEAL)
                self.assertGreater(casts[first][2][2], 0)
                self.assertEqual(found[0][1], found[2][1])  # (the same sheet: one kept for both)
                self.assertNotEqual(found[0][1], found[3][1])

    def test_a_shared_list_keeps_its_number_in_any_order(self):
        """#1535: the creatures changed over in the layout, the spells and places as they were."""
        for name, spells in SPELLS.items():
            with self.subTest(name):
                book, casts = areanumbers.Book(), []
                pair = [(CASTER[name], {"spells": spells})] * 2
                for order in (1, -1):
                    one = layout(name, *pair)
                    one["actors"] = one["actors"][::order]
                    borrowed = areaart.Imports(self.stocks[name], self.stocks[name].objects)
                    borrowed.numbers = book.of(AREA[name])
                    self.compiled(name, one, borrowed)
                    borrowed.numbers.keep()
                    casts.append(borrowed.casts)
                self.assertEqual(len(casts[0]), 1)
                self.assertEqual(*casts)

    def test_a_shared_list_outlives_another_creatures(self):
        """#1552: one of two kinds of creature with the same spells loses them. The other's set, as a save has it,
        still finds its spells in the helper."""
        for name, other in (("sl", 296), ("wotr", 434)):
            with self.subTest(name):
                spells, book, built = SPELLS[name], areanumbers.Book(), []
                for first in ({"spells": spells}, {}):
                    borrowed = areaart.Imports(self.stocks[name], self.stocks[name].objects)
                    borrowed.numbers = book.of(AREA[name])
                    self.compiled(name, layout(name, (CASTER[name], first), (other, {"spells": spells})), borrowed)
                    borrowed.numbers.keep()
                    built.append(borrowed.casts)
                self.assertEqual(len(built[0]), 1)
                self.assertEqual(*built)

    def test_other_classes_with_a_list_of_its_own(self):
        """The stock creature's list needn't suit the new classes, as it isn't used."""
        for name, spells in SPELLS.items():
            changes = {"class 1": 1, "class 2": 0, "class 3": 0}
            found, _ = self.built(name, (CASTER[name], {"spells": spells, "sheet": changes}))
            self.assertEqual(found[0][0], areacasts.FIRST[name] + areacasts.ROWS)
            with self.assertRaisesRegex(ValueError, "stock spell set"):
                self.built(name, (CASTER[name], {"sheet": changes}))

    def test_a_wrong_list_is_told(self):
        for name in GAMES:
            most = areacasts.MOST[name]
            many = list(areacasts.choices(self.stocks[name]))[:most + 1]
            for spells, words in ((many, f"{most} spells of its own at most"), ([1, 9999], "Spell 9999 is not one")):
                with self.subTest(name=name, words=words), self.assertRaisesRegex(ValueError, words):
                    self.built(name, (CASTER[name], {"spells": spells}))

    def test_check_area(self):
        for name, spells in SPELLS.items():
            stock = self.stocks[name]
            def said(spells, **sheet):
                x, y = AT[name]
                return " ".join(areacasts.warnings(stock, {"at": [x, y, CASTER[name]], "mood": "hostile", "spells": spells, "sheet": sheet}))
            self.assertEqual(said(spells), "")
            self.assertIn("INT 10", said(spells, INT=9))
            self.assertIn("no wizard or priest levels", said(spells, **{"class 1": 10}))
            high = max(areacasts.choices(stock).items(), key=lambda row: row[1].level)
            self.assertIn(f"not {high[1].name}", said([8, high[0]], **{"level 1": 3}))
            self.assertIn("is not one a creature can cast", said([9999]))


if __name__ == "__main__":
    unittest.main()
